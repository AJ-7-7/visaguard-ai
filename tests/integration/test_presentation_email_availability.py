"""Actual cloud entry and server secrets, with email transport kept offline."""

import hashlib
import json
import re
from datetime import UTC, datetime, timedelta
from pathlib import Path

import httpx
import pytest
from streamlit.testing.v1 import AppTest

from visaguard import config
from visaguard.demo_email import DemoEmailSession
from visaguard.providers import destination_hash
from visaguard.ui import app as ui

TOKEN = "offline-presentation-operator-example-only"
ADDRESS = "visitor@example.com"
ENTRY = Path(__file__).resolve().parents[2] / "cloud_app.py"


def cloud_secrets():
    now = datetime.now(UTC)
    return {
        "DEMO_EMAIL_ENABLED": True,
        "DEMO_EMAIL_SPENDING_AUTHORIZED": True,
        "DEMO_OPERATOR_TOKEN_SHA256": hashlib.sha256(TOKEN.encode()).hexdigest(),
        "DEMO_EMAIL_GRANT_ID": "b" * 32,
        "DEMO_EMAIL_DESTINATION_SHA256": destination_hash("email", ADDRESS),
        "DEMO_EMAIL_STARTS_AT": (now - timedelta(minutes=1)).isoformat(),
        "DEMO_EMAIL_EXPIRES_AT": (now + timedelta(minutes=14)).isoformat(),
        "RESEND_API_KEY": "offline-example",  # pragma: allowlist secret
        "RESEND_FROM": "sender@example.com",
    }


def button(app, label):
    return next(item for item in app.button if item.label == label)


def notices(app):
    return " ".join(item.value for item in app.info)


@pytest.fixture
def cloud_app(monkeypatch):
    # Exercise cloud_app.py and settings(st.secrets), never bypass the public lock.
    monkeypatch.setattr(config, "PUBLIC_ENTRY_POINT", False)
    monkeypatch.delenv("AUTHORIZED_TEST_EMAIL", raising=False)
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

    def create(secrets, presentation=False):
        app = AppTest.from_file(ENTRY, default_timeout=20)
        app.secrets.update(secrets)
        if presentation:
            app.query_params["view"] = "presentation"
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


@pytest.mark.parametrize(
    "missing",
    [
        "DEMO_EMAIL_ENABLED",
        "DEMO_EMAIL_SPENDING_AUTHORIZED",
        "DEMO_OPERATOR_TOKEN_SHA256",
        "DEMO_EMAIL_GRANT_ID",
        "DEMO_EMAIL_DESTINATION_SHA256",
        "DEMO_EMAIL_STARTS_AT",
        "DEMO_EMAIL_EXPIRES_AT",
        "RESEND_API_KEY",
        "RESEND_FROM",
    ],
)
def test_missing_cloud_secret_explains_unavailability_without_sending(cloud_app, missing):
    create, requests = cloud_app
    supplied = cloud_secrets()
    supplied.pop(missing)
    app = create(supplied, presentation=True)
    assert "Ask the app owner" in notices(app)
    assert not any(item.key == "operator_code" for item in app.text_input)
    app.radio(key="navigation").set_value("reminders").run()
    assert button(app, "Send verification code").disabled
    assert "owner must enable a current presentation" in notices(app)
    assert not requests and not app.exception


def test_cloud_secrets_operator_consent_and_otp_enable_verification(cloud_app):
    create, requests = cloud_app
    supplied = cloud_secrets()
    public = create(supplied)
    public.radio(key="navigation").set_value("reminders").run()
    assert button(public, "Send verification code").disabled
    assert "Authorize presentation access in this session" in notices(public)

    app = create(supplied, presentation=True)
    app.text_input(key="operator_code").set_value(TOKEN).run()
    button(app, "Authorize presentation").click().run()
    assert "Enter the authorized presentation email" in notices(app)
    app.text_input(key="contact_email").set_value("someone@example.com").run()
    assert button(app, "Send verification code").disabled
    assert "Use the authorized inbox" in notices(app)
    app.text_input(key="contact_email").set_value(" visitor@EXAMPLE.COM ").run()
    assert app.text_input(key="contact_email").value == ADDRESS
    assert button(app, "Send verification code").disabled
    assert "Select Email notifications and agree" in notices(app)
    app.checkbox(key="email_option").check().run()
    assert button(app, "Send verification code").disabled
    app.checkbox(key="consent_email").check().run()
    assert not button(app, "Send verification code").disabled
    assert not requests
    button(app, "Send verification code").click().run()
    assert len(requests) == 1 and not app.exception
    payload = json.loads(requests[0].content)
    code = re.search(r"\b\d{6}\b", payload["text"]).group()
    assert code not in notices(app)
    assert requests[0].headers["Idempotency-Key"].endswith(":verify")
    app.text_input(key="otp_email").set_value(code).run()
    button(app, "Verify").click().run()
    assert any(item.value == "Email verified" for item in app.success)
    manager = app.session_state["private"].data["demo_authority"].manager
    button(app, "Clear email").click().run()
    assert button(app, "Send verification code").disabled
    assert "verification email was already attempted" in notices(app)
    assert manager.used == {"verify"} and len(requests) == 1
    assert app.session_state["private"].close().complete
    assert manager.used == {"verify"}  # Deletion cannot reset the global send budget.


def test_expired_authorized_session_explains_disabled_verification(cloud_app):
    create, requests = cloud_app
    app = create(cloud_secrets(), presentation=True)
    app.text_input(key="operator_code").set_value(TOKEN).run()
    button(app, "Authorize presentation").click().run()
    authority = app.session_state["private"].data["demo_authority"]
    expiry = datetime.fromisoformat(authority.manager.config.demo_expires_at)
    authority.manager.clock = lambda: expiry
    app.run()
    assert button(app, "Send verification code").disabled
    assert "expired or is unavailable" in notices(app)
    assert not requests and not app.exception


@pytest.mark.parametrize("source", ["secrets", "environment"])
def test_authorized_test_email_completes_bounded_verification_and_reminder(
    cloud_app, monkeypatch, admission, source
):
    create, requests = cloud_app
    supplied = cloud_secrets()
    supplied.pop("DEMO_EMAIL_DESTINATION_SHA256")
    if source == "secrets":
        supplied["AUTHORIZED_TEST_EMAIL"] = " visitor@EXAMPLE.COM "
    else:
        monkeypatch.setenv("AUTHORIZED_TEST_EMAIL", " visitor@EXAMPLE.COM ")
    app = create(supplied, presentation=True)
    app.session_state["private"].data["admission"] = admission
    app.text_input(key="operator_code").set_value(TOKEN).run()
    button(app, "Authorize presentation").click().run()
    assert ADDRESS not in notices(app)  # Server configuration never pre-fills the inbox.
    app.text_input(key="contact_email").set_value("someone@example.com").run()
    app.checkbox(key="email_option").check().run()
    app.checkbox(key="consent_email").check().run()
    assert button(app, "Send verification code").disabled and not requests
    app.checkbox(key="consent_email").uncheck().run()
    app.text_input(key="contact_email").set_value(ADDRESS).run()
    assert button(app, "Send verification code").disabled
    app.checkbox(key="consent_email").check().run()
    assert not button(app, "Send verification code").disabled
    button(app, "Send verification code").click().run()
    assert len(requests) == 1
    payload = json.loads(requests[0].content)
    assert payload["to"] == [ADDRESS]
    code = re.search(r"\b\d{6}\b", payload["text"]).group()
    assert code not in notices(app)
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


@pytest.mark.parametrize("value", ["", "bad @example.com", "another@example.com"])
def test_invalid_or_conflicting_recipient_explains_unavailability(cloud_app, value):
    create, requests = cloud_app
    supplied = cloud_secrets()
    supplied["AUTHORIZED_TEST_EMAIL"] = value
    app = create(supplied, presentation=True)
    assert "Ask the app owner" in notices(app)
    assert not any(item.key == "operator_code" for item in app.text_input)
    assert not requests and not app.exception
