"""Schedule-matched ICS reminders and a deadline marker, without user identifiers."""

from datetime import UTC, datetime, timedelta
from uuid import uuid4
from zoneinfo import ZoneInfo

from visaguard.deadlines import calculate
from visaguard.models import Admission
from visaguard.scheduling import SchedulePreferences, plan


def calendar_export(
    admission: Admission,
    now: datetime,
    buffer_days: int = 3,
    preferences: SchedulePreferences | None = None,
) -> bytes:
    result = calculate(admission, now, buffer_days)
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//VisaGuard AI//Education Demo//EN",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
    ]
    if preferences is not None:
        # UTC instants preserve the selected zone, DST and quiet-hour calculations.
        for job in plan(admission, now, preferences):
            due = datetime.fromisoformat(job["due"])
            lines += [
                "BEGIN:VEVENT",
                f"UID:{uuid4()}@visaguard.example",
                f"DTSTAMP:{now.astimezone(UTC):%Y%m%dT%H%M%SZ}",
                f"DTSTART:{due.astimezone(UTC):%Y%m%dT%H%M%SZ}",
                f"DTEND:{(due + timedelta(minutes=15)).astimezone(UTC):%Y%m%dT%H%M%SZ}",
                "SUMMARY:Travel planning reminder",
                "DESCRIPTION:Review your travel arrangements and official records.",
                "BEGIN:VALARM",
                "TRIGGER:PT0M",
                "ACTION:DISPLAY",
                "DESCRIPTION:Review your travel arrangements",
                "END:VALARM",
                "END:VEVENT",
            ]
    for day, title, description in (
        (result.planning_date, "Travel planning check", "Recommended planning date only."),
        (
            result.deadline,
            "Review recorded travel date",
            "User-confirmed recorded admission deadline.",
        ),
    ):
        if preferences is not None and (
            day < now.astimezone(ZoneInfo(preferences.timezone)).date()
            or title == "Travel planning check"
        ):
            continue
        lines += [
            "BEGIN:VEVENT",
            f"UID:{uuid4()}@visaguard.example",
            f"DTSTAMP:{now.astimezone(UTC):%Y%m%dT%H%M%SZ}",
            f"DTSTART;VALUE=DATE:{day:%Y%m%d}",
            f"DTEND;VALUE=DATE:{day + timedelta(days=1):%Y%m%d}",
            f"SUMMARY:{title}",
            f"DESCRIPTION:{description}",
            "TRANSP:TRANSPARENT",
        ]
        if preferences is None:
            lines += [
                "BEGIN:VALARM",
                "TRIGGER:-P1D",
                "ACTION:DISPLAY",
                "DESCRIPTION:Review your travel arrangements",
                "END:VALARM",
            ]
        lines.append("END:VEVENT")
    return ("\r\n".join(lines + ["END:VCALENDAR"]) + "\r\n").encode("utf-8")
