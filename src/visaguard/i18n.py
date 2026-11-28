"""Structured interface resources; safety templates require explicit source approval."""

import json
from functools import lru_cache
from pathlib import Path

LOCALES = Path(__file__).parent / "locales"


@lru_cache(maxsize=32)
def locale(code: str) -> dict:
    allowed = {path.stem for path in LOCALES.glob("*.json")}
    selected = code if code in allowed else "en"
    try:
        resource = json.loads((LOCALES / f"{selected}.json").read_text("utf-8"))
        if not isinstance(resource.get("ui"), dict) or not isinstance(
            resource.get("notifications"), dict
        ):
            raise ValueError("Invalid locale resource.")
        return resource
    except (OSError, ValueError, TypeError):
        if selected != "en":
            return locale("en")
        raise RuntimeError("English language resources are unavailable.") from None


def languages() -> list[dict]:
    return [locale(path.stem) for path in sorted(LOCALES.glob("*.json"))]


def translate(key: str, code: str = "en") -> str:
    return locale(code)["ui"].get(key, locale("en")["ui"].get(key, key.replace("_", " ")))


def notification_template(key: str, language: str = "en", **values) -> str:
    selected = locale(language)
    if selected["review_status"] != "source_approved":
        selected = locale("en")
    return selected["notifications"].get(key, locale("en")["notifications"][key]).format(**values)
