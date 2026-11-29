# VisaGuard AI — 0.5.1

Published source: [AJ-7-7/visaguard-ai](https://github.com/AJ-7-7/visaguard-ai), branch `main`, version 0.5.1. Deploy only `cloud_app.py`. Original development history is preserved locally; the public repository contains the audited, sanitized publication history. See the [publication audit](docs/security/publication-audit.md). Public classroom app: https://visaguard-ai.streamlit.app/.

Current Phase 5: normal `app.py` starts with blank manual dates and runs privately at http://127.0.0.1:8501. Use `scripts/classroom_demo.py` for a separate fictional classroom demonstration. Date editing, all ten requested chat messages, live Gemini through the UI, and one authorized email verification/reminder were tested. See [current report](FINAL_DELIVERY_REPORT.md).


A privacy-first academic prototype for understanding and tracking a confirmed admission date. **AI explains. Python calculates. Humans verify.**

![Current dashboard](assets/screenshots/phase5/overview.png)

## Run locally

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address=127.0.0.1
```

For a fresh checkout, create a Python 3.13 virtual environment and install requirements.txt (requirements-dev.txt for checks). On macOS/Linux use .venv/bin/python. No credentials or database are needed for manual dates and calendar reminders. The existing .env is never overwritten.

Cloud preparation now uses `cloud_app.py`, server-side secrets and public sending restrictions. See [local/cloud deployment instructions](docs/deployment/streamlit-cloud.md) for HTTPS, Google Sites and smoke-test steps. The current report distinguishes local checks, cloud acceptance and remaining owner configuration.

## Current release

- Blank manual dates → optional Reminders setup → Overview; deterministic countdown calculations preserved.
- Normalized email input, schedule previews and matching calendar downloads. Cloud email requires a short-lived, owner-authorized operator grant for one inbox; ordinary public sending stays blocked. Scheduled email remains inactive.
- Weekly + urgent, daily and important-date preferences; calendar export, pause, stop and deletion.
- Natural greetings, local deadline answers, practical urgent travel/bond guidance and source-grounded Gemini with privacy-checked public wording.
- SMS remains disabled. Public classroom simulation uses `scripts/classroom_demo.py` and fictional entries only.

Actual normal-app browser acceptance, Gemini generation and owner-confirmed live email receipt passed. See the current report for the post-deployment regression results. See [delivery report](FINAL_DELIVERY_REPORT.md) for evidence and the single-command private email launcher.

## Privacy and limitations

Private manual dates remain in session RAM; public classroom entries remain synthetic-only. Private sessions expire after 20 minutes inactive. Email simulation uses reserved contacts in encrypted memory; live contacts never enter SQLite. The authorized normal-app email test needs no database and clears contact state on change, stop, expiry or deletion.

Persistent reminders require encrypted PostgreSQL plus independently managed per-record keys. Retention ends at the earlier of deadline + seven calendar days or 180 days from creation. Deletion serializes with sends, cancels jobs including legacy SMS, revokes keys and verifies removal. It cannot erase delivered mail, provider records or exported calendars. Managed key backups require independent review; two databases alone do not establish erasure.

This is educational software, not a legal-status determination, government verification or guaranteed reminder service. The motivating classroom anecdote is unverified; no prevention benefit has been measured.

[Privacy](PRIVACY.md) · [Security](SECURITY.md) · [Inventory](DATA_INVENTORY.md) · [Retention](DATA_RETENTION_POLICY.md) · [Deletion](DATA_DELETION_SPECIFICATION.md)

## Validate

```powershell
.\.venv\Scripts\python.exe -m pytest --cov --cov-report=term-missing
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m ruff format --check .
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pip_audit --disable-pip --no-deps -r requirements.txt
.\.venv\Scripts\python.exe -m pip_audit --disable-pip --no-deps -r requirements-dev.txt
.\.venv\Scripts\python.exe scripts\scan_secrets.py
.\.venv\Scripts\python.exe scripts\notification_worker.py --synthetic-smoke
```

Tests block external network and use synthetic fixtures/mocked providers. Coverage excludes the UI, which has Streamlit and browser tests. [Validation evidence](docs/security/validation.md) states exact results and gaps. Browser scripts require optional Playwright and installed Edge/Chromium.

## Deliverables

- [Academic worksheet and package](docs/academic/README.md)
- [13-step demo script](docs/presentation/live-demo-script.md)
- [Google Sites copy](docs/presentation/google-sites-content.md) and [talking points/Q&A](docs/presentation/talking-points-and-qa.md)
- [Architecture](docs/architecture/architecture.md), [notification architecture](docs/architecture/notifications.md) and [official source review](docs/research/source-review.md)
- [Streamlit/GitHub publication instructions and secrets template](docs/deployment/streamlit-cloud.md)
- [Provider, database and worker setup](docs/deployment/providers-and-worker.md)

No public deployment or remote publishing is implied by these prepared materials.
