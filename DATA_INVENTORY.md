# Data inventory — post-deployment corrections

| Data | Purpose and location | Protection and lifetime |
| --- | --- | --- |
| Admission class, arrival, recorded date, time zone, optional bond | Current private session; confirmed by user | In-process isolation; cleared after 20 minutes inactive, reset or departure |
| Raw approved PDF bytes | Local extraction only | Never written to a repository/database or transmitted; upload widget cleared after processing/reset |
| Raw question | Local routing and privacy check | Unrestricted text not sent to Gemini, not application-logged, bounded private-session history only |
| Current educational answer and up to 20 conversation turns | Current private session | Public facts only; cleared with session |
| Public source corpus | Versioned official URLs, summaries, review dates and limits | Non-personal repository content; stale-source handling |
| Gemini request | Closed public vocabulary, reviewed corpus facts, language and length | Provider terms apply; no traveler records, identifiers, unrestricted question text or history |
| Reminder ID | Scope one temporary aggregate | Random 128-bit ID; not a user identity |
| Management capability/hash | Private code authorizes access; hash in storage | Random 256-bit secret; constant-time checks; never logged or placed in URLs; deleted with record |
| Contacts, consent, date, preferences, jobs and provider IDs | Temporary reminder aggregate | AES-256-GCM ciphertext; reserved contacts in demo; live contacts require PostgreSQL |
| OTP salt/digest, expiry, attempts | Independent destination verification | Inside encrypted aggregate; ten-minute expiry, five attempts; consumed or removed |
| Record key | Decrypt one aggregate | RAM for demo; independent restricted key database for persistence; revoked before ciphertext deletion |
| Send attempt and outcome | Prevent duplicates, bound retries | Encrypted job state; persisted before external request; unknown sends require reconciliation |
| Provider destination/message | Resend email only, when explicitly authorized; SMS disabled | External provider/carrier retention applies; date and day details independently opt-in |
| Legacy phone/SMS state | Not collected in the current UI | Removed on access/maintenance; no new SMS jobs or provider calls; reusable parser metadata contains no contacts |
| Future SMS adapter attempt cache | Offline compatibility tests only in this release | No live SMS requests; record-associated cache entries cleared on cleanup/deletion |
| Private one-off email contact/code digest/provider ID | Explicitly authorized loopback session, including normal Reminders | RAM only, maximum one code and one verified reminder, ten-minute proof window; cleared on change, stop, expiry or deletion; no database, log or report destination |
| Cloud presentation contact and OTP digest | Owner-authorized immediate verification/test email | Session RAM only; ten-minute proof, 30-minute maximum grant; cleared on change, stop, expiry or deletion |
| Presentation operator/destination hashes, grant ID and UTC window | Private Streamlit Secrets; helper output only in ignored .runtime | No raw inbox in helper files; protect hashes; never publish operator code; owner explicitly provisions each grant |
| Presentation attempt budget | Process-wide purpose/attempt counters and fixed provider idempotency keys | No contact in counters/keys; deletion does not reset budget; Resend retains keys for 24 hours, exceeding the 30-minute grant |
| Sanitized diagnostic states | Local report of configuration, HTTP status and fixed error category | No credentials, raw error text, message ID, destination or destination hash; does not establish delivery |
| Authorized destination hashes | Server configuration | Protect as private configuration; hashes do not anonymize guessable addresses/numbers |
| API keys and database URLs | Server-only configuration | `.env`/deployment secrets, gitignored; never printed, committed or included in screenshots |
| Public application origin | Server environment or root-level Streamlit secrets | Validated HTTPS origin; navigation links contain no contacts, OTPs or management capabilities |
| Calendars, downloads and screenshots | User-controlled export | Outside application deletion; no hidden identifier in ICS |

Persistent aggregates expire by deadline + seven calendar days, capped at 180 days from creation. Detailed enforcement and backup limits: [retention](DATA_RETENTION_POLICY.md), [deletion](DATA_DELETION_SPECIFICATION.md), [privacy](PRIVACY.md).

Verification request counters survive stopping/changing email until record expiry/deletion to prevent limit resets. They contain count/time only inside the encrypted aggregate. SMS counters and challenges are removed with disabled-channel state.

Ordinary manual admission profiles and calendar preferences stay in private session RAM. SQLite-backed stores reject non-synthetic admissions on create and update; the legacy synthetic store also rejects them. The normal app never initializes a scenario.

The public Cloud entry permits fictional admission records only and skips local `.env`. Ordinary public sends are blocked at both UI and provider boundaries; the explicit server-secret presentation grant permits only one approved inbox and two immediate messages after operator authorization, consent and OTP verification. No new persistent store is introduced. B-1/B-2 personalization is appended locally; changing the admission class does not change the outbound Gemini request. Host telemetry/security overrides and publication checks are documented in the [Cloud guide](docs/deployment/streamlit-cloud.md).
