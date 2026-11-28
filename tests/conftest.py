from datetime import UTC, date, datetime

import pytest

from visaguard.lifecycle import ReminderService
from visaguard.models import Admission
from visaguard.storage import SyntheticVault


@pytest.fixture(autouse=True)
def future_sms_contracts_only(request, monkeypatch):
    if request.node.get_closest_marker("future_sms"):
        from visaguard import config

        monkeypatch.setattr(config, "SMS_RELEASE_AVAILABLE", True)


@pytest.fixture(autouse=True)
def no_live_network_and_dispose_test_vaults(monkeypatch):
    """All automated tests are offline; clean test-created SQLite connections."""
    import socket

    engines = []
    original = SyntheticVault.__init__
    original_connect = socket.socket.connect

    def initialize(self, *args, **kwargs):
        original(self, *args, **kwargs)
        engines.append(self.engine)

    def forbidden(sock, address):
        # Windows asyncio uses a loopback socket pair for AppTest's local event loop.
        if isinstance(address, tuple) and address[0] in {"127.0.0.1", "::1"}:
            return original_connect(sock, address)
        raise AssertionError("Automated tests must mock network connections.")

    monkeypatch.setattr(SyntheticVault, "__init__", initialize)
    monkeypatch.setattr(socket.socket, "connect", forbidden)
    yield
    for engine in engines:
        engine.dispose()


@pytest.fixture
def now():
    return datetime(2026, 11, 27, 12, tzinfo=UTC)


@pytest.fixture
def admission():
    return Admission(
        classification="B-2",
        arrival=date(2026, 11, 1),
        admit_until=date(2026, 12, 27),
        confirmed=True,
    )


@pytest.fixture
def service():
    svc = ReminderService(SyntheticVault())
    yield svc
    svc.vault.engine.dispose()


@pytest.fixture
def active(service, admission, now):
    return service.activate(admission, True, service.issue_verification(now), now)
