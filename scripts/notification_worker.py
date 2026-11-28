"""Independent worker. No personal output. No database needed for --synthetic-smoke."""

import argparse
import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from visaguard.config import settings  # noqa: E402
from visaguard.durable import PostgresNotificationStore  # noqa: E402
from visaguard.models import Admission  # noqa: E402
from visaguard.notifications import SAMPLES  # noqa: E402
from visaguard.runtime import build_service  # noqa: E402
from visaguard.scheduling import SchedulePreferences  # noqa: E402


def smoke():
    now = datetime(2026, 11, 1, 0, tzinfo=UTC)
    service = build_service(settings())
    admission = Admission(
        classification="B-2",
        arrival=now.date(),
        admit_until=now.date() + timedelta(days=30),
        confirmed=True,
    )
    owner = service.create(admission, SchedulePreferences(), now)
    for channel, destination in {"email": SAMPLES["email"]}.items():
        _, code = service.request_verification(*owner, channel, destination, True, now)
        assert service.verify(*owner, channel, code, now)
    due = datetime.fromisoformat(service.read(*owner, now)["schedule"][0]["due"])
    first = service.dispatch(due)
    restarted = type(service)(service.store, service.providers)
    second = restarted.dispatch(due)
    assert first["simulated"] == 1 and second["simulated"] == 0
    service.delete(*owner)
    assert not service.store.ids()
    return {
        "mode": "synthetic",
        "simulated": 1,
        "sms": "disabled",
        "duplicates": 0,
        "deletion": "verified",
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--synthetic-smoke", action="store_true")
    parser.add_argument("--migrate", action="store_true")
    parser.add_argument("--check-connections", action="store_true")
    parser.add_argument("--allow-authorized-live", action="store_true")
    args = parser.parse_args()
    if args.synthetic_smoke:
        print(json.dumps(smoke()))
        return 0
    config = settings()
    if not config.persistent_ready:
        print(
            json.dumps(
                {"state": "unavailable", "reason": "database and key store configuration required"}
            )
        )
        return 0
    try:
        if args.check_connections or args.migrate:
            store = PostgresNotificationStore(config.database_url, config.key_database_url)
            try:
                if args.check_connections:
                    print(json.dumps(store.check_connections()))
                else:
                    store.migrate()
                    print(json.dumps({"state": "schema prepared"}))
            finally:
                store.engine.dispose()
                store.key_engine.dispose()
            return 0
        live = args.allow_authorized_live and config.live_enabled
        if live and not config.scheduled_ready:
            print(
                json.dumps(
                    {
                        "state": "restricted",
                        "reason": "validated scheduling infrastructure required",
                    }
                )
            )
            return 2
        if config.live_enabled and not args.allow_authorized_live:
            print(
                json.dumps({"state": "restricted", "reason": "explicit live worker flag required"})
            )
            return 2
        service = build_service(config, persistent=True, live=live)
        print(json.dumps(service.dispatch(datetime.now(UTC))))
        return 0
    except Exception:
        print(
            json.dumps(
                {
                    "state": "unavailable",
                    "reason": "worker stopped; inspect configuration privately",
                }
            )
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
