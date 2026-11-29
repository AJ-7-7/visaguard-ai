"""An isolated private session, expired by an in-process timer and on each interaction."""

import threading
import time
from datetime import UTC, datetime

from visaguard.lifecycle import DeletionResult, ReminderService
from visaguard.storage import SyntheticVault

PRIVATE_TTL_SECONDS = 20 * 60


class PrivateSession:
    def __init__(self, ttl: float = PRIVATE_TTL_SECONDS, start_timer: bool = True):
        self.lock = threading.RLock()
        self.ttl = ttl
        self.last_activity = time.monotonic()
        self.data: dict = {}
        self.service: ReminderService | None = None
        self.tracking: tuple[str, str] | None = None
        self.reminder_binding: tuple | None = None
        self.expired = False
        self.maintenance_failures = 0
        self.timer: threading.Timer | None = None
        self.start_timer = start_timer
        if start_timer:
            self._arm()

    def _arm(self):
        self.timer = threading.Timer(min(self.ttl, 60), self._tick)
        self.timer.daemon = True
        self.timer.start()

    def _tick(self):
        with self.lock:
            try:
                self.maintain()
            except Exception:
                # Retry on the next tick without logging inputs or claiming cleanup succeeded.
                self.maintenance_failures += 1
            if not self.expired or self.tracking or self.reminder_binding:
                self._arm()

    def maintain(self, now: datetime | None = None, monotonic: float | None = None):
        with self.lock:
            if self.service:
                self.service.expire(now or datetime.now(UTC))
                if self.tracking and not self.service.vault.contains(self.tracking[0]):
                    self.tracking = None
            if (
                monotonic if monotonic is not None else time.monotonic()
            ) >= self.last_activity + self.ttl:
                self.clear(stop_reminders=False)
                self.expired = True

    def touch(self):
        with self.lock:
            self.maintain()
            self.last_activity = time.monotonic()

    def enable_demo_reminders(self) -> ReminderService:
        with self.lock:
            if self.service is None:
                self.service = ReminderService(SyntheticVault())
            return self.service

    def clear(self, stop_reminders: bool = True) -> DeletionResult:
        with self.lock:
            result = DeletionResult(True, "Session information deleted.")
            if self.reminder_binding:
                service, binding = self.reminder_binding
                if stop_reminders or not service.store.persistent:
                    try:
                        service.delete(*binding)
                        self.reminder_binding = None
                    except Exception:
                        result = DeletionResult(False, "Deletion incomplete. Retry cleanup.")
                else:
                    # Explicitly consented durable reminders survive a private browser session.
                    self.reminder_binding = None
            if self.service and self.tracking:
                legacy_result = self.service.delete(*self.tracking)
                if legacy_result.complete:
                    self.tracking = None
                else:
                    result = legacy_result
            diagnostic = self.data.pop("email_diagnostic", None)
            if diagnostic is not None:
                diagnostic.close()
            authority = self.data.pop("demo_authority", None)
            if authority is not None:
                authority.close()
            self.data.clear()
            if result.complete and self.service:
                self.service.verifications.clear()
                self.service.vault.engine.dispose()
                self.service = None
            return result

    def close(self) -> DeletionResult:
        with self.lock:
            result = self.clear()
            if result.complete:
                self.expired = True
                if self.timer:
                    self.timer.cancel()
            return result
