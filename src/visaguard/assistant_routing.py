"""Private deadline questions stay with Python; policy questions use public retrieval."""

import re
from difflib import get_close_matches

from visaguard.deadlines import calculate
from visaguard.knowledge import Answer, load_sources, travel_intent


def with_local_classification(answer, admission):
    """Add relevant class guidance locally; never pass an admission object to AI."""
    if (
        admission is None
        or admission.tracking_problem()
        or not {"visitor-requirements", "visitor-activities"} & {s["id"] for s in answer.sources}
    ):
        return answer
    guidance = {
        "B-1": "Your recorded B-1 class covers specified business activities, "
        "such as meetings or contract negotiations.",
        "B-2": "Your recorded B-2 class covers activities such as tourism and family visits.",
    }[admission.classification]
    source = next(s for s in load_sources() if s["id"] == "visitor-activities")
    sources = answer.sources if source in answer.sources else (*answer.sources, source)
    return Answer(answer.text + "\n\n" + guidance, sources, answer.mode)


def asks_recorded_deadline(question: str) -> bool:
    words = re.findall(r"[a-z]+", question.lower())
    vocabulary = (
        "when should must do i leave depart return my recorded deadline how many days"
        " have are left is the"
    ).split()
    words = [
        (get_close_matches(word, vocabulary, n=1, cutoff=0.7) or [word])[0]
        if len(word) >= 4 and word not in vocabulary
        else word
        for word in words
    ]
    question = " ".join(words)
    return bool(
        re.search(
            r"\bmy (?:recorded )?deadline\b|\bwhen(?: \w+){0,3} I (?:leave|depart|return)\b|"
            r"\bhow many days (?:do I have|are left)\b",
            question,
            re.I,
        )
    )


def conversation_answer(question, admission, now, ai, history=(), language="en", more=False):
    """Route locally; contextual requests reuse public topics, never raw prior turns."""
    text = " ".join(re.findall(r"[a-z]+", question.lower()))
    if text in {"hello", "hi", "hey", "good morning", "good afternoon", "good evening"}:
        return Answer(
            (
                "Hello! I can help you check your recorded deadline, plan reminders and "
                "understand visitor guidance. What would you like to know?"
            ),
            (),
            "VisaGuard assistant",
        )
    if text in {"thanks", "thank you", "thank you very much", "ok", "okay"}:
        return Answer(
            "You're welcome. I'm here if you have another question.", (), "VisaGuard assistant"
        )
    if re.fullmatch(r"what can you (?:do|help me with)|how can you help(?: me)?", text):
        return Answer(
            (
                "I can show your confirmed deadline and days remaining, explain public "
                "visitor guidance, and help you find reminder settings. Edit dates in My "
                "stay; manage email and calendar alerts in Reminders."
            ),
            (),
            "VisaGuard assistant",
        )
    intent = travel_intent(question)
    if intent:
        canonical = {
            "flights": "flight cancellation urgent departure extraordinary circumstances extension",
            "medical": "medical emergency extraordinary circumstances late extension",
            "bond": "visa bond departure airport conditions refund",
            "documents": "what documents keep after departure",
        }[intent]
        answer = ai.answer(canonical, now.date(), language, more)
        practical = {
            "flights": (
                "Travel planning: search [Google "
                "Flights](https://www.google.com/travel/flights) and contact airlines directly "
                "about the earliest suitable departure or rebooking. Confirm transit and "
                "airport requirements with the airline. I have not searched live flights or "
                "prices. Keep cancellation notices and boarding passes."
            ),
            "medical": (
                "Get medical care if needed and keep dated medical evidence. Promptly ask USCIS "
                "or a qualified immigration adviser about your options; hospitalization does "
                "not itself change the recorded deadline."
            ),
            "bond": (
                "Check your individual Form I-352 conditions and the current State Department "
                "instructions before booking. Keep your boarding passes and departure evidence. "
                "No bond refund is guaranteed; filing an extension alone does not establish "
                "bond compliance."
            ),
            "documents": (
                "Keep boarding passes, itinerary or ticket receipts and any relevant border "
                "stamps. Retain copies of your admission and bond documents privately; do not "
                "upload them here."
            ),
        }[intent]
        text = practical + "\n\n" + answer.text
        if intent in {"flights", "medical"} and admission and not admission.tracking_problem():
            text += "\n\n" + recorded_deadline_answer(admission, now).text
        return Answer(text, answer.sources, answer.mode)
    if asks_recorded_deadline(question):
        return recorded_deadline_answer(admission, now)
    if text in {"tell me more", "explain more", "go on", "why", "what does that mean"}:
        previous = history[-1]["answer"] if history else None
        if previous and previous.mode == "Your recorded stay · calculated locally":
            answer = recorded_deadline_answer(admission, now)
            return Answer(
                answer.text
                + (
                    " Update the confirmed date in My stay whenever your applicable official "
                    "record changes. A planning buffer does not change that recorded deadline."
                ),
                (),
                answer.mode,
            )
        if previous and previous.sources:
            # Only reviewed source titles cross this boundary, not conversation text.
            answer = ai.answer(
                "Explain " + " ".join(s["title"] for s in previous.sources),
                now.date(),
                language,
                True,
            )
            return with_local_classification(answer, admission)
        return Answer(
            (
                "Which part would you like to explore: your deadline, visitor activities, "
                "extensions or reminders?"
            ),
            (),
            "VisaGuard assistant",
        )
    if re.search(r"\b(?:where|how)\b.*\b(?:reminder|calendar|email|edit|delete)\b", text):
        return Answer(
            (
                "Use Reminders for email setup and calendar alerts, My stay to edit dates, or"
                " Privacy to delete your information."
            ),
            (),
            "VisaGuard assistant",
        )
    return with_local_classification(ai.answer(question, now.date(), language, more), admission)


def recorded_deadline_answer(admission, now) -> Answer:
    mode = "Your recorded stay · calculated locally"
    if admission is None or admission.tracking_problem():
        return Answer(
            "Your recorded deadline needs to be confirmed. "
            "Review My stay and your official record first.",
            (),
            mode,
        )
    result = calculate(admission, now)
    timing = (
        f"{result.remaining_days} calendar days remain."
        if result.remaining_days > 0
        else "That date is today."
        if result.remaining_days == 0
        else "That recorded date has passed. Review your latest official record "
        "and seek qualified assistance if needed."
    )
    return Answer(
        f"Your confirmed recorded admission deadline is {result.deadline.strftime('%B %d, %Y')}. "
        f"{timing} Verify your official record before making travel decisions.",
        (),
        mode,
    )
