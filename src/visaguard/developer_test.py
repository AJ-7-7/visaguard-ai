"""Local operator-only, ephemeral test sessions. Never mounted by the public app."""

import hashlib
import secrets
import time
from dataclasses import replace

from visaguard.diagnostics import notification_preflight
from visaguard.i18n import notification_template
from visaguard.phone import normalize_email
from visaguard.providers import ResendProvider, destination_hash


class DiagnosticSession:
    """One authorized OTP and at most one verified reminder; no files or database.

    CLI flags plus hidden destination grant authority for this session only.
    They never change .env or scheduler settings.
    """

    def __init__(
        self,
        config,
        channel,
        destination,
        *,
        authorize_send=False,
        authorize_cost=False,
        client=None,
        clock=time.monotonic,
    ):
        if not (authorize_send and authorize_cost):
            raise PermissionError("Explicit destination and cost authorization are required.")
        if channel != "email":
            raise PermissionError("SMS notifications are temporarily unavailable.")
        self.destination = normalize_email(destination)
        self.config = replace(
            config,
            live_enabled=True,
            spending_authorized=True,
            destination_hashes=frozenset({destination_hash(channel, self.destination)}),
        )
        self.channel, self.clock = channel, clock
        self.provider = ResendProvider(self.config, client)
        self.owns_client = client is None
        self.verified, self.otp_attempted, self.reminder_attempted = False, False, False
        self.expires, self.guesses, self.digest = 0.0, 0, ""
        self.reference = secrets.token_hex(16)
        self.last_result = None

    def preflight(self):
        return notification_preflight(
            self.config, self.channel, self.destination, verified=self.verified
        )

    def request_verification(self):
        if self.otp_attempted or self.preflight()["blockers"]:
            raise PermissionError(
                "Verification is blocked or was already attempted. Review preflight."
            )
        self.otp_attempted = True
        code = f"{secrets.randbelow(1000000):06d}"
        self.digest = hashlib.sha256(code.encode()).hexdigest()
        self.expires = self.clock() + 600
        self.last_result = self.provider.send(
            self.destination,
            notification_template("verify", code=code),
            "diagnostic:" + self.reference + ":verify",
        )
        # Unknown submission may still deliver; permit proof, never automatically resend.
        if self.last_result.state not in {"accepted", "unknown"}:
            self.digest = ""
        return self.report(self.last_result)

    def verify(self, code):
        self.guesses += 1
        self.verified = bool(
            self.digest
            and self.clock() < self.expires
            and self.guesses <= 5
            and secrets.compare_digest(self.digest, hashlib.sha256(code.encode()).hexdigest())
        )
        if self.verified or self.guesses >= 5 or self.clock() >= self.expires:
            self.digest = ""
        return self.verified

    def send_reminder(self):
        if not self.verified or self.clock() >= self.expires or self.reminder_attempted:
            raise PermissionError("Current verification required; one reminder per session.")
        self.reminder_attempted = True
        self.last_result = self.provider.send(
            self.destination,
            notification_template("discreet"),
            "diagnostic:" + self.reference + ":reminder",
        )
        return self.report(self.last_result)

    def report(self, result):
        return {
            "provider": self.config.sms_provider if self.channel == "sms" else "resend",
            "recipient_format": "valid",
            "recipient_verified": self.verified,
            "sender_authorized": "provider accepted"
            if result.state == "accepted"
            else "not established",
            "submitted": result.submitted,
            "accepted": result.state == "accepted",
            "state": result.state,
            "category": result.category,
            "quota_remaining": result.quota_remaining,
            "message_id_received": bool(result.provider_id),
            "delivery": "unknown" if result.submitted else "not attempted",
        }

    def delivery_status(self):
        if (
            not self.last_result
            or not self.last_result.provider_id
            or not hasattr(self.provider, "delivery_status")
        ):
            return "unknown"
        return self.provider.delivery_status(self.last_result.provider_id)

    def close(self):
        if hasattr(self.provider, "forget_record"):
            self.provider.forget_record("diagnostic")
        if self.owns_client and hasattr(self.provider, "client"):
            self.provider.client.close()
        self.destination, self.digest, self.reference = "", "", ""
        self.last_result, self.config, self.provider = None, None, None
        self.verified = False
