from visaguard.session import PrivateSession


def test_timer_rearms_after_transient_failure(monkeypatch):
    session = PrivateSession(start_timer=False)
    armed = []

    def fail():
        raise OSError("synthetic maintenance outage")

    monkeypatch.setattr(session, "maintain", fail)
    monkeypatch.setattr(session, "_arm", lambda: armed.append(True))
    session._tick()
    assert session.maintenance_failures == 1 and armed == [True]
    session.close()
