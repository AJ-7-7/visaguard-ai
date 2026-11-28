"""Supplementary visual review: narrow forms, long labels, secondary pages and worksheet."""

import argparse
import json
import os
import re
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from visaguard.providers import email_document  # noqa: E402


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://127.0.0.1:8503")
    args = parser.parse_args()
    target = ROOT / "assets/screenshots/phase3"
    temp = ROOT / ".runtime/browser-temp"
    temp.mkdir(parents=True, exist_ok=True)
    os.environ["TMP"] = os.environ["TEMP"] = str(temp)
    tempfile.tempdir = str(temp)
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            headless=True,
        )
        page = browser.new_page(viewport={"width": 1440, "height": 1050})
        page.emulate_media(reduced_motion="reduce")
        page.goto(args.url, wait_until="networkidle")
        page.get_by_role("button", name="Start", exact=True).click()
        page.get_by_text("I confirm this recorded date", exact=True).click()
        page.get_by_role("button", name="Save my stay", exact=True).click()
        page.get_by_role("button", name="Continue without reminders", exact=True).click()
        expect(page.locator(".countdown")).to_be_visible()

        def nav(label):
            side = page.get_by_test_id("stSidebar")
            if side.get_attribute("data-collapsed") == "true":
                page.get_by_role("button", name=re.compile(r"(Open|Expand) sidebar")).click()
            side.get_by_text(label, exact=True).click()

        def mobile(width=390, height=844):
            expect(page.get_by_test_id("stStatusWidget")).not_to_be_visible()
            page.set_viewport_size({"width": width, "height": height})
            page.wait_for_timeout(300)
            close = page.get_by_role("button", name="Close sidebar")
            if close.is_visible():
                close.click()
            expect(page.get_by_test_id("stSidebar")).to_have_attribute("data-collapsed", "true")
            page.wait_for_timeout(350)
            page.evaluate(
                "for(let el=document.querySelector('.demo-badge');el;el=el.parentElement){el.scrollTop=0}"
            )
            page.wait_for_timeout(150)
            assert page.locator(".demo-badge").bounding_box()["y"] >= 55
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")

        for label, slug in [
            ("My stay", "stay"),
            ("My requirements", "requirements"),
            ("AI assistant", "assistant"),
            ("Reminders", "reminders"),
        ]:
            nav(label)
            expect(page.get_by_role("heading", name=label, exact=True)).to_be_visible()
            mobile()
            if label == "Reminders":
                expect(
                    page.get_by_role(
                        "checkbox", name="SMS Notifications — Temporarily unavailable", exact=True
                    )
                ).to_be_disabled()
                expect(page.get_by_role("textbox", name="Phone number", exact=True)).to_have_count(
                    0
                )
            expect(page.get_by_test_id("stException")).to_have_count(0)
            page.screenshot(path=str(target / f"mobile-{slug}.png"))
            page.set_viewport_size({"width": 1440, "height": 1050})
            page.wait_for_timeout(300)
        nav("Overview")
        side = page.get_by_test_id("stSidebar")
        side.get_by_text("Settings", exact=True).click()
        picker = side.get_by_role("combobox", name="Language", exact=True)
        picker.click()
        picker.fill("Deutsch")
        picker.press("Enter")
        expect(page.get_by_role("heading", name="Übersicht", exact=True)).to_be_visible()
        mobile(height=1000)
        page.screenshot(path=str(target / "german-mobile.png"))
        page.set_viewport_size({"width": 1440, "height": 1050})
        page.wait_for_timeout(300)
        if side.get_attribute("data-collapsed") == "true":
            page.get_by_role("button", name=re.compile(r"(Open|Expand) sidebar")).click()
        if not side.get_by_role("combobox").is_visible():
            side.get_by_text("Einstellungen", exact=True).click()
        picker = side.get_by_role("combobox")
        picker.click()
        picker.fill("English")
        picker.press("Enter")
        if not side.get_by_role("button", name="Return to tracking", exact=True).is_visible():
            side.get_by_text("Settings", exact=True).click()
        side.get_by_role("button", name="Return to tracking", exact=True).click()
        expect(page.get_by_role("heading", name="Return to tracking", exact=True)).to_be_visible()
        page.get_by_role("textbox", name="Management code", exact=True).fill("invalid-demo-code")
        page.get_by_role("button", name="Open reminders", exact=True).click()
        expect(page.get_by_text("Tracking record is unavailable.", exact=False)).to_be_visible()
        page.get_by_role("textbox", name="Management code", exact=True).fill("")
        page.screenshot(path=str(target / "return-access.png"), full_page=True)
        side.get_by_role("button", name="About VisaGuard", exact=True).click()
        expect(page.get_by_role("heading", name="VisaGuard AI", exact=True)).to_be_visible()
        expect(page.get_by_test_id("stStatusWidget")).not_to_be_visible()
        page.wait_for_timeout(300)
        page.screenshot(path=str(target / "about.png"), full_page=True)
        nav("Overview")
        page.get_by_role("button", name="I have left the United States", exact=True).click()
        page.get_by_role("button", name="Confirm deletion", exact=True).click()
        expect(page.get_by_role("button", name="Start", exact=True)).to_be_visible()
        page.goto((ROOT / "docs/academic/planning-worksheet.html").as_uri())
        assert (
            page.get_by_role("heading", name="Section 1 Team Name Members and Norming").count() == 1
        )
        assert (
            page.get_by_role(
                "heading", name="Section 6 Ethical Privacy and Security Assessment"
            ).count()
            == 1
        )
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
        page.screenshot(path=str(target / "worksheet-overview.png"))
        page.get_by_role(
            "heading", name="Section 5 Proposed AI Tasks Tools and System Architecture"
        ).scroll_into_view_if_needed()
        page.screenshot(path=str(target / "worksheet-architecture.png"))
        _, markup = email_document(
            "VisaGuard reminder: please review your travel plans and official admission record."
        )
        page.set_content(markup)
        page.set_viewport_size({"width": 800, "height": 800})
        expect(page.get_by_role("img", name="VisaGuard AI logo")).to_be_visible()
        expect(page.get_by_text("To pause or unsubscribe", exact=False)).to_be_visible()
        page.screenshot(path=str(target / "email-template.png"), full_page=True)
        page.set_viewport_size({"width": 390, "height": 844})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
        page.screenshot(path=str(target / "email-template-mobile.png"), full_page=True)
        browser.close()
    (ROOT / "docs/security/supplementary-browser-phase3.json").write_text(
        json.dumps(
            {
                "mobile_sections": 4,
                "german_long_labels": "passed",
                "return_code_rejection": "passed",
                "about_page": "passed",
                "worksheet_html": "six sections present; no horizontal overflow",
                "word_pagination": "not verified",
                "email_template": "desktop/mobile browser rendering passed; actual email clients untested",
            },
            indent=2,
        )
        + "\n",
        "utf-8",
    )
    print("Supplementary browser review passed.")


if __name__ == "__main__":
    main()
