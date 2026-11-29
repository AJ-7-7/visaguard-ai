"""Actual cloud entry and direct server-authorized email, with HTTP mocked."""

import json
import re
from pathlib import Path

import httpx
import pytest
from streamlit.testing.v1 import AppTest

from visaguard import config
from visaguard.demo_email import DemoEmailSession
from visaguard.ui import app as ui

ADDRESS = "visitor@example.com"
ENTRY = Path(__file__).resolve().parents[2] / "cloud_app.py"


def cloud_secrets():
    return {
        "AUTHORIZED_TEST_EMAIL": ADDRESS,
        "DEMO_EMAIL_ENABLED": True,
        "DEMO_EMAIL_SPENDING_AUTHORIZED": True,
        "RESEND_API_KEY": "offline-example",  # pragma: allowlist secret
        "RESEND_FROM": "sender@example.com",
    }


def button(app, label):
    return next(item for item in app.button if item.label == label)


def notices(app):
    return " ".join(item.value for item in app.info)


@pytest.fixture
def cloud_app(monkeypatch):
    monkeypatch.setattr(config, "PUBLIC_ENTRY_POINT", False)
    for key in cloud_secrets():
        monkeypatch.delenv(key, raising=False)
    ui.services.clear()
    ui.demo_email_manager.clear()
    apps, requests = [], []

    def handler(request):
        requests.append(request)
        return httpx.Response(200, json={"id": "offline-message"})

    client = httpx.Client(transport=httpx.MockTransport(handler))
    monkeypatch.setattr(
        ui, "DemoEmailSession", lambda *a, **kw: DemoEmailSession(*a, **kw, client=client)
    )

    def create(secrets, route=None):
        app = AppTest.from_file(ENTRY, default_timeout=20)
        app.secrets.update(secrets)
        if route:
            app.query_params["view"] = route
        app.run()
        assert not app.exception
        apps.append(app)
        return app

    yield create, requests
    for app in apps:
        app.session_state["private"].close()
    client.close()
    ui.services.clear()
    ui.demo_email_manager.clear()


@pytest.mark.parametrize("missing", list(cloud_secrets()))
def test_each_required_secret_disables_verification_without_sending(cloud_app, missing):
    create, requests = cloud_app
    supplied = cloud_secrets()
    supplied.pop(missing)
    app = create(supplied)
    app.radio(key="navigation").set_value("reminders").run()
    assert button(app, "Send verification code").disabled
    assert "must configure email testing" in notices(app)
    assert not requests and not app.exception


@pytest.mark.parametrize("route", [None, "presentation", "reminders"])
def test_direct_reminders_complete_bounded_verification_and_test_email(cloud_app, admission, route):
    create, requests = cloud_app
    app = create(cloud_secrets(), route=route)
    if route is None:
        app.radio(key="navigation").set_value("reminders").run()
    assert not any(item.key == "operator_code" for item in app.text_input)
    assert not any(item.label == "Authorize presentation" for item in app.button)
    app.session_state["private"].data["admission"] = admission
    app.run()
    app.text_input(key="contact_email").set_value("someone@example.com").run()
    app.checkbox(key="email_option").check().run()
    app.checkbox(key="consent_email").check().run()
    assert button(app, "Send verification code").disabled and not requests
    assert "Use the authorized inbox" in notices(app)
    app.checkbox(key="consent_email").uncheck().run()
    app.text_input(key="contact_email").set_value(" visitor@EXAMPLE.COM ").run()
    assert app.text_input(key="contact_email").value == ADDRESS
    assert button(app, "Send verification code").disabled
    app.checkbox(key="consent_email").check().run()
    assert not button(app, "Send verification code").disabled
    button(app, "Send verification code").click().run()
    assert len(requests) == 1
    payload = json.loads(requests[0].content)
    code = re.search(r"\b\d{6}\b", payload["text"]).group()
    assert payload["to"] == [ADDRESS] and code not in notices(app)
    app.text_input(key="otp_email").set_value(code).run()
    button(app, "Verify").click().run()
    assert any(item.value == "Email verified" for item in app.success)
    assert button(app, "Send test email").disabled
    app.checkbox(key="test_email_consent").check().run()
    button(app, "Send test email").click().run()
    assert len(requests) == 2 and not app.exception
    assert json.loads(requests[1].content)["to"] == [ADDRESS]
    assert requests[0].headers["Idempotency-Key"].endswith(":verify")
    assert requests[1].headers["Idempotency-Key"].endswith(":reminder")
    assert button(app, "Send test email").disabled
    manager = app.session_state["private"].data["demo_authority"].manager
    button(app, "Clear email").click().run()
    assert button(app, "Send verification code").disabled
    assert manager.used == {"verify", "reminder"}
    assert app.session_state["private"].close().complete
    assert manager.used == {"verify", "reminder"} and len(requests) == 2


def test_process_budget_cannot_be_reset_by_a_new_browser_session(cloud_app):
    create, requests = cloud_app
    first = create(cloud_secrets())
    first.radio(key="navigation").set_value("reminders").run()
    first.text_input(key="contact_email").set_value(ADDRESS).run()
    first.checkbox(key="email_option").check().run()
    first.checkbox(key="consent_email").check().run()
    button(first, "Send verification code").click().run()
    assert len(requests) == 1
    second = create(cloud_secrets())
    second.radio(key="navigation").set_value("reminders").run()
    second.text_input(key="contact_email").set_value(ADDRESS).run()
    second.checkbox(key="email_option").check().run()
    second.checkbox(key="consent_email").check().run()
    assert button(second, "Send verification code").disabled
    assert "limit was already used" in notices(second) and len(requests) == 1
