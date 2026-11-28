"""Explicitly enabled loopback-only email test UI; no database and no public route."""

import os
import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from visaguard.config import settings  # noqa: E402
from visaguard.developer_test import DiagnosticSession  # noqa: E402
from visaguard.phone import normalize_email  # noqa: E402
from visaguard.providers import SendGate, delivery_message  # noqa: E402
from visaguard.session import PrivateSession  # noqa: E402

st.set_page_config(page_title="VisaGuard private email test")
st.title("Private email test")
config = settings()
if not (
    not config.public_mode
    and os.environ.get("PRIVATE_EMAIL_TEST_ENABLED") == "true"
    and st.get_option("server.address") == "127.0.0.1"
    and config.live_enabled
    and config.spending_authorized
    and config.destination_hashes
):
    st.info("Private testing is disabled. Use the authorized local setup instructions.")
    st.stop()
if "private" not in st.session_state:
    st.session_state["private"] = PrivateSession(ttl=600)
private = st.session_state["private"]
private.touch()
if private.expired:
    for key in list(st.session_state):
        del st.session_state[key]
    st.info("The private test expired. Reload to begin again.")
    st.stop()
st.caption("One verification email and one optional test reminder. No admission data or database.")
diagnostic = private.data.get("email_diagnostic")
try:
    if diagnostic is None:
        address = st.text_input("Email address", key="test_email")
        consent = st.checkbox("I authorize this verification email and its provider cost.")
        if st.button("Send verification code", disabled=not consent or not address):
            normalized = normalize_email(address)
            SendGate(config).check("email", normalized)
            diagnostic = DiagnosticSession(
                config, "email", normalized, authorize_send=True, authorize_cost=True
            )
            private.data["email_diagnostic"] = diagnostic
            result = diagnostic.request_verification()
            private.data["feedback"] = delivery_message(result["state"], "email", verification=True)
            st.rerun()
    else:
        st.info(private.data.get("feedback", "Check your inbox."))
        if not diagnostic.verified:
            code = st.text_input("Verification code", type="password", key="test_code")
            if st.button("Verify"):
                if diagnostic.verify(code):
                    st.rerun()
                st.error("The code is incorrect, expired or its attempt limit was reached.")
        else:
            st.success("Email verified")
            consent = st.checkbox("I authorize one test reminder and its provider cost.")
            if st.button(
                "Send test reminder", disabled=not consent or diagnostic.reminder_attempted
            ):
                result = diagnostic.send_reminder()
                st.info(delivery_message(result["state"], "email"))
                st.caption("Delivery status: " + diagnostic.delivery_status())
    if st.button("End test and clear contact"):
        private.close()
        for key in list(st.session_state):
            del st.session_state[key]
        st.rerun()
except (ValueError, PermissionError):
    st.error(
        "Check the email format, authorized inbox and sender configuration. No unrestricted sending is permitted."
    )
except Exception:
    st.error("The test is unavailable. A submission may be unknown; do not resend automatically.")
