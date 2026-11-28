"""Demonstrate synthetic failure recovery, expiry and access denial without a network."""

import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from visaguard.lifecycle import ReminderService  # noqa: E402
from visaguard.storage import AccessDenied, SyntheticVault  # noqa: E402
from visaguard.synthetic import scenario  # noqa: E402


def main():
    now = datetime.now(UTC)
    admission, _ = scenario("A little time to plan", now.date())
    admission = admission.model_copy(update={"confirmed": True})
    service = ReminderService(SyntheticVault())
    record = service.activate(admission, True, service.issue_verification(now), now)
    results = {}
    try:
        service.vault.read(record[0], "wrong-capability", now)
    except AccessDenied:
        results["unauthorized_read_blocked"] = True
    original = service.vault._remove

    def outage(record_id):
        raise OSError("Synthetic cleanup outage")

    service.vault._remove = outage
    results["partial_deletion_reported_incomplete"] = not service.delete(*record).complete
    results["access_revoked_during_failure"] = service.vault.read(*record, now) is None
    results["no_send_after_revocation"] = service.dispatch(*record, now + timedelta(days=7)) == {
        "simulated": 0,
        "failed": 0,
    }
    service.vault._remove = original
    results["retry_verified_absence"] = service.delete(
        *record
    ).complete and not service.vault.contains(record[0])
    another = service.activate(admission, True, service.issue_verification(now), now)
    expires = datetime.fromisoformat(service.vault.read(*another, now)["expires"])
    results["expiry_removes_record"] = service.expire(expires) == 1 and not service.vault.contains(
        another[0]
    )
    service.vault.engine.dispose()
    assert all(results.values())
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
