"""Static public documentation for the VisaGuard user interface."""

import re

from visaguard.knowledge import (
    PUBLIC_TYPOS,
    Answer,
    load_sources,
    review_label,
    unauthorized_request,
)

APP_FACTS = (
    "VisaGuard is a B-1/B-2 fixed-date educational tracker. My stay: enter the actual "
    "Class of Admission, arrival date and Admit Until Date from the latest applicable official "
    "record, select the time zone, confirm the dates and save. Retrieve the I-94 directly from "
    "CBP, never submit identifiers to chat. Visa expiration is not the admission deadline. "
    "D/S, conflicting records, other classes and pending applications need individual review. "
    "Overview displays remaining calendar days, the recorded deadline and a separate planning "
    "buffer. My requirements displays reviewed official policy sources. Reminders provides "
    "schedule previews and calendar export; import the calendar into a calendar application. "
    "Public live email is restricted to an authorized test inbox with consent and verification; "
    "delivery is not assured. Background email and SMS are not active. Privacy in the sidebar "
    "provides data deletion. Clear conversation removes chat history. Departure self-reporting "
    "stops tracking; it does not notify CBP. No government database or case verification access. "
    "Use non-sensitive fictional data for public academic testing."
)


def app_help(question, today):
    """Answer high-confidence product setup questions locally, independent of Gemini."""
    if refusal := unauthorized_request(question):
        return refusal
    text = " ".join(re.findall(r"[a-z0-9]+", question.lower()))
    words = {PUBLIC_TYPOS.get(word, word) for word in text.split()}
    lookup = bool(
        words & {"where", "find", "locate", "retrieve", "get", "enter", "input", "put", "fill"}
    )
    navigation = lookup or bool(
        words & {"how", "what", "edit", "change", "update", "save", "use", "export", "download"}
    )
    date_terms = (
        bool(words & {"date", "dates", "deadline", "arrival", "i94", "expiry", "expiration"})
        or "i 94" in text
    )
    app = bool(words & {"app", "visaguard", "tracker", "calculator", "dashboard"}) or (
        "my stay" in text and bool(words & {"open", "enter", "edit", "save", "update", "click"})
    )
    policy = bool(
        words
        & {
            "extension",
            "extend",
            "pending",
            "denied",
            "overstay",
            "bond",
            "refund",
            "flight",
            "medical",
        }
    )
    edit_dates = navigation and date_terms and bool(words & {"edit", "change", "update", "save"})
    date_lookup = lookup and (date_terms or (app and words & {"information", "details", "fields"}))
    # Location/setup help is distinct from calculating an individual's deadline.
    if (date_lookup or edit_dates) and not policy:
        inventory = {source["id"]: source for source in load_sources()}
        ids = ["i94-record", "visa-validity"]
        intro = (
            "Use your latest applicable official admission record, not the visa expiration date. "
        )
        if "visa" in words and words & {
            "expiration",
            "expiry",
            "issued",
            "issuance",
            "dates",
            "date",
        }:
            intro = (
                "Visa issuance and expiration dates appear on the visa foil in your passport. "
                "They are not the dates used to calculate your authorized stay. " + intro
            )
        if words & {"missing", "wrong", "incorrect", "error", "errors"} or "can t find" in text:
            ids.append("i94-missing")
            intro += (
                "If the record is missing or incorrect, follow the official CBP help instructions "
                "and request correction if needed; do not guess a date. "
            )
        sources = tuple(
            inventory[key] for key in ids if inventory[key]["reviewed_on"] <= today.isoformat()
        )
        answer = intro + (
            "Open the [official CBP I-94 website](https://i94.cbp.dhs.gov/) and choose "
            "Get Most Recent I-94. Complete the identity checks only on the government site. "
            "Then open My stay in VisaGuard and enter:\n\n"
            "1. Admission type: Class of Admission (B-1 or B-2).\n"
            "2. Arrival date: Most Recent Date of Entry on your record.\n"
            "3. Recorded deadline: Admit Until Date, not visa expiration.\n"
            "4. Time zone: your relevant local time zone.\n\n"
            "Confirm the information and select Save my stay. The countdown is based on the "
            "accuracy of your entries. If the record is missing, incorrect, D/S, conflicting, "
            "or an extension is pending, obtain official review before tracking. "
            "Do not enter sensitive identifiers into chat."
        )
        if any("STALE" in review_label(source, today) for source in sources):
            answer += " The reviewed source snapshot needs updating; verify the official site."
        return Answer(answer, sources, "VisaGuard assistant · application guidance")
    if not navigation or policy:
        return None
    sections = []
    if words & {
        "reminder",
        "reminders",
        "calendar",
        "calendars",
        "email",
        "emails",
        "verification",
        "code",
        "notification",
        "notifications",
    }:
        sections.append(
            "Open Reminders after saving My stay. Choose frequency, time and time zone, "
            "review the schedule, then download the calendar file (.ics) and import it into "
            "your calendar. Public email testing is limited to the authorized inbox and "
            "requires consent and verification. Delivery may fail; check spam and the app's "
            "delivery status, and contact the app owner if necessary. Background email and "
            "SMS are not active."
        )
    if words & {"privacy", "delete", "clear", "remove"} and (
        app
        or words & {"data", "information", "conversation", "chat", "history", "tracking", "privacy"}
    ):
        sections.append(
            "Open Privacy in the sidebar to delete tracking information. Clear conversation "
            "in AI Assistant removes the current chat. Previously delivered emails and downloaded "
            "calendars must be deleted separately. Reporting departure stops tracking; "
            "it does not notify CBP."
        )
    if app and not sections:
        sections.append(
            "Start with My stay to enter and confirm the applicable official admission details. "
            "Overview displays your countdown and planning buffer. My requirements links to "
            "official "
            "guidance. AI Assistant explains public immigration policies. Reminders offers "
            "schedule "
            "previews and calendar exports. Open Privacy in the sidebar to clear tracking "
            "information."
        )
    if sections:
        return Answer("\n\n".join(sections), (), "VisaGuard assistant · application guidance")
    return None
