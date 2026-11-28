"""Restricted sample extraction. Arbitrary uploads never reach the PDF parser."""

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

import pymupdf

from visaguard.deadlines import parse_date
from visaguard.models import Admission, CaseIssue

ROOT = Path(__file__).resolve().parents[2]
SAMPLES = ROOT / "data" / "synthetic"
MAX_BYTES = 2 * 1024 * 1024


@dataclass(frozen=True)
class Extraction:
    admission: Admission | None
    issues: tuple[str, ...]
    confidence: str
    provenance: str = "Locally extracted from a fictional sample; not government verified"


def extract_fields(text: str) -> Extraction:
    """Only labeled allowlisted fields survive; no raw text is returned or logged."""
    labels = {
        "classification": r"Admission Class:\s*([A-Z0-9/-]+)",
        "arrival": r"Arrival Date:\s*([0-9-]+)",
        "admit_until": r"Admit Until:\s*([0-9A-Z/-]+)",
    }
    values = {key: set(re.findall(pattern, text)) for key, pattern in labels.items()}
    issues = [f"Missing {key.replace('_', ' ')}" for key, val in values.items() if not val]
    if any(len(val) > 1 for val in values.values()):
        issues.append("Conflicting admission fields; verify the applicable official record.")
    if issues:
        return Extraction(None, tuple(issues), "Needs review")
    fields = {key: next(iter(val)) for key, val in values.items()}
    duration = fields["admit_until"] == "D/S"
    try:
        admission = Admission(
            classification=fields["classification"],
            arrival=parse_date(fields["arrival"]),
            admit_until=None if duration else parse_date(fields["admit_until"]),
            issue=CaseIssue.DURATION if duration else CaseIssue.NONE,
        )
    except ValueError:
        return Extraction(None, ("Invalid or inconsistent admission dates.",), "Needs review")
    if duration:
        issues.append("Duration of status is outside this release's supported scope.")
    if admission.classification not in {"B-1", "B-2"}:
        issues.append("Unsupported admission classification.")
    return Extraction(
        admission, tuple(issues), "Review required" if issues else "Exact label match"
    )


def extract_sample(data: bytes, content_type: str = "application/pdf") -> Extraction:
    if content_type != "application/pdf" or not data.startswith(b"%PDF-"):
        raise ValueError("Only approved synthetic PDF samples are supported.")
    if len(data) > MAX_BYTES:
        raise ValueError("PDF exceeds the two megabyte limit.")
    allowed = {hashlib.sha256(path.read_bytes()).digest() for path in SAMPLES.glob("*.pdf")}
    if hashlib.sha256(data).digest() not in allowed:
        raise ValueError("This public demo accepts only unchanged, bundled fictional samples.")
    try:
        with pymupdf.open(stream=data, filetype="pdf") as doc:
            if doc.is_encrypted or doc.page_count != 1:
                raise ValueError("Unsupported PDF structure.")
            # Hash gating bounds resources to small, reviewed one-page fixtures.
            text = doc[0].get_text()[:8000]
            return extract_fields(text)
    except Exception:
        raise ValueError("Unable to process the approved sample.") from None
