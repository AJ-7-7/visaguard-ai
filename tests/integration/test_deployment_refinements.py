import json
from dataclasses import replace
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest
from streamlit.testing.v1 import AppTest

from visaguard.ai import GeminiAssistant
from visaguard.assistant_routing import conversation_answer
from visaguard.config import Settings, public_base_url, settings
from visaguard.knowledge import retrieve
from visaguard.providers import ResendProvider, destination_hash, email_document
from visaguard.ui import app as ui


def test_cloud_entry_lock_cannot_be_disabled_by_copied_secrets(monkeypatch, tmp_path):
    from visaguard import config as feature_config

    monkeypatch.setattr(feature_config, "PUBLIC_ENTRY_POINT", True)
    local = tmp_path / ".env"
    local.write_text("RESEND_API_KEY=local-only\n")
    config = settings(
        local,
        environ={"VISAGUARD_PUBLIC_MODE": "false"},
        secrets={"VISAGUARD_PUBLIC_MODE": "false", "PRIVATE_EMAIL_TEST_ENABLED": True},
    )
    assert config.public_mode and not config.resend_key
    assert not config.scheduled_ready


def test_cloud_secrets_precedence_and_no_dotenv_dependency(tmp_path):
    env = tmp_path / ".env"
    env.write_text("GEMINI_API_KEY=local-only\nRESEND_API_KEY=local-only\n")
    config = settings(
        env,
        environ={"VISAGUARD_PUBLIC_MODE": "true"},
        secrets={
            "GEMINI_API_KEY": "cloud-only",  # pragma: allowlist secret — fake test value
            "GEMINI_FREE_TIER_CONFIRMED": True,
            "GEMINI_TERMS_ELIGIBLE": True,
            "GEMINI_PUBLIC_AUDIENCE_APPROVED": True,
            "PUBLIC_APP_BASE_URL": "https://visaguard.example/",
        },
    )
    assert config.gemini_key == "cloud-only" and config.ai_enabled
    assert not config.resend_key and config.public_app_base_url == "https://visaguard.example"
    assert not replace(config, gemini_public_approved=False).ai_enabled
    assert (
        settings(
            env,
            environ={"GEMINI_API_KEY": "process"},  # pragma: allowlist secret — fake test value
            secrets={"GEMINI_API_KEY": "cloud"},  # pragma: allowlist secret — fake test values
        ).gemini_key
        == "process"
    )


@pytest.mark.parametrize(
    "url",
    [
        "http://example.com",
        "https://localhost",
        "https://localhost.",
        "https://127.1",
        "https://%31%32%37.0.0.1",
        "https://127.0.0.1",
        "https://[::1]",
        "https://owner:secret@example.com",  # pragma: allowlist secret — rejected fictional URL
        "https://example.com/?token=x",
        "https://example.com/#x",
        "https://example.com/path",
        "https://example.com\\evil",
    ],
)
def test_public_url_rejects_unsafe_destinations(url):
    with pytest.raises(ValueError):
        public_base_url(url)


def test_email_links_have_no_capability_or_otp_in_url():
    text, markup = email_document("Code: 123456", "private-capability", "https://visaguard.example")
    assert 'href="https://visaguard.example/?view=manage"' in markup
    assert "private-capability" in text and "view=manage" in text
    assert "token=" not in markup and "view=manage&" not in markup
    assert "localhost" not in markup


def test_public_send_is_blocked_even_with_all_credentials_and_flags():
    config = Settings(
        public_mode=True,
        live_enabled=True,
        spending_authorized=True,
        resend_key="fake",
        resend_from="sender@example.com",
        private_email_enabled=True,
        destination_hashes=frozenset({destination_hash("email", "visitor@example.com")}),
    )
    calls = []
    provider = ResendProvider(
        config, httpx.Client(transport=httpx.MockTransport(lambda r: calls.append(r)))
    )
    with pytest.raises(PermissionError, match="public"):
        provider.send("visitor@example.com", "test", "test-key")
    assert not calls
    assert not replace(
        config, database_url="set", key_database_url="set", scheduled_delivery_validated=True
    ).scheduled_ready


@pytest.mark.parametrize(
    "question",
    [
        "What are the visitor visa requirements?",
        "visitor visa requriements",
        "What documents do I need to apply for a tourist visa?",
    ],
)
def test_requirement_questions_retrieve_the_application_checklist(question):
    answer = retrieve(question, date(2026, 11, 28))
    assert answer.sources[0]["id"] == "visitor-requirements"
    assert "DS-160" in answer.text and "intent to depart" in answer.text


def test_local_classification_never_enters_gemini_request(admission, now):
    now = now.replace(day=28)
    calls = []

    def generate(**kwargs):
        calls.append(json.loads(kwargs["contents"]))
        return SimpleNamespace(
            text=json.dumps(
                {
                    "explanation": "Prepare the DS-160 and required documents.",
                    "source_ids": ["visitor-requirements"],
                }
            )
        )

    ai = GeminiAssistant(
        Settings(gemini_key="fake", gemini_free_confirmed=True, gemini_terms_confirmed=True),
        SimpleNamespace(models=SimpleNamespace(generate_content=generate)),
    )
    first = conversation_answer(
        "visitor visa requirements", admission.model_copy(update={"classification": "B-1"}), now, ai
    )
    second = conversation_answer(
        "visitor visa requirements", admission.model_copy(update={"classification": "B-2"}), now, ai
    )
    assert "recorded B-1" in first.text and "recorded B-2" in second.text
    assert calls[0] == calls[1]
    assert admission.admit_until.isoformat() not in json.dumps(calls)
    assert "visitor-requirements" in {s["id"] for s in first.sources}


def test_irrelevant_requirements_generation_uses_relevant_fallback():
    ai = GeminiAssistant(
        Settings(gemini_key="fake", gemini_free_confirmed=True, gemini_terms_confirmed=True),
        SimpleNamespace(
            models=SimpleNamespace(
                generate_content=lambda **k: SimpleNamespace(
                    text=json.dumps(
                        {
                            "explanation": "Visa validity differs from admission.",
                            "source_ids": ["visa-validity"],
                        }
                    )
                )
            )
        ),
    )
    answer = ai.answer("visitor visa requirements", date(2026, 11, 28))
    assert "DS-160" in answer.text and "AI unavailable" in answer.mode


def test_public_ui_works_without_loopback_or_operator_controls(monkeypatch):
    import streamlit as st

    config = Settings(
        public_mode=True,
        private_email_enabled=True,
        live_enabled=True,
        spending_authorized=True,
        database_url="must-not-open",
        key_database_url="must-not-open",
    )
    monkeypatch.setattr(ui, "settings", lambda: config)
    option = st.get_option
    monkeypatch.setattr(
        st, "get_option", lambda key: "0.0.0.0" if key == "server.address" else option(key)
    )
    ui.services.clear()
    app = AppTest.from_file(Path(__file__).resolve().parents[2] / "app.py").run()
    assert not app.exception and app.date_input(key="deadline_input").value is None
    app.radio(key="navigation").set_value("reminders").run()
    assert not app.exception
    assert app.text_input(key="contact_email").value == ""
    assert not any(x.key in {"operator_code", "otp_email"} for x in app.text_input)
    assert next(b for b in app.button if b.label == "Send verification code").disabled
    assert not any(b.label == "Send test email" for b in app.button)
    app.session_state["private"].close()
    ui.services.clear()


def test_scheduling_requires_validation_and_route_does_not_authorize(monkeypatch):
    config = Settings(
        live_enabled=True, spending_authorized=True, database_url="set", key_database_url="set"
    )
    assert (
        not config.scheduled_ready
        and replace(config, scheduled_delivery_validated=True).scheduled_ready
    )
    monkeypatch.setattr(ui, "settings", lambda: Settings(public_mode=True))
    app = AppTest.from_file(Path(__file__).resolve().parents[2] / "app.py")
    app.query_params["view"] = "unsubscribe"
    app.run()
    assert app.text_input(key="return_code").value == ""
    assert not app.session_state["private"].reminder_binding
    assert not app.exception
    app.session_state["private"].close()
