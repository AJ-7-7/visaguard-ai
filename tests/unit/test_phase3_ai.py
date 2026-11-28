from datetime import UTC, date, datetime
from types import SimpleNamespace

import pytest

from visaguard.ai import GeminiAssistant
from visaguard.assistant_routing import asks_recorded_deadline, recorded_deadline_answer
from visaguard.config import Settings
from visaguard.knowledge import retrieve
from visaguard.models import Admission


@pytest.mark.parametrize(
    "failure",
    [
        TimeoutError("private"),
        RuntimeError("429 quota exhausted private"),
        PermissionError("403 private"),
    ],
)
def test_ai_failure_has_cited_fallback_no_private_provider_details(failure):
    def generate(**kwargs):
        raise failure

    ai = GeminiAssistant(
        Settings(gemini_key="fake", gemini_free_confirmed=True, gemini_terms_confirmed=True),
        SimpleNamespace(models=SimpleNamespace(generate_content=generate)),
    )
    answer = ai.answer("visa expiration", date(2026, 11, 28))
    assert "AI unavailable" in answer.mode and answer.sources
    assert "private" not in answer.text and "429" not in answer.text


def test_recorded_date_answer_is_deterministic_and_never_passes_to_model():
    admission = Admission(
        classification="B-2",
        arrival=date(2026, 11, 1),
        admit_until=date(2026, 12, 28),
        confirmed=True,
    )
    before = admission.model_dump()
    now = datetime(2026, 11, 28, 12, tzinfo=UTC)
    assert asks_recorded_deadline("When should I leave the United States?")
    assert asks_recorded_deadline("How many days do I have?")
    assert not asks_recorded_deadline("Can I work during a visit?")
    answer = recorded_deadline_answer(admission, now)
    assert "December 28, 2026" in answer.text and "30 calendar days" in answer.text
    assert "calculated locally" in answer.mode and admission.model_dump() == before
    assert "needs to be confirmed" in recorded_deadline_answer(None, now).text
    assert "today" in recorded_deadline_answer(admission, now.replace(month=12, day=28)).text
    assert "passed" in recorded_deadline_answer(admission, now.replace(month=12, day=29)).text


@pytest.mark.parametrize("explanation", ["Your deadline is 2027-01-01.", "word " * 91])
def test_generated_deadline_or_overlong_response_falls_back(explanation):
    import json

    sources = retrieve("visa expiration", date(2026, 11, 28)).sources
    response = SimpleNamespace(
        text=json.dumps({"explanation": explanation, "source_ids": [sources[0]["id"]]})
    )
    client = SimpleNamespace(models=SimpleNamespace(generate_content=lambda **kwargs: response))
    answer = GeminiAssistant(
        Settings(gemini_key="fake", gemini_free_confirmed=True, gemini_terms_confirmed=True), client
    ).answer("visa expiration", date(2026, 11, 28))
    assert "AI unavailable" in answer.mode
