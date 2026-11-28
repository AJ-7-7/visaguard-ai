"""Local browser acceptance fixture: fixed clock and offline providers, never deploy."""

import sys
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from visaguard.config import Settings  # noqa: E402
from visaguard.ui import app  # noqa: E402


class ReferenceClock(datetime):
    @classmethod
    def now(cls, tz=None):
        return datetime(2026, 11, 28, 12, tzinfo=UTC).astimezone(tz)


app.datetime = ReferenceClock
app.settings = lambda: Settings()
app.main()
