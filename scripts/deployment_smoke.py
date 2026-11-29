"""Browser smoke for local/cloud URLs; never submits a real email request.

Only manually entered fictional dates are used. This script never sends email.
Guidance questions use the server-approved AI mode; --live-ai requires observed generation.
Use --embed to exercise an iframe, or --embed-page-url for the published Google Site.
"""

import argparse
import json
from datetime import datetime, timedelta
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

from playwright.sync_api import Error, expect, sync_playwright


def application_frame(page):
    """Community Cloud can wrap the app in its own iframe, including inside embeds."""
    for _ in range(450):
        for frame in page.frames:
            try:
                if frame.get_by_role("heading", name="My stay", exact=True).is_visible():
                    return frame
            except Error:
                continue  # A startup/redeployment frame may have been replaced.
        page.wait_for_timeout(200)
    raise AssertionError("The application did not finish loading within 90 seconds.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", required=True)
    parser.add_argument("--browser", help="Optional installed Chromium/Edge executable")
    parser.add_argument("--expect-public", action="store_true")
    parser.add_argument(
        "--live-ai",
        action="store_true",
        help="Require actual public-topic generation in the guidance journey",
    )
    parser.add_argument("--embed", action="store_true")
    parser.add_argument("--mobile", action="store_true")
    parser.add_argument(
        "--embed-page-url", help="Published Google Sites page containing the app iframe"
    )
    args = parser.parse_args()
    origin = urlsplit(args.url)
    if origin.scheme != "https" and not (
        origin.scheme == "http" and origin.hostname in {"localhost", "127.0.0.1"}
    ):
        parser.error("Use HTTPS for deployments; HTTP is allowed only for local smoke tests.")
    if origin.username or origin.password or origin.query or origin.fragment:
        parser.error("Provide the app origin without credentials, query or fragment.")
    today = datetime.now(ZoneInfo("America/New_York")).date()
    with sync_playwright() as p:
        browser = p.chromium.launch(
            **({"executable_path": args.browser} if args.browser else {}), headless=True
        )
        context = browser.new_context(
            viewport={"width": 390, "height": 844}
            if args.mobile
            else {"width": 1440, "height": 1050}
        )
        page = context.new_page()
        page.set_default_timeout(30000)
        if args.embed_page_url:
            if urlsplit(args.embed_page_url).scheme != "https":
                parser.error("The published embed page must use HTTPS.")
            page.goto(args.embed_page_url)
            frame = None
            for _ in range(100):
                frame = next(
                    (f for f in page.frames if f.url.startswith(args.url.rstrip("/") + "/")), None
                )
                if frame:
                    break
                page.wait_for_timeout(200)
            assert frame, "The published page did not load the application iframe."
            surface = frame
        elif args.embed:
            # Public embed parameter, no auth tokens or identifiers in the frame URL.
            page.set_content(
                '<iframe title="VisaGuard" style="width:100%;height:1000px;border:0"></iframe>'
            )
            page.locator("iframe").evaluate(
                "(e, url) => e.src = url", args.url.rstrip("/") + "/?embed=true"
            )
            surface = page.frame_locator("iframe")
        else:
            page.goto(args.url)
            surface = page
        surface = application_frame(page)
        expect(surface.get_by_role("heading", name="My stay", exact=True)).to_be_visible()
        assert all(
            not item.input_value()
            for item in surface.get_by_test_id("stDateInput").locator("input").all()
        )

        def settle():
            page.wait_for_timeout(600)
            expect(surface.get_by_test_id("stStatusWidget")).not_to_be_visible(timeout=30000)
            expect(surface.get_by_test_id("stException")).to_have_count(0)

        def nav(label):
            expand = surface.get_by_role("button", name="Expand sidebar")
            if expand.is_visible():
                expand.click()
                settle()
            surface.get_by_test_id("stSidebar").get_by_text(label, exact=True).click()
            settle()

        surface.get_by_test_id("stSelectbox").filter(has_text="Admission class").locator(
            '[role="combobox"]'
        ).click()
        surface.get_by_role("option", name="B-2", exact=True).click()
        settle()
        for label, day in [
            ("Arrival date", today - timedelta(days=11)),
            ("Recorded deadline", today + timedelta(days=60)),
        ]:
            field = surface.get_by_test_id("stDateInput").filter(has_text=label).locator("input")
            field.fill(day.isoformat())
            field.press("Tab")
            settle()
            field.press("Escape")
            settle()
        confirmation = surface.get_by_role(
            "checkbox", name="I confirm this recorded date", exact=True
        )
        confirmation.focus()
        confirmation.press("Space")
        settle()
        expect(confirmation).to_be_checked()
        expect(surface.get_by_role("button", name="Save my stay", exact=True)).to_be_enabled()
        surface.get_by_role("button", name="Save my stay", exact=True).click()
        settle()
        expect(surface.get_by_role("button", name="Skip for now", exact=True)).to_be_visible()
        email = surface.get_by_role("textbox", name="Email address", exact=True)
        email.fill(" Visitor+Study@EXAMPLE.COM ")
        email.press("Tab")
        settle()
        expect(email).to_have_value("Visitor+Study@example.com")
        expect(surface.get_by_role("button", name="Send verification code")).to_be_disabled()
        calendars = {}
        from pathlib import Path

        for label in ["Weekly + urgent (recommended)", "Daily", "Important dates only"]:
            frequency = (
                surface.get_by_test_id("stSelectbox")
                .filter(has_text="Frequency")
                .locator('[role="combobox"]')
            )
            frequency.click()
            page.wait_for_timeout(800)
            frequency.fill(label)
            frequency.press("Enter")
            settle()
            expect(surface.get_by_text("Upcoming reminders", exact=True)).to_be_visible()
            with page.expect_download() as pending:
                surface.get_by_role(
                    "button", name="Download calendar file (.ics)", exact=True
                ).click()
            content = Path(pending.value.path()).read_text(encoding="utf-8")
            settle()
            assert "BEGIN:VCALENDAR" in content and "SUMMARY:Review recorded travel date" in content
            assert "BEGIN:VALARM" in content
            calendars[label] = content.count("BEGIN:VEVENT")
        assert (
            calendars["Daily"]
            > calendars["Weekly + urgent (recommended)"]
            > calendars["Important dates only"]
            == 6
        )
        for days in [14, 7, 3, 1, 0]:
            due = (
                datetime.combine(today + timedelta(days=60 - days), datetime.min.time())
                .replace(hour=9, tzinfo=ZoneInfo("America/New_York"))
                .astimezone(ZoneInfo("UTC"))
            )
            assert f"DTSTART:{due:%Y%m%dT%H%M%SZ}" in content
        surface.get_by_role("button", name="Finish setup", exact=True).click()
        settle()
        expect(surface.get_by_text("Total = arrival", exact=False)).to_have_count(0)
        expect(surface.get_by_role("link", name="Open VisaGuard in a new tab")).to_have_count(0)
        expect(surface.locator(".count-number")).to_have_text("60Days remaining")
        expect(
            surface.get_by_text("Total authorized stay (from your record): 71 days", exact=False)
        ).to_be_visible()
        nav("My requirements")
        nav("Overview")
        expect(surface.locator(".count-number")).to_have_text("60Days remaining")
        # Independent browser session must never inherit the first profile.
        second = browser.new_context()
        other = second.new_page()
        other.goto(args.url)
        other_surface = application_frame(other)
        expect(other_surface.get_by_role("heading", name="My stay", exact=True)).to_be_visible()
        expect(other_surface.locator(".count-number")).to_have_count(0)
        second.close()
        nav("Reminders")
        expect(
            surface.get_by_role("checkbox", name="SMS Notifications — Temporarily unavailable")
        ).to_be_disabled()
        expect(
            surface.get_by_text("Scheduled email delivery is not active.", exact=False)
        ).to_be_visible()
        if args.expect_public:
            expect(surface.get_by_role("textbox", name="Email address", exact=True)).to_be_visible()
            expect(surface.get_by_role("button", name="Send verification code")).to_be_disabled()
            expect(surface.get_by_role("button", name="Send test email")).to_have_count(0)
        nav("AI assistant")
        chat = surface.get_by_placeholder("Ask about public visitor guidance")
        chat.fill("hello")
        chat.press("Enter")
        expect(surface.get_by_test_id("stChatMessage")).to_have_count(2)
        questions = [
            ("Where can I find flights? I have one day left.", "Google Flights"),
            ("My flight got cancelled and my deadline is tomorrow.", "rebooking"),
            ("What if I am hospitalized and cannot leave?", "medical"),
            ("How can I avoid losing my visa bond?", "I-352"),
            ("Can I extend my stay?", "extension"),
            ("Which airport should I leave from if I have a visa bond?", "commercial"),
            ("What documents should I keep after departure?", "boarding passes"),
            ("What are my requirements for a visitor visa?", "DS-160"),
            ("When should I leave?", "60 calendar days"),
            ("My fligth was canceld", "Google Flights"),
        ]
        generated = 0
        for question, expected in questions:
            chat.fill(question)
            chat.press("Enter")
            settle()
            response = surface.get_by_test_id("stChatMessage").last
            expect(response).to_contain_text(expected, timeout=30000)
            expect(response).not_to_contain_text("curated sources do not answer")
            if "Gemini · public sources" in response.inner_text():
                generated += 1
        if args.live_ai:
            assert generated > 0, "Live generation was requested but only fallback was observed."
        page.set_viewport_size({"width": 390, "height": 844})
        settle()
        collapse = surface.get_by_role("button", name="Collapse sidebar")
        if collapse.is_visible():
            collapse.click()
            settle()
        expect(chat).to_be_visible()
        assert surface.locator("html").evaluate("e => e.scrollWidth <= innerWidth + 1")
        page.set_viewport_size({"width": 1440, "height": 1050})
        settle()
        expand = surface.get_by_role("button", name="Expand sidebar")
        if expand.is_visible():
            expand.click()
            settle()
        nav("Overview")
        surface.get_by_role("button", name="I have left the United States").click()
        surface.get_by_role("button", name="Confirm deletion").click()
        settle()
        expect(surface.get_by_role("heading", name="My stay", exact=True)).to_be_visible()
        expect(surface.locator(".count-number")).to_have_count(0)
        nav("AI assistant")
        expect(surface.get_by_test_id("stChatMessage")).to_have_count(0)
        browser.close()
    print(
        json.dumps(
            {
                "date": today.isoformat(),
                "transport": origin.scheme,
                "embedded": bool(args.embed or args.embed_page_url),
                "mobile_journey": args.mobile,
                "countdown_navigation_isolation_mobile_deletion": "passed",
                "live_gemini_responses": generated,
                "calendar_event_counts": calendars,
                "onboarding_email_preview_frequencies_guidance": "passed",
                "email_sends": 0,
                "scheduled_delivery": "inactive",
            }
        )
    )


if __name__ == "__main__":
    main()
