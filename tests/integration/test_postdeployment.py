import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import pytest
from streamlit.testing.v1 import AppTest

from visaguard.ai import GeminiAssistant
from visaguard.assistant_routing import conversation_answer
from visaguard.calendar import calendar_export
from visaguard.config import Settings
from visaguard.scheduling import SchedulePreferences, plan
from visaguard.ui import app as ui


def button(app, label):
    return next(b for b in app.button if b.label == label)


def test_onboarding_schedule_changes_calendar_and_edit_preserves_preferences(monkeypatch):
    monkeypatch.setattr(ui, "settings", lambda: Settings(public_mode=True))
    ui.services.clear()
    app = AppTest.from_file(
        Path(__file__).resolve().parents[2] / "app.py", default_timeout=20
    ).run()
    today = datetime.now(UTC).date()
    app.selectbox(key="class_input").set_value("B-2").run()
    app.date_input(key="arrival_input").set_value(today - timedelta(days=11)).run()
    app.date_input(key="deadline_input").set_value(today + timedelta(days=60)).run()
    app.checkbox(key="date_confirmation").check().run()
    button(app, "Save my stay").click().run()
    assert app.radio(key="navigation").value == "reminders" and not app.exception
    app.text_input(key="contact_email").set_value(" User+tag@EXAMPLE.COM ").run()
    assert app.text_input(key="contact_email").value == "User+tag@example.com"
    assert button(app, "Send verification code").disabled
    assert list(app.dataframe[0].value.columns) == [
        "Date",
        "Time",
        "Reminder",
        "Priority",
        "Status",
    ]
    assert set(app.dataframe[0].value["Status"]) == {"Planned"}
    app.selectbox(key="reminder_frequency").set_value("daily").run()
    assert len(app.dataframe[-1].value) > 10
    app.selectbox(key="reminder_frequency").set_value("important").run()
    assert len(app.dataframe[0].value) == 5
    button(app, "Finish setup").click().run()
    assert app.radio(key="navigation").value == "overview"
    assert not any("Total = arrival" in c.value for c in app.caption)
    app.radio(key="navigation").set_value("my_stay").run()
    app.date_input(key="deadline_input").set_value(today + timedelta(days=30)).run()
    app.checkbox(key="date_confirmation").check().run()
    button(app, "Save my stay").click().run()
    assert app.radio(key="navigation").value == "overview"
    assert app.session_state["private"].data["reminder_preferences"].frequency == "important"
    app.session_state["private"].close()
    ui.services.clear()


@pytest.mark.parametrize("frequency", ["weekly", "daily", "important"])
def test_calendar_matches_schedule_and_zone(admission, now, frequency):
    prefs = SchedulePreferences(
        frequency=frequency, timezone="America/Los_Angeles", hour=14, minute=30
    )
    jobs = plan(admission, now, prefs)
    calendar = calendar_export(admission, now, preferences=prefs).decode()
    assert (
        calendar.startswith("BEGIN:VCALENDAR\r\n")
        and "SUMMARY:Review recorded travel date" in calendar
    )
    assert calendar.count("BEGIN:VEVENT") == len(jobs) + 1
    assert calendar.count("BEGIN:VALARM") == len(jobs)
    for job in jobs:
        due = datetime.fromisoformat(job["due"]).astimezone(UTC)
        assert f"DTSTART:{due:%Y%m%dT%H%M%SZ}" in calendar
    assert "BEGIN:VALARM" in calendar and "Travel planning reminder" in calendar
    assert len({j["due"] for j in jobs}) == len(jobs)


@pytest.mark.parametrize(
    "question,expected",
    [
        ("Where can I find flights? I have one day left.", "Google Flights"),
        ("My flight got cancelled and my deadline is tomorrow.", "rebooking"),
        ("What if I am hospitalized and cannot leave?", "medical"),
        ("How can I avoid losing my visa bond?", "Form I-352"),
        ("Which airport should I leave from if I have a visa bond?", "commercial air"),
        ("What documents should I keep after departure?", "boarding passes"),
        ("My fligth was canceld", "Google Flights"),
        ("I am hospitlized", "medical"),
    ],
)
def test_urgent_questions_have_actionable_cited_fallback(admission, question, expected):
    now = datetime(2026, 11, 28, tzinfo=UTC)
    answer = conversation_answer(question, admission, now, GeminiAssistant(Settings()))
    assert expected in answer.text and answer.sources
    assert all(
        0 <= (now.date() - datetime.fromisoformat(s["reviewed_on"]).date()).days <= 30
        for s in answer.sources
    )
    assert "curated sources do not answer" not in answer.text
    if "flight" in question or "fligth" in question:
        assert "I have not searched live flights" in answer.text


def test_emergency_generation_keeps_private_context_local(admission):
    calls = []

    def generate(**kwargs):
        calls.append(json.loads(kwargs["contents"]))
        return SimpleNamespace(
            text=json.dumps(
                {
                    "explanation": "Review extraordinary circumstances with USCIS promptly.",
                    "source_ids": ["emergency-extension"],
                }
            )
        )

    ai = GeminiAssistant(
        Settings(gemini_key="fake", gemini_free_confirmed=True, gemini_terms_confirmed=True),
        SimpleNamespace(models=SimpleNamespace(generate_content=generate)),
    )
    answer = conversation_answer(
        "My flight got cancelled; my email is visitor@example.com",
        admission,
        datetime(2026, 11, 28, tzinfo=UTC),
        ai,
    )
    outbound = json.dumps(calls)
    assert (
        "visitor@example.com" not in outbound and admission.admit_until.isoformat() not in outbound
    )
    assert "Gemini" in answer.mode and "Google Flights" in answer.text
    assert "emergency-extension" in calls[0]["public_facts"][0]["id"]
