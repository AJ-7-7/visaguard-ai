"""Run locally, never through a public page. --connect makes GET requests only."""

import argparse
import json
import logging
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from visaguard.config import settings  # noqa: E402
from visaguard.diagnostics import connection_check, inspect_config  # noqa: E402


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--connect", action="store_true")
    parser.add_argument("--save-report", action="store_true")
    args = parser.parse_args()
    logging.disable(logging.CRITICAL)
    report = connection_check(settings()) if args.connect else inspect_config(settings())
    text = json.dumps(report, indent=2)
    if args.save_report:
        (ROOT / "docs/research/provider-account-status.json").write_text(text + "\n", "utf-8")
    print(text)


if __name__ == "__main__":
    main()
