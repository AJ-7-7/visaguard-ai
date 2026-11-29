import json
from dataclasses import replace
from datetime import date
from types import SimpleNamespace

import httpx
import pytest

from visaguard.ai import GeminiAssistant
from visaguard.config import Settings, settings
from visaguard.diagnostics import connection_check, inspect_config
from visaguard.knowledge import retrieve
from visaguard.providers import (
    ResendProvider,
    SimulatedChannel,
    VonageProvider,
    destination_hash,
    email_document,
    sms_encoding,
)

pytestmark = pytest.mark.future_sms


def authorized():
    return Settings(
        sms_provider="vonage",
        sms_enabled=True,
        resend_key="fake",
        resend_from="demo@example.com",
        vonage_key="fake",
        vonage_secret="fake",  # pragma: allowlist secret — test sentinel, never a credential
        vonage_from="Demo",
        live_enabled=True,
        spending_authorized=True,
        destination_hashes=frozenset(
            [
                destination_hash("email", "visitor@example.com"),
                destination_hash("sms", "+12025550123"),
            ]
        ),
    )


@pytest.mark.parametrize("channel", ["email", "sms"])
def test_credentials_do_not_authorize_send(channel):
    called = []
    client = httpx.Client(transport=httpx.MockTransport(lambda r: called.append(r)))
    config = replace(authorized(), spending_authorized=False)
    provider = (
        ResendProvider(config, client) if channel == "email" else VonageProvider(config, client)
    )
    destination = "visitor@example.com" if channel == "email" else "+12025550123"
    with pytest.raises(PermissionError):
        provider.send(destination, "test", "job")
    assert not called
    with pytest.raises(PermissionError):
        ResendProvider(authorized(), client).send("unapproved@example.com", "test", "job")


def test_resend_payload_is_branded_escaped_plaintext_and_idempotent():
    calls = []

    def handler(request):
        calls.append(request)
        return httpx.Response(200, json={"id": "accepted-test-id"})

    provider = ResendProvider(authorized(), httpx.Client(transport=httpx.MockTransport(handler)))
    assert provider.send("visitor@example.com", "hello <script>", "stable-key").state == "accepted"
    request = calls[0]
    body = json.loads(request.content)
    assert body["to"] == ["visitor@example.com"] and "<script>" not in body["html"]
    assert body["text"].startswith("hello <script>") and "unsubscribe" in body["text"]
    assert request.headers["Idempotency-Key"] == "stable-key"
    text, markup = email_document("test", "private-code")
    assert "unsubscribe" in text and "private-code" in markup and "<a " not in markup


@pytest.mark.parametrize(
    "status,data,state",
    [
        (429, {"name": "rate_limit_exceeded"}, "retry"),
        (429, {"name": "daily_quota_exceeded"}, "restricted"),
        (409, {"name": "concurrent_idempotent_requests"}, "retry"),
        (409, {"name": "invalid_idempotent_request"}, "failed"),
        (401, {}, "restricted"),
        (403, {}, "restricted"),
        (500, {}, "unknown"),
        (422, {}, "failed"),
    ],
)
def test_resend_failure_classification(status, data, state):
    client = httpx.Client(
        transport=httpx.MockTransport(lambda r: httpx.Response(status, json=data))
    )
    assert (
        ResendProvider(authorized(), client).send("visitor@example.com", "test", "job").state
        == state
    )


def test_vonage_wire_protocol_and_status():
    def handler(request):
        assert str(request.url) == "https://rest.nexmo.com/sms/json"
        assert request.headers["authorization"].startswith("Basic ")
        assert b"to=12025550123" in request.content and b"type=unicode" in request.content
        assert b"api_secret=" not in request.content
        return httpx.Response(200, json={"messages": [{"status": "0", "message-id": "opaque"}]})

    provider = VonageProvider(authorized(), httpx.Client(transport=httpx.MockTransport(handler)))
    result = provider.send("+12025550123", "Unicode مرحبا", "stable-key")
    assert result.state == "accepted" and result.provider_id == "opaque"


@pytest.mark.parametrize(
    "status,state", [("1", "retry"), ("4", "restricted"), ("9", "restricted"), ("15", "failed")]
)
def test_vonage_definite_rejections(status, state):
    client = httpx.Client(
        transport=httpx.MockTransport(
            lambda r: httpx.Response(200, json={"messages": [{"status": status}]})
        )
    )
    assert VonageProvider(authorized(), client).send("+12025550123", "test", "job").state == state


@pytest.mark.parametrize("kind", ["resend", "vonage"])
def test_uncertain_transport_never_retries(kind):
    calls = []

    def handler(request):
        calls.append(True)
        raise httpx.ReadTimeout("private error text must not be reported")

    client = httpx.Client(transport=httpx.MockTransport(handler))
    provider = (
        ResendProvider(authorized(), client)
        if kind == "resend"
        else VonageProvider(authorized(), client)
    )
    destination = "visitor@example.com" if kind == "resend" else "+12025550123"
    assert provider.send(destination, "test", "job").state == "unknown"
    assert len(calls) == 1


def test_readonly_diagnostics_do_not_expose_values():
    config = replace(authorized(), gemini_key="PRIVATE_VALUE", database_url="postgresql://secret")

    def handler(request):
        assert request.method == "GET"
        if "googleapis" in request.url.host:
            return httpx.Response(200, json={"models": [{"name": "models/" + config.gemini_model}]})
        if "resend" in request.url.host:
            return httpx.Response(401, json={"name": "restricted_api_key", "message": "private"})
        return httpx.Response(200, json={"value": 99, "autoReload": False})

    result = connection_check(config, httpx.Client(transport=httpx.MockTransport(handler)))
    assert result["gemini"]["state"] == result["vonage"]["state"] == "connection verified"
    assert result["resend"]["state"] == "restricted"
    assert "PRIVATE_VALUE" not in json.dumps(result) and "99" not in json.dumps(result)
    assert "PRIVATE_VALUE" not in repr(config)
    assert inspect_config(Settings())["database"]["state"] == "unavailable"


def test_configuration_preserves_file_and_environment(tmp_path):
    path = tmp_path / "config"
    path.write_text("GEMINI_API_KEY=private\nGEMINI_FREE_TIER_CONFIRMED=true\n")
    before = path.read_bytes()
    config = settings(path, environ={"GEMINI_API_KEY": "override"})
    assert config.gemini_key == "override" and not config.ai_enabled
    assert path.read_bytes() == before


def fake_ai(payload=None, failure=False):
    calls = []

    class Models:
        def generate_content(self, **kwargs):
            calls.append(kwargs)
            if failure:
                raise TimeoutError("sensitive provider details")
            return SimpleNamespace(text=json.dumps(payload or {}))

    return SimpleNamespace(models=Models()), calls


def test_gemini_never_transmits_question_or_personal_context():
    today = date(2026, 11, 28)
    ids = [s["id"] for s in retrieve("visa expiration", today).sources]
    client, calls = fake_ai(
        {"explanation": "Check the official admission record.", "source_ids": ids}
    )
    config = Settings(gemini_key="fake", gemini_free_confirmed=True, gemini_terms_confirmed=True)
    ai = GeminiAssistant(config, client)
    answer = ai.answer("My name is Jane Sample. What is visa expiration?", today)
    assert answer.mode.startswith("Gemini")
    outbound = calls[0]["contents"]
    assert "Jane" not in outbound and "My name" not in outbound
    assert not calls[0]["config"].automatic_continuation
    assert "public_facts" in outbound
    blocked = ai.answer("passport 123456789 visa expiration", today)
    assert not blocked.sources and len(calls) == 1


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"explanation": "Go to https://evil.example", "source_ids": ["visa-validity"]},
        {"explanation": "A fact", "source_ids": ["fabricated"]},
    ],
)
def test_gemini_bad_response_falls_back(payload):
    client, calls = fake_ai(payload)
    ai = GeminiAssistant(
        Settings(gemini_key="fake", gemini_free_confirmed=True, gemini_terms_confirmed=True), client
    )
    answer = ai.answer("visa expiration", date(2026, 11, 28))
    assert answer.mode.endswith("AI unavailable") and answer.sources


def test_gemini_cost_rate_and_staleness_gates():
    client, calls = fake_ai(failure=True)
    ai = GeminiAssistant(Settings(gemini_key="fake"), client)
    assert (
        "free-tier confirmation required" in ai.answer("visa expiration", date(2026, 11, 28)).mode
    )
    assert not calls
    config = Settings(gemini_key="fake", gemini_free_confirmed=True, gemini_terms_confirmed=True)
    ai = GeminiAssistant(config, client, clock=lambda: 42)
    assert "review needed" in ai.answer("visa expiration", date(2030, 1, 1)).mode
    assert not calls
    for _ in range(6):
        answer = ai.answer("visa expiration", date(2026, 11, 28))
    assert "request limit" in answer.mode and len(calls) == 5


def test_simulator_rejects_actual_contact():
    with pytest.raises(PermissionError):
        SimulatedChannel("email").send("x@example.com", "test", "job")


def test_sms_segment_boundaries_and_cap():
    assert sms_encoding("a" * 160) == ("text", 1)
    assert sms_encoding("a" * 161) == ("text", 2)
    assert sms_encoding("^" * 81) == ("text", 2)
    assert sms_encoding("語" * 70) == ("unicode", 1)
    assert sms_encoding("語" * 71) == ("unicode", 2)
    client = httpx.Client(transport=httpx.MockTransport(lambda r: pytest.fail("must not send")))
    assert (
        VonageProvider(authorized(), client).send("+12025550123", "語" * 202, "job").state
        == "restricted"
    )


@pytest.mark.parametrize(
    "status,event,expected",
    [
        (200, "delivered", "delivered"),
        (200, "arbitrary", "unknown"),
        (403, "delivered", "unavailable"),
    ],
)
def test_resend_status_reads_allowlisted_events(status, event, expected):
    client = httpx.Client(
        transport=httpx.MockTransport(lambda r: httpx.Response(status, json={"last_event": event}))
    )
    provider = ResendProvider(authorized(), client)
    assert provider.delivery_status("opaque-id") == expected
    assert provider.delivery_status("../../private") == "unavailable"
