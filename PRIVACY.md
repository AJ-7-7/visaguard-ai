# Privacy policy — private prototype and separate classroom mode

VisaGuard AI is an independent educational project. Public admission examples must be fictional. No government account or restricted database is accessed. The app is not legal advice and does not decide immigration status.

## What we keep

The private session uses only admission class, arrival, a user-confirmed recorded date, time zone, optional reported bond and preferences. The normal interface does not accept document uploads. The retained document parser accepts approved synthetic samples only; raw documents are not persisted or transmitted. There is no permanent immigration history.

The assistant selects public topics locally. When enabled, Gemini receives reviewed public summaries, limitations, citation IDs and privacy-checked public wording assembled from a closed vocabulary. Unknown or potentially identifying text is not forwarded; canonical public topics or local handling are used instead. Personal records, identifiers, contact details and documents are not forwarded. The application keeps at most 20 user/assistant turns in private session memory, cleared on conversation reset, expiry, departure or deletion. No history is sent to Gemini. Input widgets are transient session state, cleared on reset/expiry rerun. Gemini's free service may retain/use submitted public material under its own terms; this is not a zero-retention provider claim.

## Optional reminders

Email and calendar reminders are available. SMS is temporarily unavailable: no phone input, SMS verification or live SMS request is allowed. Each live email needs consent, an expiring code and an explicitly authorized inbox. The separate classroom launcher uses a reserved sample email and simulated verification; it never checks a real inbox. Normal private mode accepts valid real addresses, but sending requires explicit server configuration, destination and cost authorization. Legacy phone and SMS job state is removed on record access/maintenance while preserving email.

Live reminders require separately configured encrypted PostgreSQL storage. Minimal date, destination, consent, verification state, preferences and jobs are encrypted. A different restricted key database holds per-record keys. The app stores only a hash of the private return capability outside ciphertext. Anyone with the management code can manage the record; protect it. A lost code is not recoverable through an unverified contact. No permanent password or account is required.

Resend receives the authorized inbox and message only when live email is explicitly enabled. Default messages omit dates/days; each detail is opt-in. Acceptance is not delivery. Provider records and delivered copies follow external policies. A separately authorized Phase 5 browser test sent one verification email and one test reminder; the owner confirmed receipt. No live sends occur in automated regression tests.

The normal private Reminders page can hold an authorized inbox in process memory without a database. Each verification attempt sends one code, with at most one test reminder after successful verification. Requests are bounded, with a cooldown and five-attempt limits. Proof expires after ten minutes; contact state is cleared on change, stop, session expiry or deletion. The public Cloud entry offers a separate, explicitly enabled presentation grant: one owner-authorized inbox, one verification email and one test reminder in at most 30 minutes. It requires a private operator code and server-side destination/cost authorization; ordinary visitors cannot send. Process-wide attempt limits and fixed provider idempotency keys bound sends across sessions and restarts. It does not enable continuous scheduling. Memory cleanup is not forensic erasure and cannot remove provider copies.

## When we delete it

Private session state and demo reminders expire after 20 minutes inactive, checked every minute while the process is running and on interaction. Process loss removes demo keys. Explicitly consented durable reminders survive browser inactivity, but their application record expires at the earlier of midnight seven calendar days after the recorded deadline or 180 days from creation. Changing a date does not restart the 180-day cap. The independent worker performs persistent retention cleanup; its deployment and operation are required.

OTP challenges expire after ten minutes, permit at most five attempts, and are removed on use, replacement, expiry maintenance or deletion. Each channel has bounded verification requests. Temporary return codes expire with the record. No profile history is retained.

## Stop reminders or delete my data

Stop email in Reminders, pause reminders, or stop all reminders while retaining the current private stay. Changing email revokes the old destination and requires new verification without resetting request limits. Privacy → Delete my data and departure remove the stay and entire reminder aggregate, including legacy phone state. Departure is self-reported and does not notify CBP.

The app verifies authority, serializes deletion with sends, clears channels/challenges/jobs, revokes the record key, removes ciphertext and verifies absence before showing success. Failed cleanup is reported and may need retry. A provider request accepted before deletion cannot be recalled. A revoked key prevents this app from decrypting restored ciphertext, provided historical keys are not restored.

## Limits

The Community Cloud entry accepts fictional admission information only. Ordinary public sending stays disabled; the optional short-lived operator presentation grant is the only immediate email exception. Temporary contacts and verification proof remain in session RAM and are cleared on change, stop, expiry or deletion. Deletion revokes session authorization without resetting the grant send budget. It reads server-side deployment secrets without uploading `.env`. Configured application links carry navigation only, never a contact, verification code or management capability. Admission-class context is added to answers locally after generation. Community Cloud overrides some local settings, including XSRF protection and usage telemetry; effective host controls must be reviewed before publication. See the dated official references and deployment gates in the [Cloud guide](docs/deployment/streamlit-cloud.md).

Application deletion cannot erase downloaded calendars, screenshots, delivered messages, provider records or historical host copies. The key store must not retain restorable deleted keys; deployment must verify backup/WAL/replica policies. Deleting a key from a live database does not establish forensic erasure from physical media. A privileged server operator can access current keys. This prototype has no independent security audit, compliance certification or production reliability guarantee. See [security](SECURITY.md) and the [deployment runbook](docs/deployment/providers-and-worker.md).
