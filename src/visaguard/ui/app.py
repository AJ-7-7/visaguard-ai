"""Five-section consumer experience over the existing deterministic/private core."""

from datetime import UTC, datetime, time
from pathlib import Path
from zoneinfo import ZoneInfo, available_timezones

import streamlit as st

from visaguard.ai import GeminiAssistant, configuration_blocker
from visaguard.assistant_routing import (
    MAX_QUESTION_CHARS,
    conversation_answer,
    recorded_deadline_answer,
)
from visaguard.calendar import calendar_export
from visaguard.config import settings
from visaguard.deadlines import calculate
from visaguard.demo_email import DemoEmailManager, DemoEmailSession
from visaguard.developer_test import DiagnosticSession
from visaguard.i18n import languages, locale, translate
from visaguard.knowledge import load_sources, review_label
from visaguard.models import Admission, CaseIssue
from visaguard.notifications import SAMPLES, management_code, parse_management_code
from visaguard.phone import calling_regions, normalize_email, parse_phone
from visaguard.providers import SendGate, delivery_message
from visaguard.runtime import build_service
from visaguard.scheduling import SchedulePreferences, plan, reminder_text
from visaguard.session import PrivateSession
from visaguard.ui.components import cards, escaped, heading, steps

ROOT = Path(__file__).resolve().parents[3]
PAGES = ["overview", "my_stay", "my_requirements", "ai_assistant", "reminders"]


def tr(key):
    return translate(key, st.session_state.get("language", "en"))


def go(page):
    session = st.session_state.get("private")
    if page != "reminders" and (session is None or not session.data.get("email_diagnostic")):
        for key in ("contact_email", "consent_email", "otp_email"):
            st.session_state.pop(key, None)
    st.session_state["next_navigation"] = page
    st.session_state.pop("secondary", None)


@st.cache_resource(show_spinner=False)
def configured_services(config):
    live = config.scheduled_ready
    return build_service(config, persistent=live, live=live), GeminiAssistant(config)


def services():
    return configured_services(settings())


services.clear = configured_services.clear


@st.cache_resource(show_spinner=False)
def demo_email_manager(config):
    return DemoEmailManager(config)


def binding(session):
    return session.reminder_binding[1] if session.reminder_binding else None


def tracking(session, now):
    if session.reminder_binding:
        service, owner = session.reminder_binding
        try:
            return service.read(*owner, now)
        except PermissionError:
            session.reminder_binding = None
    return None


def reset_session(message):
    session = st.session_state.get("private")
    if session:
        result = session.close()
        if not result.complete:
            st.error(result.message)
            return
    for key in list(st.session_state):
        del st.session_state[key]
    st.session_state["notice"] = message
    st.rerun()


def request_deletion(departure=False):
    st.session_state["delete_requested"] = departure


@st.dialog("End tracking and delete your data", dismissible=False)
def deletion_dialog(departure=False):
    st.write(
        "Your saved stay, reminder contacts and pending reminders will be deleted. This cannot be undone."
    )
    if departure:
        st.caption("Departure is self-reported. This does not notify CBP.")
    st.caption("Previously sent messages and downloaded calendars must be deleted separately.")
    if st.button(tr("confirm_delete"), type="primary", width="stretch"):
        reset_session("Deletion verified. Your application records and pending reminders are gone.")
    if st.button(tr("cancel"), width="stretch"):
        st.session_state.pop("delete_requested", None)
        st.rerun()


def sidebar(session):
    with st.sidebar:
        st.image(str(ROOT / "assets/branding/logo-dark.svg"), width=210)
        st.caption("KNOW YOUR STAY. PROTECT YOUR FUTURE.")
        st.radio(
            "Navigation",
            PAGES,
            format_func=tr,
            key="navigation",
            label_visibility="collapsed",
            on_change=lambda: st.session_state.pop("secondary", None),
        )
        st.divider()
        with st.expander(tr("settings"), key="settings_panel", on_change="rerun"):
            codes = [item["code"] for item in languages()]
            st.selectbox(
                tr("language"),
                codes,
                index=codes.index("en"),
                key="language",
                format_func=lambda code: locale(code)["native_name"],
            )
            if st.session_state.get("language", "en") != "en":
                st.caption(
                    "Interface translation is a draft. Longer guidance and safety messages use English pending review."
                )
            if st.button(tr("return_tracking"), width="stretch"):
                st.session_state["secondary"] = "return"
                st.rerun()
            if st.button("About VisaGuard", width="stretch"):
                st.session_state["secondary"] = "about"
                st.rerun()
        if st.button(tr("privacy"), width="stretch"):
            st.session_state["secondary"] = "privacy"
            st.rerun()
        st.caption("No account needed")


def welcome(session, now):
    my_stay(session, now)


def overview(session, now):
    admission = session.data.get("admission")
    if admission is None:
        welcome(session, now)
        return
    heading(tr("overview"), "Your stay at a glance.")
    if problem := admission.tracking_problem():
        st.info(problem)
        st.button(tr("review_stay"), on_click=go, args=("my_stay",))
        return
    result = calculate(admission, now, session.data.get("buffer", 3))
    tone = (
        "urgent"
        if result.remaining_days <= 3
        else "approaching"
        if result.remaining_days <= 14
        else ""
    )
    label = tr("days_past") if result.remaining_days < 0 else tr("days_remaining")
    st.markdown(
        f'<div class="countdown {tone}"><div><span class="pill">{escaped(result.status)}</span>'
        f'<div class="count-number">{abs(result.remaining_days)}<span>{escaped(label)}</span></div>'
        f'</div><div class="count-date"><span>{escaped(tr("recorded_date"))}</span>'
        f"<strong>{result.deadline:%B %d, %Y}</strong><small>Confirmed by you · "
        "verify against your official record</small></div></div>",
        unsafe_allow_html=True,
    )
    today = now.astimezone(ZoneInfo(admission.timezone)).date()
    st.progress(1 - result.elapsed_fraction, text="Remaining share of your recorded stay")
    st.caption(
        f"Total authorized stay (from your record): {(admission.admit_until - admission.arrival).days} days · Elapsed days since arrival: {max(0, (today - admission.arrival).days)}"
    )
    payload = tracking(session, now)
    jobs = (
        [
            j
            for c in payload["channels"].values()
            for j in c["jobs"]
            if j["status"] in {"pending", "retry"}
        ]
        if payload
        else []
    )
    next_due = datetime.fromisoformat(min(j["due"] for j in jobs)) if jobs else None
    preview = not payload and "reminder_preferences" in session.data
    if preview and not session.data.get("reminders_paused", False):
        jobs = plan(admission, now, session.data["reminder_preferences"])
        next_due = datetime.fromisoformat(jobs[0]["due"]) if jobs else None
    cards(
        [
            (
                tr("admission_type"),
                admission.classification,
                f"Arrival: {admission.arrival:%b %d, %Y}",
            ),
            (
                tr("bond"),
                f"${session.data['bond']:,.0f}" if session.data.get("bond") else "None reported",
                "Check any individual bond conditions.",
            ),
            (
                tr("next_reminder"),
                next_due.astimezone(ZoneInfo(admission.timezone)).strftime("%b %d, %H:%M")
                if next_due
                else tr("not_scheduled"),
                "Calendar preview · email not scheduled"
                if preview
                else "Paused"
                if payload and payload["state"] == "paused"
                else "Choose email or export calendar reminders.",
            ),
        ]
    )
    if result.remaining_days <= 0:
        st.warning(
            "The recorded date has been reached or passed. Verify your official information and seek qualified help if needed."
        )
    st.markdown(f"**{tr('planning_date')}: {result.planning_date:%B %d, %Y}**")
    st.caption(
        f"A {session.data.get('buffer', 3)}-day buffer for your plans. Your recorded deadline stays the same."
    )
    cols = st.columns(3)
    for col, label_key, target in zip(
        cols,
        ["edit_stay", "view_requirements", "ask_question"],
        ["my_stay", "my_requirements", "ai_assistant"],
        strict=True,
    ):
        col.button(tr(label_key), on_click=go, args=(target,), width="stretch")
    st.button(tr("left_us"), on_click=request_deletion, args=(True,), key="depart")


def clear_confirmation():
    st.session_state["date_confirmation"] = False


def my_stay(session, now):
    admission = session.data.get("admission")
    heading(tr("my_stay"), "Enter the dates on your official admission record.")
    st.link_button("Get your official I-94", "https://i94.cbp.dhs.gov/")
    st.caption(
        "No account or document upload needed. Use your I-94 admit-until date, not your visa expiration date."
    )
    a, b = st.columns(2)
    classes = ["B-1", "B-2", "F-1", "Other"]
    classification = a.selectbox(
        tr("admission_type"),
        classes,
        index=classes.index(admission.classification)
        if admission and admission.classification in classes
        else None,
        key="class_input",
        on_change=clear_confirmation,
    )
    arrival = b.date_input(
        tr("arrival"),
        value=admission.arrival if admission else None,
        key="arrival_input",
        on_change=clear_confirmation,
    )
    deadline = a.date_input(
        tr("recorded_date"),
        value=admission.admit_until if admission else None,
        key="deadline_input",
        on_change=clear_confirmation,
        help="The official I-94 admit-until date.",
    )
    zones = sorted(available_timezones())
    zone = b.selectbox(
        tr("timezone"),
        zones,
        index=zones.index(admission.timezone if admission else "America/New_York"),
        key="stay_zone",
        on_change=clear_confirmation,
    )
    issue = st.selectbox(
        "Does your record need further review?",
        list(CaseIssue),
        index=list(CaseIssue).index(admission.issue if admission else CaseIssue.NONE),
        format_func=lambda v: (
            "No — I have a specific confirmed date" if v == CaseIssue.NONE else v.value
        ),
        key="stay_issue",
        on_change=clear_confirmation,
    )
    with st.expander(tr("advanced")):
        buffer = st.slider("Planning buffer (days)", 0, 30, session.data.get("buffer", 3))
        bond = st.number_input(
            tr("bond"), min_value=0, max_value=1000000, value=session.data.get("bond", 0), step=1000
        )
    if admission and (arrival, deadline, classification, zone, issue) != (
        admission.arrival,
        admission.admit_until,
        admission.classification,
        admission.timezone,
        admission.issue,
    ):
        st.warning("Unsaved changes. Confirm the recorded date, then save your stay.")
    confirmed = st.checkbox(tr("confirm_date"), key="date_confirmation")
    if st.button(
        tr("save_stay"),
        type="primary",
        disabled=not (confirmed and arrival and deadline and classification),
    ):
        try:
            updated = Admission(
                classification=classification,
                arrival=arrival,
                admit_until=deadline,
                timezone=zone,
                confirmed=True,
                issue=issue,
                synthetic=settings().classroom_demo or settings().public_mode,
            )
            if problem := updated.tracking_problem():
                raise ValueError(problem)
            payload = tracking(session, now)
            if payload:
                service, owner = session.reminder_binding
                service.update(*owner, updated, SchedulePreferences(**payload["preferences"]), now)
            session.data.update(admission=updated, buffer=buffer, bond=bond)
            if admission is None and not settings().classroom_demo:
                session.data["setup_pending"] = True
            go("reminders" if session.data.get("setup_pending") else "overview")
            st.session_state["notice"] = "Your confirmed stay has been saved."
            st.rerun()
        except ValueError:
            st.error(
                "Check that arrival is on or before the deadline and that your B-1 or B-2 record has a specific date. D/S, conflicting records and pending applications need official review."
            )


def requirements(session, now):
    heading(tr("my_requirements"), "Start with these essentials, then check the official source.")
    sources = load_sources()
    cards(
        [
            (
                "Your record",
                "Check the admit-until date",
                "Visa validity and an authorized stay are different.",
            ),
            (
                "Your activities",
                "Know the limits",
                "Visitor admission has restrictions on work and study.",
            ),
            (
                "Your plans",
                "Prepare to depart",
                "Review your travel plans and any individual bond conditions.",
            ),
        ]
    )
    for source in sources:
        with st.expander(source["title"]):
            st.write(source["summary"])
            st.link_button(source["agency"] + " · Official source", source["url"])
            st.caption(f"{review_label(source, now.date())} · reviewed {source['reviewed_on']}")
            st.caption(source["limitations"])


def assistant(session, now):
    heading(tr("ai_assistant"), "A little help understanding public visitor guidance.")
    st.caption(
        "Ask a general question. Keep names, contact details and personal records out of the chat."
    )
    if blocker := configuration_blocker(settings()):
        st.caption(f"Public source summaries are active: {blocker}.")
    topics = {
        "My deadline": "When should I leave the United States?",
        "Visa and I-94": "visa expiration admission deadline",
        "Work and study": "visitor work study",
        "Extensions": "extension pending",
        "Bond conditions": "bond conditions",
        "Departure records": "verify departure information",
    }
    selected = None
    for index, (label, question) in enumerate(topics.items()):
        if index % 3 == 0:
            cols = st.columns(3)
        if cols[index % 3].button(label, width="stretch"):
            selected = question
    more = st.toggle(tr("more_details"))
    question = st.chat_input("Ask about public visitor guidance", max_chars=MAX_QUESTION_CHARS)
    if question and len(question) > MAX_QUESTION_CHARS:
        st.warning("Please keep your question to 1000 characters or fewer.")
        question = None  # Never retain the rejected text in conversation history.
    if question or selected:
        _, ai = services()
        with st.spinner("Preparing your answer…"):
            answer = conversation_answer(
                question or selected,
                session.data.get("admission"),
                now,
                ai,
                session.data.get("conversation", []),
                st.session_state.get("language", "en"),
                more,
            )
        session.data.setdefault("conversation", []).append(
            {"question": question or selected, "answer": answer}
        )
        session.data["conversation"] = session.data["conversation"][-20:]
    history = session.data.get("conversation", [])
    if history and st.button("Clear conversation"):
        session.data.pop("conversation", None)
        session.data.pop("answer", None)
        st.rerun()
    if not history:
        st.write("Ask about visitor guidance or your recorded deadline.")
    for turn in history:
        with st.chat_message("user"):
            st.write(turn["question"])
        answer = turn["answer"]
        if answer.mode == "Your recorded stay · calculated locally":
            answer = recorded_deadline_answer(session.data.get("admission"), now)
        with st.chat_message("assistant"):
            st.write(answer.text)
            st.caption(answer.mode)
            if answer.sources:
                with st.expander(tr("sources")):
                    for source in answer.sources:
                        st.link_button(source["agency"] + " · " + source["title"], source["url"])
                        st.caption(f"Reviewed {source['reviewed_on']}")


def reminder_preferences(admission, saved=None):
    saved = saved or SchedulePreferences(timezone=admission.timezone)
    frequency = st.selectbox(
        tr("frequency"),
        ["weekly", "daily", "important"],
        index=["weekly", "daily", "important"].index(saved.frequency),
        format_func=lambda value: {
            "weekly": "Weekly + urgent (recommended)",
            "daily": "Daily",
            "important": "Important dates only",
        }[value],
        key="reminder_frequency",
    )
    with st.expander(tr("advanced")):
        zones = sorted(available_timezones())
        zone = st.selectbox(
            tr("timezone"), zones, index=zones.index(saved.timezone), key="reminder_zone"
        )
        delivery_time = st.time_input(tr("delivery_time"), time(saved.hour, saved.minute), step=900)
        language = st.selectbox(
            tr("language"),
            [item["code"] for item in languages()],
            index=[item["code"] for item in languages()].index(saved.language),
            format_func=lambda code: locale(code)["native_name"],
            key="reminder_language",
        )
        include_date = st.checkbox(tr("include_date"), value=saved.include_date)
        include_days = st.checkbox(tr("include_days"), value=saved.include_days)
        follow_up = st.checkbox(
            tr("follow_up"),
            value=saved.follow_up,
            help="At most one reminder on the day after the recorded deadline.",
        )
        quiet = st.checkbox(tr("quiet_hours"), value=saved.quiet_start is not None)
        start, end = None, None
        if quiet:
            left, right = st.columns(2)
            start = left.number_input(
                "Quiet from (hour)",
                0,
                23,
                saved.quiet_start if saved.quiet_start is not None else 22,
            )
            end = right.number_input(
                "Quiet until (hour)", 0, 23, saved.quiet_end if saved.quiet_end is not None else 8
            )
    return SchedulePreferences(
        frequency=frequency,
        timezone=zone,
        hour=delivery_time.hour,
        minute=delivery_time.minute,
        language=language,
        include_date=include_date,
        include_days=include_days,
        follow_up=follow_up,
        quiet_start=start,
        quiet_end=end,
    )


def format_phone_input(key, region_key, update_region=True):
    # Streamlit commits on blur/Enter. Never rerun or rewrite on each keystroke.
    try:
        phone = parse_phone(st.session_state[key], st.session_state.get(region_key), sms=True)
    except ValueError:
        return  # Preserve every character while the visitor corrects their input.
    if phone.region_changed and not update_region:
        return  # Keep a deliberate picker change so the visitor can enter a new local number.
    st.session_state[key] = phone.international
    if phone.region:
        st.session_state[region_key] = phone.region


def phone_input(*, live=False):
    regions = {r.iso: r for r in calling_regions()}
    key = "contact_sms" if live else "sample_phone"
    region_key = "phone_country"
    st.selectbox(
        tr("country"),
        list(regions),
        format_func=lambda iso: regions[iso].label,
        index=list(regions).index("US"),
        key=region_key,
        placeholder="Search country, ISO code or + calling code",
        on_change=format_phone_input,
        args=(key, region_key, False),
    )
    entered = st.text_input(
        tr("phone"),
        value="" if live else "+1 202-555-0123",
        key=key,
        placeholder="(202) 555-0123",
        max_chars=80,
        on_change=format_phone_input,
        args=(key, region_key),
        help="Paste a number or use local formatting. An international prefix selects its calling country on leaving the field.",
    )
    if not entered:
        return ""
    try:
        phone = parse_phone(entered, st.session_state[region_key], sms=True)
    except ValueError as exc:
        st.error(str(exc))
        return ""
    if phone.region_changed and phone.region:
        st.error(
            "This number uses "
            + regions[phone.region].name
            + ". Choose that calling country or edit the number."
        )
        return ""
    st.caption("International format: " + phone.international)
    st.caption("Number format checked. Ownership and SMS delivery still need verification.")
    return phone.e164


def channel_panel(session, service, payload, name, now):
    if name != "email":
        st.caption("SMS Notifications — Temporarily unavailable")
        return
    with st.container(border=True):
        st.subheader(tr(name))
        existing = payload["channels"].get(name)
        if existing and existing["verified"]:
            st.success(
                "Email verified · reminders ready"
                if service.live
                else "Email verified · demonstration only"
            )
            attempted = [job for job in existing["jobs"] if job["attempts"]]
            latest = attempted[-1] if attempted else None
            st.caption(
                delivery_message(latest.get("delivery_status", latest["status"]), name)
                if latest
                else "No delivery attempted"
            )
            if service.live and latest and hasattr(service.providers[name], "delivery_status"):
                if st.button("Refresh " + name + " status"):
                    service.refresh_channel_status(*binding(session), name, now)
                    st.rerun()
            if service.live:
                st.caption(
                    "Accepted means the provider received the request, not confirmed delivery."
                )
            if st.button("Stop " + tr(name), key="stop_" + name):
                service.stop_channel(*binding(session), name, now)
                st.rerun()
            if st.button("Change email address"):
                service.stop_channel(*binding(session), "email", now)
                for key in ("contact_email", "otp_email", "consent_email"):
                    st.session_state.pop(key, None)
                session.data.pop("sample_code_email", None)
                st.rerun()
            return
        entered = st.text_input(
            tr("email_address"),
            value="" if service.live else "visitor@example.invalid",
            key="contact_email",
            placeholder="Enter your email address",
        )
        destination = ""
        if not service.live:
            st.caption("Simulated verification. Use visitor@example.invalid; no email is sent.")
        if entered:
            if not service.live and entered == SAMPLES["email"]:
                destination = SAMPLES["email"]
            else:
                try:
                    normalized = normalize_email(entered)
                    if service.live:
                        destination = normalized
                    else:
                        st.error(
                            "Use visitor@example.invalid for this demonstration. Your entry is not sent or saved to a reminder record."
                        )
                except ValueError:
                    st.error("Enter a valid email address.")
        limits = payload.get("verification_limits", {}).get(name, {})
        requested = limits.get("requested")
        cooldown = (
            max(0, 60 - int((now - datetime.fromisoformat(requested)).total_seconds()))
            if requested
            else 0
        )
        if cooldown:
            st.caption(f"Resend available in {cooldown} seconds. Refresh this page after the wait.")
        consent = st.checkbox(
            "I agree to receive " + tr(name) + " reminders until I stop them or they expire.",
            key="consent_" + name,
        )
        if st.button(
            "Resend code" if requested else "Send verification code",
            key="request_" + name,
            disabled=not consent or not destination or bool(cooldown),
        ):
            try:
                state, code = service.request_verification(
                    *binding(session), name, destination, consent, now
                )
                if code:
                    session.data["sample_code_" + name] = code
                st.session_state["notice"] = delivery_message(state, name, verification=True)
                st.session_state["notice_kind"] = (
                    "success" if state in {"accepted", "simulated"} else "warning"
                )
                st.rerun()
            except (ValueError, PermissionError) as exc:
                st.error(str(exc))
        if existing and existing.get("challenge"):
            code = session.data.get("sample_code_" + name)
            if code:
                st.info("Sample verification code: " + code)
            entered = st.text_input(tr("verification_code"), max_chars=6, key="otp_" + name)
            if st.button("Verify", key="verify_" + name):
                if service.verify(*binding(session), name, entered, now):
                    session.data.pop("sample_code_" + name, None)
                    st.session_state["notice"] = tr(name) + " verified."
                    st.rerun()
                st.error("The code is incorrect or expired.")


def normalize_email_widget():
    value = st.session_state.get("contact_email", "")
    try:
        st.session_state["contact_email"] = normalize_email(value)
    except ValueError:
        st.session_state["contact_email"] = value.strip()


def private_email_panel(session, now):
    config = settings()
    if config.public_mode:
        return
    enabled = bool(
        config.private_email_enabled
        and config.live_enabled
        and config.spending_authorized
        and config.destination_hashes
        and config.resend_key
        and config.resend_from
        and st.get_option("server.address") == "127.0.0.1"
    )
    with st.container(border=True):
        st.subheader("Email")
        diagnostic = session.data.get("email_diagnostic")
        if diagnostic and diagnostic.clock() >= diagnostic.expires:
            diagnostic.close()
            session.data.pop("email_diagnostic", None)
            diagnostic = None
            st.session_state.pop("otp_email", None)
            st.info("Verification expired. Request a new code.")
        if diagnostic:
            st.info(session.data.get("email_feedback", "Check your inbox for the code."))
            if diagnostic.verified:
                st.success("Email verified")
                st.caption(
                    "An immediate test email checks delivery only. Scheduled emails are not active."
                )
                consent = st.checkbox(
                    "Send one test email to my verified address.", key="test_email_consent"
                )
                if st.button(
                    "Send test email",
                    disabled=not enabled or not consent or diagnostic.reminder_attempted,
                ):
                    with session.lock:
                        SendGate(config).check("email", diagnostic.destination)
                        result = diagnostic.send_reminder()
                        session.data["email_feedback"] = delivery_message(result["state"], "email")
                    st.rerun()
                if diagnostic.reminder_attempted and st.button("Check delivery status"):
                    st.info(delivery_message(diagnostic.delivery_status(), "email"))
            else:
                code = st.text_input(
                    "Verification code", type="password", key="otp_email", max_chars=6
                )
                if st.button("Verify"):
                    with session.lock:
                        verified = diagnostic.verify(code)
                    if verified:
                        st.session_state.pop("otp_email", None)
                        st.rerun()
                    st.error("The code is incorrect, expired or its attempt limit was reached.")
            if st.button("Change email address"):
                with session.lock:
                    diagnostic.close()
                    session.data.pop("email_diagnostic", None)
                for key in ("contact_email", "otp_email", "consent_email", "test_email_consent"):
                    st.session_state.pop(key, None)
                st.rerun()
            return
        entered = st.text_input(
            "Email address",
            key="contact_email",
            placeholder="Enter your email address",
            on_change=normalize_email_widget,
        )
        destination = ""
        if entered:
            try:
                destination = normalize_email(entered)
            except ValueError:
                st.error("Enter a valid email address without spaces inside it.")
        allowed = enabled
        if enabled and destination:
            try:
                SendGate(config).check("email", destination)
            except PermissionError:
                allowed = False
                st.error("This inbox has not been authorized for this private test.")
        if not enabled:
            st.caption(
                "Email sending is not enabled for this session. Calendar reminders are available below."
            )
        elif "resend.dev" in config.resend_from.lower():
            st.caption(
                "This test sender can email only the inbox registered to the owner's Resend account. Other inboxes need a verified sender domain."
            )
        consent = st.checkbox(
            "I agree to receive a verification email and authorize its provider cost.",
            key="consent_email",
        )
        requested = session.data.get("email_requested_at")
        cooldown = max(0, 60 - int((now - requested).total_seconds())) if requested else 0
        limit = session.data.get("email_requests", 0) >= 5
        if cooldown:
            st.caption(f"You can request another code in {cooldown} seconds.")
        if limit:
            st.info("Email request limit reached for this session.")
        if st.button(
            "Send verification code",
            disabled=not (allowed and destination and consent) or bool(cooldown) or limit,
        ):
            try:
                with session.lock:
                    SendGate(config).check("email", destination)
                    session.data["email_requested_at"] = now
                    session.data["email_requests"] = session.data.get("email_requests", 0) + 1
                    diagnostic = DiagnosticSession(
                        config, "email", destination, authorize_send=True, authorize_cost=True
                    )
                    session.data["email_diagnostic"] = diagnostic
                    result = diagnostic.request_verification()
                    session.data["email_feedback"] = delivery_message(
                        result["state"], "email", verification=True
                    )
                    if result["category"] == "sender_or_recipient_restricted":
                        session.data["email_feedback"] = (
                            "The sender cannot email this inbox. A resend.dev sender requires the owner's registered Resend inbox; other recipients need a verified sender domain."
                        )
                    elif result["category"] == "authentication_failed":
                        session.data["email_feedback"] = (
                            "The email account could not sign in. Ask the owner to check the Resend key."
                        )
                st.rerun()
            except (ValueError, PermissionError):
                st.error("Check your authorized inbox and sender settings before trying again.")


def presentation_access(session):
    heading("Presentation access", "Authorize this session for the classroom email demonstration.")
    manager = demo_email_manager(settings())
    if not manager.ready():
        st.info(
            "Presentation email is unavailable. Ask the app owner to check the email settings and active presentation window."
        )
        return
    if st.session_state.pop("operator_denied", False):
        st.error("Presentation access was not authorized. Try again later.")
    token = st.text_input(
        "Presentation access code", type="password", key="operator_code", max_chars=256
    )
    if st.button("Authorize presentation"):
        try:
            session.data["demo_authority"] = manager.authorize(token)
            st.session_state.pop("operator_code", None)
            go("reminders")
            st.rerun()
        except PermissionError:
            st.session_state.pop("operator_code", None)
            st.session_state["operator_denied"] = True
            st.rerun()


def cloud_email_panel(session, now, admission, prefs):
    authority = session.data.get("demo_authority")
    diagnostic = session.data.get("email_diagnostic")
    if diagnostic and (
        diagnostic.clock() >= diagnostic.expires
        or not diagnostic.authority.permitted(diagnostic.destination)
    ):
        diagnostic.close()
        session.data.pop("email_diagnostic", None)
        diagnostic = None
        for key in ("contact_email", "otp_email", "consent_email", "test_email_consent"):
            st.session_state.pop(key, None)
        st.info("Email verification expired.")
    with st.container(border=True):
        st.subheader("Email")
        opted_in = st.checkbox(
            "Email notifications", value=session.data.get("email_opt_in", False), key="email_option"
        )
        session.data["email_opt_in"] = opted_in
        if not diagnostic:
            entered = st.text_input(
                "Email address", key="contact_email", on_change=normalize_email_widget
            )
            destination = ""
            if entered:
                try:
                    destination = normalize_email(entered)
                except ValueError:
                    st.error("Enter a valid email address without spaces inside it.")
            permitted = bool(authority and destination and authority.permitted(destination))
            st.caption(
                "Live email testing is restricted to the authorized classroom presentation. Other addresses can preview reminders."
            )
            consent = st.checkbox(
                "I agree to receive a verification email and one requested test reminder.",
                key="consent_email",
            )
            st.caption("Email not verified")
            available = permitted and "verify" not in authority.manager.used
            if not authority:
                if demo_email_manager(settings()).ready():
                    st.info("Authorize presentation access in this session to verify an email.")
                else:
                    st.info(
                        "Email verification is unavailable. The app owner must enable a current presentation email session."
                    )
            elif not authority.active or not authority.manager.ready():
                st.info(
                    "Presentation email access has expired or is unavailable. Ask the presenter for new access."
                )
            elif "verify" in authority.manager.used:
                st.info(
                    "This presentation's verification email was already attempted. Use the original session or ask the presenter for new access."
                )
            elif not destination:
                st.info("Enter the authorized presentation email address to request a code.")
            elif not permitted:
                st.info(
                    "Email verification is unavailable for this address. Use the authorized inbox."
                )
            elif not (opted_in and consent):
                st.info("Select Email notifications and agree to the email test to request a code.")
            if st.button(
                "Send verification code", disabled=not (available and opted_in and consent)
            ):
                try:
                    with session.lock:
                        diagnostic = DemoEmailSession(
                            authority, destination, consent=consent and opted_in
                        )
                        session.data["email_diagnostic"] = diagnostic
                        result = diagnostic.request_verification()
                        session.data["email_feedback"] = delivery_message(
                            result["state"], "email", verification=True
                        )
                        if result["category"] == "sender_or_recipient_restricted":
                            session.data["email_feedback"] = (
                                "Email delivery is unavailable for this address. This sender may be limited to its registered inbox."
                            )
                    st.rerun()
                except (ValueError, PermissionError):
                    st.error(
                        "Email testing is unavailable or this presentation's limit was reached."
                    )
        else:
            st.info(session.data.get("email_feedback", "Check your inbox for the code."))
            if not diagnostic.verified:
                code = st.text_input(
                    "Verification code", type="password", max_chars=6, key="otp_email"
                )
                if st.button("Verify"):
                    if diagnostic.verify(code):
                        st.session_state.pop("otp_email", None)
                        st.rerun()
                    st.error("The code is incorrect, expired or its attempt limit was reached.")
            else:
                st.success("Email verified")
                consent = st.checkbox(
                    "Send one test email to my verified address.", key="test_email_consent"
                )
                if st.button(
                    "Send test email",
                    disabled=not (opted_in and consent and admission)
                    or diagnostic.reminder_attempted,
                ):
                    try:
                        with session.lock:
                            result = diagnostic.send_reminder(
                                reminder_text(admission.admit_until, now, prefs),
                                consent=consent and opted_in,
                            )
                            session.data["email_feedback"] = delivery_message(
                                result["state"], "email"
                            )
                        st.rerun()
                    except PermissionError:
                        st.error("This presentation's email limit was reached or access expired.")
                if diagnostic.reminder_attempted and st.button("Check delivery status"):
                    st.info(delivery_message(diagnostic.delivery_status(), "email"))
            if st.button("Clear email"):
                diagnostic.close()
                session.data.pop("email_diagnostic", None)
                for key in ("contact_email", "otp_email", "consent_email", "test_email_consent"):
                    st.session_state.pop(key, None)
                st.rerun()


def reminders(session, now):
    config = settings()
    if not config.public_mode and (config.classroom_demo or config.scheduled_ready):
        scheduled_reminders(session, now)
        return
    heading(
        tr("reminders"),
        "Set up your reminders"
        if session.data.get("setup_pending")
        else "A timely nudge, on your terms.",
    )
    admission = session.data.get("admission")
    if not admission or admission.tracking_problem():
        if config.public_mode:
            cloud_email_panel(session, now, None, SchedulePreferences())
        else:
            private_email_panel(session, now)
        st.info("Confirm your recorded date in My stay to plan reminders.")
        st.button(tr("review_stay"), on_click=go, args=("my_stay",))
        return
    if session.data.get("setup_pending"):
        st.caption("Step 3 of 4 · Reminders are optional")
        if st.button("Skip for now"):
            session.data.pop("setup_pending", None)
            go("overview")
            st.rerun()
    prefs = session.data.get(
        "reminder_preferences", SchedulePreferences(timezone=admission.timezone)
    )
    prefs = reminder_preferences(admission, prefs)
    session.data["reminder_preferences"] = prefs
    with session.lock:
        if config.public_mode:
            cloud_email_panel(session, now, admission, prefs)
        else:
            private_email_panel(session, now)
    st.checkbox("SMS Notifications — Temporarily unavailable", value=False, disabled=True)
    st.caption(
        "Scheduled email delivery is not active. This plan is a preview; test emails are separate."
    )
    paused = session.data.get("reminders_paused", False)
    jobs = [] if paused else plan(admission, now, prefs)
    st.subheader("Upcoming reminders")
    show_schedule(jobs, prefs, admission.admit_until)
    a, b = st.columns(2)
    if a.button("Resume" if paused else "Pause"):
        session.data["reminders_paused"] = not paused
        st.rerun()
    if b.button("Stop reminders"):
        with session.lock:
            diagnostic = session.data.pop("email_diagnostic", None)
            if diagnostic:
                diagnostic.close()
            session.data["reminders_paused"] = True
        for key in ("contact_email", "otp_email", "consent_email", "test_email_consent"):
            st.session_state.pop(key, None)
        st.rerun()
    st.subheader("Add to your calendar")
    st.download_button(
        "Download calendar file (.ics)",
        calendar_export(admission, now, session.data.get("buffer", 3), prefs),
        "visaguard-reminders.ics",
        "text/calendar",
        disabled=paused,
        on_click="ignore",
    )
    st.caption(
        "Works with Google Calendar, Apple Calendar, Microsoft Outlook and compatible calendar apps. Imported reminders are controlled by your calendar app."
    )
    if session.data.get("setup_pending") and st.button("Finish setup", type="primary"):
        session.data.pop("setup_pending", None)
        go("overview")
        st.rerun()


def scheduled_reminders(session, now):
    heading(tr("reminders"), "A timely nudge, on your terms.")
    st.checkbox("SMS Notifications — Temporarily unavailable", value=False, disabled=True)
    admission = session.data.get("admission")
    service, _ = services()
    if not service.live:
        st.caption("Email preview · no real messages are sent in this demo.")
    with st.expander("Calendar reminders"):
        st.caption("Save reminders to your calendar. No email address is needed.")
        if admission and not admission.tracking_problem():
            st.download_button(
                "Export calendar reminders",
                calendar_export(admission, now, session.data.get("buffer", 3)),
                "visaguard-reminders.ics",
                "text/calendar",
            )
        else:
            st.caption("Confirm your recorded date in My stay to export reminders.")
    payload = tracking(session, now)
    if not admission and not payload:
        st.info("Confirm a recorded date before setting up reminders.")
        st.button(tr("review_stay"), on_click=go, args=("my_stay",))
        return
    if admission and admission.tracking_problem():
        st.warning(admission.tracking_problem())
        return
    if st.session_state.get("onboarding_reminders"):
        steps(2)
        if st.button("Continue without reminders"):
            st.session_state.pop("onboarding_reminders", None)
            go("overview")
            st.rerun()
    if payload:
        service, owner = session.reminder_binding
        st.caption("Tracking " + payload["state"] + " · auto-delete " + payload["expires"][:10])
        a, b, c = st.columns(3)
        if a.button(tr("resume" if payload["state"] == "paused" else "pause"), width="stretch"):
            service.set_paused(*owner, payload["state"] != "paused", now)
            st.rerun()
        if b.button(tr("stop") + " all reminders", width="stretch"):
            service.delete(*owner)
            session.reminder_binding = None
            for key in list(session.data):
                if key.startswith("sample_code_"):
                    session.data.pop(key)
            st.session_state["notice"] = (
                "Reminders stopped and reminder data deleted. Your private stay is still available."
            )
            go("overview")
            st.rerun()
        c.button(tr("overview"), on_click=go, args=("overview",), width="stretch")
        with st.expander("Save your private return code"):
            st.caption(
                "Anyone with this code can manage and delete these reminders. Store it privately; it is not recoverable."
            )
            st.code(management_code(*owner), language=None)
            if not service.store.persistent:
                st.caption("This preview code expires when this server or session ends.")
        channel_panel(session, service, payload, "email", now)
        with st.expander("Upcoming schedule"):
            show_schedule(payload["schedule"], SchedulePreferences(**payload["preferences"]))
        if admission:
            with st.expander("Change reminder preferences"):
                save_preferences(session, admission, now, existing=True)
        return
    save_preferences(session, admission, now)


def show_schedule(jobs, prefs, deadline=None):
    if not jobs:
        st.info("No future reminder dates fall within this tracking period.")
        return
    zone = ZoneInfo(prefs.timezone)
    rows = []
    for job in jobs:
        due = datetime.fromisoformat(job["due"]).astimezone(zone)
        days = (deadline - due.date()).days if deadline else None
        rows.append(
            {
                "Date": due.strftime("%b %d, %Y"),
                "Time": due.strftime("%H:%M %Z"),
                "Reminder": "Deadline day"
                if days == 0
                else f"{days} days remaining"
                if days is not None and days > 0
                else "Review travel plans",
                "Priority": "🔴 Urgent"
                if days is not None and days <= 3
                else "🟠 Approaching"
                if days is not None and days <= 14
                else "Standard",
                "Status": "Planned",
            }
        )
    st.dataframe(
        rows[:10], hide_index=True, width="stretch", height=min(350, 38 * min(len(rows), 10) + 38)
    )
    if len(rows) > 10:
        with st.expander(f"View all {len(rows)} reminders"):
            st.dataframe(rows, hide_index=True, width="stretch", height=350)


def save_preferences(session, admission, now, existing=False):
    try:
        current = tracking(session, now) if existing else None
        prefs = reminder_preferences(
            admission, SchedulePreferences(**current["preferences"]) if current else None
        )
        jobs = plan(admission, now, prefs)
    except ValueError:
        st.error("Check the delivery time and quiet hours.")
        return
    st.markdown("**Message preview**")
    st.info(reminder_text(admission.admit_until, now, prefs))
    show_schedule(jobs, prefs)
    st.caption(
        "No past reminders are sent. Delayed workers skip old reminders instead of sending a backlog."
    )
    if st.button("Save preferences" if existing else "Set up email reminders", type="primary"):
        service, _ = services()
        try:
            if existing:
                service.update(*binding(session), admission, prefs, now)
            else:
                owner = service.create(admission, prefs, now)
                session.reminder_binding = (service, owner)
            st.session_state.pop("onboarding_reminders", None)
            st.rerun()
        except ValueError as exc:
            st.error(str(exc))
    st.download_button(
        "Save calendar reminders",
        calendar_export(admission, now, session.data.get("buffer", 3)),
        "visaguard-reminders.ics",
        "text/calendar",
    )


def privacy(session):
    heading(tr("privacy"), "Your information stays under your control.")
    cards(
        [
            (
                tr("what_we_keep"),
                "Only what is needed",
                "Confirmed date and reminder choices. Verified contacts only if you enable delivery.",
            ),
            (
                tr("when_we_delete"),
                "Automatically, or now",
                "Private session: 20 minutes inactive. Reminders: deadline + 7 days, at most 180 days.",
            ),
            (
                "Stop reminders",
                "Pause or delete",
                "Stop email in Reminders, or delete all tracking here.",
            ),
        ]
    )
    st.button(tr("delete_data"), on_click=request_deletion, type="primary")
    st.button(tr("reminders"), on_click=go, args=("reminders",))
    with st.expander("Privacy details"):
        st.write(
            "No document upload is needed. Your confirmed dates and conversation stay in this temporary session. The assistant uses reviewed public sources and privacy-checked public wording; it never forwards your profile or conversation history to Gemini."
        )
        st.write(
            "Optional live email uses Resend. Delivered emails and provider records follow its retention policy. Application deletion does not erase downloaded copies. SMS is temporarily unavailable."
        )
        st.caption("This classroom prototype has not been independently audited.")


def return_tracking(session, now):
    heading(tr("return_tracking"), "Use the private code you saved when setting up reminders.")
    code = st.text_input(tr("management_code"), type="password", key="return_code")
    if st.button("Open reminders", type="primary"):
        try:
            owner = parse_management_code(code)
            service, _ = services()
            service.read(*owner, now)
            session.reminder_binding = (service, owner)
            go("reminders")
            st.rerun()
        except (ValueError, PermissionError):
            st.error("Tracking record is unavailable. Check your code or its expiry.")


def main():
    st.set_page_config(
        page_title="VisaGuard AI | Know your stay",
        page_icon=str(ROOT / "assets/branding/favicon.png"),
        layout="wide",
    )
    try:
        config = settings()
    except Exception:
        st.error(
            "Application configuration is unavailable. The owner needs to review server settings privately."
        )
        st.stop()
    st.markdown(
        f"<style>{(ROOT / 'assets/styles/app.css').read_text('utf-8')}</style>",
        unsafe_allow_html=True,
    )
    if "private" not in st.session_state:
        st.session_state["private"] = PrivateSession()
    session = st.session_state["private"]
    if "entry_route_applied" not in st.session_state:
        # Links choose a page only. They never verify, authorize, delete or restore a record.
        route = st.query_params.get("view")
        if route == "presentation":
            st.session_state["secondary"] = "presentation"
        elif route in {"manage", "unsubscribe"}:
            st.session_state["secondary"] = "return"
        elif route in {"reminders", "verify"}:
            st.session_state["next_navigation"] = "reminders"
        st.session_state["entry_route_applied"] = True
    for key in (
        "contact_sms",
        "sample_phone",
        "phone_country",
        "otp_sms",
        "consent_sms",
        "sms_enabled",
        "channels",
    ):
        st.session_state.pop(key, None)
    session.data.pop("sample_code_sms", None)
    session.touch()
    if session.expired:
        reset_session(
            "Your inactive private session expired. Use your saved code to return to any active persistent reminders."
        )
        return
    if "next_navigation" in st.session_state:
        st.session_state["navigation"] = st.session_state.pop("next_navigation")
    if st.session_state.get("navigation") not in [*PAGES, None]:
        # Recover open sessions from the former label-based navigation after an upgrade.
        st.session_state["navigation"] = "overview"
    if st.session_state.get("secondary"):
        # A secondary view has no active primary page. Clicking the prior page must navigate.
        st.session_state["navigation"] = None
    sidebar(session)
    lang = locale(st.session_state.get("language", "en"))
    if lang["direction"] == "rtl":
        st.markdown(
            '<style>[data-testid="stMainBlockContainer"],[data-testid="stChatInput"]{direction:rtl;text-align:right}'
            ".vg-grid,.vg-steps{direction:rtl}input{unicode-bidi:plaintext}</style>",
            unsafe_allow_html=True,
        )
    if config.classroom_demo or config.public_mode:
        st.caption("Classroom demonstration — use fictional information only")
    if "notice" in st.session_state:
        render_notice = (
            st.warning
            if st.session_state.pop("notice_kind", "success") == "warning"
            else st.success
        )
        render_notice(st.session_state.pop("notice"))
    now = datetime.now(UTC)
    secondary = st.session_state.get("secondary")
    try:
        if secondary == "presentation":
            presentation_access(session)
        elif secondary == "privacy":
            privacy(session)
        elif secondary == "return":
            return_tracking(session, now)
        elif secondary == "about":
            heading("VisaGuard AI", "Know your stay. Protect your future.")
            st.write(
                "An independent UNIV 182 project at George Mason University. AI explains. Python calculates. Humans verify."
            )
            st.caption(
                "The motivating $10,000 bond story is an unverified anecdote. No government or university endorsement, measured prevention benefit or financial guarantee is claimed."
            )
        else:
            {
                "overview": overview,
                "my_stay": my_stay,
                "my_requirements": requirements,
                "ai_assistant": assistant,
                "reminders": reminders,
            }[st.session_state.get("navigation") or "overview"](session, now)
    except Exception:
        # Final UI boundary: malformed deployment settings and unexpected provider/store
        # failures must not render exception text, which can include private connection data.
        # Streamlit navigation/stop signals inherit BaseException and remain unaffected.
        st.error(
            "This feature is temporarily unavailable. Your private session is still available."
        )
    st.divider()
    st.caption("Educational information, not legal advice. Verify your official records.")
    if "delete_requested" in st.session_state:
        deletion_dialog(st.session_state["delete_requested"])
