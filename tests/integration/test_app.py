from datetime import date
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from visaguard.config import Settings


@pytest.fixture(autouse=True)
def isolated_ui_configuration(monkeypatch):
    from visaguard.ui import app as ui

    ui.services.clear()
    monkeypatch.setattr(ui, "settings", lambda: Settings(classroom_demo=True))
    yield
    ui.services.clear()


ENTRY = Path(__file__).resolve().parents[2] / "app.py"


def button(app, label):
    return next(b for b in app.button if b.label == label)


def confirmed_app():
    app = AppTest.from_file(ENTRY, default_timeout=20).run()
    app.selectbox(key="class_input").set_value("B-2").run()
    app.date_input(key="arrival_input").set_value(date(2026, 11, 1)).run()
    app.date_input(key="deadline_input").set_value(date(2027, 2, 28)).run()
    app.checkbox(key="date_confirmation").check().run()
    button(app, "Save my stay").click().run()
    assert not app.exception
    assert app.session_state["private"].data["admission"].confirmed
    return app


def test_app_startup_and_confirmed_demo():
    app = confirmed_app()
    assert any("countdown" in m.value for m in app.markdown)
    assert len(app.radio(key="navigation").options) == 5
    button(app, "Privacy").click().run()
    assert app.radio(key="navigation").value is None
    app.radio(key="navigation").set_value("overview").run()
    assert any("countdown" in m.value for m in app.markdown)
    for page in ["my_stay", "my_requirements", "ai_assistant", "reminders", "overview"]:
        app.radio(key="navigation").set_value(page).run()
        assert not app.exception, page
    app.session_state["navigation"] = "Overview"
    app.run()
    assert not app.exception
    assert any("countdown" in m.value for m in app.markdown)
    app.session_state["private"].close()


def test_sample_confirmation_and_deletion():
    app = confirmed_app()
    button(app, "I have left the United States").click().run()
    button(app, "Cancel").click().run()
    assert app.session_state["private"].data
    button(app, "I have left the United States").click().run()
    button(app, "Confirm deletion").click().run()
    assert not app.exception
    assert any("Deletion verified" in message.value for message in app.success)
    assert not app.session_state["private"].data
    app.session_state["private"].close()


def test_email_pause_resume_change_and_stop_with_sms_unavailable():
    app = confirmed_app()
    app.radio(key="navigation").set_value("reminders").run()
    button(app, "Set up email reminders").click().run()
    assert not app.exception
    assert not any(t.key in {"sample_phone", "contact_sms"} for t in app.text_input)
    disabled = next(c for c in app.checkbox if "SMS Notifications" in c.label)
    assert disabled.disabled and not disabled.value
    for name in ["email"]:
        app.checkbox(key="consent_" + name).check().run()
        app.button(key="request_" + name).click().run()
        assert not app.exception
        code = app.session_state["private"].data["sample_code_" + name]
        app.text_input(key="otp_" + name).set_value(code).run()
        app.button(key="verify_" + name).click().run()
        assert not app.exception
    button(app, "Pause").click().run()
    button(app, "Resume").click().run()
    assert not any(b.label == "Run next sample reminder" for b in app.button)
    button(app, "Stop Email").click().run()
    assert not app.exception
    session = app.session_state["private"]
    service, owner = session.reminder_binding
    with service.store.locked(*owner) as record:
        assert "email" not in record.payload["channels"]
        assert "sms" not in record.payload["channels"]
    session.close()


def test_private_return_code_across_sessions_and_shared_deletion():
    from visaguard.notifications import management_code

    first = confirmed_app()
    first.radio(key="navigation").set_value("reminders").run()
    button(first, "Set up email reminders").click().run()
    first_session = first.session_state["private"]
    _, owner = first_session.reminder_binding
    second = AppTest.from_file(ENTRY, default_timeout=20).run()
    button(second, "Return to tracking").click().run()
    second.text_input(key="return_code").set_value(management_code(*owner)).run()
    button(second, "Open reminders").click().run()
    assert not second.exception
    assert second.session_state["private"].reminder_binding[1] == owner
    button(second, "Privacy").click().run()
    button(second, "Delete my data").click().run()
    button(second, "Confirm deletion").click().run()
    assert not second.exception
    assert first_session.close().complete
    second.session_state["private"].close()


def test_future_phone_widget_in_isolated_developer_harness():
    # Reusable widget coverage retained, without exposing it in the consumer app.
    app = AppTest.from_string(
        "from visaguard.ui.app import phone_input\nimport streamlit as st\nvalid = phone_input()\nst.button('Preview valid', key='request_sms', disabled=not valid)"
    ).run()
    assert len(app.selectbox(key="phone_country").options) == 245
    app.text_input(key="sample_phone").set_value("202.555.0123").run()
    assert app.text_input(key="sample_phone").value == "+1 202-555-0123"
    app.text_input(key="sample_phone").set_value("+1 416 555 0123").run()
    assert app.selectbox(key="phone_country").value == "CA"
    for invalid, message in [("202555", "incomplete"), ("202abc5550123", "Use digits")]:
        app.text_input(key="sample_phone").set_value(invalid).run()
        assert app.text_input(key="sample_phone").value == invalid
        assert app.button(key="request_sms").disabled
        assert any(message in error.value for error in app.error)
    app.text_input(key="sample_phone").set_value("+12025550123").run()
    assert not app.button(key="request_sms").disabled
    assert app.selectbox(key="phone_country").value == "US"
    app.selectbox(key="phone_country").set_value("GB").run()
    assert app.selectbox(key="phone_country").value == "GB"
    assert app.button(key="request_sms").disabled
    assert any("This number uses United States" in error.value for error in app.error)
    app.text_input(key="sample_phone").set_value("+12025550123 ").run()
    assert app.selectbox(key="phone_country").value == "US"
    assert not app.exception


def test_manipulated_sms_ui_state_is_removed_and_no_controls_exposed():
    app = confirmed_app()
    app.session_state["contact_sms"] = "+12025550123"
    app.session_state["sms_enabled"] = True
    app.session_state["channels"] = "both"
    app.session_state["private"].data["sample_code_sms"] = "123456"
    app.radio(key="navigation").set_value("reminders").run()
    button(app, "Set up email reminders").click().run()
    assert not any(t.key in {"sample_phone", "contact_sms", "otp_sms"} for t in app.text_input)
    assert not any(b.key in {"request_sms", "verify_sms"} for b in app.button)
    assert "contact_sms" not in app.session_state and "sms_enabled" not in app.session_state
    assert "sample_code_sms" not in app.session_state["private"].data
    assert any("Calendar reminders" == e.label for e in app.expander)
    app.session_state["private"].close()


@pytest.mark.parametrize("failure", [ValueError, ConnectionError, RuntimeError])
def test_configuration_or_provider_failure_never_renders_private_exception(monkeypatch, failure):
    from visaguard.ui import app as ui

    def unavailable(*args, **kwargs):
        raise failure("PRIVATE_CONNECTION_SENTINEL")

    monkeypatch.setattr(ui, "build_service", unavailable)
    app = AppTest.from_file(ENTRY, default_timeout=20).run()
    app.radio(key="navigation").set_value("reminders").run()
    assert not app.exception
    assert any("temporarily unavailable" in error.value for error in app.error)
    assert "PRIVATE_CONNECTION_SENTINEL" not in str(app)
    app.radio(key="navigation").set_value("my_stay").run()
    assert not app.exception
    app.session_state["private"].close()
