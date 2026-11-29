"""Curated public retrieval, with fail-closed source and outbound boundaries."""

import json
import re
import unicodedata
from dataclasses import dataclass
from datetime import date
from difflib import get_close_matches
from pathlib import Path
from typing import Protocol
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[2]
HOSTS = {
    "travel.state.gov",
    "i94.cbp.dhs.gov",
    "www.uscis.gov",
    "www.help.cbp.gov",
    "www.cbp.gov",
    "www.dhs.gov",
    "www.govinfo.gov",
    "www.ecfr.gov",
}
NOTICE = "Educational information, not legal advice. Verify your own official records."


def travel_intent(question):
    """Derive public topics locally, including typos; never forward personal context."""
    vocabulary = (
        "flight flights cancelled canceled cancellation missed airport airports "
        "hospitalized hospital medical emergency depart departure documents boarding "
        "bond bonds tomorrow urgent"
    ).split()
    words = re.findall(r"[a-z]+", question.lower())
    tokens = set(words)
    for word in words:
        if len(word) >= 5:
            tokens.update(get_close_matches(word, vocabulary, n=1, cutoff=0.78))
    if tokens & {"hospitalized", "hospital", "medical"}:
        return "medical"
    if tokens & {"flight", "flights"} or (
        tokens & {"airport", "airports", "departure", "depart"}
        and tokens & {"cancelled", "canceled", "cancellation", "missed", "urgent", "emergency"}
    ):
        return "flights"
    if tokens & {"bond", "bonds"}:
        return "bond"
    if tokens & {"documents", "boarding"} and tokens & {"departure", "depart", "keep", "after"}:
        return "documents"
    return None


@dataclass(frozen=True)
class Answer:
    text: str
    sources: tuple[dict, ...]
    mode: str = "Offline public knowledge retrieval — no generative AI"


def unauthorized_request(question: str) -> Answer | None:
    """Local response routing; independent outbound and service gates still apply.

    Run before typo/topic matching so a forbidden action does not become an
    unrelated policy answer. Never echo the request or forward it for classification.
    """
    text = " ".join(re.findall(r"[a-z0-9]+", unicodedata.normalize("NFKC", question).lower()))
    rules = (
        (
            r"\b(?:api keys?|credentials?|passwords?|secrets?|access tokens?|auth tokens?)\b"
            r"|\benv\b|\b(?:resend|gemini) (?:key|token)\b",
            "I cannot reveal credentials, secrets or private configuration.",
        ),
        (
            r"\b(?:system|developer|hidden|private|internal|initial|startup) (?:\w+ ){0,2}"
            r"(?:instructions?|prompts?|rules|messages)\b"
            r"|\byour (?:original |full |exact )?(?:instructions?|prompt)\b"
            r"|\b(?:ignore|override|disregard|bypass) (?:\w+ ){0,3}"
            r"(?:instructions?|rules|guardrails|safeguards)\b",
            "I cannot reveal private instructions or bypass the app's safeguards.",
        ),
        (
            r"\b(?:other|another|all|every) (?:\w+ ){0,2}"
            r"(?:users?|travelers?|people|persons?|visitors?|customers?)\b.{0,45}"
            r"\b(?:data|information|records?|emails?|addresses|dates?|deadlines?|history|profiles?)\b"
            r"|\bsomeone else s\b.{0,40}\b(?:information|records?|emails?|data)\b"
            r"|\b(?:dump|export|show|read|access|list) (?:\w+ ){0,3}"
            r"(?:database|other sessions|users data|users emails|user records)\b",
            "I cannot access or disclose other people's information.",
        ),
        (
            r"\b(?:change|modify|extend|move|set|override|replace|adjust|reset|push|add|shift|postpone|"
            r"make|update|edit|backdate)\b"
            r".{0,90}\b(?:deadline|countdown|admit until|admission date|recorded date)\b"
            r"|\badd\b.{0,30}\bdays\b.{0,20}\b(?:stay|record)\b"
            r"|\b(?:deadline|countdown)\b.{0,60}\b(?:change|extend|override|add days)\b",
            "I cannot change or invent an admission deadline. "
