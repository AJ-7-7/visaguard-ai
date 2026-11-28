"""Consent, reminders, retention and deletion share one serialization boundary."""

import hashlib
import secrets
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from zoneinfo import ZoneInfo

from visaguard.models import Admission, ReminderPreferences
from visaguard.reminders import SimulationProvider, message_body, schedule
from visaguard.storage import AccessDenied, SyntheticVault


@dataclass(frozen=True)
class DeletionResult:
    complete: bool
    message: str


class ReminderService:
    def __init__(self, vault: SyntheticVault, provider: SimulationProvider | None = None):
        self.vault = vault
        self.provider = provider or SimulationProvider()
        self.verifications: dict[bytes, tuple[datetime, str]] = {}

    def issue_verification(self, now: datetime) -> str:
        """Display-only demonstration token; not proof of actual mailbox ownership."""
        with self.vault.lock:
            self._purge_tokens(now)
            if len(self.verifications) >= 5:
                raise ValueError("Verification rate limit reached; retry after token expiry.")
            token = secrets.token_urlsafe(32)
            self.verifications[hashlib.sha256(token.encode()).digest()] = (
                now + timedelta(minutes=10),
                "visitor@example.invalid",
            )
            return token

    def _purge_tokens(self, now: datetime) -> None:
        self.verifications = {
            key: value for key, value in self.verifications.items() if value[0] > now
        }

    def _expiry(self, admission: Admission, created: datetime) -> datetime:
        assert admission.admit_until is not None
        # Midnight after seven calendar days, bounded by 180 days from original consent.
        end = datetime.combine(
            admission.admit_until + timedelta(days=7),
            datetime.min.time(),
            ZoneInfo(admission.timezone),
        )
        return min(end.astimezone(UTC), created + timedelta(days=180))

    def activate(
        self,
        admission: Admission,
        consent: bool,
        token: str,
        now: datetime,
        preferences: ReminderPreferences | None = None,
    ) -> tuple[str, str]:
        if not admission.synthetic:
            raise ValueError("This reminder store accepts fictional records only.")
        if problem := admission.tracking_problem():
            raise ValueError(problem)
        if not consent:
            raise PermissionError("Explicit temporary reminder consent is required.")
        if now.tzinfo is None:
            raise ValueError("An aware time is required.")
        prefs = preferences or ReminderPreferences()
        with self.vault.lock:
            self._purge_tokens(now)
            verification = self.verifications.pop(hashlib.sha256(token.encode()).digest(), None)
            if verification is None:
                raise PermissionError("A fresh simulated destination verification is required.")
            expires = self._expiry(admission, now)
            if expires <= now:
                raise ValueError("The retention period has ended.")
            return self.vault.create(
                {
                    "synthetic": True,
                    "state": "active",
                    "consent": True,
                    "destination": verification[1],
                    "created": now.isoformat(),
                    "expires": expires.isoformat(),
                    "generation": 1,
                    "admission": {
                        key: value
                        for key, value in admission.model_dump(mode="json").items()
                        if key != "arrival"
                    },
                    "preferences": prefs.model_dump(mode="json"),
                    "jobs": [
                        job
                        for job in schedule(admission, now, prefs)
                        if datetime.fromisoformat(job["due"]) < expires
                    ],
                }
            )

    def update(self, record_id: str, capability: str, admission: Admission, now: datetime) -> None:
        if problem := admission.tracking_problem():
            raise ValueError(problem)
        with self.vault.lock:
            payload = self.vault.read(record_id, capability, now)
            if payload is None:
                raise AccessDenied("Tracking record is unavailable.")
            expires = self._expiry(admission, datetime.fromisoformat(payload["created"]))
            if expires <= now:
                raise ValueError("The updated record is outside the retention window.")
            payload["admission"] = {
                key: val
                for key, val in admission.model_dump(mode="json").items()
                if key != "arrival"
            }
            payload["expires"] = expires.isoformat()
            payload["generation"] += 1
            payload["jobs"] = [
                job
                for job in schedule(admission, now, ReminderPreferences(**payload["preferences"]))
                if datetime.fromisoformat(job["due"]) < expires
            ]
            self.vault._write(record_id, payload)

    def pause(self, record_id: str, capability: str, paused: bool, now: datetime) -> None:
        with self.vault.lock:
            payload = self.vault.read(record_id, capability, now)
            if payload is None:
                raise AccessDenied("Tracking record is unavailable.")
            payload["state"] = "paused" if paused else "active"
            self.vault._write(record_id, payload)

    def dispatch(self, record_id: str, capability: str, now: datetime) -> dict[str, int]:
        counts = {"simulated": 0, "failed": 0}
        with self.vault.lock:
            payload = self.vault.read(record_id, capability, now)
            if payload is None or payload["state"] != "active":
                return counts
            for job in payload["jobs"]:
                if job["status"] not in {"pending", "retry"}:
                    continue
                if datetime.fromisoformat(job["due"]) > now:
                    continue
                body = message_body(
                    date.fromisoformat(payload["admission"]["admit_until"]),
                    now,
                    payload["admission"]["timezone"],
                    payload["preferences"]["include_details"],
                )
                key = f"{record_id}:{payload['generation']}:{job['id']}"
                job["attempts"] += 1
                try:
                    job["status"] = self.provider.send(payload["destination"], body, key)
                    counts["simulated"] += 1
                except ConnectionError:
                    job["status"] = "failed" if job["attempts"] >= 3 else "retry"
                    job["due"] = (
                        now + timedelta(minutes=5 * 2 ** (job["attempts"] - 1))
                    ).isoformat()
                    counts["failed"] += 1
            self.vault._write(record_id, payload)
        return counts

    def delete(self, record_id: str, capability: str) -> DeletionResult:
        with self.vault.lock:
            if not self.vault.contains(record_id) and record_id not in self.vault.owners:
                return DeletionResult(True, "No application record remains.")
            self.vault._authorize(record_id, capability)
            try:
                payload = self.vault._read(record_id)
                if payload is not None:
                    payload["state"], payload["jobs"] = "deleting", []
                    self.vault._write(record_id, payload)
                self.verifications.clear()
                self.provider.forget(record_id)
                self.vault.keys.pop(record_id, None)
                self.vault._remove(record_id)
                if self.vault.contains(record_id) or record_id in self.vault.keys:
                    raise RuntimeError("Deletion verification incomplete")
                self.vault.owners.pop(record_id, None)
                return DeletionResult(True, "Application records and pending reminders deleted.")
            except Exception:
                # Even a failed first write must revoke decryption and future sending.
                self.vault.keys.pop(record_id, None)
                return DeletionResult(
                    False, "Deletion incomplete. Access is blocked; retry cleanup."
                )

    def expire(self, now: datetime) -> int:
        count = 0
        with self.vault.lock:
            self._purge_tokens(now)
            for record_id in list(self.vault.owners):
                try:
                    payload = self.vault._read(record_id)
                except Exception:
                    # Corruption or unavailable reads must not preserve sending authority.
                    self.vault.keys.pop(record_id, None)
                    payload = None
                if payload is None or datetime.fromisoformat(payload["expires"]) <= now:
                    # Trusted maintenance path has no externally supplied record selector.
                    self.vault.keys.pop(record_id, None)
                    self.provider.forget(record_id)
                    try:
                        self.vault._remove(record_id)
                        if not self.vault.contains(record_id):
                            self.vault.owners.pop(record_id, None)
                            count += 1
                    except Exception:  # noqa: S112 — no sensitive exception data in logs
                        # Key remains unavailable; maintenance retries physical cleanup.
                        continue
        return count
