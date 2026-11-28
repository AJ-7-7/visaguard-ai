import json
from datetime import UTC, date, datetime, timedelta
from string import Formatter
from zoneinfo import ZoneInfo

import phonenumbers as pn
import pytest

from visaguard.i18n import languages, locale, notification_template, translate
from visaguard.models import Admission
from visaguard.phone import calling_regions, normalize_email, normalize_phone
from visaguard.scheduling import (
    SchedulePreferences,
    delivery_instant,
    local_instant,
    plan,
    reminder_text,
)

NOW = datetime(2028, 2, 1, 0, tzinfo=UTC)


def admission(deadline=date(2028, 3, 1)):
    return Admission(
        classification="B-2", arrival=date(2028, 1, 1), admit_until=deadline, confirmed=True
    )


@pytest.mark.parametrize("frequency", ["weekly", "daily", "important"])
def test_schedule_no_history_no_duplicates_and_leap_day(frequency):
    prefs = SchedulePreferences(frequency=frequency, follow_up=True)
    jobs = plan(admission(), NOW, prefs)
    assert all(datetime.fromisoformat(j["due"]) >= NOW for j in jobs)
    assert len({j["id"] for j in jobs}) == len(jobs)
    assert "2028-02-29" in {j["id"] for j in jobs}
    assert "2028-03-02" in {j["id"] for j in jobs}
    assert plan(admission(), NOW, prefs) == jobs


def test_weekly_stops_at_urgent_interval():
    jobs = plan(admission(date(2028, 3, 30)), NOW, SchedulePreferences())
    days = {j["id"] for j in jobs}
    assert "2028-02-07" in days  # Jan 31 local + 7
    assert "2028-03-16" in days  # 14-day milestone
    assert "2028-03-23" in days
    assert "2028-03-24" not in days


def test_dst_gap_and_fold_are_single_instants():
    zone = ZoneInfo("America/New_York")
    gap = local_instant(date(2028, 3, 12), 2, 30, zone)
    assert gap.astimezone(zone).hour == 3 and gap.astimezone(zone).minute == 0
    fold = local_instant(date(2028, 11, 5), 1, 30, zone)
    assert fold.astimezone(zone).fold == 0
    assert fold == datetime(2028, 11, 5, 5, 30, tzinfo=UTC)


def test_quiet_hours_cross_midnight_and_same_day():
    prefs = SchedulePreferences(timezone="UTC", hour=23, quiet_start=22, quiet_end=8)
    assert delivery_instant(date(2028, 2, 28), prefs) == datetime(2028, 2, 29, 8, tzinfo=UTC)
    prefs = SchedulePreferences(timezone="UTC", hour=12, quiet_start=10, quiet_end=14)
    assert delivery_instant(date(2028, 2, 28), prefs).hour == 14
    with pytest.raises(ValueError):
        SchedulePreferences(quiet_start=9, quiet_end=9)
    with pytest.raises(ValueError):
        SchedulePreferences(quiet_start=9)


def test_bounds_and_unsupported_admission():
    with pytest.raises(ValueError):
        plan(admission().model_copy(update={"confirmed": False}), NOW, SchedulePreferences())
    with pytest.raises(ValueError):
        plan(admission(), NOW.replace(tzinfo=None), SchedulePreferences())
    jobs = plan(admission(date(2030, 1, 1)), NOW, SchedulePreferences(frequency="daily"))
    assert len(jobs) <= 181
    assert plan(admission(date(2028, 1, 20)), NOW, SchedulePreferences()) == []


def test_independent_content_privacy_preferences():
    deadline = date(2028, 3, 1)
    generic = reminder_text(deadline, NOW, SchedulePreferences())
    assert "2028" not in generic and "days remaining" not in generic
    only_date = reminder_text(deadline, NOW, SchedulePreferences(include_date=True))
    assert "2028-03-01" in only_date and "Days remaining" not in only_date
    only_days = reminder_text(deadline, NOW, SchedulePreferences(include_days=True))
    assert "Days remaining" in only_days and "2028-03-01" not in only_days
    detailed = reminder_text(
        deadline, NOW, SchedulePreferences(include_date=True, include_days=True)
    )
    assert "2028-03-01" in detailed and "days remaining" in detailed
    passed = reminder_text(
        deadline, NOW + timedelta(days=50), SchedulePreferences(include_days=True)
    )
    assert "has passed" in passed and "illegal" not in passed


@pytest.mark.parametrize(
    "iso", ["US", "CA", "GB", "IN", "PK", "AE", "BR", "CN", "JP", "DE", "FR", "ZA"]
)
def test_global_metadata_round_trip(iso):
    number = pn.example_number_for_type(iso, pn.PhoneNumberType.MOBILE)
    international = pn.format_number(number, pn.PhoneNumberFormat.INTERNATIONAL)
    national = pn.format_number(number, pn.PhoneNumberFormat.NATIONAL)
    expected = pn.format_number(number, pn.PhoneNumberFormat.E164)
    assert normalize_phone(international) == expected
    assert normalize_phone(national, iso) == expected
    # A pasted international code overrides the picker's default; it is not nationality.
    assert normalize_phone(international, "US") == expected


def test_shared_country_codes_and_validation():
    regions = {item.iso: item for item in calling_regions()}
    assert len(regions) >= 240 and regions["US"].dial == regions["CA"].dial == 1
    assert regions["GB"].dial == regions["GG"].dial == 44
    assert "US" in regions["US"].label and "+1" in regions["US"].label
    for invalid in ["", "1", "+999123456789", "+12025550123 ext 42", "x" * 81]:
        with pytest.raises(ValueError):
            normalize_phone(invalid)
    assert normalize_email("Visitor@EXAMPLE.com") == "Visitor@example.com"
    for invalid in ["x", "a@", "a@example.invalid", "a@b\nBcc:x@y.com"]:
        with pytest.raises(ValueError):
            normalize_email(invalid)


def test_locale_key_and_placeholder_parity_and_review_fallback():
    all_languages = languages()
    assert {item["code"] for item in all_languages} == set(
        "en ar es fr zh hi ur pt de ru tr bn ja ko".split()
    )
    english = locale("en")

    def fields(value):
        return {name for _, name, _, _ in Formatter().parse(value) if name}

    for item in all_languages:
        assert set(item["ui"]) == set(english["ui"])
        assert set(item["notifications"]) == set(english["notifications"])
        for key, template in item["notifications"].items():
            assert fields(template) == fields(english["notifications"][key])
        assert notification_template(
            "verify", item["code"], code="123456"
        ) == notification_template("verify", "en", code="123456")
        if item["code"] != "en":
            assert item["review_status"] == "draft"
    assert locale("ar")["direction"] == locale("ur")["direction"] == "rtl"
    assert locale("../../secret") == english
    assert translate("overview", "unknown") == "Overview"
    assert "\\u" not in json.dumps(locale("ar"), ensure_ascii=False)
