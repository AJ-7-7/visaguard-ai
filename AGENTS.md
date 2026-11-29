# VisaGuard AI engineering instructions

Read PROJECT_STATUS.md, project_status.json and recent Git history before work.
Follow docs/requirements.md, docs/requirements-phase2.md and the superseding
Phase 5 requirements in docs/requirements-phase5.md (which supersede prior UX requirements).

- AI explains. Python calculates. Humans verify.
- Public classroom admission records remain synthetic-only. Phase 2 authorizes provider implementation,
  read-only credential checks, and public-topic Gemini integration. Never send unrestricted user text, identifiers, records or history
  to Gemini. Closed public vocabulary and reviewed facts are permitted; unsafe wording stays local. Real email/SMS sends require explicit destination and spending authorization; API keys alone
  do not authorize sends or paid generation. Preserve simulation and offline fallback.
- Never overwrite .env, print values or commit it. Configuration diagnostics expose states only.
- Phase 3 release disables SMS in UI, service, worker and provider gate. SMS_ENABLED=false;
  SMS_RELEASE_AVAILABLE remains false even if an environment flag is changed. Do not pursue
  SMS providers this release. Retain offline future-adapter tests and reusable phone metadata.
- Use Resend for email. The isolated email test requires exact destination and cost authority,
  retains no contacts, sends one OTP and at most one verified reminder.
  Production reminders still require encrypted PostgreSQL, independent keys and scoped verification.
- Phone syntax must be checked before metadata parsing. Do not convert vanity letters or strip
  arbitrary characters; formatting, validity, ownership and carrier delivery are separate states.
- Persist send intent before dispatch; unknown sends never retry or switch providers automatically.
  Remove in-process attempt metadata during verified record deletion.
- Missing DATABASE_URL must not block private/demo mode. Persistent contact storage requires encrypted
  PostgreSQL, scoped access, verification, retention and deletion; do not store real contacts in SQLite.
- Never infer an admission deadline from visa expiry, pending applications or model output.
- D/S, conflicting records and unsupported admissions block tracking.
- Every policy claim needs a dated official citation. No government verification claims.
- Minimize session fields; never log personal data, raw documents, prompts, credentials or tokens.
- Never persist raw PDFs. Uploaded demo files must match approved synthetic sample hashes.
- Reminder operations require scoped capability authorization. Deletion must serialize with sends,
  cancel work, destroy per-record keys, clear records and verify absence before success.
- Encryption keys stay outside persisted data. No real data in SQLite, fixtures or screenshots.
- No paid services, remote repository creation or publication without explicit authorization.
- Work within this project. Use the project .venv; do not change global configuration.
- Run pytest, Ruff, dependency and secret checks; document evidence and remaining gaps truthfully.
- Keep progress and final reports accurate. Use local Git checkpoints after tested milestones.
- Do not mark unavailable integrations or prepared deployment as completed deployment.

Use ordinary implementation judgment and continue through achievable requirements. Preserve
recoverable state if external authentication or environment limits prevent a remaining action.

- Phase 4 retains at most 20 conversation turns in private session memory only. Clear on explicit clear, expiry, departure and deletion; never forward raw history externally.
- Ordinary app.py starts with blank manual dates, no scenario selection or auto-loaded profile. Private manual profiles remain in session RAM; never put them in SQLite. Public classroom use remains synthetic-only via scripts/classroom_demo.py.
- Normal Reminders supports transient live email only on loopback with explicit server enablement and send/cost/recipient gates. Persistent delivery still requires validated PostgreSQL/key storage and worker operation.
- Verify the actual app.py and real clock with scripts/browser_phase5.py on port 8508. Never substitute browser_fixture.py for ordinary-app acceptance or deployment. Do not run live email sends in automated regression tests.
- Cloud uses cloud_app.py: server-pinned public mode, server-side secrets, no local .env dependency. Ordinary public sends stay blocked. The superseding post-deployment request permits one short-lived operator grant for one authorized inbox, one OTP and one verified test reminder, protected by server-secret hashes, consent, spending authority, absolute expiry and fixed provider idempotency keys. Never reset its global attempt budget on session deletion. Keep CORS/XSRF protections enabled where the host permits.
- PUBLIC_APP_BASE_URL is an explicit HTTPS origin. Links may route to a screen but never contain email, OTP or management capabilities and never perform deletion/verification on GET. Scheduled delivery needs explicit infrastructure validation, not just credentials.
