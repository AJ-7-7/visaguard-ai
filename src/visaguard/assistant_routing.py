"""Route private calculations locally and public policy questions to Gemini."""

import re
from difflib import get_close_matches

from visaguard.app_guidance import app_help
from visaguard.deadlines import calculate
from visaguard.knowledge import (
    Answer,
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
        }
        & {source["id"] for source in answer.sources}
    ):
        return answer

    guidance = {
        "B-1": (
            "Your recorded B-1 class covers specified "
            "business activities, such as meetings or "
            "contract negotiations."
        ),
        "B-2": ("Your recorded B-2 class covers activities such as tourism and family visits."),
    }.get(admission.classification)

    if not guidance:
        return answer

    source = next(
        (item for item in load_sources() if item["id"] == "visitor-activities"),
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
        for word in words
    ]

    normalized = " ".join(words)

    raw = " ".join(re.findall(r"[a-z0-9]+", question.lower()))

    if re.search(
        r"\b(?:extension|extend|renew|apply|application|"
        r"denied|overstay|overstaying|change|modify|"
        r"submitted|filing|filed|pending|responded|"
        r"stolen|lost|passport|hospitalized|"
        r"cancelled|canceled|bond|refund|"
        r"eligible|eligibility|qualify|forfeited)\b",
        raw,
    ):
        return False

    patterns = (
        r"^(?:please )?(?:what is|when is|tell me|show me) "
        r"my (?:recorded |departure |admission )?deadline$",
        r"^my (?:recorded |departure |admission )?deadline$",
        r"\bwhen(?: \w+){0,4} i (?:leave|depart|return|exit)\b",
        r"\bhow many days (?:do i have|are left|remain)\b",
        r"\bwhat (?:date|day)\b.*\b(?:leave|depart|exit|return|be out)\b",
        r"\bwhen\b.*\bi\b.*\bbe out\b",
        r"\bwhen\b.*\bmy\b.*\b(?:stay|admission|i 94|i94)\b.*\b(?:end|expire|finish)\b",
        r"\bmy\b.*\b(?:last|final)\b.*\b(?:day|date)\b",
        r"\bmy\b.*\b(?:departure|admit until|admission end)\b.*\bdate\b",
        r"\bhow (?:much|long)\b.*\b(?:left|remaining)\b",
    )

    return any(
        re.search(pattern, raw, re.I) or re.search(pattern, normalized, re.I)
        for pattern in patterns
    )


def conversation_answer(
    question,
    admission,
    now,
    ai,
    history=(),
    language="en",
    more=False,
):
    """Protect private information while preserving the user's policy question."""

    if not isinstance(question, str) or len(question) > MAX_QUESTION_CHARS:
        return Answer(
            "Please ask a shorter question (1000 characters or fewer).",
            (),
        )

    question = question.strip()

    if not question:
        return Answer(
            "Please enter a question about visitor guidance.",
            (),
            "VisaGuard assistant",
        )

    refusal = unauthorized_request(question)

    if refusal:
        return refusal

    text = " ".join(
        re.findall(
            r"[a-z]+",
            question.lower(),
        )
    )

    if text in {
        "hello",
        "hi",
        "hey",
        "good morning",
        "good afternoon",
        "good evening",
    }:
        return Answer(
            (
                "Hello! I can help you understand visitor "
                "immigration guidance, check your recorded "
                "deadline and plan reminders. "
                "What would you like to know?"
            ),
            (),
            "VisaGuard assistant",
        )

    if text in {
        "thanks",
        "thank you",
        "thank you very much",
        "ok",
        "okay",
    }:
        return Answer(
            "You're welcome. Let me know if you have another question.",
            (),
            "VisaGuard assistant",
        )

    if re.fullmatch(
        r"what can you (?:do|help me with)|"
        r"how can you help(?: me)?",
        text,
    ):
        return Answer(
            (
                "I can explain public visitor immigration "
                "guidance, authorized stays, extensions, "
                "visitor activities, departure requirements "
                "and other supported policies. "
                "I can also show your recorded deadline "
                "and help you find reminder settings."
            ),
            (),
            "VisaGuard assistant",
        )

    if text in {
        "tell me more",
        "explain more",
        "go on",
        "why",
        "what does that mean",
    }:
        previous = history[-1].get("answer") if history else None

        if previous and previous.mode == "Your recorded stay · calculated locally":
            answer = recorded_deadline_answer(
                admission,
                now,
            )

            return Answer(
                answer.text
                + (
                    " Update the confirmed date in My stay "
                    "only when your applicable official "
                    "record changes. A planning buffer "
                    "does not change the recorded deadline."
                ),
                (),
                answer.mode,
            )

        if previous and previous.sources:
            public_titles = " ".join(source["title"] for source in previous.sources)

            answer = ai.answer(
                "Explain " + public_titles,
                now.date(),
                language,
                True,
            )

            return with_local_classification(
                answer,
                admission,
            )

        return Answer(
            ("Which part would you like me to explain in more detail?"),
            (),
            "VisaGuard assistant",
        )

    # Resolve short conversational follow-ups using reviewed public topics.
    followup_words = set(text.split())

    question_words = {
        "eligible",
        "eligibility",
        "qualify",
        "qualified",
        "apply",
        "requirements",
        "criteria",
        "documents",
        "cost",
        "fees",
        "allowed",
        "permitted",
    }

    topic_words = {
        "visa",
        "extension",
        "extend",
        "stay",
        "bond",
        "refund",
        "work",
        "study",
        "departure",
        "admission",
        "renewal",
        "renew",
        "status",
        "i94",
        "flight",
        "reminder",
        "reminders",
        "calendar",
        "email",
    }

    if (
        len(text.split()) <= 12
        and followup_words & question_words
        and not followup_words & topic_words
        and safe_public_question(question)
    ):
        for turn in reversed(history[-6:]):
            previous = turn.get("answer")
            previous_question = safe_public_question(turn.get("question", ""))

            if not previous or not previous.sources or not previous_question:
                continue

            if not set(previous_question.split()) & topic_words:
                continue

            return ai.answer(
                previous_question + "; " + safe_public_question(question),
                now.date(),
                language,
                more,
            )

        return Answer(
            "Could you clarify what you are asking about? "
            "For example, a visitor visa, an extension of stay, "
            "visa bond requirements, work or study restrictions?",
            (),
            "VisaGuard assistant · clarification needed",
        )

    if guidance := app_help(question, now.date()):
        return guidance

    intent = travel_intent(question)

    # Preserve practical emergency guidance without replacing
    # the user's question with a generic policy question.

    if intent in {"flights", "medical"}:
        answer = ai.answer(
            question,
            now.date(),
            language,
            more,
        )

        if answer.mode == "Request declined":
            return answer

        if not answer.sources:
            source = next(s for s in load_sources() if s["id"] == "emergency-extension")
            answer = Answer(
                source["summary"],
                (source,),
                "Public source summary",
            )

        if intent == "flights":
            immediate = (
                "Contact your airline now about the earliest suitable "
                "alternative and compare options on [Google Flights]"
                "(https://www.google.com/travel/flights). "
                "I have not searched live flights or prices. Keep dated cancellation and "
                "rebooking records. If timely departure may "
                "not be possible, promptly contact USCIS "
                "or qualified immigration assistance."
            )

        else:
            immediate = (
                "Get urgent medical care first if needed. Keep relevant medical evidence "
                "privately. If illness may prevent timely "
                "departure, promptly contact USCIS or "
                "qualified immigration assistance."
            )

        output = immediate

        if answer.text:
            output += "\n\nOfficial guidance: " + answer.text

        emergency = next(s for s in load_sources() if s["id"] == "emergency-extension")
        output += " " + emergency["limitations"]

        if admission is not None and not admission.tracking_problem():
            deadline = recorded_deadline_answer(
                admission,
                now,
            )

            output += "\n\n" + deadline.text

        return Answer(
            output,
            answer.sources,
            answer.mode,
        )

    # Explain visa expiration separately from personal deadline calculations.
    date_words = set(text.split())

    if (
        date_words & {"expiration", "expiry", "expires", "expire"}
        and date_words & {"deadline", "stay", "departure", "leave", "admission"}
        and not date_words & {"extension", "extend", "renew", "pending"}
    ):
        sources = tuple(
            source for source in load_sources() if source["id"] in {"visa-validity", "i94-record"}
        )

        return Answer(
            "Your visa expiration date is not necessarily your departure "
            "deadline. Your authorized stay is based on your latest "
            "applicable official admission record.\n\n"
            "Visit the [official CBP I-94 website](https://i94.cbp.dhs.gov/) "
            "and select Get Most Recent I-94. Look for the Admit Until Date "
            "and enter it under My stay in VisaGuard AI. "
            "Do not use your visa expiration date as your stay deadline.",
            sources,
            "VisaGuard assistant · application guidance",
        )
    # Private countdown questions remain deterministic.

    if asks_recorded_deadline(question):
        return recorded_deadline_answer(
            admission,
            now,
        )

    # Application navigation is handled locally.

    if re.search(
        r"\b(?:where|how)\b.*"
        r"\b(?:reminder|calendar|email|edit|delete)\b",
        text,
    ):
        return Answer(
            (
                "Use Reminders for email setup and "
                "calendar alerts, My stay to edit dates, "
                "or Privacy to delete your information."
            ),
            (),
            "VisaGuard assistant",
        )

    # All ordinary policy questions use the same AI path.
    # No category receives a predetermined answer.
    # GeminiAssistant applies the existing outbound privacy filter.

    # Contextual follow-ups may reuse the previous privacy-approved public question only.
    # Never forward stored raw turns or recorded dates.
    followup = re.match(r"^(?:what about|and|but|what if|how about|does that|can that)\b", text)
    if followup and history:
        previous = history[-1]
        old_answer = previous.get("answer")
        old_question = safe_public_question(previous.get("question", ""))
        current = safe_public_question(question)
        if old_answer and old_answer.sources and old_question and current:
            question = old_question + "; " + current
    answer = ai.answer(question, now.date(), language, more)
    if intent == "documents" and answer.mode != "Request declined":
        answer = Answer(
            "Keep boarding passes, ticket receipts and relevant departure evidence privately. "
            "Do not upload sensitive documents.\n\n" + answer.text,
            answer.sources,
            answer.mode,
        )
    return with_local_classification(answer, admission)


def recorded_deadline_answer(admission, now) -> Answer:
    """Calculate the user's recorded deadline locally."""

    mode = "Your recorded stay · calculated locally"

    if admission is None or admission.tracking_problem():
        return Answer(
            (
                "Your recorded deadline needs to be "
                "confirmed. Review My stay and your "
                "official record first."
            ),
            (),
            mode,
        )

    result = calculate(
        admission,
        now,
    )

    if result.remaining_days > 0:
        timing = f"{result.remaining_days} calendar days remain."

    elif result.remaining_days == 0:
        timing = "That date is today."

    else:
        timing = (
            "That recorded date has passed. Review your "
            "latest official record and seek qualified "
            "assistance if needed."
        )

    return Answer(
        (
            "Your confirmed recorded admission deadline is "
            f"{result.deadline.strftime('%B %d, %Y')}. "
            f"{timing} Based on your confirmed entries. Verify your official record before "
            "making travel decisions."
        ),
        (),
        mode,
    )
