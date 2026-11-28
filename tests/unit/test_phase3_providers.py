import json
import re
from dataclasses import replace
from urllib.parse import parse_qs

import httpx
import pytest

from visaguard.config import Settings, settings
from visaguard.developer_test import DiagnosticSession
from visaguard.diagnostics import connection_check, notification_preflight
from visaguard.providers import TextbeltProvider, delivery_message, destination_hash, sms_provider

pytestmark = pytest.mark.future_sms


def config(**kwargs):
    return replace(
        Settings(
            textbelt_key="fake",
            sms_enabled=True,
            textbelt_regions=frozenset({"US"}),
            live_enabled=True,
            spending_authorized=True,
            destination_hashes=frozenset({destination_hash("sms", "+12025550123")}),
        ),
        **kwargs,
    )


def client_response(status, data):
    return httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(status, json=data)))


def test_textbelt_success_wire_format_and_duplicate_suppression():
    calls = []

    def handler(request):
        calls.append(request)
        assert str(request.url) == "https://textbelt.com/text"
        body = parse_qs(request.content.decode())
        assert body["phone"] == ["+12025550123"]
        assert body["sender"] == ["VisaGuard"] and "STOP" in body["message"][0]
        return httpx.Response(200, json={"success": True, "textId": 12345, "quotaRemaining": 4})

    provider = TextbeltProvider(config(), httpx.Client(transport=httpx.MockTransport(handler)))
    result = provider.send("+1 (202) 555-0123", "test", "one")
    assert result.state == "accepted" and result.provider_id == "12345"
    assert result.quota_remaining == 4 and result.submitted
    assert provider.send("+12025550123", "test", "one") == result
    assert len(calls) == 1


@pytest.mark.parametrize(
    "status,data,state,category",
    [
        (
            200,
            {"success": False, "error": "Out of quota", "quotaRemaining": 0},
            "restricted",
            "quota_exhausted",
        ),
        (
            200,
            {"success": False, "error": "Account suspended SECRET"},
            "restricted",
            "account_restricted",
        ),
        (
            200,
            {"success": False, "error": "Invalid API key SECRET"},
            "restricted",
            "authentication_failed",
        ),
        (
            200,
            {"success": False, "error": "Unsupported country"},
            "restricted",
            "destination_unsupported",
        ),
        (200, {"success": False, "error": "Invalid phone SECRET"}, "failed", "recipient_invalid"),
        (200, {"success": False, "error": "Something else SECRET"}, "failed", "provider_rejected"),
        (429, {"success": False}, "retry", "rate_limited"),
        (429, {}, "unknown", "invalid_response"),
        (500, {"success": False}, "unknown", "invalid_response"),
        (200, {"success": True}, "unknown", "invalid_response"),
        (200, [], "unknown", "invalid_response"),
    ],
)
def test_textbelt_failures_sanitized(status, data, state, category):
    result = TextbeltProvider(config(), client_response(status, data)).send(
        "+12025550123", "test", "one"
    )
    assert result.state == state and result.category == category
    assert "SECRET" not in repr(result)


def test_timeout_and_concurrent_repeated_key_do_not_resubmit():
    from concurrent.futures import ThreadPoolExecutor

    calls = []

    def handler(request):
        calls.append(True)
        raise httpx.ReadTimeout("PRIVATE")

    provider = TextbeltProvider(config(), httpx.Client(transport=httpx.MockTransport(handler)))
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda _: provider.send("+12025550123", "test", "one"), range(4)))
    assert all(r.state == "unknown" for r in results) and len(calls) == 1


@pytest.mark.parametrize(
    "state,expected",
    [
        ("DELIVERED", "delivered"),
        ("SENT", "sent"),
        ("SENDING", "sending"),
        ("FAILED", "failed"),
        ("UNKNOWN", "unknown"),
        ("PRIVATE", "unknown"),
    ],
)
def test_delivery_status_mapping(state, expected):
    provider = TextbeltProvider(config(), client_response(200, {"status": state}))
    assert provider.delivery_status("12345") == expected
    assert provider.delivery_status("../../private") == "unavailable"


def test_live_gates_demo_key_routes_invalid_and_test_key():
    client = httpx.Client(transport=httpx.MockTransport(lambda r: pytest.fail("must not send")))
    for cfg, category in [
        (config(textbelt_key=""), "missing_credentials"),
        (config(textbelt_key="textbelt"), "demo_key_developer_only"),
        (config(textbelt_key="fake_test"), "test_key_not_delivery"),
        (config(textbelt_regions=frozenset()), "destination_unsupported"),
    ]:
        assert (
            TextbeltProvider(cfg, client).send("+12025550123", "test", "one").category == category
        )
    with pytest.raises(ValueError):
        TextbeltProvider(config(), client).send("invalid", "test", "one")
    with pytest.raises(PermissionError):
        TextbeltProvider(config(live_enabled=False), client).send("+12025550123", "test", "one")
    with pytest.raises(PermissionError):
        TextbeltProvider(config(destination_hashes=frozenset()), client).send(
            "+12025550123", "test", "one"
        )
    assert (
        TextbeltProvider(config(), client).send("+12025550123", "語" * 200, "one").category
        == "message_too_long"
    )
    assert sms_provider(config(sms_provider="unavailable"), client).send().state == "restricted"


def test_local_rate_limit_and_process_bound():
    provider = TextbeltProvider(
        config(), client_response(200, {"success": True, "textId": "123"}), clock=lambda: 10
    )
    assert provider.send("+12025550123", "test", "one").state == "accepted"
    assert provider.send("+12025550123", "test", "two").state == "retry"
    provider.attempted = {str(n): None for n in range(1000)}
    assert provider.send("+12025550123", "test", "limit").category == "process_limit"


def test_readonly_quota_probe_sanitized_and_no_send():
    def handler(request):
        assert request.method == "GET" and request.url.path == "/quota/fake"
        return httpx.Response(200, json={"success": True, "quotaRemaining": 7})

    result = connection_check(config(), httpx.Client(transport=httpx.MockTransport(handler)))
    assert result["textbelt"]["authentication"] == "successful"
    assert result["textbelt"]["quota"] == "available"
    assert "fake" not in json.dumps(result)


def test_ephemeral_verification_test_no_database_and_cleanup():
    codes = []

    def handler(request):
        if request.method == "GET":
            return httpx.Response(200, json={"last_event": "delivered"})
        body = json.loads(request.content)
        if match := re.search(r"\b(\d{6})\b", body["text"]):
            codes.append(match.group(1))
        return httpx.Response(200, json={"id": "synthetic-id"})

    original = Settings(resend_key="fake", resend_from="test@example.com")
    client = httpx.Client(transport=httpx.MockTransport(handler))
    with pytest.raises(PermissionError):
        DiagnosticSession(original, "email", "visitor@example.com", client=client)
    session = DiagnosticSession(
        original,
        "email",
        "visitor@example.com",
        authorize_send=True,
        authorize_cost=True,
        client=client,
    )
    assert session.preflight()["persistent_scheduling"] == "unavailable"
    with pytest.raises(PermissionError):
        session.send_reminder()
    report = session.request_verification()
    assert report["accepted"] and not report["recipient_verified"]
    assert "visitor" not in json.dumps(report) and "synthetic-id" not in json.dumps(report)
    with pytest.raises(PermissionError):
        session.request_verification()
    assert session.verify(codes[0])
    assert session.send_reminder()["accepted"]
    assert session.delivery_status() == "delivered"
    with pytest.raises(PermissionError):
        session.send_reminder()
    session.close()
    assert not session.destination and not session.digest and session.last_result is None
    assert not original.live_enabled and not original.destination_hashes


def test_preflight_and_user_messages_are_truthful():
    report = notification_preflight(Settings(), "email", "visitor@example.com")
    assert {
        "live_send_disabled",
        "spending_not_authorized",
        "recipient_not_authorized",
        "missing_sender",
    } <= set(report["blockers"])
    assert report["reminder_blocked_until_verified"] and not report["submitted"]
    assert "visitor" not in json.dumps(report)
    assert "accepted" in delivery_message("accepted", "email")
    assert "not yet been confirmed" in delivery_message("sent", "sms")
    assert "use email" in delivery_message("restricted", "sms")


def test_textbelt_config_selection_without_vonage_credentials(tmp_path):
    path = tmp_path / "config"
    path.write_text(
        "SMS_PROVIDER=textbelt\nTEXTBELT_API_KEY=textbelt\nTEXTBELT_ALLOWED_REGIONS=US, CA\n"
    )
    cfg = settings(path, environ={})
    assert cfg.sms_provider == "textbelt" and cfg.textbelt_regions == {"US", "CA"}
    assert not cfg.live_enabled and not cfg.vonage_key


@pytest.mark.parametrize(
    "code,data,category",
    [
        (401, {"title": "Account suspended PRIVATE_RESPONSE_SENTINEL"}, "account_restricted"),
        (401, {"title": "credentials PRIVATE_RESPONSE_SENTINEL"}, "authentication_rejected"),
        (403, {}, "access_denied"),
        (500, {}, "provider_rejected"),
    ],
)
def test_future_sms_diagnostic_fixed_categories_never_emit_response(code, data, category):
    cfg = config(
        sms_provider="vonage",
        vonage_key="fake",
        vonage_secret="fake",  # pragma: allowlist secret — synthetic sentinel
    )
    report = connection_check(cfg, client_response(code, data))
    assert report["vonage"]["category"] == category
    assert "PRIVATE_RESPONSE_SENTINEL" not in json.dumps(report)


@pytest.mark.parametrize("provider", ["vonage", "textbelt"])
def test_future_sms_read_only_diagnostic_timeout_is_sanitized(provider):
    def transport(request):
        assert request.method == "GET"
        raise httpx.ReadTimeout("private details")

    cfg = config(
        sms_provider=provider,
        vonage_key="fake",
        vonage_secret="fake",  # pragma: allowlist secret — synthetic sentinel
    )
    report = connection_check(cfg, httpx.Client(transport=httpx.MockTransport(transport)))
    assert report[provider]["state"] == "unavailable"
    assert "private details" not in json.dumps(report)
