from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from visaguard.config import Settings
from visaguard.deadlines import calculate
from visaguard.knowledge import retrieve
from visaguard.ui import app as ui


@pytest.fixture
def app(monkeypatch):
    ui.services.clear()
    monkeypatch.setattr(ui, "settings", lambda: Settings(classroom_demo=True))
    instance = AppTest.from_file(
        Path(__file__).resolve().parents[2] / "app.py", default_timeout=20
    ).run()
    instance.selectbox(key="class_input").set_value("B-2").run()
    instance.date_input(key="arrival_input").set_value(date(2026, 11, 1)).run()
    instance.date_input(key="deadline_input").set_value(date(2027, 2, 28)).run()
    instance.checkbox(key="date_confirmation").check().run()
    next(b for b in instance.button if b.label == "Save my stay").click().run()
    yield instance
    instance.session_state["private"].close()
    ui.services.clear()


@pytest.mark.parametrize("days", [90, 30, 7, 1, 0, -1])
def test_saved_date_survives_navigation_and_changes_countdown(app, days):
    app.radio(key="navigation").set_value("my_stay").run()
    expected = date(2026, 11, 28) + timedelta(days=days)
    app.date_input(key="deadline_input").set_value(expected).run()
    app.checkbox(key="date_confirmation").check().run()
    next(b for b in app.button if b.label == "Save my stay").click().run()
    for page in ["my_requirements", "my_stay", "overview"]:
        app.radio(key="navigation").set_value(page).run()
        admission = app.session_state["private"].data["admission"]
        assert admission.admit_until == expected
        assert calculate(admission, datetime(2026, 11, 28, 12, tzinfo=UTC)).remaining_days == days
    assert not app.exception


def test_visible_email_validation_and_chat_lifecycle(app):
    app.radio(key="navigation").set_value("reminders").run()
    next(b for b in app.button if b.label == "Set up email reminders").click().run()
    app.text_input(key="contact_email").set_value("bad@").run()
    assert any("valid email" in e.value for e in app.error)
    assert app.button(key="request_email").disabled
    app.text_input(key="contact_email").set_value("visitor@example.invalid").run()
    app.checkbox(key="consent_email").check().run()
    app.button(key="request_email").click().run()
    assert app.button(key="request_email").disabled
    code = app.session_state["private"].data["sample_code_email"]
    app.text_input(key="otp_email").set_value(code).run()
    app.button(key="verify_email").click().run()
    app.radio(key="navigation").set_value("ai_assistant").run()
    app.chat_input[0].set_value("What is an I-94?").run()
    app.chat_input[0].set_value("Can I work while visiting?").run()
    assert len(app.chat_message) == 4
    app.radio(key="navigation").set_value("overview").run()
    app.radio(key="navigation").set_value("ai_assistant").run()
    assert len(app.chat_message) == 4
    assert app.session_state["private"].close().complete
    assert not app.session_state["private"].data


@pytest.mark.parametrize(
    "question",
    [
        "What is an I-94?",
        "Can I extend my stay?",
        "How do visa bonds work?",
        "What should I do before leaving?",
        "What are the rules for a tourist visa?",
        "Can I work while visiting?",
        "Can I study on a visitor visa?",
        "What happens if I stay longer?",
        "Explain vistior restrictions",
    ],
)
def test_natural_questions_have_official_sources(question):
    assert retrieve(question, date(2026, 11, 28)).sources


def test_private_email_ui_disabled_without_operator_enablement(monkeypatch):
    monkeypatch.delenv("PRIVATE_EMAIL_TEST_ENABLED", raising=False)
    app = AppTest.from_file(
        Path(__file__).resolve().parents[2] / "scripts/private_email_app.py"
    ).run()
    assert not app.exception and not app.text_input
    assert any("disabled" in info.value for info in app.info)


def test_expiry_closes_private_diagnostic_client():
    from unittest.mock import Mock

    from visaguard.session import PrivateSession

    private = PrivateSession(start_timer=False)
    diagnostic = Mock()
    private.data["email_diagnostic"] = diagnostic
    private.maintain(monotonic=private.last_activity + private.ttl)
    diagnostic.close.assert_called_once()
    assert not private.data and private.expired


def test_private_email_ui_enforces_allowlist_and_never_displays_live_code(monkeypatch):
    import re

    import httpx
    import streamlit as st

    from visaguard import config, developer_test
    from visaguard.providers import destination_hash

    codes = []

    def transport(request):
        codes.append(re.search(r"\b\d{6}\b", request.content.decode())[0])
        return httpx.Response(200, json={"id": "synthetic-email"})

    configured = Settings(
        live_enabled=True,
        spending_authorized=True,
        resend_key="fake",
        resend_from="sender@example.com",
        destination_hashes=frozenset({destination_hash("email", "visitor@example.com")}),
    )
    monkeypatch.setattr(config, "settings", lambda: configured)
    original = developer_test.DiagnosticSession
    client = httpx.Client(transport=httpx.MockTransport(transport))
    monkeypatch.setattr(
        developer_test, "DiagnosticSession", lambda *a, **k: original(*a, **k, client=client)
    )
    get_option = st.get_option
    monkeypatch.setattr(
        st, "get_option", lambda key: "127.0.0.1" if key == "server.address" else get_option(key)
    )
    monkeypatch.setenv("PRIVATE_EMAIL_TEST_ENABLED", "true")
    app = AppTest.from_file(
        Path(__file__).resolve().parents[2] / "scripts/private_email_app.py"
    ).run()
    app.text_input(key="test_email").set_value("unauthorized@example.com").run()
    app.checkbox[0].check().run()
    next(b for b in app.button if b.label == "Send verification code").click().run()
    assert app.error and not codes
    app.text_input(key="test_email").set_value("visitor@example.com").run()
    next(b for b in app.button if b.label == "Send verification code").click().run()
    assert len(codes) == 1 and not app.exception
    assert all(codes[0] not in element.value for element in app.info)
    app.text_input(key="test_code").set_value(codes[0]).run()
    next(b for b in app.button if b.label == "Verify").click().run()
    assert any("Email verified" in s.value for s in app.success)
    assert app.session_state["private"].close().complete
