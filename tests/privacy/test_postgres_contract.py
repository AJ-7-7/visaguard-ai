"""SQL transport doubles test repository semantics; not a deployed PostgreSQL test."""

from contextlib import contextmanager

import pytest

from visaguard.durable import PostgresNotificationStore
from visaguard.storage import AccessDenied


class Result:
    def __init__(self, row=None, scalar=None, values=()):
        self.row, self.scalar, self.values = row, scalar, values

    def first(self):
        return self.row

    def mappings(self):
        return self

    def scalar_one_or_none(self):
        return self.scalar

    def scalar_one(self):
        return self.scalar

    def scalars(self):
        return iter(self.values)


class DatabaseDouble:
    def __init__(self, events, name):
        self.rows, self.events, self.name = {}, events, name
        self.fail_insert = self.fail_delete = False

    @contextmanager
    def connect(self):
        yield self

    begin = connect

    def commit(self):
        self.events.append((self.name, "commit"))

    def rollback(self):
        self.events.append((self.name, "rollback"))

    def execute(self, statement, params=None):
        kind = statement.__visit_name__
        parameters = statement.compile().params
        self.events.append((self.name, str(statement)))
        if kind == "insert":
            if self.fail_insert:
                raise OSError("injected insert failure")
            self.rows[parameters["id"]] = parameters
        elif kind == "update":
            self.rows[parameters["id_1"]]["ciphertext"] = parameters["ciphertext"]
        elif kind == "delete":
            if self.fail_delete:
                raise OSError("injected delete failure")
            self.rows.pop(parameters["id_1"], None)
        elif kind == "select":
            row = self.rows.get(parameters.get("id_1"))
            return Result(row=row, scalar=row.get("key") if row else None, values=self.rows)
        return Result()


@pytest.fixture
def store(monkeypatch):
    events = []
    data, keys = DatabaseDouble(events, "data"), DatabaseDouble(events, "keys")
    engines = iter([data, keys])
    monkeypatch.setattr("visaguard.durable.create_engine", lambda *a, **k: next(engines))
    repository = PostgresNotificationStore(
        "postgresql://data/reminders?sslmode=require",
        "postgresql://keys/recordkeys?sslmode=require",
    )
    return repository, data, keys, events


def test_create_scope_update_and_key_first_deletion(store):
    repository, data, keys, events = store
    owner = repository.create({"destination": "visitor@example.invalid", "state": "active"})
    row = data.rows[owner[0]]
    assert b"visitor" not in row["ciphertext"] and owner[1].encode() != row["owner_hash"]
    assert repository.ids() == [owner[0]]
    with pytest.raises(AccessDenied):
        with repository.locked(owner[0], "wrong"):
            pass
    with repository.locked(*owner) as record:
        assert record.payload["destination"] == "visitor@example.invalid"
        record.payload["state"] = "paused"
        record.save()
    with repository.locked(*owner) as record:
        assert record.payload["state"] == "paused"
        record.erase()
    assert not data.rows and not keys.rows
    key_delete = next(
        i for i, event in enumerate(events) if event[0] == "keys" and "DELETE" in event[1]
    )
    data_delete = next(
        i for i, event in enumerate(events) if event[0] == "data" and "DELETE" in event[1]
    )
    assert key_delete < data_delete
    assert any("pg_advisory_lock" in event[1] for event in events)
    assert any("pg_advisory_unlock" in event[1] for event in events)


def test_postgres_failure_revokes_key_and_retry_removes_ciphertext(store):
    repository, data, keys, _ = store
    owner = repository.create({"state": "active"})
    data.fail_delete = True
    with pytest.raises(OSError):
        with repository.locked(*owner) as record:
            record.erase()
    assert not keys.rows and data.rows
    with repository.locked(*owner) as record:
        assert record.payload is None
        with pytest.raises(AccessDenied):
            record.save()
    data.fail_delete = False
    with repository.locked(owner[0], maintenance=True) as record:
        record.erase()
    assert not repository.ids()


def test_failed_creation_and_migration_roles(store, monkeypatch):
    repository, data, keys, events = store
    data.fail_insert = True
    with pytest.raises(OSError):
        repository.create({"state": "active"})
    assert not keys.rows
    monkeypatch.setattr(repository.metadata, "create_all", lambda engine: None)
    monkeypatch.setattr(repository.key_metadata, "create_all", lambda engine: None)
    repository.migrate()
    assert sum("ENABLE ROW LEVEL SECURITY" in statement for _, statement in events) == 2
    assert sum("REVOKE ALL" in statement for _, statement in events) == 6


@pytest.mark.parametrize("tls,rls", [(True, True), (False, None), (True, False)])
def test_read_only_connection_check_reports_tls_and_missing_schema(store, monkeypatch, tls, rls):
    repository, data, keys, _ = store
    statements = []

    def execute(statement, params=None):
        query = str(statement)
        statements.append(query)
        assert query.startswith(("SELECT", "SET TRANSACTION READ ONLY"))
        if "SELECT 1" in query:
            return Result(scalar=1)
        if "pg_stat_ssl" in query:
            return Result(scalar=tls)
        if "pg_class" in query:
            assert params["name"] in {"vg_reminders", "vg_record_keys"}
            return Result(scalar=rls)
        return Result()

    monkeypatch.setattr(data, "execute", execute)
    monkeypatch.setattr(keys, "execute", execute)
    report = repository.check_connections()
    for state in report.values():
        assert state["connection"] == "verified"
        assert state["tls"] == ("verified" if tls else "not established")
        assert state["schema"] == ("present" if rls is not None else "migration required")
        assert state["rls"] == ("enabled" if rls else "not established")
    assert statements.count("SET TRANSACTION READ ONLY") == 2
    assert not data.rows and not keys.rows


def test_connection_check_sanitizes_failure_and_checks_other_database(store, monkeypatch):
    repository, data, keys, events = store

    def fail(*args, **kwargs):
        raise OSError("private connection credentials")

    monkeypatch.setattr(data, "execute", fail)
    report = repository.check_connections()
    assert report["data"] == {"connection": "unavailable"}
    assert "private" not in str(report)
    assert any(name == "keys" for name, _ in events)
