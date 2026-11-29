"""Server-authorized test email; no durable contacts, jobs or open public relay."""

import re
import secrets
import threading
import time

from visaguard.developer_test import DiagnosticSession
from visaguard.providers import ResendProvider, destination_hash


class DemoEmailManager:
    """One server-approved inbox, one verification and one test reminder per process."""

    def __init__(self, config):
        self.config = config
        self.lock = threading.RLock()
        self.used = set()
        self.guesses = 0
        self._reference = secrets.token_hex(16)

    def ready(self):
        c = self.config
        return bool(
            c.public_mode
            and c.demo_email_enabled
            and c.demo_email_spending
            and c.resend_key
            and c.resend_from
            and re.fullmatch(r"[a-f0-9]{64}", c.demo_destination_hash)
        )

    def authority(self):
        if not self.ready():
            raise PermissionError("Email testing is unavailable.")
        return DemoAuthority(self)

    @property
    def reference(self):
        # Stable within one running process, unique for a new authorized test window.
        # Prevent provider idempotency collisions with a different OTP after a restart.
        return self._reference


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
        self.reference = "demo:" + authority.manager.reference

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
