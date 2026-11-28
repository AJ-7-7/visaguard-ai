"""Launch the normal app with one private, process-only authorized email inbox."""

import argparse
import getpass
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from visaguard.phone import normalize_email  # noqa: E402
from visaguard.providers import destination_hash  # noqa: E402


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--authorize-send", action="store_true")
    parser.add_argument("--authorize-cost", action="store_true")
    parser.add_argument("--port", type=int, default=8501)
    args = parser.parse_args()
    if not (args.authorize_send and args.authorize_cost):
        parser.error("Explicit --authorize-send and --authorize-cost are required.")
    try:
        destination = normalize_email(getpass.getpass("Authorized email inbox (hidden): "))
    except ValueError:
        parser.error("Enter a valid email address.")
    environment = dict(os.environ)
    environment.update(
        PRIVATE_EMAIL_TEST_ENABLED="true",
        LIVE_NOTIFICATIONS_ENABLED="true",
        NOTIFICATION_SPENDING_AUTHORIZED="true",
        AUTHORIZED_DESTINATION_HASHES=destination_hash("email", destination),
        VISAGUARD_CLASSROOM_DEMO="false",
        # This launcher authorizes transient tests, never activates durable scheduling.
        DATABASE_URL="",
        KEY_DATABASE_URL="",
    )
    destination = ""
    subprocess.run(  # noqa: S603 — fixed local executable and entry point, no shell
        [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            "app.py",
            "--server.address=127.0.0.1",
            f"--server.port={args.port}",
        ],
        cwd=ROOT,
        env=environment,
        check=True,
    )


if __name__ == "__main__":
    main()
