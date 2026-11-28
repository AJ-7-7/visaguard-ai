"""Regenerate only reviewed fictional PDFs, never a facsimile government document."""

from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/synthetic"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cases = {
        "fictional_visitor": [
            "Admission Class: B-2",
            "Arrival Date: 2026-11-01",
            "Admit Until: 2026-12-27",
        ],
        "fictional_conflict": [
            "Admission Class: B-2",
            "Arrival Date: 2026-11-01",
            "Admit Until: 2026-12-27",
            "Admit Until: 2026-12-15",
        ],
        "fictional_duration": [
            "Admission Class: F-1",
            "Arrival Date: 2026-11-01",
            "Admit Until: D/S",
        ],
    }
    for name, fields in cases.items():
        with pymupdf.open() as doc:
            page = doc.new_page(width=612, height=792)
            page.draw_rect((0, 0, 612, 145), color=None, fill=(0.04, 0.11, 0.18))
            page.insert_text((48, 55), "VISAGUARD AI", fontsize=14, color=(0.21, 0.84, 0.73))
            page.insert_text(
                (48, 93), "Fictional admission worksheet", fontsize=23, color=(1, 1, 1)
            )
            page.insert_text(
                (48, 122),
                "NOT A GOVERNMENT DOCUMENT - NOT VALID FOR TRAVEL",
                fontsize=10,
                color=(1, 1, 1),
            )
            page.insert_text(
                (48, 195),
                "Synthetic I-94-style fields for a classroom extraction exercise.",
                fontsize=12,
            )
            page.insert_text(
                (48, 218),
                "No passport, admission identifier, legal name or birth date is included.",
                fontsize=11,
            )
            for i, field in enumerate(fields):
                page.insert_text((48, 290 + i * 44), field, fontsize=17, color=(0.06, 0.16, 0.25))
            page.draw_line((48, 510), (564, 510), color=(0.7, 0.8, 0.8))
            page.insert_text(
                (48, 550), "Human confirmation is required before tracking.", fontsize=13
            )
            page.insert_text(
                (48, 577),
                "A real visitor should retrieve their own official record directly from CBP.",
                fontsize=10,
            )
            page.insert_text(
                (48, 600),
                "VisaGuard has no connection to government admission databases.",
                fontsize=10,
            )
            page.insert_text(
                (48, 727), "FICTIONAL SAMPLE ONLY  |  VisaGuard AI  |  UNIV 182", fontsize=10
            )
            doc.set_metadata(
                {"title": "Fictional VisaGuard admission sample", "author": "VisaGuard AI"}
            )
            doc.save(OUT / f"{name}.pdf", garbage=4, deflate=True, no_new_id=True)


if __name__ == "__main__":
    main()
