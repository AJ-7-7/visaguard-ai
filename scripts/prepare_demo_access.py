"""Prepare a private, bounded presentation grant. No email sends or .env changes."""

import argparse
import getpass
import hashlib
import os
import secrets
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from visaguard.phone import normalize_email  # noqa: E402
from visaguard.providers import destination_hash  # noqa: E402


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--authorize-send", action="store_true")
    parser.add_argument("--authorize-cost", action="store_true")
    parser.add_argument(
        "--replace", action="store_true", help="Replace the prior local grant files"
    )
    args = parser.parse_args()
    if not (args.authorize_send and args.authorize_cost):
        parser.error("Authorize one verification and one test reminder, including provider cost.")
    try:
        destination = normalize_email(
            os.environ["AUTHORIZED_TEST_EMAIL"]
            if "AUTHORIZED_TEST_EMAIL" in os.environ
            else getpass.getpass("Owner-authorized test inbox (hidden): ")
        )
    except ValueError:
        parser.error("Enter a valid email address.")
    directory = ROOT / ".runtime"
    directory.mkdir(exist_ok=True)
    config_path = directory / "cloud-demo-settings.toml"
    access_path = directory / "presentation-access.txt"
    if not args.replace and (config_path.exists() or access_path.exists()):
        parser.error(
            "Private grant files already exist. Use --replace only to authorize a new grant."
        )
    token = secrets.token_urlsafe(32)
    start = datetime.now(UTC)
    values = {
        "DEMO_EMAIL_ENABLED": True,
        "DEMO_EMAIL_SPENDING_AUTHORIZED": True,
        "DEMO_OPERATOR_TOKEN_SHA256": hashlib.sha256(token.encode()).hexdigest(),
        "DEMO_EMAIL_DESTINATION_SHA256": destination_hash("email", destination),
        "DEMO_EMAIL_GRANT_ID": secrets.token_hex(16),
        "DEMO_EMAIL_STARTS_AT": start.isoformat(),
        "DEMO_EMAIL_EXPIRES_AT": (start + timedelta(minutes=30)).isoformat(),
    }
    config_path.write_text(
        "\n".join(
            f"{key} = {'true' if value is True else chr(34) + value + chr(34)}"
            for key, value in values.items()
        )
        + "\n",
        encoding="utf-8",
    )
    access_path.write_text(token + "\n", encoding="utf-8")
    print(
        "Private grant saved under .runtime. Merge cloud-demo-settings.toml into Streamlit Secrets."
    )
    print(
        "Open presentation-access.txt privately for the access code. Grant expires in 30 minutes."
    )
    print("No email sent. Existing Gemini, Resend and .env settings were not changed.")


if __name__ == "__main__":
    main()
