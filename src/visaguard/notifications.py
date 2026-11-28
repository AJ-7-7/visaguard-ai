"""Independent channel consent, verification, delivery and account-free management."""

import copy
import hashlib
import secrets
from datetime import UTC, date, datetime, timedelta
from zoneinfo import ZoneInfo

from visaguard import config as feature_config
from visaguard.i18n import notification_template
from visaguard.models import Admission
from visaguard.phone import normalize_email, normalize_phone
from visaguard.scheduling import SchedulePreferences, plan, reminder_text
from visaguard.storage import AccessDenied

SAMPLES = {"email": "visitor@example.invalid", "sms": "+12025550123"}


def management_code(record_id, capability):
    return record_id + "." + capability


def parse_management_code(value):
    parts = value.strip().split(".")
    if len(parts) != 2 or len(parts[0]) != 32 or len(parts[1]) != 43:
        raise AccessDenied("Tracking record is unavailable.")
    return tuple(parts)


def expiry(admission: Admission, created: datetime):
    end = datetime.combine(
        admission.admit_until + timedelta(days=7), datetime.min.time(), ZoneInfo(admission.timezone)
    )
    return min(end.astimezone(UTC), created + timedelta(days=180))


class NotificationService:
    def __init__(self, store, providers: dict, *, live=False, sms_enabled=False):
        if live and not store.persistent:
            raise ValueError("Live destinations require encrypted persistent storage.")
        self.store, self.providers, self.live = store, providers, live
        self.sms_enabled = sms_enabled

    def _sms_allowed(self):
        return feature_config.SMS_RELEASE_AVAILABLE and self.sms_enabled

    def _remove_disabled_sms(self, record):
        if (
            not self._sms_allowed()
            and record.payload
            and (
                "sms" in record.payload["channels"]
                or "sms" in record.payload.get("verification_limits", {})
            )
        ):
            record.payload["channels"].pop("sms", None)
            record.payload.get("verification_limits", {}).pop("sms", None)
            record.save()
            self._forget_provider_records(record.id)

    def create(self, admission: Admission, prefs: SchedulePreferences, now: datetime):
        if problem := admission.tracking_problem():
            raise ValueError(problem)
        if not admission.synthetic and not self.store.persistent:
            raise ValueError(
                "Manual private profiles stay in session memory; "
                "persistent reminders require PostgreSQL."
            )
        expires = expiry(admission, now)
        if expires <= now:
            raise ValueError("The retention period has ended.")
        return self.store.create(
            {
                "synthetic": admission.synthetic,
                "state": "active",
                "created": now.isoformat(),
                "expires": expires.isoformat(),
                "generation": 1,
                "deadline": admission.admit_until.isoformat(),
                "preferences": prefs.model_dump(mode="json"),
                "channels": {},
                "schedule": [
                    job
                    for job in plan(admission, now, prefs)
                    if datetime.fromisoformat(job["due"]) < expires
                ],
            }
        )

    @staticmethod
    def _active(record, now):
        payload = record.payload
        if (
            payload is None
            or payload["state"] == "deleting"
            or datetime.fromisoformat(payload["expires"]) <= now
        ):
            raise AccessDenied("Tracking record is unavailable.")
        return payload

    def read(self, record_id, capability, now):
        with self.store.locked(record_id, capability) as record:
            self._active(record, now)
            self._remove_disabled_sms(record)
            if not self._sms_allowed():
                self._forget_provider_records(record_id)
            return copy.deepcopy(self._active(record, now))

    def request_verification(self, record_id, capability, channel, destination, consent, now):
        if channel == "sms" and not self._sms_allowed():
            self.read(record_id, capability, now)
            raise PermissionError("SMS notifications are temporarily unavailable.")
        if channel not in SAMPLES or not consent:
            raise PermissionError("Select a channel and consent to its reminders.")
        if not self.live and destination != SAMPLES[channel]:
            raise PermissionError("Demo tracking uses only bundled fictional destinations.")
        if self.live:
            destination = (
                normalize_email(destination)
                if channel == "email"
                else normalize_phone(destination, sms=True)
            )
        with self.store.locked(record_id, capability) as record:
            payload = self._active(record, now)
            old = payload["channels"].get(channel, {})
            limits = payload.setdefault("verification_limits", {}).get(channel, old)
            last = limits.get("requested")
            if last and (now - datetime.fromisoformat(last)).total_seconds() < 60:
                raise ValueError("Wait one minute before requesting another code.")
            # Bound repeated sends for this record/channel across process restarts.
            count = limits.get("verification_requests", 0)
            if count >= 5:
                raise ValueError("Verification request limit reached; stop and restart setup.")
            code, salt = f"{secrets.randbelow(1000000):06d}", secrets.token_hex(16)
            data = {
                "destination": destination,
                "consent": True,
                "verified": False,
                "requested": now.isoformat(),
                "verification_requests": count + 1,
                "challenge": {
                    "salt": salt,
                    "digest": hashlib.sha256((salt + code).encode()).hexdigest(),
                    "expires": (now + timedelta(minutes=10)).isoformat(),
                    "attempts": 0,
                },
                "jobs": [],
                "status": "sending verification",
            }
            payload["channels"][channel] = data
            payload["verification_limits"][channel] = {
                "requested": now.isoformat(),
                "verification_requests": count + 1,
            }
            record.save()
            # Hold the same record lock during send and deletion. Do not retry an uncertain OTP.
            try:
                result = self.providers[channel].send(
                    destination,
                    notification_template("verify", payload["preferences"]["language"], code=code),
                    f"{record_id}:verify:{channel}:{count + 1}",
                )
                data["status"] = result.state
                if result.state not in {"accepted", "simulated"}:
                    data["challenge"] = None
            except PermissionError:
                data["status"], data["challenge"] = "restricted", None
            except Exception:
                data["status"], data["challenge"] = "unknown", None
            record.save()
            # Production code is only delivered through the chosen provider, never returned.
            return data["status"], None if self.live else code

    def verify(self, record_id, capability, channel, code, now):
        if channel == "sms" and not self._sms_allowed():
            self.read(record_id, capability, now)
            return False
        with self.store.locked(record_id, capability) as record:
            payload = self._active(record, now)
            data = payload["channels"].get(channel)
            challenge = data.get("challenge") if data else None
            if not challenge or datetime.fromisoformat(challenge["expires"]) <= now:
                if data:
                    data["challenge"] = None
                    record.save()
                return False
            challenge["attempts"] += 1
            matches = secrets.compare_digest(
                challenge["digest"],
                hashlib.sha256((challenge["salt"] + str(code)).encode()).hexdigest(),
            )
            if challenge["attempts"] <= 5 and matches:
                data["verified"], data["challenge"], data["status"] = True, None, "ready"
                data["jobs"] = [
                    copy.deepcopy(job)
                    for job in payload["schedule"]
                    if datetime.fromisoformat(job["due"]) >= now
                ]
            elif challenge["attempts"] >= 5:
                data["challenge"] = None
            record.save()
            return data["verified"]

    def set_paused(self, record_id, capability, paused, now):
        with self.store.locked(record_id, capability) as record:
            self._active(record, now)["state"] = "paused" if paused else "active"
            record.save()

    def stop_channel(self, record_id, capability, channel, now):
        with self.store.locked(record_id, capability) as record:
            self._active(record, now)["channels"].pop(channel, None)
            record.save()

    def refresh_email_status(self, record_id, capability, now):
        self.refresh_channel_status(record_id, capability, "email", now)

    def refresh_channel_status(self, record_id, capability, name, now):
        with self.store.locked(record_id, capability) as record:
            payload = self._active(record, now)
            self._remove_disabled_sms(record)
            channel = payload["channels"].get(name)
            if not channel or not channel["verified"] or not channel["consent"] or not self.live:
                return
            provider = self.providers.get(name)
            if not hasattr(provider, "delivery_status"):
                return
            last = channel.get("status_checked")
            if last and now - datetime.fromisoformat(last) < timedelta(minutes=5):
                return
            channel["status_checked"] = now.isoformat()
            for job in channel["jobs"][-20:]:
                if job["status"] == "accepted" and job.get("provider_id"):
                    if job.get("provider", type(provider).__name__) != type(provider).__name__:
                        job["delivery_status"] = "unavailable"
                    else:
                        try:
                            job["delivery_status"] = provider.delivery_status(job["provider_id"])
                        except Exception:
                            job["delivery_status"] = "unavailable"
            record.save()

    def update(self, record_id, capability, admission, prefs, now):
        if not admission.synthetic and not self.store.persistent:
            raise ValueError("Manual private profiles stay in session memory.")
        jobs = plan(admission, now, prefs)
        with self.store.locked(record_id, capability) as record:
            payload = self._active(record, now)
            self._remove_disabled_sms(record)
            expires = expiry(admission, datetime.fromisoformat(payload["created"]))
            if expires <= now:
                raise ValueError("The retention period has ended.")
            payload.update(
                synthetic=admission.synthetic,
                deadline=admission.admit_until.isoformat(),
                preferences=prefs.model_dump(mode="json"),
                expires=expires.isoformat(),
                generation=payload["generation"] + 1,
                schedule=[j for j in jobs if datetime.fromisoformat(j["due"]) < expires],
            )
            for channel in payload["channels"].values():
                # Preserve already-attempted delivery dates across an update to prevent duplicates.
                attempted = {j["id"] for j in channel["jobs"] if j["attempts"]}
                channel["jobs"] = (
                    [copy.deepcopy(j) for j in payload["schedule"] if j["id"] not in attempted]
                    if channel["verified"]
                    else []
                )
            record.save()

    def delete(self, record_id, capability):
        # Idempotent no-op after another authorized session has already removed the record.
        # Existing records always require authority before any mutation.
        if record_id not in self.store.ids():
            self._forget_provider_records(record_id)
            return True
        with self.store.locked(record_id, capability) as record:
            if record.payload is not None:
                record.payload["state"], record.payload["channels"] = "deleting", {}
                try:
                    record.save()
                except Exception:
                    # A failed state write must still attempt key revocation and verified cleanup.
                    record.erase()
                    self._forget_provider_records(record_id)
                    return True
                record.erase()
            else:
                record.erase()
        self._forget_provider_records(record_id)
        return True

    def _forget_provider_records(self, record_id):
        for provider in self.providers.values():
            if hasattr(provider, "forget_record"):
                provider.forget_record(record_id)

    def dispatch(self, now, record_id=None, capability=None):
        counts = {"simulated": 0, "accepted": 0, "failed": 0, "unknown": 0, "expired": 0}
        if record_id is not None:
            self.read(record_id, capability, now)
        record_ids = [record_id] if record_id is not None else self.store.ids()
        for record_id in record_ids:
            try:
                with self.store.locked(record_id, maintenance=True) as record:
                    payload = record.payload
                    if (
                        payload is None
                        or payload["state"] == "deleting"
                        or datetime.fromisoformat(payload["expires"]) <= now
                    ):
                        record.erase()
                        self._forget_provider_records(record_id)
                        counts["expired"] += 1
                        continue
                    if payload["state"] != "active":
                        self._remove_disabled_sms(record)
                        if not self._sms_allowed():
                            self._forget_provider_records(record_id)
                        continue
                    self._remove_disabled_sms(record)
                    if not self._sms_allowed():
                        self._forget_provider_records(record_id)
                    prefs = SchedulePreferences(**payload["preferences"])
                    for name, channel in payload["channels"].items():
                        challenge = channel.get("challenge")
                        if challenge and datetime.fromisoformat(challenge["expires"]) <= now:
                            channel["challenge"] = None
                        if not channel["verified"] or not channel["consent"]:
                            continue
                        self._dispatch_channel(record, record_id, name, channel, prefs, now, counts)
                    record.save()
            except Exception:
                # Fail closed per record; continue others. No secret-bearing exception logs.
                counts["failed"] += 1
        return counts

    def _dispatch_channel(self, record, record_id, name, channel, prefs, now, counts):
        if name == "sms" and not self._sms_allowed():
            return
        jobs = channel["jobs"]
        for job in jobs:
            if job["status"] == "sending":
                job["status"] = "unknown"  # Worker crashed after persisting the attempt.
        eligible = [
            j
            for j in jobs
            if j["status"] in {"pending", "retry"}
            and datetime.fromisoformat(j.get("retry_at", j["due"])) <= now
        ]
        if not eligible:
            return
        # Missed windows: skip older dates, at most the most recent due job, within 12 hours.
        for job in eligible[:-1]:
            job["status"] = "missed"
        job = eligible[-1]
        if now - datetime.fromisoformat(job["due"]) > timedelta(hours=12):
            job["status"] = "missed"
            return
        local_today = now.astimezone(ZoneInfo(prefs.timezone)).date().isoformat()
        if channel.get("last_attempt_day") == local_today and job["attempts"] == 0:
            job["status"] = "missed"
            return
        if job["attempts"] >= 3:
            job["status"] = "failed"
            return
        payload = record.payload
        provider_name = type(self.providers[name]).__name__
        if job.get("provider", provider_name) != provider_name:
            job["status"] = "restricted"
            counts["failed"] += 1
            return
        job["provider"] = provider_name
        job.setdefault("body", reminder_text(date.fromisoformat(payload["deadline"]), now, prefs))
        job["attempts"] += 1
        job["status"] = "sending"
        channel["last_attempt_day"] = local_today
        record.save()  # Durable attempt before network I/O; same advisory lock until completion.
        key = f"{record_id}:{payload['generation']}:{name}:{job['id']}"
        try:
            result = self.providers[name].send(channel["destination"], job["body"], key)
            job["status"], job["provider_id"] = result.state, result.provider_id
            if result.state == "retry":
                job["status"] = "failed" if job["attempts"] >= 3 else "retry"
                job["retry_at"] = (
                    now
                    + timedelta(seconds=max(result.retry_after, 300 * 2 ** (job["attempts"] - 1)))
                ).isoformat()
            counts[result.state if result.state in counts else "failed"] += 1
        except PermissionError:
            job["status"] = "restricted"
            counts["failed"] += 1
        except Exception:
            job["status"] = "unknown"
            counts["unknown"] += 1
        record.save()
