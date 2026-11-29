"""Real provider adapters. No constructor sends; every send requires explicit scope."""

import hashlib
import html
import math
import re
import threading
import time
from dataclasses import dataclass
from typing import Literal

import httpx

from visaguard import config as feature_config
from visaguard.config import Settings
from visaguard.phone import normalize_email, normalize_phone, parse_phone


@dataclass(frozen=True)
class Delivery:
    state: Literal["accepted", "simulated", "retry", "failed", "restricted", "unknown"]
    provider_id: str = ""
    retry_after: int = 300
    category: str = ""
    quota_remaining: int | None = None
    submitted: bool = False


def destination_hash(channel: str, destination: str) -> str:
    return hashlib.sha256(f"{channel}:{destination}".encode()).hexdigest()


class SendGate:
    def __init__(self, config: Settings):
        self.config = config

    def check(self, channel: str, destination: str):
        config = self.config
        if config.public_mode:
            raise PermissionError("Live delivery is unavailable in the public application.")
        if channel == "sms" and not (feature_config.SMS_RELEASE_AVAILABLE and config.sms_enabled):
            raise PermissionError("SMS notifications are temporarily unavailable.")
        if not (config.live_enabled and config.spending_authorized):
            raise PermissionError(
                "Live delivery requires explicit sending and spending authorization."
            )
        if destination_hash(channel, destination) not in config.destination_hashes:
            raise PermissionError("This destination has not been authorized for live delivery.")


def sms_encoding(text: str) -> tuple[str, int]:
    basic = set(
        "@£$¥èéùìòÇ\nØø\rÅåΔ_ΦΓΛΩΠΨΣΘΞÆæßÉ !\"#¤%&'()*+,-./0123456789:;<=>?¡"
        "ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÑÜ§¿abcdefghijklmnopqrstuvwxyzäöñüà"
    )
    extended = set("\f^{}\\[~]|€")
    if all(char in basic or char in extended for char in text):
        units = sum(2 if char in extended else 1 for char in text)
        return "text", 1 if units <= 160 else math.ceil(units / 153)
    units = len(text.encode("utf-16-be")) // 2
    return "unicode", 1 if units <= 70 else math.ceil(units / 67)


def email_document(body: str, management_code: str = "", base_url: str = "") -> tuple[str, str]:
    # A code, rather than a bearer token in a URL, avoids URL history/referrer leakage.
    management = (
        f"\n\nTo pause, unsubscribe or delete your data, open VisaGuard, choose Return to "
        f"tracking and enter your private management code: {management_code}"
        if management_code
        else "\n\nTo unsubscribe or stop reminders, open Reminders in VisaGuard. "
        "To delete your information, open Privacy. "
        "A test email does not activate scheduled delivery."
    )
    from visaguard.config import public_base_url

    base_url = public_base_url(base_url)
    # Routing only: no OTP, email, bearer capability or identifier in a URL.
    link = (
        base_url + ("/?view=manage" if management_code else "/?view=reminders") if base_url else ""
    )
    if link:
        management += "\nOpen VisaGuard: " + link
    text = (
        body + management + "\n\nEducational information. Please verify your official records. "
        "Your email provider may retain a copy; deleting tracking does not erase delivered email."
    )
    markup = (
        '<html lang="en"><body style="margin:0;background:#f3f6fa;font-family:Arial,sans-serif;'
        'color:#102a43"><div style="max-width:520px;margin:24px auto;background:white;'
        'border-radius:16px;padding:32px;border-top:5px solid #138d86">'
        '<div role="img" aria-label="VisaGuard AI logo" style="font-size:22px;font-weight:bold">'
        '<span style="display:inline-block;background:#102a43;color:white;padding:9px;'
        'border-radius:8px 8px 14px 14px;margin-right:10px;font-size:16px">VG</span>'
        'VisaGuard <span style="color:#138d86">AI</span></div>'
        '<h1 style="font-size:24px">Your travel reminder</h1>'
        f'<p style="font-size:16px;line-height:1.7;white-space:pre-line">{html.escape(body)}</p>'
        f'<p style="font-size:14px;line-height:1.6">{html.escape(management)}</p>'
        + (f'<p><a href="{html.escape(link, quote=True)}">Open VisaGuard</a></p>' if link else "")
        + '<hr style="border:0;border-top:1px solid #dce5ed">'
        '<p style="font-size:12px;color:#49647c">Educational information. '
        "Please verify your official records. Your email provider may retain a copy; "
        "deleting tracking does not erase delivered email.</p></div></body></html>"
    )
    return text, markup


class ResendProvider:
    def __init__(
        self, config: Settings, client: httpx.Client | None = None, *, demo_authority=None
    ):
        self.config, self.gate = config, SendGate(config)
        self.demo_authority = demo_authority
        self.client = client or httpx.Client(timeout=15, follow_redirects=False)

    def send(self, destination: str, body: str, key: str, management_code: str = "") -> Delivery:
        destination = normalize_email(destination)
        if self.demo_authority is not None:
            self.demo_authority.reserve(destination, key)
        else:
            self.gate.check("email", destination)
        if not self.config.resend_key or not self.config.resend_from:
            return Delivery("restricted", category="missing_credentials_or_sender")
        if len(key) > 256 or not re.fullmatch(r"[a-zA-Z0-9:_-]+", key):
            raise ValueError("Invalid message key.")
        text, markup = email_document(body, management_code, self.config.public_app_base_url)
        try:
            response = self.client.post(
                "https://api.resend.com/emails",
                headers={
                    "Authorization": f"Bearer {self.config.resend_key}",
                    "Idempotency-Key": key,
                },
                json={
                    "from": self.config.resend_from,
                    "to": [destination],
                    "subject": "Your travel reminder",
                    "text": text,
                    "html": markup,
                },
            )
            data = response.json()
            if not isinstance(data, dict):
                return Delivery("unknown", category="invalid_response", submitted=True)
            if response.status_code in {200, 201}:
                if isinstance(data.get("id"), str) and re.fullmatch(
                    r"[a-zA-Z0-9-]{1,100}", data["id"]
                ):
                    return Delivery("accepted", data["id"], submitted=True)
                return Delivery("unknown", category="invalid_response", submitted=True)
            if response.status_code == 429:
                if data.get("name") in {"daily_quota_exceeded", "monthly_quota_exceeded"}:
                    return Delivery("restricted", category="quota_exhausted", submitted=True)
                delay = response.headers.get("retry-after", "300")
                return Delivery(
                    "retry",
                    retry_after=min(86400, max(60, int(delay))),
                    category="rate_limited",
                    submitted=True,
                )
            if response.status_code == 409 and data.get("name") == "concurrent_idempotent_requests":
                return Delivery("retry", category="idempotency_pending", submitted=True)
            if response.status_code in {401, 403}:
                category = (
                    "authentication_failed"
                    if response.status_code == 401
                    else "sender_or_recipient_restricted"
                )
                return Delivery("restricted", category=category, submitted=True)
            return Delivery(
                "unknown" if response.status_code >= 500 else "failed",
                category="api_error",
                submitted=True,
            )
        except (httpx.HTTPError, ValueError, TypeError):
            # An exception may happen after acceptance. Never blindly retry uncertain sends.
            return Delivery("unknown", category="transport_or_response_error", submitted=True)

    def delivery_status(self, provider_id: str) -> str:
        if not re.fullmatch(r"[a-zA-Z0-9-]{1,100}", provider_id):
            return "unavailable"
        try:
            response = self.client.get(
                f"https://api.resend.com/emails/{provider_id}",
                headers={"Authorization": f"Bearer {self.config.resend_key}"},
            )
            if response.status_code != 200:
                return "unavailable"
            event = response.json().get("last_event")
            return (
                event
                if event
                in {
                    "sent",
                    "delivered",
                    "bounced",
                    "failed",
                    "complained",
                    "delivery_delayed",
                    "suppressed",
                }
                else "unknown"
            )
        except (httpx.HTTPError, ValueError, TypeError, AttributeError):
            return "unavailable"


class VonageProvider:
    def __init__(self, config: Settings, client: httpx.Client | None = None):
        self.config, self.gate = config, SendGate(config)
        self.client = client or httpx.Client(timeout=15, follow_redirects=False)

    def send(self, destination: str, body: str, key: str, management_code: str = "") -> Delivery:
        destination = normalize_phone(destination, sms=True)
        self.gate.check("sms", destination)
        if not (self.config.vonage_key and self.config.vonage_secret and self.config.vonage_from):
            return Delivery("restricted", category="missing_credentials_or_sender")
        if len(key) > 100:
            raise ValueError("Invalid message key.")
        encoding, segments = sms_encoding(body)
        if segments > 3:
            return Delivery("restricted")
        try:
            response = self.client.post(
                "https://rest.nexmo.com/sms/json",
                auth=(self.config.vonage_key, self.config.vonage_secret),
                data={
                    "from": self.config.vonage_from,
                    "to": destination[1:],
                    "text": body,
                    "type": encoding,
                    "client-ref": key,
                    "status-report-req": "false",
                },
            )
            if response.status_code == 429:
                return Delivery("retry", category="rate_limited", submitted=True)
            if response.status_code in {401, 403}:
                return Delivery(
                    "restricted", category="authentication_or_account_restricted", submitted=True
                )
            if response.status_code != 200:
                return Delivery("unknown", category="api_error", submitted=True)
            messages = response.json().get("messages", [])
            if len(messages) != 1:
                return Delivery("unknown", category="invalid_response", submitted=True)
            message = messages[0]
            status = str(message.get("status", ""))
            if status == "0":
                identifier = message.get("message-id")
                if isinstance(identifier, str) and re.fullmatch(r"[a-zA-Z0-9-]{1,100}", identifier):
                    return Delivery("accepted", identifier, submitted=True)
                return Delivery("unknown", category="invalid_response", submitted=True)
            if status == "1":  # Explicit rejection due to throttling; not an uncertain send.
                return Delivery("retry", category="rate_limited", submitted=True)
            category = {
                "4": "authentication_failed",
                "8": "account_restricted",
                "9": "quota_exhausted",
                "15": "sender_restricted",
                "29": "recipient_restricted",
            }.get(status, "provider_rejected")
            return Delivery(
                "restricted" if status in {"4", "8", "9", "29"} else "failed",
                category=category,
                submitted=True,
            )
        except (httpx.HTTPError, ValueError, TypeError, AttributeError):
            return Delivery("unknown", category="transport_or_response_error", submitted=True)


def textbelt_error(data: dict) -> str:
    """Classify, never echo provider text: it may contain a destination or key."""
    message = str(data.get("error", "")).casefold()
    if data.get("quotaRemaining") == 0 or any(s in message for s in ("quota", "balance", "credit")):
        return "quota_exhausted"
    if any(s in message for s in ("invalid key", "api key", "invalid api")):
        return "authentication_failed"
    if any(s in message for s in ("country", "not supported", "unsupported", "destination")):
        return "destination_unsupported"
    if any(s in message for s in ("blocked", "suspended", "restricted", "disabled", "whitelist")):
        return "account_restricted"
    if any(s in message for s in ("phone", "number")):
        return "recipient_invalid"
    return "provider_rejected"


class TextbeltProvider:
    """No server idempotency contract: uncertain attempts are never resubmitted.

    This bounded process guard supplements the worker's durable sending/unknown
    ledger. It does not promise exactly-once delivery across a process restart.
    The public demonstration key is restricted to the local developer test path.
    """

    def __init__(
        self, config: Settings, client=None, *, allow_demo_key=False, clock=time.monotonic
    ):
        self.config, self.gate = config, SendGate(config)
        self.client = client or httpx.Client(timeout=15, follow_redirects=False)
        self.allow_demo_key, self.clock = allow_demo_key, clock
        self.lock = threading.Lock()
        self.attempted: dict[str, Delivery] = {}
        self.next_request = 0.0

    def forget_record(self, record_id):
        with self.lock:
            for key in list(self.attempted):
                if key.startswith(record_id + ":"):
                    del self.attempted[key]

    def send(self, destination: str, body: str, key: str, management_code: str = "") -> Delivery:
        phone = parse_phone(destination, sms=True)
        self.gate.check("sms", phone.e164)
        if not self.config.textbelt_key:
            return Delivery("restricted", category="missing_credentials")
        if self.config.textbelt_key.endswith("_test"):
            return Delivery("restricted", category="test_key_not_delivery")
        if self.config.textbelt_key == "textbelt" and not self.allow_demo_key:
            return Delivery("restricted", category="demo_key_developer_only")
        if phone.region not in self.config.textbelt_regions:
            return Delivery("restricted", category="destination_unsupported")
        if not re.fullmatch(r"[a-zA-Z0-9:_-]{1,256}", key):
            raise ValueError("Invalid message key.")
        # Sender identification and opt-out text are included before segment budgeting.
        body = body if body.startswith("VisaGuard:") else "VisaGuard: " + body
        body += " Reply STOP to unsubscribe."
        if len(body.encode("utf-8")) > 256 or sms_encoding(body)[1] > 3:
            return Delivery("restricted", category="message_too_long")
        with self.lock:
            if key in self.attempted:
                return self.attempted[key]
            if len(self.attempted) >= 1000:
                return Delivery("restricted", category="process_limit")
            if self.clock() < self.next_request:
                return Delivery("retry", category="rate_limited")
            self.next_request = self.clock() + 1
            self.attempted[key] = Delivery("unknown", category="attempt_started", submitted=True)
            result = self._submit(phone.e164, body)
            if result.state == "retry":
                # Only a definite nonacceptance can be retried by the bounded worker.
                del self.attempted[key]
            else:
                self.attempted[key] = result
            return result

    def _submit(self, destination, body):
        try:
            response = self.client.post(
                "https://textbelt.com/text",
                data={
                    "phone": destination,
                    "message": body,
                    "key": self.config.textbelt_key,
                    "sender": "VisaGuard",
                },
            )
            data = response.json()
            if not isinstance(data, dict):
                return Delivery("unknown", category="invalid_response", submitted=True)
            quota = data.get("quotaRemaining")
            quota = quota if type(quota) is int and quota >= 0 else None
            identifier = data.get("textId")
            if (
                response.status_code == 200
                and data.get("success") is True
                and type(identifier) in {str, int}
                and re.fullmatch(r"[a-zA-Z0-9-]{1,100}", str(identifier))
            ):
                return Delivery("accepted", str(identifier), quota_remaining=quota, submitted=True)
            if data.get("success") is False and response.status_code < 500:
                category = textbelt_error(data)
                if response.status_code == 401:
                    category = "authentication_failed"
                elif response.status_code == 403 and category == "provider_rejected":
                    category = "account_restricted"
                if response.status_code == 429:
                    return Delivery(
                        "retry", category="rate_limited", quota_remaining=quota, submitted=True
                    )
                return Delivery(
                    "restricted"
                    if category
                    in {
                        "quota_exhausted",
                        "account_restricted",
                        "authentication_failed",
                        "destination_unsupported",
                    }
                    else "failed",
                    category=category,
                    quota_remaining=quota,
                    submitted=True,
                )
            return Delivery(
                "unknown", category="invalid_response", quota_remaining=quota, submitted=True
            )
        except (httpx.HTTPError, ValueError, TypeError):
            return Delivery("unknown", category="transport_or_response_error", submitted=True)

    def delivery_status(self, provider_id: str) -> str:
        if not (feature_config.SMS_RELEASE_AVAILABLE and self.config.sms_enabled):
            return "unavailable"
        if not re.fullmatch(r"[a-zA-Z0-9-]{1,100}", provider_id):
            return "unavailable"
        try:
            response = self.client.get(f"https://textbelt.com/status/{provider_id}")
            if response.status_code != 200:
                return "unavailable"
            return {
                "DELIVERED": "delivered",
                "SENT": "sent",
                "SENDING": "sending",
                "FAILED": "failed",
                "UNKNOWN": "unknown",
            }.get(response.json().get("status"), "unknown")
        except (httpx.HTTPError, ValueError, TypeError, AttributeError):
            return "unavailable"


class UnavailableSMS:
    def send(self, *args, **kwargs):
        return Delivery("restricted", category="provider_unavailable")


def sms_provider(config: Settings, client=None, *, developer_test=False):
    if not (feature_config.SMS_RELEASE_AVAILABLE and config.sms_enabled):
        return UnavailableSMS()
    if config.sms_provider == "textbelt":
        return TextbeltProvider(config, client, allow_demo_key=developer_test)
    if config.sms_provider == "vonage":
        return VonageProvider(config, client)
    return UnavailableSMS()


def delivery_message(state: str, channel: str, *, verification=False) -> str:
    """Consumer wording never interpolates provider errors or configuration details."""
    if verification:
        return {
            "accepted": "Your verification code was accepted for sending.",
            "simulated": "Sample verification code ready. No message was sent.",
            "unknown": (
                "Delivery has not yet been confirmed. Check for your code before trying again."
            ),
        }.get(
            state,
            "We couldn't send your verification code. Please try again or use another channel.",
        )
    return {
        "accepted": f"Your {channel} reminder was accepted for sending.",
        "delivered": "Your message was delivered (provider confirmed).",
        "simulated": "Sample reminder simulated. No message was sent.",
        "failed": "Delivery failed. Please check your contact details or use another channel.",
        "bounced": "Email delivery failed. Please check your email address.",
        "restricted": "SMS is temporarily unavailable. You can use email instead."
        if channel == "sms"
        else (
            "Email reminders are temporarily unavailable. "
            "You can export calendar reminders instead."
        ),
        "retry": "Sending is delayed. We will retry within the reminder window.",
        "missed": "This reminder's sending window has passed.",
    }.get(state, "Delivery has not yet been confirmed.")


class SimulatedChannel:
    def __init__(self, channel: str):
        self.channel, self.fail = channel, False

    def send(self, destination: str, body: str, key: str, management_code: str = "") -> Delivery:
        approved = {"email": "visitor@example.invalid", "sms": "+12025550123"}
        if destination != approved[self.channel]:
            raise PermissionError("Simulation accepts only the bundled fictional destination.")
        return Delivery("failed" if self.fail else "simulated")
