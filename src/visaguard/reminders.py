"""Deterministic reminder planning and credential-free provider boundaries."""

from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from typing import Protocol
from zoneinfo import ZoneInfo

from visaguard.models import Admission, ReminderPreferences

DISCREET_MESSAGE = (
    "VisaGuard: You have an upcoming travel reminder. "
    "Please review your confirmed travel arrangements."
)


def message_body(deadline: date, now: datetime, timezone: str, include_details: bool) -> str:
    if not include_details:
        return DISCREET_MESSAGE
    days = (deadline - now.astimezone(ZoneInfo(timezone)).date()).days
    return f"{DISCREET_MESSAGE} Recorded date: {deadline}. Calendar days remaining: {days}."


def schedule(admission: Admission, now: datetime, prefs: ReminderPreferences) -> list[dict]:
    if problem := admission.tracking_problem():
        raise ValueError(problem)
    if now.tzinfo is None:
        raise ValueError("An aware time is required.")
    zone = ZoneInfo(admission.timezone)
    today = now.astimezone(zone).date()
    deadline = admission.admit_until
    assert deadline is not None
    dates = {deadline - timedelta(days=offset) for offset in prefs.offsets}
    if prefs.weekly:
        day = today + timedelta(days=7)
        while day < deadline - timedelta(days=14):
            dates.add(day)
            day += timedelta(days=7)
    if prefs.follow_up:
        dates.add(deadline + timedelta(days=1))
    jobs = []
    for day in sorted(dates):
        when = datetime(day.year, day.month, day.day, prefs.hour, tzinfo=zone).astimezone(UTC)
        if when < now:
            continue
        jobs.append(
            {"id": day.isoformat(), "due": when.isoformat(), "status": "pending", "attempts": 0}
        )
    return jobs


class Provider(Protocol):
    def send(self, destination: str, body: str, idempotency_key: str) -> str: ...


@dataclass
class SimulationProvider:
    """Never uses the network. Records only opaque job keys for duplicate suppression."""

    fail: bool = False

    def __post_init__(self):
        self.sent: set[str] = set()

    def send(self, destination: str, body: str, idempotency_key: str) -> str:
        if destination != "visitor@example.invalid":
            raise ValueError("Only the fictional demonstration destination is permitted.")
        if self.fail:
            raise ConnectionError("Simulated provider failure")
        self.sent.add(idempotency_key)
        return "simulated"

    def forget(self, record_id: str) -> None:
        self.sent = {key for key in self.sent if not key.startswith(record_id + ":")}


class DisabledExternalProvider:
    """SMTP/SMS adapter seam; real sending is intentionally unavailable."""

    def send(self, destination: str, body: str, idempotency_key: str) -> str:
        raise PermissionError("External delivery is disabled in the synthetic release.")
