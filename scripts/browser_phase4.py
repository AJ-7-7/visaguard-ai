"""Actual browser acceptance with a local test wrapper fixing November 28, 2026."""

import json
from datetime import date, timedelta
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def main():
    captures = ROOT / "assets/screenshots/phase4"
    captures.mkdir(parents=True, exist_ok=True)
    evidence = {"reference_date": "2026-11-28", "countdowns": []}
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            headless=True,
        )
        page = browser.new_page(viewport={"width": 1440, "height": 1050})

        def settled():
            page.wait_for_timeout(500)
            expect(page.get_by_test_id("stStatusWidget")).not_to_be_visible()
            expect(page.get_by_test_id("stException")).to_have_count(0)

        def nav(label):
            page.get_by_test_id("stSidebar").get_by_text(label, exact=True).click()
            settled()
            expect(page.get_by_role("heading", name=label, exact=True)).to_be_visible()

        page.goto("http://127.0.0.1:8508")
        settled()
        page.get_by_role("button", name="Start", exact=True).click()
        settled()
        page.get_by_text("I confirm this recorded date", exact=True).click()
        settled()
        page.get_by_role("button", name="Save my stay", exact=True).click()
        settled()
        page.get_by_role("button", name="Continue without reminders", exact=True).click()
        settled()
        for days in [90, 30, 7, 1, 0, -1]:
            nav("My stay")
            deadline = date(2026, 11, 28) + timedelta(days=days)
            field = (
                page.get_by_test_id("stDateInput")
                .filter(has_text="Recorded deadline")
                .locator("input")
            )
            field.fill(deadline.isoformat())
            field.press("Tab")
            settled()
            page.keyboard.press("Escape")
            settled()
            page.get_by_text("I confirm this recorded date", exact=True).click()
            settled()
            page.get_by_role("button", name="Save my stay", exact=True).click()
            settled()
            nav("Overview")
            expect(page.locator(".count-number")).to_contain_text(str(abs(days)))
            expect(page.locator(".count-date")).to_contain_text(deadline.strftime("%B %d, %Y"))
            nav("My requirements")
            nav("Overview")
            expect(page.locator(".count-date")).to_contain_text(deadline.strftime("%B %d, %Y"))
            evidence["countdowns"].append(
                {
                    "remaining": days,
                    "saved_deadline": deadline.isoformat(),
                    "navigation_persisted": True,
                }
            )
        page.screenshot(path=str(captures / "countdown.png"))
        heights = page.locator(".vg-card").evaluate_all(
            "els => els.map(e => e.getBoundingClientRect().height)"
        )
        assert max(heights) - min(heights) <= 1
        nav("Reminders")
        page.get_by_role("button", name="Set up email reminders", exact=True).click()
        settled()
        address = page.get_by_role("textbox", name="Email address", exact=True)
        address.fill("bad@")
        address.press("Tab")
        settled()
        expect(page.get_by_text("Enter a valid email address.", exact=True)).to_be_visible()
        address.fill("visitor@example.invalid")
        address.press("Tab")
        settled()
        page.get_by_text(
            "I agree to receive Email reminders until I stop them or they expire.", exact=True
        ).click()
        settled()
        page.get_by_role("button", name="Send verification code", exact=True).click()
        settled()
        code = (
            page.get_by_text("Sample verification code:", exact=False)
            .inner_text()
            .split(":")[-1]
            .strip()
        )
        expect(page.get_by_role("button", name="Resend code", exact=True)).to_be_disabled()
        page.get_by_role("textbox", name="Verification code", exact=True).fill(code)
        page.get_by_role("button", name="Verify", exact=True).click()
        settled()
        expect(page.get_by_text("Email verified · simulation ready", exact=True)).to_be_visible()
        page.get_by_role("button", name="Change email address", exact=True).click()
        settled()
        expect(address).to_be_visible()
        page.screenshot(path=str(captures / "email.png"))
        page.set_viewport_size({"width": 390, "height": 844})
        settled()
        address.scroll_into_view_if_needed()
        expect(address).to_be_visible()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
        page.screenshot(path=str(captures / "mobile-email.png"))
        page.set_viewport_size({"width": 1440, "height": 1050})
        settled()
        evidence["email"] = (
            "input, invalid feedback, consent, simulation, cooldown, verified, change passed"
        )
        nav("AI assistant")
        chat = page.get_by_placeholder("Ask about public visitor guidance")
        for question in ["What is an I-94?", "Can I work while visiting?"]:
            chat.fill(question)
            chat.press("Enter")
            settled()
            expect(page.get_by_text(question, exact=True)).to_be_visible()
        expect(page.get_by_test_id("stChatMessage")).to_have_count(4)
        page.get_by_role("button", name="My deadline", exact=True).click()
        settled()
        expect(
            page.get_by_text(
                "Your confirmed recorded admission deadline is November 27, 2026.", exact=False
            )
        ).to_be_visible()
        chat.fill("How do I bake a cake?")
        chat.press("Enter")
        settled()
        expect(page.get_by_text("The curated sources do not answer", exact=False)).to_be_visible()
        nav("Overview")
        nav("AI assistant")
        expect(page.get_by_test_id("stChatMessage")).to_have_count(8)
        page.screenshot(path=str(captures / "conversation.png"), full_page=True)
        evidence["conversation"] = (
            "Enter, multi-turn, suggestion, current local date, unsupported feedback, navigation passed"
        )
        page.set_viewport_size({"width": 390, "height": 844})
        settled()
        close = page.get_by_role("button", name="Close sidebar")
        if close.is_visible():
            close.click()
            settled()
        expect(chat).to_be_visible()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
        page.screenshot(path=str(captures / "mobile-chat.png"))
        page.set_viewport_size({"width": 1440, "height": 1050})
        settled()
        nav("Overview")
        page.get_by_role("button", name="I have left the United States", exact=True).click()
        settled()
        page.get_by_role("button", name="Confirm deletion", exact=True).click()
        settled()
        expect(page.get_by_role("button", name="Start", exact=True)).to_be_visible()
        nav("AI assistant")
        expect(page.get_by_test_id("stChatMessage")).to_have_count(0)
        evidence["deletion"] = "tracking and conversation removed"
        browser.close()
    (ROOT / "docs/security/browser-phase4.json").write_text(
        json.dumps(evidence, indent=2) + "\n", "utf-8"
    )
    print("Phase 4 browser acceptance passed.")


if __name__ == "__main__":
    main()
