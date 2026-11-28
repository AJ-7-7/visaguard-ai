"""Offline secret scan of repository text using detect-secrets' maintained detectors."""

from pathlib import Path

from detect_secrets import SecretsCollection
from detect_secrets.settings import default_settings

ROOT = Path(__file__).resolve().parents[1]
SKIP = {
    ".git",
    ".venv",
    ".cache",
    ".runtime",
    ".pytest_cache",
    ".ruff_cache",
    "__pycache__",
    "htmlcov",
}
SUFFIXES = {".py", ".md", ".toml", ".json", ".yml", ".yaml", ".txt", ".css", ".html", ".example"}


def main() -> int:
    secrets = SecretsCollection()
    scanned = 0
    with default_settings():
        for path in ROOT.rglob("*"):
            if not path.is_file() or any(part in SKIP for part in path.relative_to(ROOT).parts):
                continue
            if path.suffix in SUFFIXES:
                secrets.scan_file(str(path))
                scanned += 1
    findings = secrets.json()
    if findings:
        # Locations only, never discovered values or detector hashes.
        for path, entries in findings.items():
            for entry in entries:
                print(
                    f"Review required: {Path(path).relative_to(ROOT)}:{entry['line_number']} ({entry['type']})"
                )
        return 1
    print(f"Secret scan passed: {scanned} text files; no detector findings.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
