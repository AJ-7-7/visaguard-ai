from datetime import UTC, date, datetime, timedelta

import httpx
import pytest

from visaguard.config import Settings
from visaguard.developer_test import DiagnosticSession
from visaguard.diagnostics import connection_check, notification_preflight
from visaguard.models import Admission
from visaguard.notifications import NotificationService
from visaguard.providers import TextbeltProvider, VonageProvider, destination_hash
from visaguard.runtime import build_service
from visaguard.scheduling import SchedulePreferences
from visaguard.session import PrivateSession

NOW = datetime(2026, 11, 28, 12, tzinfo=UTC)
ADMISSION = Admission(
    classification="B-2", arrival=date(2026, 11, 1), admit_until=date(2026, 12, 28), confirmed=True
)


def test_release_lock_blocks_direct_sms_even_with_all_configuration_enabled():
    config = Settings(
        sms_enabled=True,
        live_enabled=True,
        spending_authorized=True,
        destination_hashes=frozenset({destination_hash("sms", "+12025550123")}),
        textbelt_key="fake",
        vonage_key="fake",
        vonage_secret="fake",  # pragma: allowlist secret — synthetic test sentinel
        vonage_from="test",
    )
    client = httpx.Client(
        transport=httpx.MockTransport(lambda r: pytest.fail("SMS must not request network"))
    )
    for provider in (
        VonageProvider(config, client),
        TextbeltProvider(config, client, allow_demo_key=True),
    ):
        with pytest.raises(PermissionError, match="temporarily unavailable"):
            provider.send("+12025550123", "test", "one")
    service = build_service(config)
    assert TextbeltProvider(config, client).delivery_status("synthetic-id") == "unavailable"
    owner = service.create(ADMISSION, SchedulePreferences(), NOW)
    with pytest.raises(PermissionError, match="temporarily unavailable"):
        service.request_verification(*owner, "sms", "+12025550123", True, NOW)
    assert not service.verify(*owner, "sms", "123456", NOW)
    assert service.read(*owner, NOW)["channels"] == {}
    with pytest.raises(PermissionError):
        DiagnosticSession(
            config, "sms", "+12025550123", authorize_send=True, authorize_cost=True, client=client
        )
    report = connection_check(config, client)
    assert report["notifications"]["sms"] == "disabled for this release"
    service.delete(*owner)


@pytest.mark.parametrize("paused", [False, True])
def test_legacy_phone_and_jobs_removed_while_email_is_preserved(paused):
    service = build_service(Settings())
    owner = service.create(ADMISSION, SchedulePreferences(), NOW)
    _, code = service.request_verification(*owner, "email", "visitor@example.invalid", True, NOW)
    assert service.verify(*owner, "email", code, NOW)
    due = datetime.fromisoformat(service.read(*owner, NOW)["schedule"][0]["due"])
    with service.store.locked(*owner) as record:
        record.payload["channels"]["sms"] = {
            "destination": "+12025550123",
            "consent": True,
            "verified": True,
            "jobs": record.payload["schedule"],
            "challenge": {"digest": "sample"},
        }
        record.payload["state"] = "paused" if paused else "active"
        record.save()

    class Forbidden:
        def send(self, *args):
            pytest.fail("legacy SMS must not send")

    service.providers["sms"] = Forbidden()
    restarted = NotificationService(service.store, service.providers, sms_enabled=True)
    result = restarted.dispatch(due)
    assert result["simulated"] == (0 if paused else 1)
    payload = restarted.read(*owner, due)
    assert "sms" not in payload["channels"]
    assert payload["channels"]["email"]["verified"]
    assert restarted.dispatch(due)["simulated"] == 0
    restarted.delete(*owner)
    assert not service.store.ids() and not service.store.vault.keys


def test_email_change_cannot_reset_verification_rate_limits():
    service = build_service(Settings())
    owner = service.create(ADMISSION, SchedulePreferences(), NOW)
    service.request_verification(*owner, "email", "visitor@example.invalid", True, NOW)
    service.stop_channel(*owner, "email", NOW)
    with pytest.raises(ValueError, match="minute"):
        service.request_verification(*owner, "email", "visitor@example.invalid", True, NOW)
    for index in range(1, 5):
        instant = NOW + timedelta(minutes=index)
        service.request_verification(*owner, "email", "visitor@example.invalid", True, instant)
        service.stop_channel(*owner, "email", instant)
    with pytest.raises(ValueError, match="limit"):
        service.request_verification(
            *owner, "email", "visitor@example.invalid", True, NOW + timedelta(minutes=5)
        )
    service.delete(*owner)


@pytest.mark.parametrize("start", [0.00001, 0.1, 1.37, 190.37, 103857.666])
def test_session_expiry_exact_boundary_avoids_float_subtraction_loss(start):
    session = PrivateSession(start_timer=False)
    session.last_activity = start
    session.data["temporary"] = "synthetic"
    session.maintain(NOW, start + session.ttl - 0.00001)
    assert not session.expired
    session.maintain(NOW, start + session.ttl)
    assert session.expired and not session.data


@pytest.mark.parametrize(
    "channel,destination", [("email", "bad@"), ("sms", "123"), ("push", "none")]
)
def test_invalid_preflight_never_authorizes_or_leaks_destination(channel, destination):
    report = notification_preflight(Settings(), channel, destination)
    assert "invalid_destination" in report["blockers"]
    assert not report["recipient_authorized"] and not report["submitted"]
    if channel == "sms":
        assert "sms_disabled" in report["blockers"]


@pytest.mark.parametrize("provider", ["textbelt", "vonage", "none"])
def test_disabled_sms_preflight_reports_missing_setup_without_network(provider):
    report = notification_preflight(Settings(sms_provider=provider), "sms", "+12025550123")
    assert "sms_disabled" in report["blockers"]
    assert not report["submitted"] and "+1202" not in str(report)
    if provider == "textbelt":
        assert "missing_credentials" in report["blockers"]
        assert "destination_not_allowlisted" in report["blockers"]
    elif provider == "vonage":
        assert "missing_sender" in report["blockers"]


@pytest.mark.parametrize("response", ["timeout", "malformed", "null"])
def test_read_only_provider_failure_is_sanitized_and_never_checks_sms(response):
    def transport(request):
        assert request.method == "GET"
        assert request.url.host in {"generativelanguage.googleapis.com", "api.resend.com"}
        if response == "timeout":
            raise httpx.ReadTimeout("private account details")
        return httpx.Response(
            200, text="private invalid response" if response == "malformed" else "null"
        )

    report = connection_check(
        Settings(gemini_key="fake", resend_key="fake", sms_enabled=True),
        httpx.Client(transport=httpx.MockTransport(transport)),
    )
    assert report["gemini"]["state"] == report["resend"]["state"] == "unavailable"
    assert "private" not in str(report)
