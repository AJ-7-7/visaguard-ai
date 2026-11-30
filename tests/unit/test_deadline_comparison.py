from datetime import UTC, datetime

import pytest

from visaguard.assistant_routing import conversation_answer


class NoAI:
    def answer(self, *args, **kwargs):
        raise AssertionError("Date comparison should be answered locally.")


@pytest.mark.parametrize(
    "question",
    [
        "Is my deadline my expiration date?",
        "Is my deadline the same as my visa expiration date?",
        "Is my visa expiry my departure deadline?",
        "Does my authorized stay end when my visa expires?",
        "Should I use my visa expiration as my deadline?",
        "Is my expiration date the date I must leave?",
    ],
)
def test_deadline_comparison_without_saved_stay(question):
    answer = conversation_answer(
        question,
        None,
        datetime(2026, 11, 30, tzinfo=UTC),
        NoAI(),
    )

    assert "Admit Until Date" in answer.text
    assert "https://i94.cbp.dhs.gov/" in answer.text
    assert answer.sources
    assert "needs to be confirmed" not in answer.text
