"""Offline Gemini adapter regression cases using an injected fake provider."""

import json
from datetime import UTC, date, datetime
from types import SimpleNamespace

from visaguard.ai import GeminiAssistant
from visaguard.assistant_routing import conversation_answer
from visaguard.config import Settings

TODAY = date(2026, 11, 29)
NOW = datetime(2026, 11, 29, 12, tzinfo=UTC)


def assistant(explanation, source_ids):
    calls = []

    def generate(**kwargs):
        calls.append(json.loads(kwargs["contents"]))
        return SimpleNamespace(
            text=json.dumps({"explanation": explanation, "source_ids": source_ids})
        )

    config = Settings(gemini_key="fake", gemini_free_confirmed=True, gemini_terms_confirmed=True)
    client = SimpleNamespace(models=SimpleNamespace(generate_content=generate))
    return GeminiAssistant(config, client), calls


def test_multi_topic_question_reaches_gemini_with_app_guide():
    ai, calls = assistant(
        "An extension filing alone does not establish bond compliance.",
        ["visa-bonds", "extensions-changes"],
    )
    answer = ai.answer("Can I extend my B-2 stay without losing my visa bond?", TODAY)
    assert answer.mode == "Gemini · public sources"
    assert calls[0]["public_question"] == "can i extend my b2 stay without losing my visa bond"
    assert len(calls[0]["public_facts"]) >= 19
    assert "Admit Until Date" in calls[0]["application_guide"]


def test_unknown_question_is_not_replaced_with_policy_title():
    ai, calls = assistant("Irrelevant answer", ["visitor-requirements"])
    answer = ai.answer("visa unknownword", TODAY)
    assert "clarification" in answer.mode
    assert not calls


def test_unrelated_citation_rejected():
    ai, _ = assistant("Visa validity differs from admission.", ["visa-validity"])
    answer = ai.answer("visitor visa requirements", TODAY)
    assert "AI unavailable" in answer.mode and "DS-160" in answer.text


def test_private_clause_never_sent(admission):
    ai, calls = assistant(
        "Review extraordinary circumstances with USCIS promptly.", ["emergency-extension"]
    )
    answer = conversation_answer(
        "My flight got cancelled; my email is visitor@example.com", admission, NOW, ai
    )
    assert answer.mode == "Gemini · public sources"
    assert answer.text.startswith("Contact your airline now")
    assert "I have not searched live flights" in answer.text
    assert "visitor@example.com" not in json.dumps(calls)
    assert admission.admit_until.isoformat() not in json.dumps(calls)


def test_classification_appended_locally(admission):
    ai, calls = assistant("Prepare the DS-160 and required documents.", ["visitor-requirements"])
    a = conversation_answer("visitor visa requirements", admission, NOW, ai)
    b = conversation_answer(
        "visitor visa requirements", admission.model_copy(update={"classification": "B-1"}), NOW, ai
    )
    assert "recorded B-2" in a.text and "recorded B-1" in b.text
    assert calls[0] == calls[1]


def test_date_setup_does_not_need_gemini():
    ai, calls = assistant("Wrong answer", ["visitor-requirements"])
    answer = ai.answer("where to find the dates to put in the app", TODAY)
    assert "Admit Until Date" in answer.text
    assert not calls
