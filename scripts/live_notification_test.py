"""Local interactive operator test; no persistent database or public UI."""

import argparse
import getpass
import json
import logging
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from visaguard.config import settings  # noqa: E402
from visaguard.developer_test import DiagnosticSession  # noqa: E402
from visaguard.diagnostics import notification_preflight  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--channel", default="email", choices=["email"])
    parser.add_argument("--authorize-send", action="store_true")
    parser.add_argument("--authorize-cost", action="store_true")
    parser.add_argument(
        "--send-reminder",
        action="store_true",
        help="Authorize a second discreet reminder after ownership verification",
    )
    parser.add_argument(
        "--preflight", action="store_true", help="Local inspection only; sends nothing"
    )
    args = parser.parse_args()
    logging.disable(logging.CRITICAL)
    if not args.preflight and not (args.authorize_send and args.authorize_cost):
        print("Restricted: explicit destination-specific send and cost authorization are required.")
        return 2
    if not sys.stdin.isatty():
        print("Restricted: use a private interactive terminal; never CI or a public page.")
        return 2
    session = None
    value = ""
    try:
        config = settings()
        value = getpass.getpass("Authorized test inbox (hidden): ")
        if args.preflight:
            print(json.dumps(notification_preflight(config, args.channel, value), indent=2))
            return 0
        session = DiagnosticSession(
            config,
            args.channel,
            value,
            authorize_send=args.authorize_send,
            authorize_cost=args.authorize_cost,
        )
        value = ""
        preflight = session.preflight()
        print(json.dumps(preflight, indent=2))
        if preflight["blockers"]:
            return 2
        print("Sending one VisaGuard verification code. No admission details are included.")
        result = session.request_verification()
        print(json.dumps(result, indent=2))
        if result["state"] not in {"accepted", "unknown"}:
            return 1
        print("Acceptance is not delivery. If uncertain, do not restart this test to resend.")
        code = getpass.getpass("Received verification code (hidden; blank to finish): ")
        verified = session.verify(code)
        code = ""
        print(json.dumps({"recipient_verified": verified, "delivery": session.delivery_status()}))
        if args.send_reminder and verified:
            print(json.dumps(session.send_reminder(), indent=2))
            print(json.dumps({"delivery": session.delivery_status()}))
        return 0 if verified else 1
    except (ValueError, PermissionError):
        print(
            "Test blocked. Check destination format, authorization and sanitized preflight states."
        )
        return 2
    except (Exception, KeyboardInterrupt):
        print(
            "Test unavailable or interrupted. Delivery may be unknown; do not automatically resend."
        )
        return 1
    finally:
        value = ""
        if session:
            session.close()


if __name__ == "__main__":
    raise SystemExit(main())
