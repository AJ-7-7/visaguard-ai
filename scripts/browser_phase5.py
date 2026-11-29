"""Normal app.py acceptance, actual clock, manual input. No scenario/test fixture import."""

import argparse
import json
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--live-ai", action="store_true", help="Require observed live Gemini generation"
    )
    args = parser.parse_args()
    today = datetime.now(ZoneInfo("America/New_York")).date()
    evidence = {
        "entry": "app.py",
        "actual_date": today.isoformat(),
        "countdowns": [],
        "conversation": [],
    }
    captures = ROOT / "assets/screenshots/phase5"
    captures.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            headless=True,
        )
        page = browser.new_page(viewport={"width": 1440, "height": 1050})
        page.set_default_timeout(25000)

        def settled():
            page.wait_for_timeout(600)
            expect(page.get_by_test_id("stStatusWidget")).not_to_be_visible(timeout=25000)
            expect(page.get_by_test_id("stException")).to_have_count(0)

        def nav(label):
            page.get_by_test_id("stSidebar").get_by_text(label, exact=True).click()
            settled()

        def enter_date(label, value):
            field = page.get_by_test_id("stDateInput").filter(has_text=label).locator("input")
            field.fill(value.isoformat())
            field.press("Tab")
            settled()
            page.keyboard.press("Escape")
            settled()

        page.goto("http://127.0.0.1:8508")
        expect(page.get_by_role("heading", name="My stay", exact=True)).to_be_visible()
        settled()
        expect(page.get_by_role("button", name="Start", exact=True)).to_have_count(0)
        assert all(
            not field.input_value()
            for field in page.get_by_test_id("stDateInput").locator("input").all()
        )
        page.screenshot(path=str(captures / "onboarding.png"))
        page.get_by_test_id("stSelectbox").filter(has_text="Admission class").locator(
            '[role="combobox"]'
        ).click()
        page.get_by_role("option", name="B-2", exact=True).click()
        settled()
        arrival = today - timedelta(days=23)
        enter_date("Arrival date", arrival)
        for days in [90, 60, 14, 3]:
            if days != 90:
                nav("My stay")
            deadline = today + timedelta(days=days)
            enter_date("Recorded deadline", deadline)
            page.get_by_text("I confirm this recorded date", exact=True).click()
            settled()
            page.get_by_role("button", name="Save my stay", exact=True).click()
            settled()
            skip = page.get_by_role("button", name="Skip for now", exact=True)
            if days == 90:
                expect(skip).to_be_visible(timeout=25000)
                skip.click()
                settled()
            expect(page.get_by_role("heading", name="Overview", exact=True)).to_be_visible()
            expect(page.locator(".count-number")).to_have_text(f"{days}Days remaining")
            expect(page.locator(".count-date")).to_contain_text(deadline.strftime("%B %d, %Y"))
            expect(
                page.get_by_text(
                    f"Total authorized stay (from your record): {days + 23} days", exact=False
                )
            ).to_be_visible()
            nav("My requirements")
            nav("Overview")
            expect(page.locator(".count-date")).to_contain_text(deadline.strftime("%B %d, %Y"))
            evidence["countdowns"].append(
                {
                    "remaining": days,
                    "duration": days + 23,
                    "saved_deadline": deadline.isoformat(),
                    "navigation_persisted": True,
                }
            )
        page.screenshot(path=str(captures / "overview.png"))
        heights = page.locator(".vg-card").evaluate_all(
            "els => els.map(e => e.getBoundingClientRect().height)"
        )
        assert max(heights) - min(heights) <= 1
        nav("Reminders")
        address = page.get_by_role("textbox", name="Email address", exact=True)
        address.fill("  User+tag@EXAMPLE.com  ")
        address.press("Tab")
        settled()
        expect(address).to_have_value("User+tag@example.com")
        address.fill("bad @example.com")
        address.press("Tab")
        settled()
        expect(
            page.get_by_text("Enter a valid email address without spaces inside it.", exact=True)
        ).to_be_visible()
        address.fill("")
        address.press("Tab")
        settled()
        assert not page.get_by_text("Simulate email failure", exact=True).count()
        assert not page.get_by_text("Run next sample reminder", exact=True).count()
        expect(
            page.get_by_text("Scheduled email delivery is not active.", exact=False)
        ).to_be_visible()
        expect(
            page.get_by_role("checkbox", name="SMS Notifications — Temporarily unavailable")
        ).to_be_disabled()
        with page.expect_download() as download:
            page.get_by_role("button", name="Download calendar file (.ics)", exact=True).click()
        data = Path(download.value.path()).read_text()
        assert f"DTSTART;VALUE=DATE:{deadline:%Y%m%d}" in data
        page.screenshot(path=str(captures / "reminders.png"))
        evidence["email"] = (
            "visible; surrounding whitespace removed; domain normalized; plus/local case preserved; malformed rejected; sends correctly gated"
        )
        evidence["calendar"] = "current confirmed deadline exported"
        nav("AI assistant")
        questions = [
            "hello",
            "thanks",
            "what can you do",
            "when shiudl i return",
            "when is my deadline",
            "can i wok while im here",
            "what is an i94",
            "can i extend my stay",
            "what if i stay longer",
            "tell me more",
        ]
        for index, question in enumerate(questions):
            chat = page.get_by_placeholder("Ask about public visitor guidance")
            chat.fill(question)
            chat.press("Enter")
            expect(page.get_by_test_id("stChatMessage")).to_have_count((index + 1) * 2)
            settled()
            answer = page.get_by_test_id("stChatMessage").last.inner_text()
            assert "do not answer that question" not in answer, question
            if question.startswith("when"):
                assert deadline.strftime("%B %d, %Y") in answer and "3 calendar days" in answer
            if index >= 5:
                assert "Sources" in answer, question
                page.get_by_test_id("stChatMessage").last.get_by_text("Sources", exact=True).click()
                expect(
                    page.get_by_test_id("stChatMessage").last.get_by_role("link").first
                ).to_be_visible()
                expect(
                    page.get_by_test_id("stChatMessage")
                    .last.get_by_text("Reviewed", exact=False)
                    .first
                ).to_be_visible()
            evidence["conversation"].append({"question": question, "rendered_answer": answer})
        evidence["live_ai_observed"] = any(
            "Gemini · public sources" in turn["rendered_answer"]
            for turn in evidence["conversation"]
        )
        if args.live_ai:
            assert evidence["live_ai_observed"], "Live Gemini generation was not observed."
        page.screenshot(path=str(captures / "conversation.png"))
        nav("Overview")
        nav("AI assistant")
        expect(page.get_by_test_id("stChatMessage")).to_have_count(20)
        page.set_viewport_size({"width": 390, "height": 844})
        settled()
        close = page.get_by_role("button", name="Collapse sidebar")
        if close.is_visible():
            close.click()
        expect(page.get_by_placeholder("Ask about public visitor guidance")).to_be_visible()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
        page.screenshot(path=str(captures / "mobile-chat.png"))
        page.set_viewport_size({"width": 1440, "height": 1050})
        settled()
        if page.get_by_role("button", name="Expand sidebar").is_visible():
            page.get_by_role("button", name="Expand sidebar").click()
        nav("Overview")
        page.get_by_role("button", name="I have left the United States").click()
        page.get_by_role("button", name="Confirm deletion").click()
        settled()
        expect(page.locator(".count-number")).to_have_count(0)
        assert all(
            not field.input_value()
            for field in page.get_by_test_id("stDateInput").locator("input").all()
        )
        nav("AI assistant")
        expect(page.get_by_test_id("stChatMessage")).to_have_count(0)
        evidence["deletion"] = "profile and conversation cleared; no scenario recreated"
        evidence["layout"] = "equal desktop cards; mobile chat no horizontal overflow"
        browser.close()
    (ROOT / "docs/security/browser-phase5.json").write_text(
        json.dumps(evidence, indent=2) + "\n", "utf-8"
    )
    print(
        "Normal app browser acceptance passed; actual clock, all ten questions, dates, email, calendar, deletion. See evidence for AI mode."
    )


if __name__ == "__main__":
    main()
