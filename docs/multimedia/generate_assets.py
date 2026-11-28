"""Rebuild original VisaGuard vector assets and optional PNG derivatives.

Run from the repository root with the project Python environment. The diagrams
describe intended trust boundaries; functional evidence comes from actual tests.
"""

from __future__ import annotations

import html
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GRAPHICS = ROOT / "assets" / "graphics"
BRANDING = ROOT / "assets" / "branding"
NAVY = "#10283F"
DEEP = "#0B1C2D"
TEAL = "#16877B"
MINT = "#35D5BA"
SLATE = "#526477"
LIGHT = "#F5F7FA"
LINE = "#D9E2E9"


def text(x, y, value, size=24, color=NAVY, weight=400, anchor="start"):
    return (
        f'<text x="{x}" y="{y}" font-family="Arial, sans-serif" '
        f'font-size="{size}" font-weight="{weight}" fill="{color}" '
        f'text-anchor="{anchor}">{html.escape(str(value))}</text>'
    )


def lines(x, y, value, width=40, size=23, color=SLATE, leading=34):
    return "".join(
        text(x, y + i * leading, line, size, color)
        for i, line in enumerate(textwrap.wrap(value, width=width))
    )


def rect(x, y, w, h, fill="white", stroke=LINE, radius=20):
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" '
        f'rx="{radius}" fill="{fill}" stroke="{stroke}"/>'
    )


def arrow(x1, y1, x2, y2, color=TEAL):
    direction = 1 if x2 >= x1 else -1
    head_x = x2 - direction * 12
    return (
        f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{color}" '
        'stroke-width="3" fill="none"/>'
        f'<polygon points="{x2},{y2} {head_x},{y2 - 7} '
        f'{head_x},{y2 + 7}" fill="{color}"/>'
    )


def dot(x, y, n):
    return f'<circle cx="{x}" cy="{y}" r="24" fill="{TEAL}"/>' + text(
        x, y + 8, n, 23, "white", 700, "middle"
    )


def base(title, subtitle, body, desc):
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" '
        'viewBox="0 0 1600 900" role="img" aria-labelledby="title desc">'
        f'<title id="title">{html.escape(title)}</title>'
        f'<desc id="desc">{html.escape(desc)}</desc>'
        '<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" '
        'refY="4" orient="auto"><path d="M0 0 L8 4 L0 8" fill="#16877B"/>'
        "</marker></defs>"
        f'<rect width="1600" height="900" fill="{LIGHT}"/>'
        f'<rect width="1600" height="12" fill="{MINT}"/>'
        + text(72, 65, "VISAGUARD AI  /  PRODUCT DESIGN", 19, TEAL, 700)
        + text(72, 127, title, 45, NAVY, 700)
        + text(72, 172, subtitle, 23, SLATE)
        + body
        + f'<path d="M72 828 H1528" stroke="{LINE}"/>'
        + text(72, 864, "AI explains. Python calculates. Humans verify.", 20, NAVY, 700)
        + text(1528, 864, "Synthetic classroom prototype", 19, SLATE, anchor="end")
        + "</svg>"
    )


def save(name, title, subtitle, body, desc):
    (GRAPHICS / f"{name}.svg").write_text(base(title, subtitle, body, desc), encoding="utf-8")


def make_logo(dark=False):
    color = "white" if dark else NAVY
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="760" height="160" '
        'viewBox="0 0 760 160" role="img" aria-labelledby="title desc">'
        '<title id="title">VisaGuard AI</title><desc id="desc">Original mark '
        "combining a curved journey path and a confirmation tick.</desc>"
        f'<rect x="8" y="16" width="128" height="128" rx="30" fill="{NAVY}"/>'
        f'<path d="M39 101 C36 53 63 37 95 48" stroke="{MINT}" stroke-width="10" '
        'fill="none" stroke-linecap="round"/>'
        f'<path d="M58 85 L75 102 L110 64" stroke="{MINT}" stroke-width="10" '
        'fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
        '<circle cx="40" cy="111" r="6" fill="white"/>'
        + text(166, 82, "VisaGuard", 59, color, 700)
        + text(478, 82, "AI", 59, TEAL if not dark else MINT, 700)
        + text(169, 119, "Know your stay. Protect your future.", 24, color)
        + "</svg>"
    )


def build():
    GRAPHICS.mkdir(parents=True, exist_ok=True)
    BRANDING.mkdir(parents=True, exist_ok=True)
    (BRANDING / "logo.svg").write_text(make_logo(), encoding="utf-8")
    (BRANDING / "logo-dark.svg").write_text(make_logo(True), encoding="utf-8")
    (BRANDING / "favicon.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" '
        'role="img"><title>VisaGuard AI icon</title>'
        f'<rect width="128" height="128" rx="28" fill="{NAVY}"/>'
        f'<path d="M31 85 C28 37 55 21 87 32 M50 69 L67 86 L102 48" '
        f'stroke="{MINT}" stroke-width="10" fill="none" '
        'stroke-linecap="round" stroke-linejoin="round"/>'
        '<circle cx="32" cy="95" r="6" fill="white"/></svg>',
        encoding="utf-8",
    )

    body = ""
    for x, title, badge, items in [
        (
            72,
            "Person and interface",
            "STREAMLIT",
            [
                "Fictional profile or approved sample",
                "Extracted fields shown for review",
                "Explicit date confirmation",
                "Countdown and privacy controls",
            ],
        ),
        (
            572,
            "Application services",
            "PYTHON",
            [
                "Pydantic input validation",
                "Deterministic deadline engine",
                "Cited public-knowledge retrieval",
                "Email and calendar reminders",
            ],
        ),
        (
            1072,
            "Controlled state",
            "PRIVACY BOUNDARY",
            [
                "Session memory by default",
                "Encrypted reminders; separate keys",
                "Scoped record authorization",
                "Expiry and verified deletion",
            ],
        ),
    ]:
        body += rect(x, 230, 456, 390)
        body += text(x + 28, 273, badge, 17, TEAL, 700)
        body += text(x + 28, 319, title, 29, NAVY, 700)
        for i, item in enumerate(items):
            body += text(x + 28, 378 + 57 * i, item, 21, SLATE)
    body += arrow(532, 432, 564, 432) + arrow(1032, 432, 1064, 432)
    body += rect(72, 660, 1456, 116, NAVY, NAVY)
    body += text(104, 707, "Separate public knowledge from traveler state", 29, "white", 700)
    body += text(
        104,
        746,
        "No restricted government access. "
        "Public-only Gemini; authorized email. SMS unavailable. Demo remains offline.",
        23,
        "white",
    )
    save(
        "architecture",
        "Clear responsibilities, narrow boundaries",
        "A modular monolith keeps safety decisions visible and testable.",
        body,
        "Three connected layers: person and Streamlit interface, validated Python services, "
        "and controlled temporary state. Public knowledge is separated from traveler state.",
    )

    body = ""
    stages = [
        ("Choose a sample", "Approved PDF or supported manual demonstration fields"),
        ("Review and confirm", "Candidate fields stay unverified until a person confirms them"),
        (
            "Calculate and explain",
            "Python computes dates; public-only AI explains with citations",
        ),
        (
            "Use and remove",
            "Email and calendar previews, then end tracking with verified cleanup",
        ),
    ]
    for i, (title, detail) in enumerate(stages):
        x = 64 + i * 380
        body += rect(x, 252, 332, 294)
        body += dot(x + 42, 294, i + 1)
        body += text(x + 25, 355, title, 26, NAVY, 700)
        body += lines(x + 25, 399, detail, width=24, size=23)
        if i < 3:
            body += arrow(x + 341, 399, x + 369, 399)
    body += rect(64, 594, 714, 183, NAVY, NAVY)
    body += text(92, 641, "Public source collection", 29, "white", 700)
    body += lines(
        92,
        684,
        "Official URLs, applicability, review dates and uncertainty. No private database access.",
        47,
        23,
        "white",
    )
    body += rect(802, 594, 734, 183)
    body += text(830, 641, "External calendar boundary", 29, NAVY, 700)
    body += lines(
        830,
        684,
        "An ICS download leaves application control. Imported events need separate deletion.",
        49,
        23,
    )
    save(
        "data-flow",
        "Information follows a limited path",
        "A document is input to inspect, never an instruction to execute.",
        body,
        "Choose a sample moves to human confirmation, Python calculations and cited explanations, "
        "then limited use and deletion. Public sources and externally exported calendar files "
        "have separate boundaries.",
    )

    body = ""
    for i, (title, detail) in enumerate(
        [
            ("Collect less", "Sample admissions; authorized email only; no phone collection"),
            ("Confirm purpose", "Explain what is used and require reminder consent"),
            ("Use briefly", "Session-first processing and bounded temporary tracking"),
            ("End tracking", "Departure, manual deletion or retention expiration"),
            ("Verify absence", "Cancel work, clear state and confirm retrieval fails"),
        ]
    ):
        x = 64 + 298 * i
        body += rect(x, 244, 280, 324)
        body += dot(x + 42, 287, i + 1)
        body += text(x + 24, 351, title, 26, NAVY, 700)
        body += lines(x + 24, 399, detail, width=20, size=22)
    body += rect(64, 614, 1472, 163, NAVY, NAVY)
    body += text(94, 662, "Your journey is temporary. Your data should be too.", 32, "white", 700)
    body += text(
        94,
        711,
        "Tracking retention ends no later than seven days after the recorded deadline.",
        24,
        "white",
    )
    body += text(
        94,
        749,
        "Application deletion does not erase external calendar files "
        "or guarantee forensic memory erasure.",
        21,
        "white",
    )
    save(
        "privacy-lifecycle",
        "Privacy follows the whole journey",
        "Deletion is part of the product's main workflow.",
        body,
        "Five stages: collect less, confirm purpose, use briefly, end tracking, "
        "and verify absence. Retention is bounded and external copies remain "
        "outside application control.",
    )

    body = ""
    lane_xs = [176, 592, 1008, 1424]
    for x, label in zip(
        lane_xs, ["Person", "Deletion service", "Reminder worker", "Store and keys"], strict=True
    ):
        body += rect(x - 112, 220, 224, 58, NAVY, NAVY, 12)
        body += text(x, 257, label, 22, "white", 700, "middle")
        body += f'<path d="M{x} 288 V727" stroke="{LINE}" stroke-width="2" stroke-dasharray="7 7"/>'
    messages = [
        (176, 592, 323, "Confirm request"),
        (592, 1008, 390, "Block and cancel work"),
        (1008, 592, 457, "No new sends"),
        (592, 1424, 524, "Invalidate tokens; remove controlled records and keys"),
        (1424, 592, 591, "Verify the record cannot be retrieved"),
        (592, 176, 658, "Report verified outcome"),
    ]
    for x1, x2, y, label in messages:
        body += text((x1 + x2) / 2, y - 14, label, 21, NAVY, 400, "middle")
        body += arrow(x1, y, x2, y)
    body += text(
        72,
        775,
        "Incomplete cleanup remains a failure with retry. "
        "Previously handed-off provider messages may not be retractable.",
        22,
        SLATE,
    )
    save(
        "deletion-sequence",
        "Delete only after authority is checked",
        "Manual deletion, self-reported departure and expiry use the same lifecycle.",
        body,
        "The person confirms deletion; the service coordinates the reminder worker, invalidates "
        "tokens, removes stored records and keys, verifies absence, then reports the outcome. "
        "Partial failure is not reported as success.",
    )

    body = ""
    for x, title, label, detail, limit in [
        (
            72,
            "AI explains",
            "PUBLIC INFORMATION",
            "Find and explain reviewed public guidance with official citations.",
            "No private records or legal verdicts",
        ),
        (
            572,
            "Python calculates",
            "DETERMINISTIC LOGIC",
            "Compute calendar days from a validated, confirmed date and time zone.",
            "No invented or silently extended dates",
        ),
        (
            1072,
            "Humans verify",
            "MEANINGFUL CONTROL",
            "Check official records, resolve uncertainty and confirm important actions.",
            "No implied government verification",
        ),
    ]:
        body += rect(x, 238, 456, 405)
        body += text(x + 27, 285, label, 18, TEAL, 700)
        body += text(x + 27, 339, title, 35, NAVY, 700)
        body += lines(x + 27, 397, detail, 30, 25, SLATE, 38)
        body += lines(x + 27, 570, limit, 33, 21, TEAL, 30)
    body += text(
        72, 711, "Show uncertainty. Link evidence. Preserve the user's choice.", 33, NAVY, 700
    )
    body += text(
        72,
        758,
        "The credential-free prototype uses knowledge retrieval, not live generative AI.",
        25,
        SLATE,
    )
    save(
        "responsible-ai",
        "Authority stays in the right place",
        "Useful assistance does not require unrestricted access or independent decisions.",
        body,
        "AI explains public information, Python calculates confirmed dates, and humans verify "
        "official records and actions. The public prototype uses retrieval without a live "
        "generative model.",
    )

    body = ""
    journey = [
        ("Choose a scenario", "A clearly fictional visitor profile"),
        ("Inspect the sample", "Approved document and candidate fields"),
        ("Confirm the date", "Human review before tracking starts"),
        ("Understand the plan", "Countdown, buffer and cited guidance"),
        ("Prepare reminders", "Simulation and optional calendar export"),
        ("End and delete", "Self-report or manual deletion; verify"),
    ]
    for i, (title, detail) in enumerate(journey):
        row, col = divmod(i, 3)
        x, y = 72 + col * 500, 237 + row * 259
        body += rect(x, y, 456, 218)
        body += dot(x + 42, y + 48, i + 1)
        body += text(x + 27, y + 109, title, 29, NAVY, 700)
        body += lines(x + 27, y + 153, detail, 31, 23)
    body += text(
        72,
        784,
        "At every step: fictional data, clear labels and no government verification claims.",
        23,
        SLATE,
    )
    save(
        "user-journey",
        "From a careful check to a clean ending",
        "A complete demonstration should show what happens after the reminder.",
        body,
        "Six user steps: choose a fictional scenario, inspect the sample, confirm the date, "
        "understand the plan, prepare reminders, and end tracking with verified deletion.",
    )

    body = ""
    for x, label, title, detail in [
        (
            72,
            "THE FRICTION",
            "Too much to interpret",
            "Unfamiliar terminology, several dates and fragmented information "
            "can make planning harder.",
        ),
        (
            572,
            "THE DESIGN RESPONSE",
            "Clear next steps",
            "Plain-language explanations, human confirmation and deterministic "
            "date tracking support understanding.",
        ),
        (
            1072,
            "THE INTENDED BENEFIT",
            "More informed choices",
            "Help visitors and families plan while preserving control "
            "over unnecessary data collection.",
        ),
    ]:
        body += rect(x, 245, 456, 383)
        body += text(x + 27, 293, label, 18, TEAL, 700)
        body += lines(x + 27, 349, title, 25, 31, NAVY, 40)
        body += lines(x + 27, 448, detail, 31, 24, SLATE, 36)
    body += rect(72, 674, 1456, 112, NAVY, NAVY)
    body += text(101, 720, "A mission to evaluate, not an outcome to assume", 28, "white", 700)
    body += text(
        101,
        759,
        "No measured reduction in violations, financial loss or accidental overstays is claimed.",
        23,
        "white",
    )
    save(
        "social-impact",
        "Make the next check easier to understand",
        "Designed for visitors and families facing information and language barriers.",
        body,
        "The proposed social impact links difficult information to clearer planning and informed "
        "choices. These are intended benefits, not measured reductions in violations "
        "or financial losses.",
    )

    body = rect(72, 236, 932, 528, NAVY, NAVY)
    body += text(112, 299, "KNOW YOUR STAY", 20, MINT, 700)
    body += text(112, 371, "A clearer planning experience.", 43, "white", 700)
    body += lines(
        112,
        428,
        "Confirm the record. Understand the guidance. End tracking when its purpose ends.",
        46,
        30,
        "white",
        44,
    )
    body += text(112, 650, "Your journey is temporary.", 32, MINT, 700)
    body += text(112, 698, "Your data should be too.", 32, MINT, 700)
    for y, label, detail in [
        (236, "Confirmed-date tracking", "A countdown with a separate planning buffer"),
        (420, "Cited public knowledge", "Explanations that show their sources and limits"),
        (604, "Verified deletion", "An explicit ending for application-controlled data"),
    ]:
        body += rect(1040, y, 488, 160)
        body += text(1067, y + 49, label, 28, NAVY, 700)
        body += lines(1067, y + 92, detail, 32, 23)
    save(
        "product-features",
        "VisaGuard AI",
        "Know your stay. Protect your future.",
        body,
        "VisaGuard's three product priorities are confirmed-date tracking, cited public knowledge, "
        "and verified deletion. The image is a feature infographic, not an application screenshot.",
    )


def notification_diagram():
    body = ""
    steps = [
        ("Consent and verify", "One authorized email; no phone collected"),
        ("Plan in Python", "Weekly + urgent, daily or important dates"),
        ("Check and send", "Scoped worker; gates; acceptance is not delivery"),
        ("End and verify", "Cancel jobs; revoke key; remove controlled data"),
    ]
    for i, (heading, detail) in enumerate(steps):
        x = 64 + 380 * i
        body += rect(x, 246, 332, 300)
        body += dot(x + 42, 291, i + 1)
        body += text(x + 24, 353, heading, 26, NAVY, 700)
        body += lines(x + 24, 401, detail, 23, 23)
        if i < 3:
            body += arrow(x + 341, 397, x + 369, 397)
    body += rect(64, 596, 1472, 186, NAVY, NAVY)
    body += text(94, 647, "SMS Notifications — Temporarily unavailable", 31, "white", 700)
    body += text(
        94,
        695,
        "UI and backend locked; legacy phone and SMS jobs removed; email preserved.",
        24,
        "white",
    )
    body += text(
        94,
        739,
        "Calendar exports stay with the user. Live email and deployed storage remain unverified.",
        24,
        "white",
    )
    save(
        "notification-architecture",
        "Email and calendar, with clear boundaries",
        "Current demo simulates email. No live SMS requests or automatic fallback.",
        body,
        "Consent and verification precede Python scheduling and an authorized worker. Deletion cancels jobs, revokes keys and verifies removal. SMS is disabled; calendar copies remain external.",
    )


def render_pngs():
    """Render vector assets without adding fonts or touching user settings."""
    import pymupdf

    for folder in (GRAPHICS, BRANDING):
        for source in folder.glob("*.svg"):
            with pymupdf.open(source) as doc:
                pdf = doc.convert_to_pdf()
            with pymupdf.open("pdf", pdf) as doc:
                doc[0].get_pixmap(matrix=pymupdf.Matrix(1, 1), alpha=True).save(
                    source.with_suffix(".png")
                )


if __name__ == "__main__":
    build()
    notification_diagram()
    render_pngs()
