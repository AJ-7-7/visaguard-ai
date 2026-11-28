from datetime import UTC, date, datetime

import pytest
from pydantic import ValidationError

from visaguard.deadlines import calculate, parse_date
from visaguard.models import Admission, CaseIssue, ReminderPreferences
from visaguard.synthetic import SCENARIOS, scenario


@pytest.mark.parametrize(
    "start,end,expected",
    [
        ("2024-02-28", "2024-03-01", 2),
        ("2025-02-28", "2025-03-01", 1),
        ("2026-12-31", "2027-01-01", 1),
        ("2026-04-30", "2026-05-01", 1),
        ("2026-11-27", "2026-11-27", 0),
        ("2026-11-28", "2026-11-27", -1),
    ],
)
def test_calendar_boundaries(start, end, expected):
    a = Admission(
        classification="B2",
        arrival=date(2024, 1, 1),
        admit_until=parse_date(end),
        confirmed=True,
        timezone="UTC",
    )
    result = calculate(a, datetime.fromisoformat(start).replace(tzinfo=UTC))
    assert result.remaining_days == expected
    assert result.status != "Compliant"


@pytest.mark.parametrize("text", ["2025-02-29", "12/01/2026", "2026-1-01", "", "2026-13-01"])
def test_reject_ambiguous_invalid_dates(text):
    with pytest.raises(ValueError):
        parse_date(text)


def test_timezone(admission):
    instant = datetime(2026, 12, 27, 2, tzinfo=UTC)
    assert calculate(admission, instant).remaining_days == 1
    assert calculate(admission.model_copy(update={"timezone": "UTC"}), instant).remaining_days == 0


@pytest.mark.parametrize(
    "changes",
    [
        {"confirmed": False},
        {"admit_until": None},
        {"classification": "F-1"},
        {"classification": "B-1/B-2"},
        {"issue": CaseIssue.DURATION},
        {"issue": CaseIssue.CONFLICT},
        {"issue": CaseIssue.PENDING},
    ],
)
def test_unsafe_cases_blocked(admission, now, changes):
    with pytest.raises(ValueError):
        calculate(admission.model_copy(update=changes), now)


def test_validation_and_buffer(admission, now):
    with pytest.raises(ValidationError):
        Admission(classification="B2", arrival=date(2026, 1, 2), admit_until=date(2026, 1, 1))
    with pytest.raises(ValidationError):
        Admission(classification="B2", arrival=date(2026, 1, 1), timezone="Invalid/Zone")
    with pytest.raises(ValidationError):
        Admission(classification="B2", arrival=date(2026, 1, 1), passport_number="not permitted")
    with pytest.raises(ValueError):
        calculate(admission, now.replace(tzinfo=None))
    with pytest.raises(ValueError):
        calculate(admission, now, 31)
    result = calculate(admission, now, 3)
    assert result.planning_date == date(2026, 12, 24)
    assert result.deadline == admission.admit_until


@pytest.mark.parametrize("name", SCENARIOS)
def test_synthetic_scenarios(name):
    a, bond = scenario(name, date(2026, 11, 27))
    assert a.synthetic and not a.confirmed
    assert bond in {0, 10000}


def test_preferences():
    assert ReminderPreferences(offsets=(7, 7, 1)).offsets == (7, 1)
    with pytest.raises(ValidationError):
        ReminderPreferences(offsets=(-1,))
