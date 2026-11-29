# Local and Streamlit Community Cloud deployment

Updated November 28, 2026. Existing repository: [AJ-7-7/visaguard-ai](https://github.com/AJ-7-7/visaguard-ai), branch **main**. Existing public app: https://visaguard-ai.streamlit.app/. Deploy **cloud_app.py**, Python **3.13**, with the pinned **requirements.txt**. See [current verification status](../../FINAL_DELIVERY_REPORT.md).

## Local execution

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address=127.0.0.1
```

Local `.env` is unchanged. Public `cloud_app.py` skips `.env` and pins public mode independently of copied flags. Do not deploy `app.py`, `scripts/private_email_app.py`, the private launcher or a browser fixture. No database is needed for session dates, schedule previews, calendars or the bounded immediate email demonstration.

The existing private launcher remains available for a separately authorized loopback test:

```powershell
.\.venv\Scripts\python.exe scripts\run_private_app.py --authorize-send --authorize-cost --port 8510
```

## Streamlit settings and complete secrets template

Keep repository **AJ-7-7/visaguard-ai**, branch **main**, entry **cloud_app.py**, Python **3.13** and app URL **visaguard-ai.streamlit.app**. Existing deployments normally update after a main-branch push. The post-push HTTPS check still observed the previous UI. Use **Manage app → Reboot**, then verify that saving dates opens Reminders and the old new-tab button is absent. If it remains old, confirm this exact repository/branch/entry in the deployment dashboard before retrying.

The complete root-level TOML is [deployment/secrets.example.toml](../../deployment/secrets.example.toml). Copy its keys into the app's private Settings → Secrets editor, supplying credentials privately. For an existing deployment, **merge missing keys and retain existing working Gemini values**; do not replace them with template blanks. Never upload `.env` or commit populated secrets. Keep `PUBLIC_APP_BASE_URL = "https://visaguard-ai.streamlit.app"`.

Gemini requires the key plus explicit confirmation of free-tier eligibility, provider terms and the public audience. Set the three confirmation flags true only after those checks. Otherwise cited local guidance remains available. Requests contain canonical public questions and reviewed public facts, never traveler dates, addresses or raw conversation text. Public generation remains limited to five attempts per minute per process. Review provider quotas; this is not an unlimited generation service.

### Diagnosing public source summaries

The assistant now shows its first configuration blocker without making a provider request. `AI not configured` means the effective server key is absent; `AI free-tier confirmation required`, `AI eligibility confirmation required` and `public AI approval required` correspond to `GEMINI_FREE_TIER_CONFIRMED`, `GEMINI_TERMS_ELIGIBLE` and `GEMINI_PUBLIC_AUDIENCE_APPROVED`. Each must be confirmed in the cloud server configuration; a local `.env` key or a successful model-list probe does not establish cloud configuration or authorize cost. Environment values take precedence over matching Streamlit secrets, so review conflicting flags privately. Do not turn approvals on merely to remove a fallback label.

Before this correction, a supported public question with the exact unsuffixed `Public source summary` label returned before any Gemini request when configuration approval was incomplete. Unsupported/local-only questions could also receive that label. Provider failures already added `AI unavailable`; those failures now distinguish access, quota, model availability, timeout and response validation using fixed labels, never raw error messages. Source freshness and the five-attempt limit remain separate gates. Only a validated provider response receives `Gemini · public sources`.

The developer-only `scripts/provider_check.py` reports configuration states (including public-audience approval and blockers); `--connect` checks provider metadata by GET only. Run it in the intended server environment: local results cannot prove deployed secrets. A successful model listing does not prove generation or billing eligibility. Live generation needs separate authorized cost review. See [Google API troubleshooting](https://ai.google.dev/gemini-api/docs/troubleshooting), reviewed November 28, 2026.

Leave `PRIVATE_EMAIL_TEST_ENABLED`, `LIVE_NOTIFICATIONS_ENABLED`, `NOTIFICATION_SPENDING_AUTHORIZED`, `SCHEDULED_DELIVERY_VALIDATED` and `SMS_ENABLED` **false**. These broad flags cannot enable public sending. Ordinary visitors can enter a normalized email and preview the schedule but cannot verify it or send mail. The separate presentation grant below is the only public-entry email exception.

[Official Cloud secrets instructions](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management), reviewed November 28, 2026.

## Optional authorized presentation email

This is an immediate demonstration: one verification email and one verified test reminder, to **one owner-approved inbox**, in a maximum **30-minute UTC window**. It does not schedule future emails. No new live email has been sent during this update; automated tests use mocked Resend responses. Prior private email receipt does not establish cloud delivery.

1. Privately set `AUTHORIZED_TEST_EMAIL` to the single permitted inbox, plus the existing `RESEND_API_KEY` and `RESEND_FROM`, in Cloud Settings → Secrets. Streamlit exposes root-level secrets as server environment variables; the app also accepts `AUTHORIZED_TEST_EMAIL` directly from the server environment. A server environment value takes precedence if both are present. This setting is never taken from browser input or the local `.env` in cloud mode. The address is normalized and converted to the existing recipient hash; it is not retained in application settings, prefilled in the UI or printed in diagnostics. A `resend.dev` sender is restricted to the registered account inbox; a verified sender domain is needed for other eligible recipients. An API key or permitted recipient alone does not authorize a send or cost. [Official sender restriction](https://resend.com/docs/knowledge-base/403-error-resend-dev-domain).
2. Immediately before the presentation, explicitly authorize the destination and possible provider cost by running:

   ```powershell
   .\.venv\Scripts\python.exe scripts\prepare_demo_access.py --authorize-send --authorize-cost
   ```

   The helper uses `AUTHORIZED_TEST_EMAIL` from its own process environment when present, otherwise asks for the same inbox at a hidden prompt. Do not put a private address in command-line arguments or chat. It sends nothing and leaves `.env` unchanged. It creates ignored `.runtime/cloud-demo-settings.toml` (seven `DEMO_*` settings) and `.runtime/presentation-access.txt` (random operator code). It stores the destination hash, not the address. Keep both files private; hashes of email addresses are still sensitive configuration.
3. Merge the generated settings into the private Cloud Secrets editor, preserving the other settings and `AUTHORIZED_TEST_EMAIL`. `DEMO_EMAIL_DESTINATION_SHA256` is now optional: omit it, or retain the generated hash only if it matches that inbox. Conflicting values, an invalid address, or an explicitly empty `AUTHORIZED_TEST_EMAIL` disable presentation email. Existing hash-only configurations remain supported when `AUTHORIZED_TEST_EMAIL` is absent. Saving secrets may restart the app. The window starts when the helper runs, so finish configuration promptly. Never reuse an old grant ID for a new window. A deliberate new authorization uses the helper's `--replace` option.
4. Open https://visaguard-ai.streamlit.app/?view=presentation directly. Enter the private operator code from `presentation-access.txt` in the password field. There is no operator link in ordinary navigation and no token in the URL. Configure fictional admission dates if needed, opt into email, enter the approved inbox, give consent and request the code. Enter the received OTP in **that same session**. Verify, explicitly request the test reminder, and independently confirm it arrived. Date/day details are off by default and must be opted into in Advanced settings.
5. Afterward use Privacy → Delete my data (or confirm departure), and set `DEMO_EMAIL_ENABLED = false` in Cloud Secrets. Clear the expired grant settings when no longer needed. Locally remove the private helper files when the owner no longer needs them. Delivered email cannot be recalled.

Required settings for the new recipient configuration:

| Streamlit Secret | Value |
| --- | --- |
| `AUTHORIZED_TEST_EMAIL` | The one permitted inbox, supplied privately |
| `RESEND_API_KEY` | Existing Resend key |
| `RESEND_FROM` | Existing permitted sender |
| `DEMO_EMAIL_ENABLED` | `true` during the authorized presentation |
| `DEMO_EMAIL_SPENDING_AUTHORIZED` | `true` only after authorizing provider cost |
| `DEMO_OPERATOR_TOKEN_SHA256` | Operator-code hash from the helper |
| `DEMO_EMAIL_GRANT_ID` | New grant identifier from the helper |
| `DEMO_EMAIL_STARTS_AT` | Helper-generated UTC start |
| `DEMO_EMAIL_EXPIRES_AT` | Helper-generated UTC expiry, no more than 30 minutes later |

The operator code and OTP remain separate. An inbox alone does not enable ordinary public sending. The authorized session must still opt into email, consent to verification, verify the OTP, and explicitly consent to the single test reminder. A confirmed fictional stay is required for the existing test-reminder button. Calendar exports and reminder scheduling are unchanged.

The server validates the operator hash, recipient hash, consent, current window and OTP. Operator attempts are bounded to five per minute per process; OTP guesses to five per grant/process; proof expires in ten minutes. A process-wide lock consumes each of the two send attempts before network I/O, including failure. Changing browser sessions or deleting data does not reset that budget. No automatic retry occurs.

Across restarts/replicas, the two fixed grant-specific Resend idempotency keys bound provider submissions to one verification and one reminder. Resend documents 24-hour key retention, longer than the entire 30-minute grant. Restart loses verification proof; a newly generated OTP normally conflicts with the earlier payload and is rejected, rather than causing another delivery. Recovery requires deliberate owner provisioning of a new grant. This relies on the existing provider's idempotency contract; it is not a new durable database or a guarantee of recipient delivery. [Resend idempotency documentation](https://resend.com/docs/dashboard/emails/idempotency-keys), reviewed November 28, 2026.

## Direct HTTPS and Google Sites

Open the direct app first. In Google Sites use Insert → Embed with **https://visaguard-ai.streamlit.app/?embed=true**. Allow approximately 1,000 px height initially and test mobile scrolling. A direct-app link may be placed on the surrounding presentation; the app's former Open in New Tab control has been removed. Separate browser tabs may have separate blank sessions.

The app uses relative navigation and WebSockets. Keep local CORS/XSRF protections enabled. Community Cloud documents overrides including `enableXsrfProtection=false` and `gatherUsageStats=true`; repository settings cannot guarantee otherwise. Admission records remain fictional-only on this classroom prototype, temporary cloud contact processing is operator restricted, and no persistent personal records are enabled. Review effective host controls before handling any sensitive information. [Cloud limitations](https://docs.streamlit.io/deploy/streamlit-community-cloud/status), reviewed November 28, 2026.

A generic iframe rehearsal does not establish acceptance in a specific published Google Site or every browser's cookie settings. The published Google Sites URL has not been supplied. [Streamlit embedding](https://docs.streamlit.io/deploy/streamlit-community-cloud/share-your-app/embed-your-app), [Google Sites embedding](https://support.google.com/sites/answer/90569), reviewed November 28, 2026.

## URL and localhost audit

- Shared Streamlit configuration does not force localhost. Private execution/testing retains its loopback restriction. Public presentation access is protected by separate server-only secrets, not a loopback check.
- `PUBLIC_APP_BASE_URL` accepts an explicit HTTPS DNS origin, rejects local/IP hosts, credentials, paths, queries and fragments, and is never derived from a request Host header.
- Verification uses in-session OTP entry. No verification token or contact is placed in a URL. Presentation access likewise requires password entry; visiting a link grants nothing.
- Reminder/management/unsubscribe URLs contain navigation only. Persistent management requires its separate scoped capability and backing store; that infrastructure is not enabled here. No automatic deletion or verification on GET.
- No OAuth callback, magic-link endpoint or Resend webhook is implemented. Provider endpoints are independent of the app origin. No localhost URLs are used for cloud messaging.
- Public demo Resend credentials and enablement read only Streamlit server secrets. Local environment flags cannot silently enable this capability.

## Acceptance checks

Install development requirements and a Playwright Chromium browser, or supply `--browser` with an installed Edge/Chromium executable. The smoke script enters fictional dates, exercises onboarding, all three frequencies, ICS downloads, email normalization/restrictions, ten guidance questions, countdown/navigation, isolated sessions and deletion. It never sends email. Guidance uses the deployment's approved AI configuration; `--live-ai` additionally requires observed Gemini generation.

```powershell
.\.venv\Scripts\python.exe scripts\deployment_smoke.py --url https://visaguard-ai.streamlit.app --expect-public --live-ai
.\.venv\Scripts\python.exe scripts\deployment_smoke.py --url https://visaguard-ai.streamlit.app --expect-public --embed --mobile
# Once the presentation has been published:
.\.venv\Scripts\python.exe scripts\deployment_smoke.py --url https://visaguard-ai.streamlit.app --expect-public --embed-page-url https://sites.google.com/view/YOUR-SITE
```

Calendar events use the selected frequency, delivery time and time zone (including DST), with one alarm per planned reminder and a separate non-alerting recorded-deadline marker. Import behavior and notification permissions are controlled by Google Calendar, Apple Calendar, Outlook or the chosen calendar application. Re-importing a separately downloaded file may create additional copies; remove the old import before replacing a plan. Deleting app data cannot delete imported events.

## Scheduling and publication boundaries

Schedule preview, immediate test email, calendar export and continuous background email are four different capabilities. The first three are implemented; actual cloud email requires the owner setup/receipt check above. **Continuous email scheduling is inactive**, with no new database or worker introduced. Keep its flag false. SMS remains disabled and greyed out.

Cloud sleep/restart can discard all session state; no timer or future-delivery guarantee is made. The existing independent storage/worker validation gates remain applicable only to a future separately approved deployment. Session inactivity cleanup runs every minute while the process lives and on the next interaction; exported/provider copies are outside deletion.

Push only from the existing sanitized publication checkout `.runtime/publication-0.5.1`. Preserve its public history and the original local history. The original development history contains an institutional contact in old academic files and must not be pushed. Follow [publication audit boundaries](../security/publication-audit.md); never copy `.env`, populated secrets, runtime files or private contact data.
