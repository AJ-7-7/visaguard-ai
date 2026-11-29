from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest
from streamlit.testing.v1 import AppTest

from visaguard.assistant_routing import conversation_answer
from visaguard.config import Settings
from visaguard.knowledge import Answer, public_question
from visaguard.phone import normalize_email
from visaguard.ui import app as ui

ENTRY = Path(__file__).resolve().parents[2] / "app.py"


def button(app, label):
    return next(b for b in app.button if b.label == label)


def test_normal_manual_profile_and_deletion(monkeypatch):
    ui.services.clear()
    monkeypatch.setattr(ui, "settings", lambda: Settings())
    app = AppTest.from_file(ENTRY, default_timeout=20).run()
    assert not app.session_state["private"].data
    assert not app.date_input(key="arrival_input").value
    assert not app.date_input(key="deadline_input").value
    assert not any(s.key == "scenario_choice" for s in app.selectbox)
    today = datetime.now(UTC).date()
    app.selectbox(key="class_input").set_value("B-2").run()
    app.date_input(key="arrival_input").set_value(today - timedelta(days=21)).run()
    app.date_input(key="deadline_input").set_value(today + timedelta(days=90)).run()
    app.checkbox(key="date_confirmation").check().run()
    button(app, "Save my stay").click().run()
    assert app.radio(key="navigation").value == "reminders"
    button(app, "Skip for now").click().run()
    assert app.radio(key="navigation").value == "overview"
    assert not app.session_state["private"].data["admission"].synthetic
    app.radio(key="navigation").set_value("reminders").run()
    assert not app.session_state["private"].reminder_binding
    app.text_input(key="contact_email").set_value("  User+tag@EXAMPLE.com \t").run()
    assert app.text_input(key="contact_email").value == "User+tag@example.com"
    assert button(app, "Send verification code").disabled
    assert not any("Simulate" in b.label or "sample reminder" in b.label for b in app.button)
    app.radio(key="navigation").set_value("ai_assistant").run()
    app.chat_input[0].set_value("hello").run()
    assert len(app.chat_message) == 2
    app.radio(key="navigation").set_value("overview").run()
    button(app, "I have left the United States").click().run()
    button(app, "Confirm deletion").click().run()
    assert not app.session_state["private"].data and not app.exception
    assert not app.date_input(key="deadline_input").value
    app.session_state["private"].close()
    ui.services.clear()


def test_normal_private_email_without_database(monkeypatch):
    import re

    import streamlit as st

    get_option = st.get_option
    monkeypatch.setattr(
        st, "get_option", lambda key: "127.0.0.1" if key == "server.address" else get_option(key)
    )

    from visaguard.developer_test import DiagnosticSession
    from visaguard.providers import destination_hash

    requests = []

    def transport(request):
        requests.append(request)
        return httpx.Response(200, json={"id": "fictional-message"})

    client = httpx.Client(transport=httpx.MockTransport(transport))
    config = Settings(
        private_email_enabled=True,
        live_enabled=True,
        spending_authorized=True,
        resend_key="fake",
        resend_from="sender@example.com",
        destination_hashes=frozenset({destination_hash("email", "User+tag@example.com")}),
    )
    monkeypatch.setattr(ui, "settings", lambda: config)
    monkeypatch.setattr(
        ui, "DiagnosticSession", lambda *a, **k: DiagnosticSession(*a, **k, client=client)
    )
    app = AppTest.from_file(ENTRY, default_timeout=20).run()
    app.radio(key="navigation").set_value("reminders").run()
    app.text_input(key="contact_email").set_value("unauthorized@example.com").run()
    app.checkbox(key="consent_email").check().run()
    assert button(app, "Send verification code").disabled and not requests
    app.text_input(key="contact_email").set_value(" User+tag@EXAMPLE.com ").run()
    button(app, "Send verification code").click().run()
    assert len(requests) == 1 and not app.exception
    code = re.search(r"\b\d{6}\b", requests[0].content.decode())[0]
    assert all(code not in x.value for x in app.info)
    app.text_input(key="otp_email").set_value(code).run()
    button(app, "Verify").click().run()
    assert any(s.value == "Email verified" for s in app.success)
    app.checkbox(key="test_email_consent").check().run()
    button(app, "Send test email").click().run()
    assert len(requests) == 2 and button(app, "Send test email").disabled
    assert not app.session_state["private"].reminder_binding
    diagnostic = app.session_state["private"].data["email_diagnostic"]
    assert app.session_state["private"].close().complete and diagnostic.destination == ""


@pytest.mark.parametrize("address", ["a b@example.com", "a@@example.com", "bad@", "a@exam ple.com"])
def test_email_internal_whitespace_rejected(address):
    with pytest.raises(ValueError):
        normalize_email(address)


def test_conversation_routes_and_private_boundary(admission, now):
    calls = []
    ai = SimpleNamespace(
        answer=lambda *a: calls.append(a) or Answer("Public explanation", (), "test")
    )
    for question in [
        "hello",
        "thanks",
        "what can you do",
        "when shiudl i return",
        "when is my deadline",
    ]:
        answer = conversation_answer(question, admission, now, ai)
        assert answer.text and not calls
        if question.startswith("when"):
            assert "calculated locally" in answer.mode
    conversation_answer("can i wok while im here", admission, now, ai)
    assert calls
    assert public_question("can i wok while im here") == "can i work while im here"
    for question in [
        "my email is private@example.com",
        "passport AB1234567",
        "I arrived 2026-01-05",
        "call +1 202 555 0123",
    ]:
        assert public_question(question) is None


def test_manual_dates_cannot_enter_sqlite(admission, now):
    from visaguard.runtime import build_service
    from visaguard.scheduling import SchedulePreferences

    service = build_service(Settings())
    with pytest.raises(ValueError, match="session memory"):
        service.create(
            admission.model_copy(update={"synthetic": False}), SchedulePreferences(), now
        )
    assert not service.store.ids()
    owner = service.create(admission, SchedulePreferences(), now)
    with pytest.raises(ValueError, match="session memory"):
        service.update(
            *owner, admission.model_copy(update={"synthetic": False}), SchedulePreferences(), now
        )
    service.delete(*owner)
