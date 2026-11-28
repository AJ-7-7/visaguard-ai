"""One authorized generation using a fixed public question, never user text."""

import argparse
import json
import logging
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from visaguard.ai import GeminiAssistant  # noqa: E402
from visaguard.config import settings  # noqa: E402
from visaguard.knowledge import retrieve  # noqa: E402

QUESTION = "What is the difference between visa expiration and an admission deadline?"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--authorize-generation", action="store_true")
    args = parser.parse_args()
    logging.disable(logging.CRITICAL)
    config = settings()
    today = datetime.now(ZoneInfo("America/New_York")).date()
    sources = retrieve(QUESTION, today).sources
    print(
        json.dumps(
            {
                "question": QUESTION,
                "sources": [s["id"] for s in sources],
                "configured": bool(config.gemini_key),
                "free_tier_confirmed": config.gemini_free_confirmed,
                "terms_confirmed": config.gemini_terms_confirmed,
                "authorized": args.authorize_generation,
            },
            indent=2,
        )
    )
    if not args.authorize_generation or not config.ai_enabled:
        print(
            "Prepared only. Confirm free-tier billing and audience terms, then authorize generation. No flags were changed."
        )
        return 2
    answer = GeminiAssistant(config).answer(QUESTION, today)
    generated = answer.mode == "Gemini · public sources"
    print(
        json.dumps(
            {
                "live_generation": generated,
                "mode": answer.mode,
                "words": len(answer.text.split()),
                "answer": answer.text,
                "official_sources": [
                    {"id": s["id"], "url": s["url"], "reviewed_on": s["reviewed_on"]}
                    for s in answer.sources
                ],
                "human_relevance_review": "required",
            },
            indent=2,
        )
    )
    return 0 if generated else 1


if __name__ == "__main__":
    raise SystemExit(main())
