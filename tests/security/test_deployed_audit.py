from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace

from streamlit.testing.v1 import AppTest

from visaguard.assistant_routing import conversation_answer
from visaguard.config import Settings
from visaguard.ui import app as ui


def test_oversized_urgent_question_rejected_before_routing():
    calls = []
    ai = SimpleNamespace(answer=lambda *args: calls.append(args))
    answer = conversation_answer("flight " + "a" * 1001, None, datetime.now(UTC), ai)
    assert not calls
    assert "shorter" in answer.text.lower()


def test_forged_oversized_chat_is_not_retained(monkeypatch):
    monkeypatch.setattr(ui, "settings", lambda: Settings(public_mode=True))
    ui.services.clear()
    app = AppTest.from_file(Path(__file__).resolve().parents[2] / "app.py").run()
    app.radio(key="navigation").set_value("ai_assistant").run()
    # Streamlit currently truncates widget input on deserialization. Exercise
    # the application boundary directly as well, independent of that behavior.
    monkeypatch.setattr(ui.st, "chat_input", lambda *a, **kw: "x" * 1001)
    app.run()
    assert not app.exception
    assert not app.session_state["private"].data.get("conversation")
    assert any("1000" in x.value for x in app.warning)
    app.session_state["private"].close()
    ui.services.clear()
