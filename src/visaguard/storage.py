"""Encrypted, capability-scoped synthetic storage. No production persistence claim."""

import hashlib
import json
import secrets
import threading
from datetime import UTC, datetime

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from sqlalchemy import Column, LargeBinary, MetaData, String, Table, create_engine, delete, select
from sqlalchemy.pool import StaticPool


class AccessDenied(PermissionError):
    pass


class SyntheticVault:
    """A single-process repository. Keys and capabilities are never written to the DB.

    All operations share the same reentrant lock; services hold it through provider calls
    and deletion. This intentionally trades demo throughput for a simple race guarantee.
    A restart loses keys; orphaned ciphertext is purged on next startup.
    """

    def __init__(self, url: str = "sqlite://"):
        if not url.startswith("sqlite:"):
            raise ValueError("This synthetic repository supports SQLite only.")
        args = {"connect_args": {"check_same_thread": False}}
        if url == "sqlite://":
            args["poolclass"] = StaticPool
        self.engine = create_engine(url, **args)
        self.lock = threading.RLock()
        self.keys: dict[str, bytes] = {}
        self.owners: dict[str, bytes] = {}
        metadata = MetaData()
        self.records = Table(
            "tracking",
            metadata,
            Column("id", String(64), primary_key=True),
            Column("ciphertext", LargeBinary, nullable=False),
        )
        metadata.create_all(self.engine)
        # This single-process demo has no durable key service. Restored or orphaned
        # ciphertext must never silently regain access after process loss.
        with self.engine.begin() as conn:
            conn.execute(delete(self.records))

    def _seal(self, record_id: str, payload: dict) -> bytes:
        nonce = secrets.token_bytes(12)
        plain = json.dumps(payload, separators=(",", ":")).encode()
        return nonce + AESGCM(self.keys[record_id]).encrypt(nonce, plain, record_id.encode())

    def _authorize(self, record_id: str, capability: str) -> None:
        digest = hashlib.sha256(capability.encode()).digest()
        if not secrets.compare_digest(self.owners.get(record_id, b""), digest):
            raise AccessDenied("Tracking record is unavailable.")

    def _read(self, record_id: str) -> dict | None:
        if record_id not in self.keys:
            return None
        with self.engine.connect() as conn:
            row = conn.execute(
                select(self.records.c.ciphertext).where(self.records.c.id == record_id)
            ).scalar_one_or_none()
        if row is None:
            return None
        plain = AESGCM(self.keys[record_id]).decrypt(row[:12], row[12:], record_id.encode())
        return json.loads(plain)

    def _write(self, record_id: str, payload: dict) -> None:
        with self.engine.begin() as conn:
            conn.execute(
                self.records.update()
                .where(self.records.c.id == record_id)
                .values(ciphertext=self._seal(record_id, payload))
            )

    def create(self, payload: dict) -> tuple[str, str]:
        if payload.get("synthetic") is not True:
            raise ValueError("Real-data persistence is disabled.")
        with self.lock:
            if len(self.keys) >= 100:
                raise ValueError("Synthetic tracking limit reached.")
            record_id, capability = secrets.token_hex(16), secrets.token_urlsafe(32)
            self.keys[record_id] = AESGCM.generate_key(bit_length=256)
            self.owners[record_id] = hashlib.sha256(capability.encode()).digest()
            try:
                with self.engine.begin() as conn:
                    conn.execute(
                        self.records.insert().values(
                            id=record_id, ciphertext=self._seal(record_id, payload)
                        )
                    )
            except Exception:
                self.keys.pop(record_id, None)
                self.owners.pop(record_id, None)
                raise
            return record_id, capability

    def read(self, record_id: str, capability: str, now: datetime | None = None) -> dict | None:
        with self.lock:
            self._authorize(record_id, capability)
            payload = self._read(record_id)
            if payload is None or payload["state"] == "deleting":
                return None
            if datetime.fromisoformat(payload["expires"]) <= (now or datetime.now(UTC)):
                return None
            return payload

    def rotate_key(self, record_id: str, capability: str) -> None:
        with self.lock:
            self._authorize(record_id, capability)
            payload = self._read(record_id)
            if payload is None:
                raise AccessDenied("Tracking record is unavailable.")
            old = self.keys[record_id]
            self.keys[record_id] = AESGCM.generate_key(bit_length=256)
            try:
                self._write(record_id, payload)
            except Exception:
                self.keys[record_id] = old
                raise

    def _remove(self, record_id: str) -> None:
        with self.engine.begin() as conn:
            conn.execute(delete(self.records).where(self.records.c.id == record_id))

    def contains(self, record_id: str) -> bool:
        """Internal verification hook, not exposed to the user interface."""
        with self.engine.connect() as conn:
            return (
                conn.execute(
                    select(self.records.c.id).where(self.records.c.id == record_id)
                ).first()
                is not None
            )
