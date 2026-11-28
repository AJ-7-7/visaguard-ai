"""Calendar-day arithmetic only. An elapsed record is not a legal finding."""

from dataclasses import dataclass
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from visaguard.models import Admission


def parse_date(value: str) -> date:
    """Require unambiguous ISO dates, including actual calendar validity."""
    import re

    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise ValueError("Use YYYY-MM-DD.")
    return date.fromisoformat(value)


@dataclass(frozen=True)
class Countdown:
    deadline: date
    planning_date: date
    remaining_days: int
    elapsed_fraction: float
    status: str


def calculate(admission: Admission, now: datetime, buffer_days: int = 3) -> Countdown:
    if problem := admission.tracking_problem():
        raise ValueError(problem)
    if now.tzinfo is None:
        raise ValueError("An aware current time is required.")
    if not 0 <= buffer_days <= 30:
        raise ValueError("Planning buffer must be between zero and 30 days.")
    today = now.astimezone(ZoneInfo(admission.timezone)).date()
    deadline = admission.admit_until
    assert deadline is not None
    days = (deadline - today).days
    status = (
        "Recorded deadline passed"
        if days < 0
        else "Deadline reached"
        if days == 0
        else "Urgent"
        if days <= 3
        else "Approaching"
        if days <= 14
        else "Monitoring"
    )
    duration = max(1, (deadline - admission.arrival).days)
    elapsed = max(0.0, min(1.0, (today - admission.arrival).days / duration))
    return Countdown(deadline, deadline - timedelta(days=buffer_days), days, elapsed, status)
