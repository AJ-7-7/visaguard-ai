import hashlib
import json
import re
from dataclasses import replace
from datetime import UTC, datetime, timedelta

import httpx
import pytest

from visaguard.config import Settings, settings
from visaguard.demo_email import DemoEmailManager, DemoEmailSession
from visaguard.providers import ResendProvider, destination_hash
from visaguard.session import PrivateSession

TOKEN = "fictional-operator-code-for-offline-tests-only"
ADDRESS = "visitor@example.com"
NOW = datetime(2026, 11, 28, 12, tzinfo=UTC)


def config():
    return Settings(
        public_mode=True,
        demo_email_enabled=True,
        demo_email_spending=True,
        demo_operator_hash=hashlib.sha256(TOKEN.encode()).hexdigest(),
        demo_grant_id="a" * 32,
        demo_destination_hash=destination_hash("email", ADDRESS),
        demo_starts_at=NOW.isoformat(),
        demo_expires_at=(NOW + timedelta(minutes=15)).isoformat(),
        resend_key="fake",
        resend_from="sender@example.com",
    )


def setup(transport=None):
    calls = []

    def handler(request):
        calls.append(request)
        return httpx.Response(200, json={"id": "mock-message"})

    client = httpx.Client(transport=httpx.MockTransport(transport or handler))
    manager = DemoEmailManager(config(), clock=lambda: NOW)
    authority = manager.authorize(TOKEN)
    session = DemoEmailSession(authority, ADDRESS, consent=True, client=client)
    return manager, authority, session, calls, client


def test_cloud_demo_requires_operator_consent_scope_and_verification():
    manager, authority, session, calls, client = setup()
    with pytest.raises(PermissionError):
        manager.authorize("wrong")
    with pytest.raises(PermissionError):
        DemoEmailSession(authority, "someone@example.com")
    with pytest.raises(PermissionError):
        session.send_reminder()
    assert session.request_verification()["accepted"]
    code = re.search(r"\b\d{6}\b", json.loads(calls[0].content)["text"]).group()
    assert session.verify(code)
    assert session.send_reminder("Review your official records.", consent=True)["accepted"]
    with pytest.raises(PermissionError):
        session.send_reminder()
    another = DemoEmailSession(authority, ADDRESS, consent=True, client=client)
    with pytest.raises(PermissionError):
        another.request_verification()
    assert len(calls) == 2 and manager.used == {"verify", "reminder"}
    session.close()
    assert session.destination == "" and session.digest == ""


def test_default_public_provider_still_cannot_send_with_all_flags():
    c = replace(
        config(),
        live_enabled=True,
        spending_authorized=True,
        destination_hashes=frozenset({destination_hash("email", ADDRESS)}),
    )
    with pytest.raises(PermissionError):
        ResendProvider(c).send(ADDRESS, "hello", "public")


@pytest.mark.parametrize(
    "changes",
    [
        {"demo_email_enabled": False},
        {"demo_email_spending": False},
        {"demo_operator_hash": ""},
        {"demo_destination_hash": ""},
        {"demo_grant_id": ""},
        {"demo_expires_at": (NOW + timedelta(days=2)).isoformat()},
        {"demo_expires_at": NOW.isoformat()},
        {"public_mode": False},
        {"demo_starts_at": "invalid"},
        {"resend_from": ""},
    ],
)
def test_cloud_demo_fails_closed(changes):
    manager = DemoEmailManager(replace(config(), **changes), clock=lambda: NOW)
    assert not manager.ready()
    with pytest.raises(PermissionError):
        manager.authorize(TOKEN)


def test_expiry_deletion_and_global_verification_attempts():
    manager, authority, session, calls, client = setup()
    session.request_verification()
    for _ in range(5):
        assert not session.verify("not-a-code")
    assert manager.guesses == 5 and not session.verify("000000")
    private = PrivateSession(start_timer=False)
    private.data.update(demo_authority=authority, email_diagnostic=session)
    assert private.clear().complete
    assert not authority.active and not private.data and session.destination == ""
    assert manager.used == {"verify"}  # Deletion cannot reset the server's budget.
    manager.clock = lambda: NOW + timedelta(minutes=16)
    assert not manager.ready()


def test_operator_rate_limit_is_process_wide():
    manager = DemoEmailManager(config(), clock=lambda: NOW)
    for _ in range(5):
        with pytest.raises(PermissionError):
            manager.authorize("wrong")
    with pytest.raises(PermissionError):
        manager.authorize(TOKEN)


def test_concurrent_sessions_cannot_multiply_email_budget():
    from concurrent.futures import ThreadPoolExecutor

    manager, authority, _, calls, client = setup()
    with pytest.raises(PermissionError):
        DemoEmailSession(authority, ADDRESS, client=client)  # Explicit consent is required.

    def attempt(_):
        session = DemoEmailSession(authority, ADDRESS, consent=True, client=client)
        try:
            return session.request_verification()["accepted"]
        except PermissionError:
            return False
        finally:
            session.close()

    with ThreadPoolExecutor(max_workers=8) as pool:
        assert sum(pool.map(attempt, range(12))) == 1
    assert len(calls) == 1 and manager.used == {"verify"}


def test_restart_reuses_provider_key_and_does_not_send_a_second_otp(monkeypatch):
    requests, delivered = [], {}

    def handler(request):
        requests.append(request)
        key = request.headers["Idempotency-Key"]
        if key in delivered:
            return httpx.Response(409, json={"name": "invalid_idempotent_request"})
        delivered[key] = request.content
        return httpx.Response(200, json={"id": "first"})

    _, _, first, _, _ = setup(handler)
    assert first.request_verification()["accepted"]
    _, _, restarted, _, _ = setup(handler)
    assert not restarted.request_verification()["accepted"]
    assert (
        len(delivered) == 1
        and requests[0].headers["Idempotency-Key"] == requests[1].headers["Idempotency-Key"]
    )
    assert not restarted.digest


@pytest.mark.parametrize("state", [403, 429, 500])
def test_failure_consumes_attempt_without_automatic_retry(state):
    manager, authority, session, _, client = setup(
        lambda r: httpx.Response(state, json={"name": "restricted"})
    )
    result = session.request_verification()
    assert not result["accepted"] and manager.used == {"verify"}
    other = DemoEmailSession(authority, ADDRESS, consent=True, client=client)
    with pytest.raises(PermissionError):
        other.request_verification()


def test_cloud_credentials_and_enablement_are_server_secrets_only():
    c = settings(
        environ={
            "VISAGUARD_PUBLIC_MODE": "true",
            "DEMO_EMAIL_ENABLED": "true",
            "RESEND_API_KEY": "fake",  # pragma: allowlist secret — offline test value
        },
        secrets={},
    )
    assert not c.demo_email_enabled and not c.resend_key
    c = settings(
        environ={"VISAGUARD_PUBLIC_MODE": "true"},
        secrets={"DEMO_EMAIL_ENABLED": True, "RESEND_API_KEY": "fake"},  # pragma: allowlist secret
    )
    assert c.demo_email_enabled and c.resend_key == "fake"


def test_cloud_operator_ui_verifies_then_sends_discreet_mock_and_deletes(monkeypatch, admission):
    from pathlib import Path

    from streamlit.testing.v1 import AppTest

    from visaguard.ui import app as ui

    manager, _, _, calls, client = setup()
    monkeypatch.setattr(ui, "settings", lambda: manager.config)
    monkeypatch.setattr(ui, "demo_email_manager", lambda config: manager)
    monkeypatch.setattr(
        ui, "DemoEmailSession", lambda *a, **k: DemoEmailSession(*a, **k, client=client)
    )
    ui.services.clear()
    app = AppTest.from_file(Path(__file__).resolve().parents[2] / "app.py")
    app.query_params["view"] = "presentation"
    app.run()
    app.text_input(key="operator_code").set_value(TOKEN).run()
    next(b for b in app.button if b.label == "Authorize presentation").click().run()
    assert not app.exception and not any(x.key == "operator_code" for x in app.text_input)
    app.session_state["private"].data["admission"] = admission
    app.run()
    app.checkbox(key="email_option").check().run()
    app.text_input(key="contact_email").set_value(" visitor@EXAMPLE.COM ").run()
    app.checkbox(key="consent_email").check().run()
    next(b for b in app.button if b.label == "Send verification code").click().run()
    assert len(calls) == 1 and not app.exception
    code = re.search(r"\b\d{6}\b", json.loads(calls[0].content)["text"]).group()
    assert all(code not in x.value for x in app.info)
    app.text_input(key="otp_email").set_value(code).run()
    next(b for b in app.button if b.label == "Verify").click().run()
    assert any(s.value == "Email verified" for s in app.success)
    app.checkbox(key="test_email_consent").check().run()
    next(b for b in app.button if b.label == "Send test email").click().run()
    assert len(calls) == 2 and not app.exception
    assert admission.admit_until.isoformat() not in json.loads(calls[-1].content)["text"]
    assert next(b for b in app.button if b.label == "Send test email").disabled
    private = app.session_state["private"]
    authority = private.data["demo_authority"]
    assert private.close().complete and not authority.active
    ui.services.clear()
