"""Short-lived operator email grants; no durable contacts, jobs or open public relay."""

import hashlib
import re
import secrets
import threading
import time
from datetime import UTC, datetime

from visaguard.developer_test import DiagnosticSession
from visaguard.providers import ResendProvider, destination_hash


class DemoEmailManager:
    """Process-wide limits, backed across restarts by two fixed Resend idempotency keys.

    One server-approved inbox, one verification, one reminder, <=30 minute window.
    Resend retains keys for 24 hours. Restart loses proof and fails closed: a new
    random OTP conflicts with the old payload, never creates another email.
    Only the owner can provision a new grant through private server secrets.
    """

    def __init__(self, config, clock=lambda: datetime.now(UTC)):
        self.config, self.clock = config, clock
        self.lock = threading.RLock()
        self.used = set()
        self.guesses = 0
        self.auth_attempts = []

    def ready(self):
        c = self.config
        try:
            start = datetime.fromisoformat(c.demo_starts_at)
            end = datetime.fromisoformat(c.demo_expires_at)
            return bool(
                c.public_mode
                and c.demo_email_enabled
                and c.demo_email_spending
                and c.resend_key
                and c.resend_from
                and re.fullmatch(r"[a-f0-9]{64}", c.demo_operator_hash)
                and re.fullmatch(r"[a-f0-9]{64}", c.demo_destination_hash)
                and re.fullmatch(r"[a-f0-9]{32}", c.demo_grant_id)
                and start.tzinfo
                and end.tzinfo
                and 0 < (end - start).total_seconds() <= 1800
                and start <= self.clock() < end
            )
        except (ValueError, TypeError):
            return False

    def authorize(self, token):
        with self.lock:
            now = self.clock().timestamp()
            self.auth_attempts = [t for t in self.auth_attempts if now - t < 60]
            if not self.ready() or len(self.auth_attempts) >= 5:
                raise PermissionError("Presentation access is unavailable. Try again later.")
            self.auth_attempts.append(now)
            if not (
                32 <= len(token) <= 256
                and secrets.compare_digest(
                    hashlib.sha256(token.encode()).hexdigest(), self.config.demo_operator_hash
                )
            ):
                raise PermissionError("Presentation access was not authorized.")
            return DemoAuthority(self)


class DemoAuthority:
    def __init__(self, manager):
        self.manager = manager
        self.active = True

    def permitted(self, destination):
        return bool(
            self.active
            and self.manager.ready()
            and secrets.compare_digest(
                destination_hash("email", destination), self.manager.config.demo_destination_hash
            )
        )

    def close(self):
        with self.manager.lock:
            self.active = False


class DemoEmailSession(DiagnosticSession):
    def __init__(self, authority, destination, *, consent=False, client=None, clock=time.monotonic):
        if not consent or not authority.permitted(destination):
            raise PermissionError("Email delivery is unavailable for this address.")
        self.authority = authority
        super().__init__(
            authority.manager.config,
            "email",
            destination,
            authorize_send=True,
            authorize_cost=True,
            client=client,
            clock=clock,
        )
        # Reuse the existing HTTP client and provider adapter, with an explicit scoped gate.
        self.provider = ResendProvider(self.config, self.provider.client, demo_authority=self)
        self.reference = "demo:" + self.config.demo_grant_id

    def reserve(self, destination, key):
        manager = self.authority.manager
        with manager.lock:
            if not self.authority.permitted(destination) or destination != self.destination:
                raise PermissionError("Email delivery is unavailable for this address.")
            purpose = key.rsplit(":", 1)[-1]
            if key != "diagnostic:" + self.reference + ":" + purpose:
                raise PermissionError("Invalid presentation request.")
            if purpose not in {"verify", "reminder"} or purpose in manager.used:
                raise PermissionError("This presentation email has already been attempted.")
            if purpose == "reminder" and (not self.verified or self.clock() >= self.expires):
                raise PermissionError("Current email verification is required.")
            manager.used.add(purpose)  # Consumed before network I/O; no automatic retry.

    def verify(self, code):
        manager = self.authority.manager
        with manager.lock:
            if not self.authority.permitted(self.destination) or manager.guesses >= 5:
                self.digest = ""
                return False
            manager.guesses += 1
            return super().verify(code)

    def send_reminder(self, body=None, *, consent=False):
        if (
            not consent
            or not self.verified
            or self.clock() >= self.expires
            or self.reminder_attempted
        ):
            raise PermissionError("Current verification required; one test reminder only.")
        self.reminder_attempted = True
        self.last_result = self.provider.send(
            self.destination,
            body or "Review your travel arrangements and official records.",
            "diagnostic:" + self.reference + ":reminder",
        )
        return self.report(self.last_result)
