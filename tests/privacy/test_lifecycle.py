import threading
from datetime import datetime, timedelta

import pytest
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from sqlalchemy import select

from visaguard.lifecycle import ReminderService
from visaguard.models import ReminderPreferences
from visaguard.reminders import SimulationProvider, schedule
from visaguard.session import PrivateSession
from visaguard.storage import AccessDenied, SyntheticVault


def next_due(service, active, now):
    return datetime.fromisoformat(service.vault.read(*active, now)["jobs"][0]["due"])


def test_private_session_has_no_persistence(admission, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    session = PrivateSession(start_timer=False)
    session.data["admission"] = admission
    assert session.service is None and session.tracking is None
    assert list(tmp_path.rglob("*")) == []
    session.clear()
    assert not session.data


def test_cross_session_isolation(admission):
    a, b = PrivateSession(start_timer=False), PrivateSession(start_timer=False)
    a.data["admission"] = admission
    assert "admission" not in b.data
    assert a.enable_demo_reminders().vault is not b.enable_demo_reminders().vault
    a.close()
    b.close()


def test_encrypted_sensitive_fields(service, active, now):
    with service.vault.engine.connect() as conn:
        blob = conn.execute(select(service.vault.records.c.ciphertext)).scalar_one()
    for field in [b"visitor@example.invalid", b"2026-12-27", b"B-2", b"America/New_York"]:
        assert field not in blob
    assert service.vault.read(*active, now)["destination"] == "visitor@example.invalid"
    assert "arrival" not in service.vault.read(*active, now)["admission"]


@pytest.mark.parametrize("operation", ["read", "delete", "pause", "update", "dispatch", "rotate"])
def test_unauthorized_operations(service, active, now, admission, operation):
    rid, _ = active
    bad = (rid, "unrelated-session-capability")
    with pytest.raises(AccessDenied):
        match operation:
            case "read":
                service.vault.read(*bad, now)
            case "delete":
                service.delete(*bad)
            case "pause":
                service.pause(*bad, True, now)
            case "update":
                service.update(*bad, admission, now)
            case "dispatch":
                service.dispatch(*bad, now)
            case "rotate":
                service.vault.rotate_key(*bad)
    assert service.vault.read(*active, now) is not None


def test_consent_verification_expiry_replay(service, admission, now):
    token = service.issue_verification(now)
    with pytest.raises(PermissionError):
        service.activate(admission, False, token, now)
    with pytest.raises(PermissionError):
        service.activate(admission, True, token, now + timedelta(minutes=11))
    token = service.issue_verification(now)
    active = service.activate(admission, True, token, now)
    with pytest.raises(PermissionError):
        service.activate(admission, True, token, now)
    service.delete(*active)
    for _ in range(5):
        service.issue_verification(now)
    with pytest.raises(ValueError, match="rate limit"):
        service.issue_verification(now)


def test_idempotent_simulation_and_pause(service, active, now):
    due = next_due(service, active, now)
    assert service.dispatch(*active, now)["simulated"] == 0
    service.pause(*active, True, now)
    assert service.dispatch(*active, due)["simulated"] == 0
    service.pause(*active, False, now)
    assert service.dispatch(*active, due)["simulated"] == 1
    assert service.dispatch(*active, due)["simulated"] == 0
    assert len(service.provider.sent) == 1


def test_retry_failure_and_recovery(service, active, now):
    due = next_due(service, active, now)
    service.provider.fail = True
    assert service.dispatch(*active, due)["failed"] == 1
    assert service.dispatch(*active, due)["failed"] == 0
    service.provider.fail = False
    assert service.dispatch(*active, due + timedelta(minutes=5))["simulated"] == 1


def test_bounded_failed_attempts(service, active, now):
    due = next_due(service, active, now)
    service.provider.fail = True
    for elapsed in [0, 5, 15]:
        service.dispatch(*active, due + timedelta(minutes=elapsed))
    first = service.vault.read(*active, now)["jobs"][0]
    assert first["status"] == "failed" and first["attempts"] == 3
    assert service.dispatch(*active, due + timedelta(minutes=30))["failed"] == 0


@pytest.mark.parametrize("reason", ["departure", "manual", "unsubscribe"])
def test_verified_deletion(service, active, now, reason):
    service.dispatch(*active, next_due(service, active, now))
    assert service.delete(*active).complete
    assert not service.vault.contains(active[0])
    assert active[0] not in service.vault.keys and active[0] not in service.vault.owners
    assert not service.provider.sent and not service.verifications
    with pytest.raises(AccessDenied):
        service.vault.read(*active, now)
    with pytest.raises(AccessDenied):
        service.dispatch(*active, now + timedelta(days=7))
    assert service.delete(*active).complete


def test_partial_deletion_retry_revokes_access(service, active, now, monkeypatch):
    original = service.vault._remove

    def fail(record_id):
        raise OSError("synthetic storage outage")

    monkeypatch.setattr(service.vault, "_remove", fail)
    result = service.delete(*active)
    assert not result.complete and service.vault.contains(active[0])
    assert service.vault.read(*active, now) is None
    assert service.dispatch(*active, now + timedelta(days=10))["simulated"] == 0
    monkeypatch.setattr(service.vault, "_remove", original)
    assert service.delete(*active).complete


def test_first_deletion_write_failure_still_blocks_sends(service, active, now, monkeypatch):
    def fail(*args):
        raise OSError("storage unavailable")

    monkeypatch.setattr(service.vault, "_write", fail)
    assert not service.delete(*active).complete
    assert service.vault.read(*active, now) is None
    assert service.dispatch(*active, now)["simulated"] == 0
    assert service.delete(*active).complete  # revoked key means retry needs only row removal


def test_retention_expiry_and_failed_cleanup_retry(service, active, now, monkeypatch):
    payload = service.vault.read(*active, now)
    expiry = datetime.fromisoformat(payload["expires"])
    assert expiry <= now + timedelta(days=180)
    original = service.vault._remove

    def fail(*args):
        raise OSError("storage unavailable")

    monkeypatch.setattr(service.vault, "_remove", fail)
    assert service.expire(expiry) == 0
    assert service.vault.read(*active, expiry) is None
    monkeypatch.setattr(service.vault, "_remove", original)
    assert service.expire(expiry) == 1
    assert not service.vault.contains(active[0])


def test_deadline_update_reschedules(admission, service, active, now):
    before = service.vault.read(*active, now)
    new = admission.model_copy(update={"admit_until": admission.admit_until + timedelta(days=20)})
    service.update(*active, new, now)
    after = service.vault.read(*active, now)
    assert before["jobs"] != after["jobs"]
    assert after["generation"] == 2
    assert after["created"] == before["created"]
    with pytest.raises(ValueError):
        service.update(*active, new.model_copy(update={"confirmed": False}), now)


def test_deleted_backup_ciphertext_cannot_be_opened(service, active, now):
    with service.vault.engine.connect() as conn:
        backup = conn.execute(select(service.vault.records.c.ciphertext)).scalar_one()
    rid = active[0]
    assert service.delete(*active).complete
    with service.vault.engine.begin() as conn:
        conn.execute(service.vault.records.insert().values(id=rid, ciphertext=backup))
    assert service.vault._read(rid) is None
    with pytest.raises(AccessDenied):
        service.vault.read(*active, now)
    with pytest.raises(InvalidTag):
        AESGCM(AESGCM.generate_key(bit_length=256)).decrypt(backup[:12], backup[12:], rid.encode())


def test_restart_clears_orphaned_ciphertext(tmp_path, admission, now):
    url = f"sqlite:///{tmp_path / 'synthetic.sqlite'}"
    first = ReminderService(SyntheticVault(url))
    rid, cap = first.activate(admission, True, first.issue_verification(now), now)
    first.vault.engine.dispose()
    second = SyntheticVault(url)
    assert not second.contains(rid)
    with pytest.raises(AccessDenied):
        second.read(rid, cap, now)
    second.engine.dispose()


def test_key_rotation(service, active, now):
    before = service.vault.keys[active[0]]
    service.vault.rotate_key(*active)
    assert before != service.vault.keys[active[0]]
    assert service.vault.read(*active, now) is not None


def test_deletion_serializes_with_active_worker(service, active, now):
    started, release, deleted = threading.Event(), threading.Event(), threading.Event()
    original = service.provider.send
    calls = []

    def slow_send(destination, body, key):
        started.set()
        assert release.wait(3)
        calls.append(key)
        return original(destination, body, key)

    service.provider.send = slow_send
    due = next_due(service, active, now)
    worker = threading.Thread(target=lambda: service.dispatch(*active, due))
    result = []

    def erase():
        result.append(service.delete(*active))
        deleted.set()

    worker.start()
    assert started.wait(3)
    deleter = threading.Thread(target=erase)
    deleter.start()
    assert not deleted.wait(0.05)
    release.set()
    worker.join(3)
    deleter.join(3)
    assert deleted.is_set() and result[0].complete and len(calls) == 1
    with pytest.raises(AccessDenied):
        service.dispatch(*active, due + timedelta(days=30))
    assert len(calls) == 1


def test_session_expiry_clears_fields_and_reminders(admission, now):
    session = PrivateSession(start_timer=False)
    service = session.enable_demo_reminders()
    session.tracking = service.activate(admission, True, service.issue_verification(now), now)
    record_id = session.tracking[0]
    session.data.update(admission=admission, extraction="fictional", question="public guidance")
    session.maintain(now, session.last_activity + session.ttl)
    assert session.expired and not session.data and session.tracking is None
    assert record_id not in service.vault.keys and session.service is None


def test_timer_actually_expires():
    done = threading.Event()
    session = PrivateSession(ttl=0.04, start_timer=False)
    original = session.clear

    def clear(**kwargs):
        result = original(**kwargs)
        done.set()
        return result

    session.clear = clear
    session._arm()
    assert done.wait(2)
    session.close()


def test_no_sensitive_logs(service, active, now, caplog):
    service.dispatch(*active, next_due(service, active, now))
    service.delete(*active)
    for text in ["visitor@example.invalid", "2026-12-27", active[1], "B-2"]:
        assert text not in caplog.text


def test_real_delivery_and_persistence_blocked(admission, service, now):
    with pytest.raises(ValueError):
        service.activate(admission.model_copy(update={"synthetic": False}), True, "demo", now)
    with pytest.raises(ValueError):
        service.vault.create({"synthetic": False})
    with pytest.raises(ValueError):
        SimulationProvider().send("real@address.invalid", "message", "demo")
    with pytest.raises(ValueError):
        SyntheticVault("postgresql://disabled")


def test_schedule_dst_and_followup(admission, now):
    prefs = ReminderPreferences(follow_up=True)
    jobs = schedule(admission, now, prefs)
    assert jobs[-1]["id"] == "2026-12-28"
    assert len({j["id"] for j in jobs}) == len(jobs)
    assert jobs[0]["due"].endswith("14:00:00+00:00")
    spring = admission.model_copy(
        update={
            "arrival": admission.arrival.replace(year=2027, month=3, day=1),
            "admit_until": admission.admit_until.replace(year=2027, month=3, day=21),
        }
    )
    jobs = schedule(spring, now.replace(year=2027, month=3, day=1), prefs)
    assert any(j["due"].endswith("13:00:00+00:00") for j in jobs)
