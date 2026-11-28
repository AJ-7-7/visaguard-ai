# Validation evidence

## Version 0.5.1 — November 28, 2026

300 tests pass; the refinement run measured 94.07% business statement coverage. Local direct/iframe browser checks passed. Publication auditing additionally checks all reachable Git blobs and screenshot text; see [the publication audit](publication-audit.md). Historical Phase 5/4/3 counts below remain evidence for their own checkpoints, not current deployment claims.

## Phase 5 — November 28, 2026

277 tests pass; 93.95% business statement coverage (1,677/1,785; UI excluded). Ruff, dependency consistency, secret scan and both dependency audits pass. Actual normal app.py/real-clock browser acceptance and live integrations are documented in the [current delivery report](../../FINAL_DELIVERY_REPORT.md). The owner confirmed the authorized test reminder arrived; automated regression tests remain offline. Earlier phase sections below are historical.


## Phase 4 — November 28, 2026

The current suite passes **270 tests**, with **94.29%** business statement coverage (1,635/1,734; UI excluded). Ruff lint/format, dependency consistency and the repository secret scan pass. Runtime and development dependency audits report no known vulnerabilities in their Phase 4 snapshots. Automated tests remain offline; no live email or SMS was sent.

The actual Edge browser acceptance run covers saved deadlines at 90, 30, 7, 1, 0 and -1 days against November 28, navigation persistence, visible demo email input, validation, verification/cooldown/change, conversation turns, suggested questions, deletion and mobile layouts. See [browser results](browser-phase4.json) and [screenshots](../../assets/screenshots/phase4/). The original countdown failure was not reproduced on the Phase 3 baseline: saved 90-day and 30-day deadlines also survived navigation there.

A separate authorized Gemini generation succeeded using only canonical public-topic content and official-source summaries. Resend delivery is **not verified**: exact destination and cost authorization remain pending. The configured sender has not been verified with the provider. Missing database URLs still allow private/demo use. See the [current delivery report](../../FINAL_DELIVERY_REPORT.md) for current configuration states and remaining actions.

## Phase 3 historical evidence

November 28, 2026. Windows, Python 3.13.7, project .venv. Local synthetic fixtures and network-blocked automated tests. Baseline: 155 tests, 93.95% coverage in Phase 2.

| Check | Observed result |
| --- | --- |
| Full Pytest suite | **251 passed**, zero failures |
| Business statement coverage | **94.25%**, 1,623/1,722 statements; UI excluded |
| Ruff lint/format | Passed |
| pip check | No broken requirements |
| Runtime dependency audit | No known vulnerabilities; [snapshot](dependency-audit-phase3.json) |
| Development dependency audit | No known vulnerabilities; [snapshot](development-dependency-audit-phase3.json) |
| Secret scan | Passed; no detector findings |
| Configuration integrity | .env hash unchanged, ignored and untracked; secrets.toml ignored/untracked |
| Streamlit HTTP health | 200 |
| Streamlit AppTest | Consumer flow, email lifecycle, manipulated SMS state, isolated future phone widget and return/deletion passed |
| Fresh-process Edge main journey | Passed; [report](browser-phase3.json) |
| Supplementary Edge review | Passed; [report](supplementary-browser-phase3.json) |
| Synthetic worker | One simulated email, SMS disabled, zero duplicate send, deletion verified |
| Missing database | Sanitized unavailable result; private/demo/calendar remain functional |
| Provider probes | Gemini metadata/model available; Resend recognized restricted key; SMS skipped |
| Controlled generation command | Dry check only; unset attestations prevent a request |

## Security and privacy scope

Regression assertions cover deterministic date arithmetic, unsupported/conflicting/D/S records, approved PDF hash allowlisting, public-source grounding, prompt isolation, cited fallback, bounded model output, no AI date mutation, provider parsing/restrictions/timeouts/quota, email normalization, OTP expiry/attempt limits, scoped management capabilities, authorization, session isolation, retention and deletion failures/races.

Phase 3 adds release-lock tests against manipulated UI state, direct adapters and status requests, old phone/jobs cleanup on active/paused records with email preserved, email verification counters across change/stop, all 245 phone regions, Unicode/international formatting and ambiguity rejection. Future SMS adapter tests explicitly patch the release constant in their fixtures; global external-network blocking remains active. These are future compatibility contracts, not evidence of current SMS availability.

SQLAlchemy transport doubles validate PostgreSQL schema/lock contracts, key/ciphertext separation, key-first deletion ordering/recovery and sanitized read-only connection checks. They do not validate actual PostgreSQL locking, RLS grants, session pooling, infrastructure isolation, WAL/backups, network failures or disaster recovery. No deployed database credentials are configured.

No automated test sends mail/SMS or invokes actual Gemini generation. The operator test is separate and requires explicit authorization. No raw contact, prompt, document, credential or provider exception is logged.

## Browser and visual review

The preview was restarted after the final layout/copy changes with live send and Gemini flags false. Isolated headless Edge checked all five sections at 1440×1050, 1280×800, 820×1180 and 390×844, with equal dashboard dimensions and no horizontal overflow. The journey covers keyboard navigation, local deadline answer, cited fallback, disabled SMS/no phone, email simulation/verification/change/pause/resume, ICS export, RTL and departure deletion; zero browser page errors.

Supplementary checks cover four mobile sections, German long labels, invalid private return access, About and the six-section worksheet HTML. Branded email HTML renders at desktop/mobile widths with unsubscribe instructions. Actual email-client rendering and RTF Word pagination were not tested.

Screenshots are synthetic and stored in assets/screenshots/phase3. Manual visual review examined dashboard, mobile Reminders, email layout and updated architecture graphics. It caught and corrected leftover SMS option copy. Phase 2 contrast/style checks remain relevant to unchanged colors; no full WCAG or screen-reader certification is asserted.

## Resolved findings

- Enforced SMS disablement beyond UI, including direct status requests and legacy cleanup.
- Preserved email and calendar when SMS credentials are absent/invalid.
- Prevented resetting OTP request limits by changing/stopping an email address.
- Sanitized provider failures, separated acceptance/delivery and retained unknown-result no-retry behavior.
- Bound job provider identity to avoid replay/status confusion after configuration changes.
- Corrected floating-point inactivity expiry at the exact boundary.
- Removed obsolete SMS choice/provider text and refreshed current screenshots.
- Added a final UI error boundary and three fault-injection cases so unexpected provider/store/configuration failures cannot render private exception text; navigation remains usable.
- Rechecked accessible official policy pages; retained partial labels for inaccessible CBP/USCIS references.

## Unperformed checks

Actual Gemini generation/relevance; Resend sender/inbox authorization, submission and delivery; deployed PostgreSQL roles/concurrency/backups; remote Linux CI/worker; public hosting; university PatriotAI; Google Sites and course sharing/submission. No independent security audit, production certification, forensic erasure or guaranteed timing is claimed.

Use README commands to reproduce. Browser scripts require optional Playwright and an installed Edge/Chromium; both accept --url, and the main script accepts --browser. Dependency snapshots should be refreshed before publication or after dependency changes. Earlier Phase 2 evidence remains in Git history and phase2 screenshots.
