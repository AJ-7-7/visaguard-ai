"""Local calendar schedules, stable UTC instants, and explicit missed-window semantics."""

from datetime import UTC, date, datetime, time, timedelta
from typing import Literal
from zoneinfo import ZoneInfo

from pydantic import BaseModel, ConfigDict, Field, model_validator

from visaguard.i18n import notification_template
from visaguard.models import Admission


class SchedulePreferences(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    frequency: Literal["weekly", "daily", "important"] = "weekly"
    timezone: str = "America/New_York"
    hour: int = Field(default=9, ge=0, le=23)
    minute: int = Field(default=0, ge=0, le=59)
    quiet_start: int | None = Field(default=None, ge=0, le=23)
    quiet_end: int | None = Field(default=None, ge=0, le=23)
    include_date: bool = False
    include_days: bool = False
    follow_up: bool = False
    language: str = "en"

    @model_validator(mode="after")
    def validate_zone_quiet(self):
        ZoneInfo(self.timezone)
        if (self.quiet_start is None) != (self.quiet_end is None):
            raise ValueError("Set both quiet-hour boundaries.")
        if self.quiet_start is not None and self.quiet_start == self.quiet_end:
            raise ValueError("Quiet hours cannot cover the entire day.")
        return self


def local_instant(day: date, hour: int, minute: int, zone: ZoneInfo) -> datetime:
    """Fold: first occurrence only. Gap: move forward to the first valid local minute."""
    wall = datetime.combine(day, time(hour, minute))
    for _ in range(181):
        aware = wall.replace(tzinfo=zone, fold=0)
        if aware.astimezone(UTC).astimezone(zone).replace(tzinfo=None) == wall:
            return aware.astimezone(UTC)
        wall += timedelta(minutes=1)
    raise ValueError("No valid delivery time within three hours.")


def delivery_instant(day: date, prefs: SchedulePreferences) -> datetime:
    hour, minute = prefs.hour, prefs.minute
    start, end = prefs.quiet_start, prefs.quiet_end
    if start is not None and end is not None:
        quiet = start <= hour < end if start < end else hour >= start or hour < end
        if quiet:
            # Move to the end of quiet hours, including the next day if necessary.
            if start > end and hour >= start:
                day += timedelta(days=1)
            hour, minute = end, 0
    return local_instant(day, hour, minute, ZoneInfo(prefs.timezone))


def plan(admission: Admission, now: datetime, prefs: SchedulePreferences) -> list[dict]:
    if problem := admission.tracking_problem():
        raise ValueError(problem)
    if now.tzinfo is None:
        raise ValueError("An aware time is required.")
    today = now.astimezone(ZoneInfo(prefs.timezone)).date()
    deadline = admission.admit_until
    assert deadline is not None
    # Consent retention is at most 180 days; avoid unbounded schedules.
    limit = min(deadline + timedelta(days=int(prefs.follow_up)), today + timedelta(days=180))
    days = {deadline - timedelta(days=d) for d in (14, 7, 3, 1, 0)}
    if prefs.frequency == "daily":
        days = {today + timedelta(days=d) for d in range(max(0, (limit - today).days + 1))}
    elif prefs.frequency == "weekly":
        day = today + timedelta(days=7)
        while day < deadline - timedelta(days=14) and day <= limit:
            days.add(day)
            day += timedelta(days=7)
    if prefs.follow_up:
        days.add(deadline + timedelta(days=1))
    jobs, delivered_days = [], set()
    zone = ZoneInfo(prefs.timezone)
    for day in sorted(days):
        if day < today or day > limit:
            continue
        due = delivery_instant(day, prefs)
        delivery_day = due.astimezone(zone).date().isoformat()
        if due < now or delivery_day in delivered_days:
            continue
        delivered_days.add(delivery_day)
        jobs.append(
            {"id": delivery_day, "due": due.isoformat(), "status": "pending", "attempts": 0}
        )
    return jobs


def reminder_text(deadline: date, now: datetime, prefs: SchedulePreferences) -> str:
    days = (deadline - now.astimezone(ZoneInfo(prefs.timezone)).date()).days
    if not prefs.include_date and not prefs.include_days:
        return notification_template("discreet", prefs.language)
    if days < 0:
        base = notification_template("passed", prefs.language)
    elif prefs.include_date and days <= 1:
        base = notification_template("urgent", prefs.language, date=deadline.isoformat())
        return base + (f" Days remaining: {days}." if prefs.include_days else "")
    elif prefs.include_date and prefs.include_days:
        return notification_template("detail", prefs.language, date=deadline.isoformat(), days=days)
    else:
        base = notification_template("discreet", prefs.language)
    # Draft translations fall back to the reviewed English source, including these suffixes.
    if prefs.include_date:
        base += f" Recorded admission deadline: {deadline.isoformat()}."
    if prefs.include_days and days >= 0:
        base += f" Days remaining: {days}."
    return base
