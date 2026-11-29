"""Gemini sees public vocabulary and reviewed facts, never unrestricted text or records."""

import json
import re
import threading
import time
from datetime import date

import httpx
from google import genai
from google.genai import errors, types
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


def configuration_blocker(config: Settings) -> str:
    """A fixed public explanation, never secret values or provider account details."""
    reasons = {
        "missing_api_key": "AI not configured",  # pragma: allowlist secret — status label only
        "free_tier_not_confirmed": "AI free-tier confirmation required",
        "terms_not_confirmed": "AI eligibility confirmation required",
        "public_audience_not_approved": "public AI approval required",
    }
    return reasons[config.ai_blockers[0]] if config.ai_blockers else ""


class GeminiAssistant:
    def __init__(self, config: Settings, client=None, clock=time.monotonic):
        self.config, self.client, self.clock = config, client, clock
        self.requests: list[float] = []
        self.lock = threading.Lock()

    def answer(self, question: str, today: date, language="en", more=False) -> Answer:
        local = retrieve(question, today)
        if local.mode == "Request declined":
            return local
        # Strip the verbose retrieval view to a short consumer response; sources stay separate.
        fallback = Answer(
            "\n\n".join(s["summary"] for s in local.sources) or local.text,
            local.sources,
            "Public source summary",
        )
        if not local.sources:
            return fallback
        if not self.config.ai_enabled:
            return Answer(
                fallback.text,
                local.sources,
                "Public source summary · " + configuration_blocker(self.config),
            )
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
                "You are VisaGuard AI, an educational visitor guidance assistant. "
                "Answer the specific question directly using only supplied public facts. "
                "Prioritize practical next steps and relevant limitations. "
                "Do not include unrelated visa application requirements. "
                "Avoid repetition and unnecessary background information. "
                "Do not infer personal immigration status, dates or legal outcomes. "
                "For uncertain outcomes, say that approval or refund is not assured. "
                "Avoid the word guaranteed. "
                "Do not provide URLs. Cite only supplied source IDs. "
                "For requirements questions, include the primary relevant source ID. "
                "Follow the requested language and length strictly. "
                "Do not repeat the educational disclaimer already shown by the interface."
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
        except Exception as exc:  # Never display/log provider text, requests or account metadata.
            reason = ""
            if isinstance(exc, errors.APIError):
                reason = {
                    400: "provider rejected request",
                    401: "provider access denied",
                    403: "provider access denied",
                    404: "model unavailable",
                    429: "provider quota reached",
                    500: "provider service unavailable",
                    503: "provider service unavailable",
                    504: "provider timed out",
                }.get(exc.code, "provider request failed")
            elif isinstance(exc, (TimeoutError, httpx.TimeoutException)):
                reason = "provider timed out"
            elif isinstance(exc, httpx.TransportError):
                reason = "provider connection unavailable"
            elif isinstance(exc, ValueError):
                reason = "response validation failed"
            mode = (
                "Public source summary · " + (reason + " · " if reason else "") + "AI unavailable"
            )
            return Answer(fallback.text, local.sources, mode)
        finally:
            if own_client and client is not None:
                try:
                    client.close()
                except Exception:  # noqa: S110 — provider errors may contain credentials
                    pass  # No provider exception or credential metadata is sent to the UI.
