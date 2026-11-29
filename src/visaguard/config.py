"""Read configuration without mutating the environment or revealing secret values."""

import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[2]
# Release lock: environment/UI state alone cannot reactivate SMS in Phase 3.
# Future adapters are retained and exercised only by explicitly marked offline tests.
SMS_RELEASE_AVAILABLE = False
# Set only by the public Python entry point, never by secrets or browser input.
PUBLIC_ENTRY_POINT = False


@dataclass(frozen=True, repr=False)
class Settings:
    public_mode: bool = False
    public_app_base_url: str = ""
    gemini_public_approved: bool = False
    scheduled_delivery_validated: bool = False
    classroom_demo: bool = False
    private_email_enabled: bool = False
    demo_email_enabled: bool = False
    demo_email_spending: bool = False
    demo_operator_hash: str = ""
    demo_grant_id: str = ""
    demo_starts_at: str = ""
    demo_expires_at: str = ""
    demo_destination_hash: str = ""
    sms_enabled: bool = False
    gemini_key: str = ""
    gemini_model: str = "gemini-3.5-flash-lite"
    gemini_free_confirmed: bool = False
    gemini_terms_confirmed: bool = False
    resend_key: str = ""
    resend_from: str = ""
    sms_provider: str = "none"
    textbelt_key: str = ""
    textbelt_regions: frozenset[str] = field(default_factory=frozenset)
    vonage_key: str = ""
    vonage_secret: str = ""
    vonage_from: str = ""
    database_url: str = ""
    key_database_url: str = ""
    live_enabled: bool = False
    spending_authorized: bool = False
    destination_hashes: frozenset[str] = field(default_factory=frozenset)

    @property
    def persistent_ready(self) -> bool:
        return bool(self.database_url and self.key_database_url)

    @property
    def ai_enabled(self) -> bool:
        return bool(
            self.gemini_key
            and self.gemini_free_confirmed
            and self.gemini_terms_confirmed
            and (not self.public_mode or self.gemini_public_approved)
        )

    @property
    def ai_blockers(self) -> tuple[str, ...]:
        """States only, for diagnostics; never infer approval from a working key."""
        return tuple(
            reason
            for blocked, reason in (
                (not self.gemini_key, "missing_api_key"),
                (not self.gemini_free_confirmed, "free_tier_not_confirmed"),
                (not self.gemini_terms_confirmed, "terms_not_confirmed"),
                (
                    self.public_mode and not self.gemini_public_approved,
                    "public_audience_not_approved",
                ),
            )
            if blocked
        )

    @property
    def scheduled_ready(self) -> bool:
        return bool(
            not self.public_mode
            and not self.classroom_demo
            and self.live_enabled
            and self.spending_authorized
            and self.persistent_ready
            and self.scheduled_delivery_validated
        )


def public_base_url(value: str) -> str:
    """Only explicit HTTPS origins; never derive links from forwarded/browser headers."""
    if not value:
        return ""
    parsed = urlsplit(value)
    host = (parsed.hostname or "").lower().rstrip(".")
    import ipaddress

    try:
        ipaddress.ip_address(host)
        is_ip = True
    except ValueError:
        is_ip = False
    if (
        parsed.scheme != "https"
        or not host
        or "." not in host
        or is_ip
        or not re.fullmatch(r"(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+[a-z][a-z0-9-]*", host)
        or host.lower() == "localhost"
        or host.lower().endswith((".localhost", ".local"))
        or parsed.username
        or parsed.password
        or parsed.query
        or parsed.fragment
        or parsed.path not in {"", "/"}
        or parsed.port not in {None, 443}
        or any(char.isspace() for char in value)
        or "\\" in value
    ):
        raise ValueError(
            "PUBLIC_APP_BASE_URL must be an HTTPS application origin "
            "without credentials, path or query."
        )
    return urlunsplit(("https", host.lower(), "", "", ""))


def streamlit_secrets() -> dict:
    """Missing secrets are normal locally. Never print or persist secret values."""
    import streamlit as st
    from streamlit.errors import StreamlitSecretNotFoundError

    try:
        return st.secrets.to_dict()
    except (FileNotFoundError, StreamlitSecretNotFoundError):
        return {}


def presentation_destination(remote: dict, legacy_hash: str) -> str:
    """Convert the private server recipient setting to the existing scoped hash.

    Never retain the address in Settings or diagnostics. An explicitly empty,
    invalid or conflicting setting disables delivery instead of widening scope.
    Existing hash-only grants continue to work when the new setting is absent.
    """
    if "AUTHORIZED_TEST_EMAIL" not in remote:
        return legacy_hash
    from hmac import compare_digest

    from visaguard.phone import normalize_email
    from visaguard.providers import destination_hash

    try:
        address = normalize_email(str(remote["AUTHORIZED_TEST_EMAIL"] or ""))
    except ValueError:
        return ""
    recipient_hash = destination_hash("email", address)
    if legacy_hash and (
        not re.fullmatch(r"[a-f0-9]{64}", legacy_hash)
        or not compare_digest(legacy_hash, recipient_hash)
    ):
        return ""
    return recipient_hash


def settings(
    path: Path | None = None, *, environ: dict | None = None, secrets: dict | None = None
) -> Settings:
    supplied = streamlit_secrets() if secrets is None and environ is None else (secrets or {})
    environment = os.environ if environ is None else environ
    remote = {**supplied, **environment}
    public = (
        PUBLIC_ENTRY_POINT or str(remote.get("VISAGUARD_PUBLIC_MODE", "false")).lower() == "true"
    )
    values = {
        **({} if public else dotenv_values(path or ROOT / ".env")),
        **remote,
    }

    def get(key, default=""):
        return str(values.get(key) or default).strip()

    def yes(key):
        return get(key).lower() == "true"

    def cloud(key):
        # Cloud email authority and provider credentials come only from server secrets.
        return str(supplied.get(key) or "").strip()

    return Settings(
        public_mode=public or yes("VISAGUARD_PUBLIC_MODE"),
        public_app_base_url=public_base_url(get("PUBLIC_APP_BASE_URL")),
        gemini_public_approved=yes("GEMINI_PUBLIC_AUDIENCE_APPROVED"),
        scheduled_delivery_validated=yes("SCHEDULED_DELIVERY_VALIDATED"),
        classroom_demo=yes("VISAGUARD_CLASSROOM_DEMO"),
        private_email_enabled=yes("PRIVATE_EMAIL_TEST_ENABLED"),
        demo_email_enabled=cloud("DEMO_EMAIL_ENABLED").lower() == "true",
        demo_email_spending=cloud("DEMO_EMAIL_SPENDING_AUTHORIZED").lower() == "true",
        demo_operator_hash=cloud("DEMO_OPERATOR_TOKEN_SHA256"),
        demo_grant_id=cloud("DEMO_EMAIL_GRANT_ID"),
        demo_starts_at=cloud("DEMO_EMAIL_STARTS_AT"),
        demo_expires_at=cloud("DEMO_EMAIL_EXPIRES_AT"),
        demo_destination_hash=presentation_destination(
            remote, cloud("DEMO_EMAIL_DESTINATION_SHA256")
        ),
        sms_enabled=yes("SMS_ENABLED"),
        gemini_key=get("GEMINI_API_KEY"),
        gemini_model=get("GEMINI_MODEL", "gemini-3.5-flash-lite"),
        gemini_free_confirmed=yes("GEMINI_FREE_TIER_CONFIRMED"),
        gemini_terms_confirmed=yes("GEMINI_TERMS_ELIGIBLE"),
        resend_key=cloud("RESEND_API_KEY") if public else get("RESEND_API_KEY"),
        resend_from=cloud("RESEND_FROM") if public else get("RESEND_FROM"),
        sms_provider=get("SMS_PROVIDER", "none").lower(),
        textbelt_key=get("TEXTBELT_API_KEY"),
        textbelt_regions=frozenset(
            part.strip().upper()
            for part in get("TEXTBELT_ALLOWED_REGIONS").split(",")
            if part.strip()
        ),
        vonage_key=get("VONAGE_API_KEY"),
        vonage_secret=get("VONAGE_API_SECRET"),
        vonage_from=get("VONAGE_FROM"),
        database_url=get("DATABASE_URL"),
        key_database_url=get("KEY_DATABASE_URL"),
        live_enabled=yes("LIVE_NOTIFICATIONS_ENABLED"),
        spending_authorized=yes("NOTIFICATION_SPENDING_AUTHORIZED"),
        destination_hashes=frozenset(get("AUTHORIZED_DESTINATION_HASHES").split(",")) - {""},
    )
