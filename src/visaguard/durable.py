"""Encrypted notification repositories with separately stored, revocable record keys.

PostgreSQL uses per-record session advisory locks across commits and provider requests.
The separate key database must have no historical key backups (see deployment runbook).
Neither SQL URL nor exception details belong in UI or logs.
"""

import hashlib
import json
import secrets
from contextlib import contextmanager

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from sqlalchemy import Column, LargeBinary, MetaData, String, Table, create_engine, select, text
from sqlalchemy.engine import make_url

from visaguard.storage import AccessDenied, SyntheticVault


def seal(key: bytes, record_id: str, payload: dict) -> bytes:
    nonce = secrets.token_bytes(12)
    return nonce + AESGCM(key).encrypt(nonce, json.dumps(payload).encode(), record_id.encode())


def unseal(key: bytes, record_id: str, ciphertext: bytes) -> dict:
    return json.loads(AESGCM(key).decrypt(ciphertext[:12], ciphertext[12:], record_id.encode()))


class MemoryRecord:
    def __init__(self, vault, record_id, payload):
        self.vault, self.id, self.payload = vault, record_id, payload

    def save(self):
        self.vault._write(self.id, self.payload)

    def erase(self):
        self.vault.keys.pop(self.id, None)
        self.vault._remove(self.id)
        if self.vault.contains(self.id):
            raise RuntimeError("Deletion verification incomplete.")
        self.vault.owners.pop(self.id, None)


class MemoryNotificationStore:
    persistent = False

    def __init__(self):
        self.vault = SyntheticVault()

    def create(self, payload):
        return self.vault.create(payload)

    def ids(self):
        with self.vault.lock:
            return list(self.vault.owners)

    @contextmanager
    def locked(self, record_id, capability=None, *, maintenance=False):
        with self.vault.lock:
            if not maintenance:
                self.vault._authorize(record_id, capability or "")
            yield MemoryRecord(self.vault, record_id, self.vault._read(record_id))


class PostgresRecord:
    def __init__(self, store, conn, record_id, payload):
        self.store, self.conn, self.id, self.payload = store, conn, record_id, payload

    def save(self):
        key = self.store.key(self.id)
        if key is None:
            raise AccessDenied("Record key has been revoked.")
        self.conn.execute(
            self.store.records.update()
            .where(self.store.records.c.id == self.id)
            .values(ciphertext=seal(key, self.id, self.payload))
        )
        self.conn.commit()

    def erase(self):
        # Durable key revocation precedes ciphertext deletion, including when the latter fails.
        with self.store.key_engine.begin() as conn:
            conn.execute(self.store.keys.delete().where(self.store.keys.c.id == self.id))
        if self.store.key(self.id) is not None:
            raise RuntimeError("Key revocation incomplete.")
        self.conn.execute(self.store.records.delete().where(self.store.records.c.id == self.id))
        self.conn.commit()
        if self.conn.execute(
            select(self.store.records.c.id).where(self.store.records.c.id == self.id)
        ).first():
            raise RuntimeError("Deletion verification incomplete.")


class PostgresNotificationStore:
    persistent = True

    def __init__(self, database_url: str, key_database_url: str):
        first, second = make_url(database_url), make_url(key_database_url)
        if any(url.get_backend_name() != "postgresql" for url in (first, second)):
            raise ValueError("Persistent reminders require PostgreSQL and a separate key database.")
        # Distinct roles in the same database are not independent key storage.
        if (first.host, first.port, first.database) == (second.host, second.port, second.database):
            raise ValueError("The record key database must be separate from the data database.")
        if any(
            url.query.get("sslmode") not in {"require", "verify-ca", "verify-full"}
            for url in (first, second)
        ):
            raise ValueError("TLS is required for both database connections.")
        self.engine = create_engine(
            first.set(drivername="postgresql+psycopg"),
            pool_pre_ping=True,
            hide_parameters=True,
            connect_args={
                "connect_timeout": 10,
                "options": "-c statement_timeout=20000 -c lock_timeout=20000",
            },
        )
        self.key_engine = create_engine(
            second.set(drivername="postgresql+psycopg"),
            pool_pre_ping=True,
            hide_parameters=True,
            connect_args={
                "connect_timeout": 10,
                "options": "-c statement_timeout=20000 -c lock_timeout=20000",
            },
        )
        metadata, key_metadata = MetaData(), MetaData()
        self.records = Table(
            "vg_reminders",
            metadata,
            Column("id", String(32), primary_key=True),
            Column("owner_hash", LargeBinary, nullable=False),
            Column("ciphertext", LargeBinary, nullable=False),
        )
        self.keys = Table(
            "vg_record_keys",
            key_metadata,
            Column("id", String(32), primary_key=True),
            Column("key", LargeBinary, nullable=False),
        )
        # Schema creation is an explicit migration command, never a request-side side effect.
        self.metadata, self.key_metadata = metadata, key_metadata

    def check_connections(self):
        """Read-only connectivity/schema states; never inspect rows or expose identities.

        This cannot establish backup isolation, role least privilege, or durable erasure.
        """
        result = {}
        for label, engine, name in [
            ("data", self.engine, "vg_reminders"),
            ("keys", self.key_engine, "vg_record_keys"),
        ]:
            try:
                with engine.connect() as conn:
                    conn.execute(text("SET TRANSACTION READ ONLY"))
                    connected = conn.execute(text("SELECT 1")).scalar_one() == 1
                    tls = conn.execute(
                        text("SELECT ssl FROM pg_stat_ssl WHERE pid = pg_backend_pid()")
                    ).scalar_one_or_none()
                    rls = conn.execute(
                        text("SELECT relrowsecurity FROM pg_class WHERE oid = to_regclass(:name)"),
                        {"name": name},
                    ).scalar_one_or_none()
                result[label] = {
                    "connection": "verified" if connected else "unavailable",
                    "tls": "verified" if tls is True else "not established",
                    "schema": "present" if rls is not None else "migration required",
                    "rls": "enabled" if rls is True else "not established",
                }
            except Exception:
                result[label] = {"connection": "unavailable"}
        return result

    def migrate(self):
        self.metadata.create_all(self.engine)
        self.key_metadata.create_all(self.key_engine)
        for engine, name in [(self.engine, "vg_reminders"), (self.key_engine, "vg_record_keys")]:
            with engine.begin() as conn:
                # Only the server's dedicated table owner may access these tables. No public API.
                conn.execute(text(f"ALTER TABLE {name} ENABLE ROW LEVEL SECURITY"))
                conn.execute(text(f"REVOKE ALL ON {name} FROM PUBLIC"))
                for role in ("anon", "authenticated"):
                    conn.execute(
                        text(
                            "DO $$ BEGIN IF EXISTS "  # noqa: S608 — constant role/table allowlist
                            f"(SELECT 1 FROM pg_roles WHERE rolname = '{role}') "  # noqa: S608 — constants
                            f"THEN REVOKE ALL ON {name} FROM {role}; END IF; END $$;"
                        )
                    )

    def key(self, record_id):
        with self.key_engine.connect() as conn:
            return conn.execute(
                select(self.keys.c.key).where(self.keys.c.id == record_id)
            ).scalar_one_or_none()

    def create(self, payload):
        record_id, capability = secrets.token_hex(16), secrets.token_urlsafe(32)
        key = AESGCM.generate_key(bit_length=256)
        with self.key_engine.begin() as conn:
            conn.execute(self.keys.insert().values(id=record_id, key=key))
        try:
            with self.engine.begin() as conn:
                conn.execute(
                    self.records.insert().values(
                        id=record_id,
                        owner_hash=hashlib.sha256(capability.encode()).digest(),
                        ciphertext=seal(key, record_id, payload),
                    )
                )
        except Exception:
            with self.key_engine.begin() as conn:
                conn.execute(self.keys.delete().where(self.keys.c.id == record_id))
            raise
        return record_id, capability

    def ids(self):
        with self.engine.connect() as conn:
            return list(conn.execute(select(self.records.c.id)).scalars())

    @contextmanager
    def locked(self, record_id, capability=None, *, maintenance=False):
        lock_id = int.from_bytes(hashlib.sha256(record_id.encode()).digest()[:8], signed=True)
        with self.engine.connect() as conn:
            # Session advisory lock survives commits that persist an attempt BEFORE sending.
            conn.execute(text("SELECT pg_advisory_lock(:lock_id)"), {"lock_id": lock_id})
            conn.commit()
            try:
                row = (
                    conn.execute(select(self.records).where(self.records.c.id == record_id))
                    .mappings()
                    .first()
                )
                if not maintenance and (
                    row is None
                    or not secrets.compare_digest(
                        row["owner_hash"], hashlib.sha256((capability or "").encode()).digest()
                    )
                ):
                    raise AccessDenied("Tracking record is unavailable.")
                key = self.key(record_id) if row else None
                payload = unseal(key, record_id, row["ciphertext"]) if key and row else None
                yield PostgresRecord(self, conn, record_id, payload)
            finally:
                conn.rollback()
                conn.execute(text("SELECT pg_advisory_unlock(:lock_id)"), {"lock_id": lock_id})
                conn.commit()
