# Local and Streamlit Community Cloud deployment

Updated November 28, 2026. Reviewed source is published at https://github.com/AJ-7-7/visaguard-ai on `main`. Local direct/iframe rehearsals passed; HTTPS application deployment and Google Sites publication remain pending.

## Local execution

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address=127.0.0.1
```

The existing `.env` remains local and unchanged. Configuration reads server environment and root-level Streamlit secrets, with local `.env` as fallback. Streamlit promotes root scalar secrets into its process environment; configure each key in one deployment location to avoid conflicting values. Public mode skips `.env` entirely, and the public entry's Python lock cannot be disabled by copied secrets. Missing secrets preserve calendar previews and local summaries. Restart after changing deployment secrets/configuration; provider resources are cached by configuration, not shared between differently configured modes.

The existing `scripts/run_private_app.py --authorize-send --authorize-cost --port 8510` launcher keeps one-off email testing on loopback with a privately entered inbox. Never publish that launcher or `scripts/private_email_app.py` as the cloud entry point. The normal app's private email panel still requires loopback, explicit enablement, consent, recipient authorization and spending authority.

## Community Cloud setup

1. The reviewed source snapshot is published at [AJ-7-7/visaguard-ai](https://github.com/AJ-7-7/visaguard-ai), branch `main`. **Do not push the original development history:** the publication audit found an instructor email in older academic documents. A separate sanitized snapshot is prepared under `.runtime/publication-0.5.1`, preserving the original history locally. See [the publication audit](../security/publication-audit.md). Do not commit `.env`, populated `.streamlit/secrets.toml`, `.runtime`, real contacts or credentials. The public GitHub repository was created using the owner’s existing local Git authentication.
2. In Community Cloud select **cloud_app.py**, the desired branch and Python **3.13**. Use the pinned `requirements.txt`. The public entry runs the same UI and pins public mode on the server. It starts with blank manual fictional dates; no scenario is loaded. It does not expose operator email inputs or sends, even if private/live flags are accidentally copied.
3. In Advanced settings → Secrets, use the root-level keys in [the safe template](../../deployment/secrets.example.toml). Set `PUBLIC_APP_BASE_URL` to the actual `https://YOUR-APP.streamlit.app` origin. Do not upload the local `.env`. Leave private-email, live-send, spending, scheduling and SMS flags false. Do not copy operator recipient hashes, Resend keys or database credentials into the public preview.
4. For public Gemini use, privately add its API key and confirm free-tier/project eligibility, terms and the intended audience. Only then set `GEMINI_FREE_TIER_CONFIRMED`, `GEMINI_TERMS_ELIGIBLE` and `GEMINI_PUBLIC_AUDIENCE_APPROVED` to true. Otherwise the app uses cited local summaries. The public rate limit remains five generation attempts per minute per process; review provider quotas for the intended audience.
5. Run the post-deployment checks below before sharing. Review current official policy sources; snapshots older than 30 days stop generation and label the source-review gap.

Streamlit stores deployment secrets in the app's private settings; populated secrets files must stay out of Git. [Official Cloud secrets instructions](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management), reviewed November 28, 2026.

## Direct HTTPS and Google Sites

The app uses relative Streamlit navigation and WebSockets. Shared configuration no longer forces a localhost bind. The repository requests `enableCORS=true` and `enableXsrfProtection=true`; embedding is not a reason to disable either locally or on a configurable host.

**Managed-host limitation:** Community Cloud documents overrides including `enableXsrfProtection=false` and `gatherUsageStats=true`, regardless of repository settings. Do not claim the hosted app retains local XSRF/telemetry settings. Review the effective platform controls before sharing; this prepared entry is restricted to a fictional public preview with no live sends or persistent personal records. Sensitive/private operation remains outside that deployment. [Official Community Cloud limitations](https://docs.streamlit.io/deploy/streamlit-community-cloud/status), reviewed November 28, 2026.

First open the deployed HTTPS app directly. For Google Sites, choose Insert → Embed and use `https://YOUR-APP.streamlit.app/?embed=true`, or its equivalent iframe embed. Allocate sufficient height (about 1,000 px initially) and check mobile scrolling. Include a direct-app link. The configured app origin also provides an “Open VisaGuard in a new tab” link; a new tab may start a separate blank session.

Community Cloud officially supports embedding public apps with `?embed=true`; private-app embedding is not supported. Google Sites can embed a supplied website URL. Actual Google Sites framing, browser cookie restrictions and the final HTTPS host still need verification after publication. [Streamlit embedding](https://docs.streamlit.io/deploy/streamlit-community-cloud/share-your-app/embed-your-app), [Google Sites instructions](https://support.google.com/sites/answer/90569), reviewed November 28, 2026.

## URL and localhost audit

| Area | Result |
| --- | --- |
| Shared `.streamlit/config.toml` | Removed fixed loopback bind; retained CORS/XSRF, theme, telemetry-off and sanitized errors |
| `cloud_app.py` / ordinary UI | Public startup no longer blocked by an app-wide loopback check |
| Operator launcher/page and email panel | Explicit loopback restriction retained; public mode blocks both UI and provider send gate |
| Configuration | Server environment / `st.secrets` supported; no cloud `.env` dependency; no secrets in query parameters |
| Public app links | `PUBLIC_APP_BASE_URL` accepts an explicit HTTPS DNS origin, rejects local/IP hosts, credentials, paths, queries and fragments; never inferred from a request Host header |
| Verification | Existing six-digit OTP entry remains; no token-bearing verification link or automatic verification on GET |
| Management/unsubscribe | Email may link to `/?view=manage`; the visitor must enter the separate private capability code. `view=unsubscribe` is navigation only, never deletion. One-off messages use `/?view=reminders` when an applicable public origin is configured |
| Callback URLs | No OAuth callback, magic-link endpoint or Resend webhook is implemented; provider delivery status remains a server-side API check |
| Provider URLs | Gemini/Resend endpoints are external provider constants, independent of the application origin |
| Old browser fixtures | Local ports remain only in historical/test scripts; never use a fixture as a deployment entry |
| New smoke script | `--url` accepts the actual HTTPS origin; HTTP is permitted only for local rehearsals |

A configured link does not enable verification or scheduled delivery in the public preview. For future persistent reminders the base URL must point to the approved application backed by the same store. Do not direct a private one-off OTP to a public session: enter its code in the original private tab. No email, OTP, record ID or bearer capability is put into a URL.

## Deployment smoke checks

Install development requirements locally and a Playwright Chromium browser (`python -m playwright install chromium`), or pass `--browser` with an existing Edge/Chromium executable. The smoke script uses fictional dates and never sends email.

```powershell
# Public HTTPS: countdown, labels, navigation, session isolation, SMS lock, mobile and deletion
.\.venv\Scripts\python.exe scripts\deployment_smoke.py --url https://YOUR-APP.streamlit.app --expect-public
# After public AI audience/terms/cost eligibility is approved: one public-topic generation
.\.venv\Scripts\python.exe scripts\deployment_smoke.py --url https://YOUR-APP.streamlit.app --expect-public --live-ai
# Frame behavior at the deployed origin
.\.venv\Scripts\python.exe scripts\deployment_smoke.py --url https://YOUR-APP.streamlit.app --expect-public --embed
# Actual published Google Sites page, including its iframe/nested frame loading
.\.venv\Scripts\python.exe scripts\deployment_smoke.py --url https://YOUR-APP.streamlit.app --expect-public --embed-page-url https://sites.google.com/view/YOUR-SITE
# Configuration states only; run in the intended private environment, never publish diagnostics
.\.venv\Scripts\python.exe scripts\provider_check.py
```

For an authorized delivery rehearsal, separately run the existing private app launcher with explicit send/cost flags and a hidden authorized inbox. Verify receipt of the OTP, enter it in that private session, send at most one test reminder and confirm receipt separately from API acceptance. Clear the contact afterward. This is an operator acceptance step, never an automated regression send. The Phase 5 authorized inbox delivery remains verified; no new email was sent during these refinements.

## Scheduling and remaining gates

Immediate verification/test email is separate from future scheduled delivery. Scheduling remains inactive until independent encrypted PostgreSQL/key storage, scoped access, retention/deletion under concurrency, backup/key destruction and a worker are validated. Only after that evidence exists may the owner set `SCHEDULED_DELIVERY_VALIDATED=true` in the controlled app/worker, along with the existing send, spending and recipient gates. The checked-in worker workflow now passes that validation flag and the application base URL. It has not run remotely. Public mode always rejects live delivery regardless of these flags.

Cloud sleeps/restarts can discard session memory and interrupt timers; there is no background-delivery guarantee. An independent worker must enforce persistent expiry. Browser tab state is cleared on the next interaction after expiry; application session cleanup remains the existing inactivity mechanism. See [provider and worker requirements](providers-and-worker.md). Publication auditing passed all 300 tests in a fresh Python 3.13 Linux container and resolved all runtime pins for manylinux 2.28. Actual Community Cloud execution, HTTPS/Google Sites acceptance and any persistent scheduling remain deployment gates, not completed work.
