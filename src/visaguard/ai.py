
"""Gemini interprets privacy-checked questions using reviewed public policy facts."""

import json
import logging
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
    application_help,
    load_sources,
    retrieve,
    review_label,
    safe_public_question,
    unauthorized_request,
)


class GeneratedAnswer(BaseModel):
    model_config = ConfigDict(extra="forbid")
    explanation: str = Field(min_length=1, max_length=2000)
    source_ids: list[str] = Field(min_length=1, max_length=4)


def configuration_blocker(config: Settings) -> str:
    """Return a public configuration status without exposing private settings."""

    reasons = {
        "missing_api_key": "AI not configured",  # pragma: allowlist secret — public status label
        "free_tier_not_confirmed": "AI free-tier confirmation required",
        "terms_not_confirmed": "AI eligibility confirmation required",
        "public_audience_not_approved": "public AI approval required",
    }

    return reasons[config.ai_blockers[0]] if config.ai_blockers else ""


class GeminiAssistant:

    def __init__(self, config: Settings, client=None, clock=time.monotonic):
        self.config = config
        self.client = client
        self.clock = clock
        self.requests: list[float] = []
        self.lock = threading.Lock()

    def answer(self, question: str, today: date, language="en", more=False) -> Answer:

        if not isinstance(question, str) or not question.strip():
            return Answer(
                "Please enter a question about visitor immigration guidance.",
                (),
                "VisaGuard assistant",
            )

        if len(question) > 1000:
            return Answer("Please ask a shorter question (1000 characters or fewer).", ())
        if refusal := unauthorized_request(question):
            return refusal
        # Product facts are known locally and never need a provider request.
        if guidance := application_help(question):
            return guidance
        safe_question = safe_public_question(question)
        # Preserve direct refusal for identifier requests and unsafe policy prompts.
        local = retrieve(question, today)
        if local.mode == "Request declined":
            return local
        if not local.sources and safe_question:
            # Only independently approved public wording may be recovered.
            if not re.search(r"\b(?:passport|social security|deport|guarantee|evad)\b", question, re.I):
                local = retrieve(safe_question, today)
        fallback = Answer(
            "\n\n".join(
                source["summary"]
                for source in local.sources
            ) or local.text,
            local.sources,
            "Public source summary",
        )
        if not safe_question:
            return Answer(
                "I cannot reliably interpret this wording within the privacy-safe question "
                "boundary. Please rephrase the general question without names, dates, "
                "identifiers or private documents. " + (
                    "I can explain public visitor guidance, extensions, bonds and the app."
                    if local.sources else local.text
