# Final refinements — 0.5.1

Publication audit follow-up: version 0.5.1 is approved for academic deployment. All 300 tests also passed in a fresh Python 3.13 Linux container. An institutional email was redacted from five current academic files; original development history is preserved locally and must not be pushed. Use the separate sanitized publication checkout and [audit procedure](docs/security/publication-audit.md). Source publication succeeded at https://github.com/AJ-7-7/visaguard-ai on `main`; actual Cloud hosting and Google Sites acceptance remain pending. No application feature code changed in this audit.

November 28, 2026. Implementation checkpoint: **e435f07**. The existing application is preserved. Visitor visa questions now retrieve the official application checklist, including DS-160 and required documents. Relevant B-1/B-2 guidance is appended locally; regression tests prove that different admission classes produce identical outbound Gemini requests. Conversational routing, typo tolerance, follow-ups and dated official citations remain.

Countdown labels now distinguish total authorized stay, elapsed days and remaining days; arithmetic is unchanged. The working private Resend integration is retained, SMS stays disabled, and no new email was sent in this refinement pass. The prior owner-confirmed OTP/test reminder remains delivery evidence, not evidence of continuous scheduling.

Cloud preparation adds root-level server secrets, a public entry locked independently of environment/secrets, validated HTTPS application origins and navigation-only management links. Public mode skips `.env` and blocks operator controls and provider sends even with copied live flags. The local/cloud/URL audit and runnable smoke commands are in the [deployment guide](docs/deployment/streamlit-cloud.md).

**Validation:** 300 tests passed; 94.07% business statement coverage (1,729/1,838, UI excluded). Ruff, dependency consistency and repository credential checks passed; runtime/development audits found no known vulnerabilities. Actual local browser checks passed for requirements generation through Gemini, countdown/navigation, separate sessions, mobile and deletion. The public entry passed direct and iframe HTTP rehearsals. [Sanitized refinement evidence](docs/security/deployment-refinements.json). `.env` is unchanged.

**Remaining deployment actions:**

1. Source is published at https://github.com/AJ-7-7/visaguard-ai on `main`. Deploy `cloud_app.py` on Python 3.13 with the supplied server-secret template and actual HTTPS base URL. Review public Gemini eligibility, terms and quotas before enabling it.
2. Review effective hosting controls: Community Cloud overrides local XSRF and telemetry settings. The prepared public entry is fictional-only, with private email operations excluded; it is not a production service for sensitive records.
3. Run the prepared smoke checks against the actual HTTPS URL and published Google Sites embed, including mobile/cookies, session isolation and deletion. Local Linux regression now passes; actual Cloud execution and Google Sites framing have not been validated here.
4. Keep scheduled delivery disabled until encrypted PostgreSQL, independent key storage, retention/deletion and an operating worker have been validated. Immediate email acceptance/receipt does not satisfy that gate.

GitHub source publication is now complete. Application deployment and Google Sites publication remain pending. No new provider or background architecture was added.

## Historical Phase 5 acceptance — 0.5.0

The evidence below records the earlier Phase 5 acceptance at implementation checkpoint **7e343a6**. Its 277-test count is historical; the current count is above.

## What caused the failures

The ordinary welcome screen required a fictional scenario. Its Start handler called `scenario(...)`, which generated an arrival 30 days earlier and a deadline from the selected offset (including 30 and 14 days). Those values became the session profile. The countdown arithmetic used that profile correctly, but the onboarding supplied fictional information. Phase 4's fixture tests did not verify a blank ordinary onboarding journey. Normal `app.py` already used the real clock; no frozen clock was found in it. The initially observed two Python PIDs were a launcher/child pair for one existing server, not evidence of two conflicting ordinary instances.

Real email was diverted to the demo branch whenever production database configuration was missing. Whitespace also reached the email validator untrimmed. Chat sent greetings and follow-ups into policy retrieval, and title-only reconstruction lost question detail.

## Implemented and verified

- Removed scenario selection, scenario imports, sample loading and document upload from ordinary onboarding. Admission class and both dates begin blank; confirmation saves one profile and opens Overview. Manual records and preferences stay in session RAM; SQLite paths reject non-synthetic admissions.
- **Normal-app browser tests, actual November 28 clock:** custom arrival 23 days earlier; saved deadlines at **90, 60, 14 and 3 days**, with independent total durations **113, 83, 37 and 26 days**. Navigation preserved dates. Planning date, remaining-share display, calendar export and local AI deadline answers followed the confirmed profile.
- Email accepts surrounding whitespace, preserves local-part case and plus addressing, normalizes the domain and rejects internal whitespace/malformed syntax. The normal Reminders page supports explicitly authorized transient verification and one test email without a database. Developer simulation controls are absent; scheduled delivery is clearly inactive. Public classroom simulation has a separate launcher.
- **All ten exact chat messages passed:** hello; thanks; what can you do; when shiudl i return; when is my deadline; can i wok while im here; what is an i94; can i extend my stay; what if i stay longer; tell me more. Greetings and deadline replies stay local. The five policy/follow-up responses were generated by Gemini through the actual UI; official links and dated review labels were inspected. Follow-up expansion uses public topics, not private history. Repeated generic disclaimers were removed from generation instructions.
- **Live email succeeded through normal Reminders:** the owner authorized one inbox and provider cost; Resend accepted the OTP, the received code verified ownership, and one test reminder was accepted. The owner confirmed the reminder arrived. The provider status API did not independently confirm delivery. No destination, code or provider ID is included in evidence. Temporary contact data was deleted through the app, and the authorized test server was closed.
- Departure cleared the profile and conversation without recreating a scenario. Desktop cards remain equal height; mobile onboarding, email and chat were visually checked. SMS remains disabled.

Evidence: [normal browser results](docs/security/browser-phase5.json), [sanitized email result](docs/security/live-email-phase5.json), and [screenshots](assets/screenshots/phase5/). Automated regression: **277 passed**, **93.95%** business statement coverage (1,677/1,785; UI excluded). Ruff, dependency consistency and secret checks pass; both dependency audits found no known vulnerabilities. Automated regression tests make no live sends.

## Remaining limits and exact actions

Open http://127.0.0.1:8501 and enter your dates. No further action is needed to complete the verified one-off email test.

For another explicitly authorized private email session, use this single command; it asks for the inbox with hidden input and opens the same normal app at port 8510 without editing `.env`:

```powershell
.\.venv\Scripts\python.exe scripts\run_private_app.py --authorize-send --authorize-cost --port 8510
```

Continuous email scheduling is **not active**. It still needs validated encrypted PostgreSQL, independent key storage and an operating worker. A successful immediate email does not establish scheduling. Sender acceptance was established only for the authorized inbox; arbitrary-recipient eligibility remains unverified. A resend.dev sender is restricted to its registered account inbox unless a sender domain is verified ([official restriction](https://resend.com/docs/knowledge-base/403-error-resend-dev-domain), checked November 28).

Public hosting remains unperformed and requires separate authorization, security/infrastructure validation and audience/AI-terms review. Normal private mode binds to loopback; the separate classroom launcher remains fictional-only. The assistant supports bounded public guidance, not unrestricted private-case reasoning or government verification.
