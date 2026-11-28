"""Fictional cases relative to the demo's local calendar date."""

from datetime import date, timedelta

from visaguard.models import Admission, CaseIssue

SCENARIOS = {
    "A little time to plan": (30, "B-2", CaseIssue.NONE, 0),
    "Departure is approaching": (7, "B-2", CaseIssue.NONE, 0),
    "A bond to keep in mind": (14, "B-2", CaseIssue.NONE, 10000),
    "The recorded date has passed": (-2, "B-2", CaseIssue.NONE, 0),
    "Two records disagree": (30, "B-2", CaseIssue.CONFLICT, 0),
    "Duration of status": (30, "F-1", CaseIssue.DURATION, 0),
    "Business visit": (30, "B-1", CaseIssue.NONE, 0),
    "Application pending": (3, "B-2", CaseIssue.PENDING, 0),
}


def scenario(name: str, today: date) -> tuple[Admission, int]:
    days, classification, issue, bond = SCENARIOS[name]
    return Admission(
        classification=classification,
        arrival=today - timedelta(days=30),
        admit_until=None if issue == CaseIssue.DURATION else today + timedelta(days=days),
        issue=issue,
    ), bond
