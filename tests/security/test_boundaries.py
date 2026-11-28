from datetime import date

import pytest
from cryptography.exceptions import InvalidTag
from sqlalchemy import select

from visaguard.reminders import DISCREET_MESSAGE, message_body


def test_discreet_default_and_explicit_detail_opt_in(admission, now):
    default = message_body(admission.admit_until, now, admission.timezone, False)
    detailed = message_body(admission.admit_until, now, admission.timezone, True)
    assert default == DISCREET_MESSAGE
    assert "2026-12-27" not in default and "B-2" not in default
    assert "2026-12-27" in detailed and "remaining: 30" in detailed


def test_ciphertext_tampering_detected(service, active, now):
    with service.vault.engine.begin() as conn:
        ciphertext = conn.execute(select(service.vault.records.c.ciphertext)).scalar_one()
        tampered = ciphertext[:-1] + bytes([ciphertext[-1] ^ 1])
        conn.execute(service.vault.records.update().values(ciphertext=tampered))
    with pytest.raises(InvalidTag):
        service.vault.read(*active, now)
    # Deletion fails closed if the corrupt record cannot be decoded, then retries removal.
    assert not service.delete(*active).complete
    assert service.vault.read(*active, now) is None
    assert service.delete(*active).complete


def test_rotation_failure_preserves_previous_readability(service, active, now, monkeypatch):
    old_key = service.vault.keys[active[0]]

    def fail(*args):
        raise OSError("Synthetic storage outage")

    monkeypatch.setattr(service.vault, "_write", fail)
    with pytest.raises(OSError):
        service.vault.rotate_key(*active)
    assert old_key == service.vault.keys[active[0]]
    assert service.vault.read(*active, now)["admission"]["admit_until"] == str(date(2026, 12, 27))


def test_maintenance_revokes_corrupt_record_and_finishes_cleanup(service, active, now, monkeypatch):
    def corrupt(*args):
        raise InvalidTag

    monkeypatch.setattr(service.vault, "_read", corrupt)
    assert service.expire(now) == 1
    assert not service.vault.contains(active[0]) and active[0] not in service.vault.keys
