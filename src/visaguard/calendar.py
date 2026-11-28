"""Minimal standards-compliant all-day ICS events, with no user identifiers."""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

from visaguard.deadlines import calculate
from visaguard.models import Admission


def calendar_export(admission: Admission, now: datetime, buffer_days: int = 3) -> bytes:
    result = calculate(admission, now, buffer_days)
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//VisaGuard AI//Education Demo//EN",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
    ]
    for day, title, description in (
        (result.planning_date, "Travel planning check", "Recommended planning date only."),
        (
            result.deadline,
            "Review recorded travel date",
            "User-confirmed recorded admission deadline.",
        ),
    ):
        lines += [
            "BEGIN:VEVENT",
            f"UID:{uuid4()}@visaguard.example",
            f"DTSTAMP:{now.astimezone(UTC):%Y%m%dT%H%M%SZ}",
            f"DTSTART;VALUE=DATE:{day:%Y%m%d}",
            f"DTEND;VALUE=DATE:{day + timedelta(days=1):%Y%m%d}",
            f"SUMMARY:{title}",
            f"DESCRIPTION:{description}",
            "TRANSP:TRANSPARENT",
            "BEGIN:VALARM",
            "TRIGGER:-P1D",
            "ACTION:DISPLAY",
            "DESCRIPTION:Review your travel arrangements",
            "END:VALARM",
            "END:VEVENT",
        ]
    return ("\r\n".join(lines + ["END:VCALENDAR"]) + "\r\n").encode("utf-8")
