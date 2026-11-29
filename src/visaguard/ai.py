"""Gemini sees public vocabulary and reviewed facts, never unrestricted text or records."""

import json
import re
import threading
import time
from datetime import date

from google import genai
from google.genai import types
from pydantic import BaseModel, ConfigDict, Field

from visaguard.config import Settings
from visaguard.i18n import languages
from visaguard.knowledge import (
    Answer,
    load_sources,
    public_question,
    retrieve,
    review_label,
)


class GeneratedAnswer(BaseModel):
    model_config = ConfigDict(extra="forbid")
    explanation: str = Field(min_length=1, max_length=1400)
    source_ids: list[str] = Field(min_length=1, max_length=2)


class GeminiAssistant:
    def __init__(self, config: Settings, client=None, clock=time.monotonic):
        self.config, self.client, self.clock = config, client, clock
        self.requests: list[float] = []
        self.lock = threading.Lock()

    def answer(self, question: str, today: date, language="en", more=False) -> Answer:
        local = retrieve(question, today)
        # Strip the verbose retrieval view to a short consumer response; sources stay separate.
        fallback = Answer(
            "\n\n".join(s["summary"] for s in local.sources) or local.text,
            local.sources,
            "Public source summary",
        )
        if not local.sources or not self.config.ai_enabled:
            return fallback
        safe_question = public_question(question)
        # Let the model interpret a safely bounded question against the reviewed corpus;
        # keyword ranking is only the offline fallback, not the model's topic selector.
        requirements = local.sources[0]["id"] in {
            "visitor-requirements",
            "emergency-extension",
            "visa-bonds",
            "departure-recording",
        }
        context = tuple(load_sources()) if safe_question and not requirements else local.sources
        if any("STALE" in review_label(source, today) for source in context):
            return Answer(fallback.text, local.sources, "Public source summary · review needed")
        with self.lock:
            now = self.clock()
            self.requests = [stamp for stamp in self.requests if now - stamp < 60]
            if len(self.requests) >= 5:
                return Answer(fallback.text, local.sources, "Public source summary · request limit")
            self.requests.append(now)
        language = language if language in {item["code"] for item in languages()} else "en"
        # Use closed public vocabulary or canonical source titles, never unrestricted text.
        payload = {
            "public_question": safe_question
            or "Explain " + "; ".join(s["title"] for s in local.sources),
            "language": language,
            "length": "100 to 160 words; expand with next steps and important limitations"
            if more
            else "under 90 words",
            "public_facts": [
                {key: source[key] for key in ("id", "title", "summary", "action", "limitations")}
                for source in context
            ],
        }
        config = types.GenerateContentConfig(
            system_instruction=(
                "Explain only these public visitor policy facts in the requested "
                "language. This is general education. Do not infer a personal date, "
                "status or legal outcome. Do not give URLs. Cite only supplied source "
                "IDs. Express specific uncertainty where needed. The interface already shows "
                "an educational/legal-advice disclosure, so do not repeat that disclaimer. "
                "Answer the question directly; when asked to expand, add useful next steps "
                "and relevant limitations from the supplied facts, not a repetition."
            ),
            response_mime_type="application/json",
            response_json_schema=GeneratedAnswer.model_json_schema(),
            max_output_tokens=650,
            automatic_continuation=False,
            temperature=0.2,
        )
        own_client = self.client is None
        client = self.client
        try:
            if client is None:
                client = genai.Client(
                    api_key=self.config.gemini_key,
                    http_options=types.HttpOptions(
                        api_version="v1beta",
                        timeout=15000,
                        retry_options=types.HttpRetryOptions(attempts=1),
                    ),
                )
            response = client.models.generate_content(
                model=self.config.gemini_model,
                contents=json.dumps(payload),
                config=config,
            )
            generated = GeneratedAnswer.model_validate_json(response.text)
            if len(generated.explanation.split()) > (180 if more else 90):
                raise ValueError("Response exceeds requested length.")
            ids = {s["id"] for s in context}
            if not set(generated.source_ids) <= ids:
                raise ValueError("Untrusted citation.")
            if requirements and local.sources[0]["id"] not in generated.source_ids:
                raise ValueError("Answer omitted the relevant requirements source.")
            if re.search(
                r"https?://|www\.|\d{4}-\d{2}-\d{2}|guaranteed|you are (?:legal|illegal)",
                generated.explanation,
                re.I,
            ):
                raise ValueError("Unsafe response.")
            return Answer(
                generated.explanation,
                tuple(s for s in context if s["id"] in generated.source_ids),
                "Gemini · public sources",
            )
        except Exception:  # Provider exceptions may contain sensitive request metadata.
            return Answer(fallback.text, local.sources, "Public source summary · AI unavailable")
        finally:
            if own_client and client is not None:
                try:
                    client.close()
                except Exception:  # noqa: S110 — provider errors may contain credentials
                    pass  # No provider exception or credential metadata is sent to the UI.
