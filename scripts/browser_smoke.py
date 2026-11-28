"""Phase 3 browser QA, isolated profile, synthetic records, no provider sends."""

import argparse
import json
import os
import tempfile
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--browser", required=True)
    parser.add_argument("--url", default="http://127.0.0.1:8503")
    args = parser.parse_args()
    captures = ROOT / "assets/screenshots/phase3"
    captures.mkdir(parents=True, exist_ok=True)
    temp = ROOT / ".runtime/browser-temp"
    temp.mkdir(parents=True, exist_ok=True)
    os.environ["TMP"] = os.environ["TEMP"] = str(temp)
    tempfile.tempdir = str(temp)
    audit = {
        "pages": [],
        "viewports": [],
        "keyboard": False,
        "channels": False,
        "deletion": False,
        "rtl": False,
        "browser_errors": 0,
    }
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=args.browser, headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 1050})
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(args.url, wait_until="networkidle")
        expect(page.get_by_role("button", name="Start", exact=True)).to_be_visible()
        page.screenshot(path=str(captures / "welcome.png"), full_page=True)
        assert page.get_by_role("radio", name="Overview", exact=True).count() == 1
        page.get_by_role("radio", name="Overview", exact=True).focus()
        page.keyboard.press("ArrowDown")
        expect(page.get_by_role("heading", name="My stay", exact=True)).to_be_visible()
        audit["keyboard"] = True
        page.get_by_test_id("stSidebar").get_by_text("Overview", exact=True).click()
        page.get_by_role("button", name="Start", exact=True).click()
        expect(page.get_by_text("I confirm this recorded date", exact=True)).to_be_visible()
        page.screenshot(path=str(captures / "my-stay.png"), full_page=True)
        page.get_by_text("I confirm this recorded date", exact=True).click()
        page.get_by_role("button", name="Save my stay", exact=True).click()
        expect(page.get_by_role("button", name="Set up email reminders")).to_be_visible()
        page.screenshot(path=str(captures / "reminder-preview.png"), full_page=True)
        with page.expect_download() as download:
            page.get_by_role("button", name="Save calendar reminders").click()
        assert download.value.suggested_filename.endswith(".ics")
        page.get_by_role("button", name="Continue without reminders").click()
        expect(page.locator(".countdown")).to_be_visible()

        def nav(label):
            sidebar = page.get_by_test_id("stSidebar")
            if not sidebar.is_visible():
                page.get_by_role("button", name="Open sidebar").click()
            sidebar.get_by_text(label, exact=True).click()

        for label, file in [
            ("Overview", "overview"),
            ("My stay", "my-stay-confirmed"),
            ("My requirements", "requirements"),
            ("AI assistant", "assistant"),
            ("Reminders", "reminders"),
        ]:
            nav(label)
            expect(page.get_by_role("heading", name=label, exact=True)).to_be_visible()
            expect(page.get_by_test_id("stException")).to_have_count(0)
            page.screenshot(path=str(captures / (file + ".png")), full_page=True)
            audit["pages"].append(label)
        nav("AI assistant")
        page.get_by_role("button", name="My deadline", exact=True).click()
        expect(
            page.get_by_text("Your recorded stay · calculated locally", exact=True)
        ).to_be_visible()
        page.get_by_role("button", name="Visa and I-94", exact=True).click()
        expect(page.get_by_text("Public source summary", exact=True)).to_be_visible()
        page.get_by_text("Sources", exact=True).last.click()
        assert page.get_by_role("link", name="Department of State", exact=False).count() >= 1
        page.screenshot(path=str(captures / "assistant-answer.png"), full_page=True)
        nav("Reminders")
        page.get_by_role("button", name="Set up email reminders").click()
        expect(
            page.get_by_text(
                "Simulated verification. Use visitor@example.invalid; no email is sent."
            )
        ).to_be_visible()
        expect(
            page.get_by_role(
                "checkbox", name="SMS Notifications — Temporarily unavailable", exact=True
            )
        ).to_be_disabled()
        expect(page.get_by_role("textbox", name="Phone number", exact=True)).to_have_count(0)
        for channel in ["Email"]:
            panel = page.get_by_test_id("stVerticalBlock").filter(
                has=page.get_by_role("heading", name=channel, exact=True)
            )
            # Use the smallest bordered parent containing exactly this channel heading.
            heading = page.get_by_role("heading", name=channel, exact=True)
            panel = heading.locator("xpath=ancestor::div[@data-testid='stVerticalBlock'][1]")
            panel.get_by_text(
                "I agree to receive " + channel + " reminders until I stop them or they expire.",
                exact=True,
            ).click()
            panel.get_by_role("button", name="Send verification code", exact=True).click()
            code_text = panel.get_by_text("Sample verification code:", exact=False).inner_text()
            code = code_text.split(":")[-1].strip()
            panel.get_by_role("textbox", name="Verification code", exact=True).fill(code)
            panel.get_by_role("button", name="Verify", exact=True).click()
            expect(
                panel.get_by_text("Email verified · simulation ready", exact=True)
            ).to_be_visible()
        page.screenshot(path=str(captures / "email-ready.png"), full_page=True)
        page.get_by_role("button", name="Pause", exact=True).click()
        expect(page.get_by_role("button", name="Resume", exact=True)).to_be_visible()
        page.get_by_role("button", name="Resume", exact=True).click()
        page.get_by_text("Try the reminder preview", exact=True).click()
        page.get_by_role("button", name="Run next sample reminder").click()
        expect(
            page.get_by_text("Simulated: 1. Failed: 0. No live messages sent.", exact=True)
        ).to_be_visible()
        page.get_by_role("button", name="Change email address", exact=True).click()
        expect(page.get_by_role("textbox", name="Email address", exact=True)).to_be_visible()
        page.screenshot(path=str(captures / "email-change.png"), full_page=True)
        audit["channels"] = True

        nav("Overview")
        for width, height, label in [
            (1440, 1050, "desktop"),
            (1280, 800, "laptop"),
            (820, 1180, "tablet"),
            (390, 844, "mobile"),
        ]:
            page.set_viewport_size({"width": width, "height": height})
            page.wait_for_timeout(200)
            page.get_by_test_id("stMain").evaluate("el => el.scrollTop = 0")
            if width <= 820:
                close = page.get_by_role("button", name="Close sidebar")
                if close.is_visible():
                    close.click()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
            if width <= 820:
                assert page.locator(".demo-badge").bounding_box()["y"] >= 55
            dimensions = page.locator(".vg-card").evaluate_all(
                "els => els.map(el => ({h:el.getBoundingClientRect().height,w:el.getBoundingClientRect().width}))"
            )
            if width >= 1280:
                assert max(x["h"] for x in dimensions) - min(x["h"] for x in dimensions) <= 1
                assert max(x["w"] for x in dimensions) - min(x["w"] for x in dimensions) <= 1
            page.screenshot(path=str(captures / (label + ".png")), full_page=True)
            audit["viewports"].append({"width": width, "height": height, "no_overflow": True})
        page.set_viewport_size({"width": 1440, "height": 1050})
        nav("Overview")
        page.get_by_test_id("stSidebar").get_by_text("Settings", exact=True).click()
        language = page.get_by_test_id("stSidebar").get_by_role(
            "combobox", name="Language", exact=True
        )
        language.click()
        language.fill("العربية")
        language.press("Enter")
        if not page.get_by_text("Interface translation is a draft.", exact=False).is_visible():
            page.get_by_test_id("stSidebar").get_by_text("الإعدادات", exact=True).click()
        expect(page.get_by_text("Interface translation is a draft.", exact=False)).to_be_visible()
        assert (
            page.get_by_test_id("stMainBlockContainer").evaluate(
                "el => getComputedStyle(el).direction"
            )
            == "rtl"
        )
        page.screenshot(path=str(captures / "arabic-rtl.png"), full_page=True)
        expect(page.get_by_test_id("stStatusWidget")).not_to_be_visible()
        arabic = json.loads((ROOT / "src/visaguard/locales/ar.json").read_text("utf-8"))
        page.get_by_test_id("stSidebar").get_by_text(
            arabic["ui"]["ai_assistant"], exact=True
        ).click()
        expect(page.get_by_test_id("stChatInput")).to_be_visible()
        assert (
            page.get_by_test_id("stMainBlockContainer").evaluate(
                "el => getComputedStyle(el).direction"
            )
            == "rtl"
        )
        page.screenshot(path=str(captures / "arabic-chat.png"), full_page=True)
        # Locale picker persists its placement; options use native names.
        page.get_by_test_id("stSidebar").get_by_role("combobox").click()
        page.get_by_role("option", name="English", exact=True).click()
        audit["rtl"] = True
        page.get_by_test_id("stSidebar").get_by_role("button", name="Privacy", exact=True).click()
        expect(page.get_by_role("heading", name="Privacy", exact=True)).to_be_visible()
        page.screenshot(path=str(captures / "privacy.png"), full_page=True)
        nav("Overview")
        page.get_by_role("button", name="I have left the United States", exact=True).click()
        page.get_by_role("button", name="Cancel", exact=True).click()
        expect(page.locator(".countdown")).to_be_visible()
        page.get_by_role("button", name="I have left the United States", exact=True).click()
        page.get_by_role("button", name="Confirm deletion", exact=True).click()
        expect(page.get_by_text("Deletion verified.", exact=False)).to_be_visible()
        expect(page.get_by_role("button", name="Start", exact=True)).to_be_visible()
        page.screenshot(path=str(captures / "deletion-verified.png"), full_page=True)
        audit["deletion"] = True
        assert not errors
        browser.close()
    (ROOT / "docs/security/browser-phase3.json").write_text(
        json.dumps(audit, indent=2) + "\n", "utf-8"
    )
    print(
        "Browser QA passed: five sections, email, SMS disabled, calendar, four viewports, RTL, deletion."
    )


if __name__ == "__main__":
    main()
