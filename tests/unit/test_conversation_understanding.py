from datetime import UTC, datetime

import pytest

from visaguard.assistant_routing import conversation_answer
from visaguard.knowledge import Answer, load_sources, safe_public_question

NOW = datetime(2026, 11, 30, tzinfo=UTC)


class RecordingAI:
    def __init__(self):
        self.questions = []

    def answer(self, question, *args):
        self.questions.append(question)
        return Answer("Public guidance", ())


@pytest.mark.parametrize(
    "question",
    [
        "how to know if im eligible for extension?",
        "How do I know if I am eligible for an extension?",
        "How can I determine whether I qualify for an extension?",
        "What criteria do I need to meet for an extension?",
        "Can I request an extension of my stay?",
        "How do I know if I qualify?",
    ],
)
def test_conversational_vocabulary(question):
    assert safe_public_question(question) is not None


@pytest.mark.parametrize(
    "question",
    [
        "How to know if im eligible?",
        "Am I eligible?",
        "Can I apply?",
        "Do I qualify?",
        "What are the requirements?",
    ],
)
def test_ambiguous_questions_request_clarification(question):
    ai = RecordingAI()
    answer = conversation_answer(question, None, NOW, ai)

    assert "clarify" in answer.text.lower()
    assert not ai.questions


def test_extension_followup_uses_context():
    ai = RecordingAI()

    source = next(s for s in load_sources() if s["id"] == "extensions-changes")

    history = [
        {
            "question": "How do I extend my stay?",
            "answer": Answer("Extension information", (source,)),
        }
    ]

    conversation_answer(
        "How do I know if I am eligible?",
        None,
        NOW,
        ai,
        history,
    )

    assert ai.questions
    assert "extend my stay" in ai.questions[0]
    assert "eligible" in ai.questions[0]


@pytest.mark.parametrize(
    "question",
    [
        "My email is visitor@example.com",
        "My passport number is 123456789",
        "My name is John Smith",
    ],
)
def test_private_information_remains_blocked(question):
    assert safe_public_question(question) is None
