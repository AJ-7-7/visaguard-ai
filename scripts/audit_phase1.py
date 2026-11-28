"""Capture the pre-refinement interface in an isolated headless browser."""

import os
import tempfile
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
PAGES = [
    "Overview",
    "Traveler profile",
    "Document center",
    "Immigration requirements",
    "AI assistant",
    "Notifications",
    "Official resources",
    "Privacy & Data Control",
    "Security & transparency",
    "About VisaGuard AI",
]


def main():
    target = ROOT / "assets/screenshots/phase1"
    target.mkdir(parents=True, exist_ok=True)
    temp = ROOT / ".runtime/browser-temp"
    temp.mkdir(parents=True, exist_ok=True)
    os.environ["TMP"] = os.environ["TEMP"] = str(temp)
    tempfile.tempdir = str(temp)
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            headless=True,
        )
        page = browser.new_page(viewport={"width": 1440, "height": 1000})
        page.goto("http://127.0.0.1:8504", wait_until="networkidle")
        expect(page.get_by_role("button", name="Explore this scenario")).to_be_visible()
        page.get_by_role("button", name="Explore this scenario").click()
        expect(page.get_by_role("heading", name="Your admission details")).to_be_visible()
        page.get_by_text(
            "I reviewed these fictional admission details and confirm the recorded date.",
            exact=True,
        ).click()
        page.get_by_text(
            "These are synthetic demonstration details, with no genuine personal information.",
            exact=True,
        ).click()
        page.get_by_role("button", name="Confirm admission details").click()
        headings = [
            "A clearer view of your stay.",
            "Your admission details",
            "Document center",
            "Immigration requirements",
            "Understand your next step",
            "A timely nudge",
            "Official resources",
            "Privacy & Data Control",
            "Built with clear boundaries",
            "VisaGuard AI",
        ]
        for i, name in enumerate(PAGES):
            page.get_by_test_id("stSidebar").get_by_text(name, exact=True).click()
            expect(page.get_by_role("heading", name=headings[i], exact=True)).to_be_visible()
            page.wait_for_timeout(700)
            expect(page.get_by_test_id("stException")).to_have_count(0)
            page.screenshot(path=str(target / f"audit-{i:02d}.png"), full_page=True)
        browser.close()
    print("Captured all ten baseline pages; no rendered exceptions.")


if __name__ == "__main__":
    main()
