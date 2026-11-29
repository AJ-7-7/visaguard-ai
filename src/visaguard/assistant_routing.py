"""Route private calculations locally and public policy questions to Gemini."""

import re
from difflib import get_close_matches

from visaguard.deadlines import calculate
from visaguard.knowledge import (
    Answer,
    application_help,
    load_sources,
    safe_public_question,
    travel_intent,
    unauthorized_request,
)

MAX_QUESTION_CHARS = 1000


def with_local_classification(answer, admission):
    """Add relevant admission class information without sharing private data."""

    if (
        admission is None
        or admission.tracking_problem()
        or not {
            "visitor-requirements",
            "visitor-activities",
        } & {
            source["id"]
            for source in answer.sources
        }
    ):
        return answer

    guidance = {
        "B-1": (
            "Your recorded B-1 class covers specified "
            "business activities, such as meetings or "
            "contract negotiations."
        ),
        "B-2": (
            "Your recorded B-2 class covers activities "
            "such as tourism and family visits."
        ),
    }.get(admission.classification)

    if not guidance:
        return answer

    source = next(
        (
            item
            for item in load_sources()
            if item["id"] == "visitor-activities"
        ),
        None,
    )

    sources = answer.sources

    if source is not None and source not in sources:
        sources = (*sources, source)

    return Answer(
        answer.text + "\n\n" + guidance,
        sources,
        answer.mode,
    )


def asks_recorded_deadline(question: str) -> bool:
    """Recognize requests for the user's recorded deadline or countdown."""

    words = re.findall(
        r"[a-z]+",
        question.lower(),
    )

    vocabulary = (
        "when should must do i leave depart return "
        "my recorded deadline how many days "
        "have are left is the"
    ).split()

    words = [
        (
            get_close_matches(
                word,
                vocabulary,
                n=1,
                cutoff=0.7,
            )
            or [word]
        )[0]
        if len(word) >= 4 and word not in vocabulary
        else word
