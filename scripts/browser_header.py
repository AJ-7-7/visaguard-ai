"""Read-only header clearance regression on actual local or deployed entry points."""

import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit

from deployment_smoke import application_frame
from playwright.sync_api import expect, sync_playwright


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", required=True)
    parser.add_argument("--browser", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--direct-only", action="store_true", help="Skip nested iframe startup")
    parser.add_argument(
        "--observe", action="store_true", help="Record the existing layout before a fix"
    )
    args = parser.parse_args()
    origin = urlsplit(args.url)
    if (
        origin.scheme not in {"http", "https"}
        or origin.username
        or origin.password
        or origin.query
        or origin.fragment
        or (origin.scheme == "http" and origin.hostname not in {"127.0.0.1", "localhost"})
    ):
        parser.error("Use a public HTTPS origin or local HTTP app, without credentials or query.")
    args.output.mkdir(parents=True, exist_ok=True)
    evidence = []
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=args.browser, headless=True)
        contexts = {}
        for width, height, embedded in [
            (1440, 1050, False),
            (390, 844, False),
            (1440, 1050, True),
            (390, 844, True),
        ]:
            if embedded and args.direct_only:
                continue
            name = f"{'embedded' if embedded else 'direct'}-{width}"
            if width not in contexts:
                contexts[width] = browser.new_context(viewport={"width": width, "height": height})
            context = contexts[width]
            page = context.new_page()
            page.emulate_media(reduced_motion="reduce")
            if embedded:
                page.set_content(
                    '<style>body{margin:0}</style><iframe title="VisaGuard" '
                    'style="width:100%;height:100vh;border:0"></iframe>'
                )
                page.locator("iframe").evaluate(
                    "(el, url) => el.src = url", args.url.rstrip("/") + "/?embed=true"
                )
            else:
                page.goto(args.url, wait_until="domcontentloaded")
            frame = application_frame(page)
            expect(frame.get_by_test_id("stStatusWidget")).not_to_be_visible(timeout=30000)
            page.wait_for_timeout(400)
            for label in ("Collapse sidebar", "Close sidebar"):
                close = frame.get_by_role("button", name=label, exact=True)
                if width < 700 and close.is_visible():
                    close.click()
                    page.wait_for_timeout(250)
                    break
            frame.evaluate(
                "for(let el=document.querySelector('[data-testid=stMainBlockContainer]');el;el=el.parentElement){el.scrollTop=0}"
            )
            metrics = frame.evaluate("""() => {
                const rect = e => e.getBoundingClientRect();
                const header = document.querySelector('[data-testid=stHeader]');
                const notice = Array.from(document.querySelectorAll('[data-testid=stMainBlockContainer] p'))
                    .find(el => el.textContent === 'Classroom demonstration — use fictional information only');
                const first = notice || document.querySelector('h1');
                const heading = document.querySelector('h1');
                const hr = header && rect(header);
                const visible = header && getComputedStyle(header).visibility !== 'hidden'
                    && getComputedStyle(header).display !== 'none' && hr.height > 0;
                return {
                    header_bottom: visible ? Math.max(0,hr.bottom) : 0,
                    classroom_notice_checked: !!notice,
                    first_top: rect(first).top,
                    first_height: rect(first).height,
                    heading_top: rect(heading).top,
                    no_overflow: document.documentElement.scrollWidth <= innerWidth + 1
                };
            }""")
            metrics.update(view=name, width=width, height=height)
            metrics["clear"] = (
                metrics["first_top"] >= metrics["header_bottom"] + 8
                and metrics["heading_top"] >= metrics["header_bottom"] + 8
                and metrics["no_overflow"]
            )
            evidence.append(metrics)
            page.screenshot(path=str(args.output / (name + ".png")))
            (args.output / "results.json").write_text(
                json.dumps(evidence, indent=2) + "\n", "utf-8"
            )
            print(json.dumps(metrics))
            expect(frame.get_by_test_id("stException")).to_have_count(0)
            if not args.observe:
                assert metrics["clear"], name
                if origin.hostname in {"127.0.0.1", "localhost"}:
                    # Reproduce a framework style injected after our stylesheet.
                    # Top clearance must survive both direct and embed layout resets.
                    late_style = frame.add_style_tag(
                        content=('[data-testid="stMainBlockContainer"]{padding-top:0}')
                    )
                    first_top = frame.locator('[data-testid="stMainBlockContainer"]').evaluate(
                        "el => (el.querySelector('[data-testid=stCaptionContainer] p') || "
                        "el.querySelector('h1')).getBoundingClientRect().top"
                    )
                    assert first_top >= metrics["header_bottom"] + 8, "Late styles clip content"
                    late_style.evaluate("el => el.remove()")
                if metrics["classroom_notice_checked"] and width == 1440 and not embedded:
                    frame.get_by_test_id("stSidebar").get_by_text("Reminders", exact=True).click()
                    expect(
                        frame.get_by_role("button", name="Send verification code")
                    ).to_be_disabled()
                    message = frame.get_by_text(
                        "Email verification is unavailable. The app owner must enable a current presentation email session.",
                        exact=True,
                    ).or_(
                        frame.get_by_text(
                            "Authorize presentation access in this session to verify an email.",
                            exact=True,
                        )
                    )
                    expect(message).to_be_visible()
                    expect(frame.get_by_test_id("stStatusWidget")).not_to_be_visible()
                    page.wait_for_timeout(300)
                    page.screenshot(path=str(args.output / "email-unavailable.png"))
            page.close()
        browser.close()


if __name__ == "__main__":
    main()
