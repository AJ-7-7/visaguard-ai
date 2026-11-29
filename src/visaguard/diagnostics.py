"""Developer-only, read-only probes. Results contain states, never account objects."""

from urllib.parse import quote

import httpx

from visaguard import config as feature_config
from visaguard.config import Settings
from visaguard.phone import normalize_email, parse_phone
from visaguard.providers import destination_hash, textbelt_error


def inspect_config(config: Settings) -> dict:
    return {
        "gemini": {
            "configured": bool(config.gemini_key),
            "state": "configured" if config.gemini_key else "unavailable",
            "generation": "enabled" if config.ai_enabled else "restricted",
            "free_tier_confirmed": config.gemini_free_confirmed,
            "terms_confirmed": config.gemini_terms_confirmed,
            "public_mode": config.public_mode,
            "public_audience_approved": config.gemini_public_approved,
            "blockers": list(config.ai_blockers),
            "authentication": "not checked",
        },
        "resend": {
            "configured": bool(config.resend_key),
            "state": "configured" if config.resend_key else "unavailable",
            "sender": "configured" if config.resend_from else "unavailable",
            "sender_authorized": "not established",
            "authentication": "not checked",
        },
        "textbelt": {
            "configured": bool(config.textbelt_key),
            "state": "configured" if config.textbelt_key else "unavailable",
            "key_type": "public demonstration"
            if config.textbelt_key == "textbelt"
            else "private"
            if config.textbelt_key
            else "absent",
            "route_allowlist": "configured" if config.textbelt_regions else "unavailable",
            "authentication": "not checked",
            "recipient_delivery": "not tested",
        },
        "vonage": {
            "configured": bool(config.vonage_key and config.vonage_secret),
            "state": "configured" if config.vonage_key and config.vonage_secret else "unavailable",
            "sender": "configured" if config.vonage_from else "unavailable",
            "authentication": "not checked",
        },
        "database": {
            "state": "configured" if config.database_url else "unavailable",
            "key_store": "configured" if config.key_database_url else "unavailable",
        },
        "notifications": {
            "state": "restricted"
            if not (
                config.live_enabled and config.spending_authorized and config.destination_hashes
            )
            else "configured",
            "live_test": "not performed",
            "live_send_flag": config.live_enabled,
            "spending_authorized": config.spending_authorized,
            "recipient_allowlist": "configured" if config.destination_hashes else "unavailable",
            "sms": "disabled for this release",
            "sms_enabled_flag": config.sms_enabled,
        },
    }


def connection_check(config: Settings, client: httpx.Client | None = None) -> dict:
    result = inspect_config(config)
    own = client is None
    client = client or httpx.Client(timeout=12, follow_redirects=False)
    try:
        if config.gemini_key:
            try:
                response = client.get(
                    "https://generativelanguage.googleapis.com/v1beta/models",
                    headers={"x-goog-api-key": config.gemini_key},
                    params={"pageSize": 100},
                )
                result["gemini"]["state"] = (
                    "connection verified" if response.status_code == 200 else "restricted"
                )
                result["gemini"]["authentication"] = (
                    "successful" if response.status_code == 200 else "not established"
                )
                if response.status_code == 200:
                    names = {m.get("name") for m in response.json().get("models", [])}
                    result["gemini"]["selected_model"] = (
                        "available" if f"models/{config.gemini_model}" in names else "not confirmed"
                    )
                result["gemini"]["billing_tier"] = "requires account review"
            except (httpx.HTTPError, ValueError, TypeError, AttributeError):
                result["gemini"]["state"] = "unavailable"
        if config.resend_key:
            try:
                response = client.get(
                    "https://api.resend.com/domains",
                    headers={"Authorization": f"Bearer {config.resend_key}"},
                )
                result["resend"]["state"] = (
                    "connection verified" if response.status_code == 200 else "restricted"
                )
                result["resend"]["authentication"] = (
                    "successful" if response.status_code == 200 else "not established"
                )
                if response.status_code == 200:
                    domains = response.json().get("data", [])
                    result["resend"]["verified_domain"] = (
                        "present"
                        if any(d.get("status") == "verified" for d in domains)
                        else "not found"
                    )
                else:
                    result["resend"]["domain_probe"] = "not permitted or unavailable"
                    if response.json().get("name") == "restricted_api_key":
                        result["resend"]["restriction"] = "sending-only key cannot list domains"
                        result["resend"]["authentication"] = "recognized restricted key"
                result["resend"]["recipient_delivery"] = "not tested"
            except (httpx.HTTPError, ValueError, TypeError, AttributeError):
                result["resend"]["state"] = "unavailable"
        if feature_config.SMS_RELEASE_AVAILABLE and config.sms_enabled and config.textbelt_key:
            try:
                # Textbelt requires the key in this path. Never log URLs or exceptions.
                response = client.get(
                    "https://textbelt.com/quota/" + quote(config.textbelt_key, safe="")
                )
                data = response.json()
                valid = response.status_code == 200 and data.get("success") is True
                result["textbelt"]["state"] = "connection verified" if valid else "restricted"
                result["textbelt"]["authentication"] = (
                    "public demo key recognized"
                    if valid and config.textbelt_key == "textbelt"
                    else "successful"
                    if valid
                    else "not established"
                )
                quota = data.get("quotaRemaining")
                result["textbelt"]["quota"] = (
                    "available"
                    if type(quota) is int and quota > 0
                    else "exhausted"
                    if quota == 0
                    else "unknown"
                )
                if not valid:
                    result["textbelt"]["category"] = textbelt_error(data)
            except (httpx.HTTPError, ValueError, TypeError, AttributeError):
                result["textbelt"]["state"] = "unavailable"
        if (
            feature_config.SMS_RELEASE_AVAILABLE
            and config.sms_enabled
            and config.sms_provider == "vonage"
            and config.vonage_key
            and config.vonage_secret
        ):
            try:
                response = client.get(
                    "https://rest.nexmo.com/account/get-balance",
                    auth=(config.vonage_key, config.vonage_secret),
                )
                valid = response.status_code == 200 and "value" in response.json()
                result["vonage"]["http_status"] = response.status_code
                result["vonage"]["state"] = "connection verified" if valid else "restricted"
                result["vonage"]["authentication"] = "successful" if valid else "not established"
                if not valid:
                    data = response.json()
                    detail = (
                        str(data.get("error-code", ""))
                        + " "
                        + str(data.get("error-code-label", ""))
                        + " "
                        + str(data.get("error", ""))
                        + " "
                        + str(data.get("title", ""))
                    )
                    detail = detail.casefold()
                    result["vonage"]["category"] = (
                        "account_restricted"
                        if any(
                            word in detail
                            for word in ("suspend", "disabled", "barred", "account restricted")
                        )
                        else "authentication_rejected"
                        if response.status_code == 401 or "credential" in detail
                        else "access_denied"
                        if response.status_code == 403
                        else "provider_rejected"
                    )
                result["vonage"]["trial_and_verified_recipients"] = "requires dashboard review"
                result["vonage"]["recipient_delivery"] = "not tested"
            except (httpx.HTTPError, ValueError, TypeError, AttributeError):
                result["vonage"]["state"] = "unavailable"
        return result
    finally:
        if own:
            client.close()


def notification_preflight(
    config: Settings, channel: str, destination: str, *, verified=False
) -> dict:
    """Local inspection only. Never return the destination, its hash, or sender."""
    report = {
        "recipient_format": "invalid",
        "recipient_verified": verified,
        "recipient_authorized": False,
        "sender_authorized": "not established",
        "submitted": False,
        "accepted": False,
        "delivery": "not attempted",
        "blockers": [],
    }
    try:
        if channel == "email":
            destination = normalize_email(destination)
        elif channel == "sms":
            phone = parse_phone(destination, sms=True)
            destination = phone.e164
        else:
            raise ValueError("Unsupported channel")
        report["recipient_format"] = "valid"
        report["recipient_authorized"] = (
            destination_hash(channel, destination) in config.destination_hashes
        )
    except ValueError:
        report["blockers"].append("invalid_destination")
    if not config.live_enabled:
        report["blockers"].append("live_send_disabled")
    if not config.spending_authorized:
        report["blockers"].append("spending_not_authorized")
    if not report["recipient_authorized"]:
        report["blockers"].append("recipient_not_authorized")
    if channel == "email":
        if not config.resend_key:
            report["blockers"].append("missing_credentials")
        if not config.resend_from:
            report["blockers"].append("missing_sender")
    elif channel == "sms":
        if not (feature_config.SMS_RELEASE_AVAILABLE and config.sms_enabled):
            report["blockers"].append("sms_disabled")
        if config.sms_provider == "textbelt":
            if not config.textbelt_key:
                report["blockers"].append("missing_credentials")
            if (
                report["recipient_format"] == "valid"
                and phone.region not in config.textbelt_regions
            ):
                report["blockers"].append("destination_not_allowlisted")
        elif config.sms_provider == "vonage":
            if not (config.vonage_key and config.vonage_secret):
                report["blockers"].append("missing_credentials")
            if not config.vonage_from:
                report["blockers"].append("missing_sender")
        else:
            report["blockers"].append("provider_unavailable")
    report["reminder_blocked_until_verified"] = not verified
    report["persistent_scheduling"] = (
        "configured_unvalidated" if config.persistent_ready else "unavailable"
    )
    return report
