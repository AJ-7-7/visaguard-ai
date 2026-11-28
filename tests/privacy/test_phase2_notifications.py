import threading
from datetime import UTC, date, datetime, timedelta

import pytest
from cryptography.exceptions import InvalidTag

from visaguard.config import Settings
from visaguard.durable import MemoryNotificationStore, PostgresNotificationStore, seal, unseal
from visaguard.models import Admission
from visaguard.notifications import (
    SAMPLES,
    NotificationService,
    management_code,
    parse_management_code,
)
from visaguard.providers import Delivery, SimulatedChannel
from visaguard.runtime import build_service
from visaguard.scheduling import SchedulePreferences
from visaguard.session import PrivateSession
from visaguard.storage import AccessDenied

pytestmark = pytest.mark.future_sms

NOW = datetime(2028, 2, 1, 0, tzinfo=UTC)
ADMISSION = Admission(
    classification="B-2", arrival=date(2028, 1, 1), admit_until=date(2028, 3, 1), confirmed=True
)


def fixture(verified=True):
    service = build_service(Settings(sms_enabled=True))
    owner = service.create(ADMISSION, SchedulePreferences(), NOW)
    if verified:
        for name, destination in SAMPLES.items():
            state, code = service.request_verification(*owner, name, destination, True, NOW)
            assert state == "simulated"
            assert service.verify(*owner, name, code, NOW)
    return service, owner


def first_due(service, owner):
    return datetime.fromisoformat(service.read(*owner, NOW)["schedule"][0]["due"])


def test_channel_failures_independent_and_restart_deduplication():
    service, owner = fixture()
    service.providers["sms"].fail = True
    due = first_due(service, owner)
    counts = service.dispatch(due)
    assert counts["simulated"] == 1 and counts["failed"] == 1
    restarted = NotificationService(service.store, service.providers, sms_enabled=True)
    assert restarted.dispatch(due)["simulated"] == 0
    payload = service.read(*owner, due)
    assert payload["channels"]["email"]["jobs"][0]["status"] == "simulated"
    assert payload["channels"]["sms"]["jobs"][0]["status"] == "failed"


def test_otp_expiration_attempt_limits_replay_and_channel_binding():
    service, owner = fixture(False)
    _, email_code = service.request_verification(*owner, "email", SAMPLES["email"], True, NOW)
    assert not service.verify(*owner, "sms", email_code, NOW)
    for _ in range(5):
        assert not service.verify(*owner, "email", "wrong", NOW)
    assert not service.verify(*owner, "email", email_code, NOW)
    with pytest.raises(ValueError, match="minute"):
        service.request_verification(*owner, "email", SAMPLES["email"], True, NOW)
    later = NOW + timedelta(minutes=1)
    _, code = service.request_verification(*owner, "email", SAMPLES["email"], True, later)
    assert not service.verify(*owner, "email", code, later + timedelta(minutes=10))
    _, code = service.request_verification(
        *owner, "email", SAMPLES["email"], True, later + timedelta(minutes=11)
    )
    assert service.verify(*owner, "email", code, later + timedelta(minutes=11))
    assert not service.verify(*owner, "email", code, later + timedelta(minutes=11))


def test_verification_requires_channel_consent_and_simulation_sample():
    service, owner = fixture(False)
    with pytest.raises(PermissionError):
        service.request_verification(*owner, "email", SAMPLES["email"], False, NOW)
    with pytest.raises(PermissionError):
        service.request_verification(*owner, "email", "real@example.com", True, NOW)
    service.providers["sms"].fail = True
    state, _ = service.request_verification(*owner, "sms", SAMPLES["sms"], True, NOW)
    assert state == "failed"
    assert service.read(*owner, NOW)["channels"]["sms"]["challenge"] is None
    assert service.dispatch(first_due(service, owner))["simulated"] == 0


def test_pause_resume_stop_one_then_neither():
    service, owner = fixture()
    due = first_due(service, owner)
    service.set_paused(*owner, True, NOW)
    assert service.dispatch(due)["simulated"] == 0
    service.set_paused(*owner, False, due)
    service.stop_channel(*owner, "email", due)
    assert service.dispatch(due)["simulated"] == 1
    service.stop_channel(*owner, "sms", due)
    assert service.read(*owner, due)["channels"] == {}


def test_update_cancels_jobs_and_preserves_retention_and_consent():
    service, owner = fixture()
    due = first_due(service, owner)
    service.dispatch(due)
    updated = ADMISSION.model_copy(update={"admit_until": date(2028, 4, 1)})
    service.update(*owner, updated, SchedulePreferences(frequency="daily"), due)
    payload = service.read(*owner, due)
    assert payload["generation"] == 2 and payload["deadline"] == "2028-04-01"
    assert all(
        j["id"]
        != due.astimezone(__import__("zoneinfo").ZoneInfo("America/New_York")).date().isoformat()
        for j in payload["channels"]["email"]["jobs"]
    )
    assert service.dispatch(due)["simulated"] == 0
    assert payload["created"] == NOW.isoformat()
    with pytest.raises(ValueError):
        service.update(
            *owner, ADMISSION.model_copy(update={"confirmed": False}), SchedulePreferences(), due
        )


def test_worker_missed_windows_and_crash_markers():
    service, owner = fixture()
    due = first_due(service, owner)
    assert service.dispatch(due + timedelta(hours=13))["simulated"] == 0
    with service.store.locked(*owner) as record:
        assert record.payload["channels"]["email"]["jobs"][0]["status"] == "missed"
        record.payload["channels"]["email"]["jobs"][1]["status"] = "sending"
        record.save()
    service.dispatch(due + timedelta(days=20))
    # Retention clean-up may erase after deadline+7; this date remains inside it.
    payload = service.read(*owner, due + timedelta(days=20))
    assert payload["channels"]["email"]["jobs"][1]["status"] == "unknown"


def test_retry_bounded_and_payload_key_stable():
    service, owner = fixture()
    calls = []

    class Retry:
        def send(self, destination, body, key):
            calls.append((body, key))
            return Delivery("retry", retry_after=1)

    service.providers["email"] = Retry()
    service.stop_channel(*owner, "sms", NOW)
    due = first_due(service, owner)
    for delay in [0, 5, 15, 30]:
        service.dispatch(due + timedelta(minutes=delay))
    assert len(calls) == 3 and len(set(calls)) == 1
    assert service.read(*owner, due)["channels"]["email"]["jobs"][0]["status"] == "failed"


def test_unauthorized_read_delete_dispatch_update_and_return():
    service, owner = fixture()
    code = management_code(*owner)
    assert parse_management_code(code) == owner
    for invalid in ["", "record.secret", "x" * 100]:
        with pytest.raises(AccessDenied):
            parse_management_code(invalid)
    for operation in [
        lambda: service.read(owner[0], "wrong", NOW),
        lambda: service.delete(owner[0], "wrong"),
        lambda: service.set_paused(owner[0], "wrong", True, NOW),
        lambda: service.dispatch(NOW, owner[0], "wrong"),
    ]:
        with pytest.raises(AccessDenied):
            operation()
    assert service.read(*owner, NOW)


def test_deletion_erases_contacts_challenges_keys_and_all_jobs():
    service, owner = fixture()
    _, code = service.request_verification(
        *owner, "email", SAMPLES["email"], True, NOW + timedelta(minutes=1)
    )
    assert service.delete(*owner)
    assert not service.store.ids() and not service.store.vault.keys
    assert service.delete(*owner)
    assert service.dispatch(NOW + timedelta(days=20))["simulated"] == 0
    with pytest.raises(AccessDenied):
        service.verify(*owner, "email", code, NOW)


def test_delete_still_revokes_when_state_write_fails(monkeypatch):
    service, owner = fixture()
    monkeypatch.setattr(service.store.vault, "_write", lambda *_: (_ for _ in ()).throw(OSError()))
    assert service.delete(*owner)
    assert not service.store.vault.keys and not service.store.ids()


def test_failed_removal_revokes_and_retry_finishes(monkeypatch):
    service, owner = fixture()
    remove = service.store.vault._remove
    monkeypatch.setattr(service.store.vault, "_remove", lambda *_: (_ for _ in ()).throw(OSError()))
    with pytest.raises(OSError):
        service.delete(*owner)
    assert not service.store.vault.keys
    with pytest.raises(AccessDenied):
        service.read(*owner, NOW)
    monkeypatch.setattr(service.store.vault, "_remove", remove)
    assert service.delete(*owner)


def test_deletion_serializes_with_send():
    service, owner = fixture()
    due = first_due(service, owner)
    entered, release, deleted = threading.Event(), threading.Event(), threading.Event()

    class Slow:
        def send(self, *args):
            entered.set()
            assert release.wait(2)
            return Delivery("simulated")

    service.providers["email"] = Slow()
    worker = threading.Thread(target=lambda: service.dispatch(due))
    worker.start()
    assert entered.wait(2)
    remover = threading.Thread(target=lambda: (service.delete(*owner), deleted.set()))
    remover.start()
    assert not deleted.wait(0.05)
    release.set()
    worker.join(2)
    remover.join(2)
    assert deleted.is_set() and not service.store.ids()
    assert service.dispatch(due)["simulated"] == 0


def test_expiry_and_private_session_cleanup():
    service, owner = fixture()
    session = PrivateSession(start_timer=False)
    session.reminder_binding = (service, owner)
    session.data["sample"] = "temporary"
    session.maintain(monotonic=session.last_activity + 1201)
    assert not session.data and not service.store.ids()
    service, owner = fixture()
    session = PrivateSession(start_timer=False)
    session.reminder_binding = (service, owner)
    # Model a durable store for the session-lifetime contract only; no real contact data.
    service.store.persistent = True
    session.maintain(monotonic=session.last_activity + 1201)
    assert session.reminder_binding is None and service.store.ids()
    expired = datetime.fromisoformat(service.read(*owner, NOW)["expires"])
    assert service.dispatch(expired)["expired"] == 1
    assert not service.store.ids()


def test_encrypted_payload_integrity_and_storage_configuration():
    key = b"k" * 32
    encrypted = seal(key, "record", {"contact": "visitor@example.invalid"})
    assert b"visitor" not in encrypted
    assert unseal(key, "record", encrypted)["contact"] == "visitor@example.invalid"
    with pytest.raises(InvalidTag):
        unseal(key, "other-record", encrypted)
    for data_url, key_url in [
        ("sqlite://", "sqlite://"),
        ("postgresql://a/b?sslmode=require", "postgresql://a/b?sslmode=require"),
        ("postgresql://a/b", "postgresql://a/c"),
    ]:
        with pytest.raises(ValueError):
            PostgresNotificationStore(data_url, key_url)
    with pytest.raises(ValueError):
        NotificationService(
            MemoryNotificationStore(), {"email": SimulatedChannel("email")}, live=True
        )
    with pytest.raises(ValueError):
        build_service(Settings(), persistent=True)


def test_live_verification_returns_no_code_and_status_poll_is_bounded():
    # All addresses are reserved examples; this is a transport-mocked protocol test.
    import re

    calls = []

    class Email:
        def send(self, destination, body, key):
            calls.append(body)
            return Delivery("accepted", "opaque-id")

        def delivery_status(self, provider_id):
            calls.append("status")
            return "delivered"

    store = MemoryNotificationStore()
    store.persistent = True
    service = NotificationService(store, {"email": Email()}, live=True)
    owner = service.create(ADMISSION, SchedulePreferences(), NOW)
    state, exposed_code = service.request_verification(
        *owner, "email", "visitor@example.com", True, NOW
    )
    assert state == "accepted" and exposed_code is None
    code = re.search(r"\b\d{6}\b", calls[0]).group()
    assert service.verify(*owner, "email", code, NOW)
    due = first_due(service, owner)
    service.dispatch(due)
    service.refresh_email_status(*owner, due)
    service.refresh_email_status(*owner, due + timedelta(seconds=1))
    assert calls.count("status") == 1
    payload = service.read(*owner, due)
    assert payload["channels"]["email"]["jobs"][0]["delivery_status"] == "delivered"
    service.delete(*owner)


def test_sms_exception_before_email_and_provider_change_do_not_duplicate():
    service, owner = fixture()

    class Broken:
        def send(self, *args):
            raise TimeoutError("private")

    service.providers["sms"] = Broken()
    with service.store.locked(*owner) as record:
        channels = record.payload["channels"]
        record.payload["channels"] = {"sms": channels["sms"], "email": channels["email"]}
        record.save()
    due = first_due(service, owner)
    result = service.dispatch(due)
    assert result["simulated"] == 1 and result["unknown"] == 1
    service.providers["sms"] = SimulatedChannel("sms")
    assert service.dispatch(due)["simulated"] == 0
    assert service.read(*owner, due)["channels"]["sms"]["jobs"][0]["status"] == "unknown"
    service.delete(*owner)


def test_textbelt_worker_bounds_retry_restart_status_and_erasure():
    import httpx

    from visaguard.providers import TextbeltProvider, destination_hash

    calls = []

    def handler(request):
        calls.append(request.method)
        if request.method == "GET":
            return httpx.Response(200, json={"status": "DELIVERED"})
        return httpx.Response(200, json={"success": True, "textId": "123"})

    service, owner = fixture()
    provider = TextbeltProvider(
        Settings(
            textbelt_key="fake",
            sms_enabled=True,
            live_enabled=True,
            spending_authorized=True,
            textbelt_regions=frozenset({"US"}),
            destination_hashes=frozenset({destination_hash("sms", SAMPLES["sms"])}),
        ),
        httpx.Client(transport=httpx.MockTransport(handler)),
    )
    service.providers["sms"] = provider
    due = first_due(service, owner)
    assert service.dispatch(due)["accepted"] == 1
    restarted = NotificationService(service.store, service.providers, sms_enabled=True)
    assert restarted.dispatch(due)["accepted"] == 0
    # Contract-only live store flag; all contacts are reserved synthetic samples.
    service.live = True
    service.refresh_channel_status(*owner, "sms", due)
    assert service.read(*owner, due)["channels"]["sms"]["jobs"][0]["delivery_status"] == "delivered"
    assert calls == ["POST", "GET"] and provider.attempted
    service.delete(*owner)
    assert not provider.attempted and not service.store.ids() and not service.store.vault.keys
