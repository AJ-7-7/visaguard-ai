# Phase 3 acceptance and scope matrix

Historical evidence only. Current 0.5.1 generation and private email receipt are verified; public deployment must use `cloud_app.py`, never the older `app.py` entry listed below. See the [current report](../../FINAL_DELIVERY_REPORT.md) and [publication audit](publication-audit.md).

November 28, 2026. The [latest Phase 3 request](../requirements-phase3.md) supersedes SMS activation in earlier requests.

| Requirement area | Local evidence | External limitation |
| --- | --- | --- |
| SMS disablement | UI disabled/no phone; service/direct adapter/status/probe guards; manipulated state rejection; legacy cleanup preserves email | Feature deliberately unavailable |
| Future phone service | Libphonenumber formatting, Unicode digits, prefix/shared-code checks, all 245 regions | Format/region validity does not prove deliverability |
| Email and calendar | Consent/OTP, change, pause/resume, settings, stop, ICS, return code and deletion | Public demo simulates email |
| Scheduling | Weekly + urgent/daily/important, DST/quiet hours, deduplication, bounded retries, updates/expiry | Remote timing unverified |
| Gemini | Public-only SDK boundary, local deadline routing, concise output, cited fallback, error/quota tests; live command prepared | Metadata only; eligibility false, generation untested |
| Resend | Safe adapter states, restricted-key diagnosis, no-database private test command | Sender missing; inbox/cost authorization and delivery untested |
| Email templates | Logo/heading, plain text, discreet defaults, opt-in details, unsubscribe/private-code instructions | Actual mail-client rendering untested; non-English safety templates unreviewed |
| Forms/errors/UX | Inline validation, five sections, equal cards, mobile/RTL, no raw diagnostics | Internal browser review, not full accessibility certification |
| Storage/worker | TLS separate-store contract, migration/read-only check, local smoke and protected workflow | URLs absent; true independent key backup/erasure and live locks need validation |
| Privacy/deletion | Scoped authorization, send serialization, key-first removal, failures/retry, absence tests; legacy phone cleanup | Provider/mail/calendar/backups outside local erasure |
| Security | 251 tests; 94.25% coverage; lint/format, dependency and secret checks pass | No independent penetration test or production certification |
| Deployment | Python 3.13, pinned dependencies, app.py, safe defaults, GitHub/Cloud commands and TOML | No repository publication, deployed URL or remote run |
| Academic | Six-section worksheet/HTML/RTF, PatriotAI package, Sites copy, diagrams, current screenshots, 13-step demo and Q&A | Real team fields/account configuration/sharing/submission remain manual |

[Detailed validation](validation.md), [provider runbook](../deployment/providers-and-worker.md), [final report](../../FINAL_DELIVERY_REPORT.md).
