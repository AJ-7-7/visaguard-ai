# Email, AI and worker runbook

Phase 5 status (November 28, 2026): actual Gemini responses and an authorized OTP/test email were verified through normal app.py. The owner confirmed receipt; API delivery status remained inconclusive. Both database URLs remain absent, and continuous scheduled delivery is inactive. `.env` was not changed. See the [current report](../../FINAL_DELIVERY_REPORT.md) for the one-command normal-app private email launcher. The older operator page/CLI remain available, but are not required for normal Reminders.

## Classroom mode

Run `.\.venv\Scripts\python.exe -m streamlit run scripts/classroom_demo.py`. No credentials or databases are required. Admissions and destinations are synthetic; email is simulated and calendar export works. Keep LIVE_NOTIFICATIONS_ENABLED=false, SMS_ENABLED=false and Gemini eligibility flags false for the public prototype. Never replace the existing .env.

## Isolated live email test

Use a private interactive terminal. Privately set RESEND_FROM to a sender authorized by Resend. For the registered account inbox, onboarding@resend.dev is the documented test option; other recipients require a verified domain. Review the account plan, remaining quota, sender authorization and exact intended inbox. A sending-only key's domain-list restriction is not a delivery test.

```powershell
# States only; --connect makes read-only Gemini/Resend GETs:
.\.venv\Scripts\python.exe scripts\provider_check.py --connect
# Hidden destination input; no send:
.\.venv\Scripts\python.exe scripts\live_notification_test.py --channel email --preflight
# Only after authorizing this inbox and possible cost:
.\.venv\Scripts\python.exe scripts\live_notification_test.py --channel email --authorize-send --authorize-cost
# Optional second discreet message after OTP verification:
.\.venv\Scripts\python.exe scripts\live_notification_test.py --channel email --authorize-send --authorize-cost --send-reminder
```

The flags and hidden destination create a process-only grant, without changing .env or production gates. One code is sent, with five entry attempts and ten-minute expiry. The optional reminder uses fictional context. No database or worker is required. Destination, code digest and provider IDs remain in memory and are cleared on exit. Provider records and delivered mail remain outside application deletion.

Output separates submission, acceptance, verification and provider delivery state. Never repeat an unknown result as an automatic retry. Check the dashboard privately when status access is restricted. Do not run with HTTP debug logging, screen sharing or terminal recording. SMS is not a CLI channel.

## Controlled Gemini generation

Privately review this API project's free billing tier and audience/region eligibility against the [dated research](../research/providers-phase3.md). Only if true, set GEMINI_FREE_TIER_CONFIRMED=true and GEMINI_TERMS_ELIGIBLE=true; the program does not make these attestations. Then:

```powershell
# Dry check; no generation:
.\.venv\Scripts\python.exe scripts\live_gemini_test.py
# Explicit permission for one fixed public-topic request:
.\.venv\Scripts\python.exe scripts\live_gemini_test.py --authorize-generation
```

Inspect actual_generated, relevance, length, limitations and each official citation. Fallback is not generation success. No paid route or billing change is authorized by these instructions. Return to offline flags before public classroom deployment unless its audience and terms have separately been approved.

## Persistent storage prerequisites

Persistent email requires two PostgreSQL connections: encrypted records and independently managed record keys. Two roles in one database are rejected. Different database names/projects only satisfy syntactic separation; they do not prove independent administrators, backups, replicas, WAL retention or cryptographic erasure.

For a synthetic infrastructure rehearsal, two Supabase projects with separate credentials can demonstrate the schema. For real contacts, use an independently operated key database with a documented lifecycle that cannot restore revoked keys. Standard managed backups may prevent that guarantee. A managed key service with validated destruction semantics is a future replacement requiring implementation, not a current integration. Do not weaken security merely because two project URLs work.

1. Create an authorized Supabase data project. In Connect choose direct PostgreSQL or **session pooler**, never transaction pooler. Session advisory locks must survive commits and provider requests.
2. Provision the independent key PostgreSQL service under its separate access and deletion/backup policy. A second Supabase project is acceptable for a synthetic-only rehearsal with erasure limitations recorded.
3. In each database create a dedicated backend login through secure provider role controls. Grant CONNECT, schema USAGE and initial schema CREATE. Run migration as that login so it owns its table, then revoke schema CREATE. Do not grant these tables to PUBLIC, anon, authenticated or browser clients. Do not use the broad project administrator as the routine application credential.
4. Store DATABASE_URL and KEY_DATABASE_URL in private server secrets. Use postgresql URLs with sslmode=require at minimum; prefer verify-full with correctly configured CA/hostname validation. URL-encode password special characters privately. Never place URLs in command lines, screenshots or Git.
5. Run checks and migration below. Independently audit role privileges; the check verifies connectivity, TLS and schema/RLS states only.
6. Before real contacts, rehearse concurrency, deletion failure recovery, expiry while the app sleeps and ciphertext restoration after key destruction. Audit all key backups/replicas so revoked keys cannot be restored. None of these deployed checks has been performed here.

[Supabase connections](https://supabase.com/docs/guides/database/connecting-to-postgres) and [backups](https://supabase.com/docs/guides/platform/backups), reviewed November 28, 2026. Confirm actual account capabilities and backup defaults.

```powershell
.\.venv\Scripts\python.exe scripts\notification_worker.py --check-connections
.\.venv\Scripts\python.exe scripts\notification_worker.py --migrate
.\.venv\Scripts\python.exe scripts\notification_worker.py --check-connections
```

Migration creates vg_reminders and vg_record_keys in separate databases, enables RLS and revokes PUBLIC/anon/authenticated privileges. Dedicated server table owners operate them; capabilities isolate visitors. The worker holds trusted maintenance access. Check output exposes no rows, credentials or account identities. Missing configuration preserves demo mode.

## Worker and scheduled email rehearsal

```powershell
# No network or persistent credentials needed:
.\.venv\Scripts\python.exe scripts\notification_worker.py --synthetic-smoke
# Persistent simulation after storage setup:
.\.venv\Scripts\python.exe scripts\notification_worker.py
# Only for authorized destinations and cost:
.\.venv\Scripts\python.exe scripts\notification_worker.py --allow-authorized-live
```

A live scheduled rehearsal first requires recorded infrastructure validation and SCHEDULED_DELIVERY_VALIDATED=true. It also needs LIVE_NOTIFICATIONS_ENABLED=true, NOTIFICATION_SPENDING_AUTHORIZED=true and AUTHORIZED_DESTINATION_HASHES containing SHA256 of email:<normalized-address>, computed privately. Hashes are sensitive configuration, not anonymization. Each inbox still requires consent and OTP verification. Use fictional admissions, one authorized inbox and a near-future schedule. Record acceptance separately from delivery. Run the worker twice and verify only one submission, then delete and verify subsequent runs send nothing.

The protected GitHub environment authorized-reminders needs both database URLs, Resend key/sender and destination hashes as secrets. Repository variables AUTHORIZED_REMINDER_WORKER=true and NOTIFICATION_SPENDING_AUTHORIZED=true are explicit owner decisions. Keep unset until local authorized rehearsal and storage checks pass. The workflow runs a synthetic smoke hourly, serializes runs and uploads no contacts. No remote workflow ran here.

Weekly + Urgent means weekly above 14 days, then 14/7/3/1/0. Daily and important-date schedules, local time, DST, quiet hours and deduplication remain deterministic. Optional follow-up is at most one day after the date. Preference/date updates do not reset the original 180-day consent ceiling.

Workers verify active consent and verified email, persist intent before I/O, skip stale backlog and send at most the latest due job within a 12-hour window. Definite throttling retries at most three times; unknown outcomes never automatically resend or switch providers. SMS cleanup runs even on paused records. Locks serialize sends and deletion; accepted mail cannot be recalled.

Retention ends at the earlier of deadline + seven calendar days or 180 days from creation. Key-first deletion precedes ciphertext removal; failure remains recoverable and is never success. An operating worker is needed for persistent expiry. Free hosting can sleep, databases can pause and GitHub scheduling can be delayed/disabled. This academic infrastructure has no delivery-time guarantee.

Return access uses a private random capability code. Save it privately; choose Return to tracking to pause, stop, change verified email or delete. Lost codes have no unverified-email recovery. No bearer tokens appear in URL query strings.

Application-origin links and Cloud secret separation are specified in [the local/cloud deployment guide](streamlit-cloud.md). The public cloud entry always rejects live sending; the existing operator flow stays loopback-only.
