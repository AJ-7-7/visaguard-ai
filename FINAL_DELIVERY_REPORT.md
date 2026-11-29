# Post-deployment corrections — VisaGuard AI 0.5.1

November 28, 2026. Public entry: **cloud_app.py**. Repository: [AJ-7-7/visaguard-ai](https://github.com/AJ-7-7/visaguard-ai). App: https://visaguard-ai.streamlit.app/.

- Confirmed dates → Reminders → Finish or Skip → Overview. Editing dates preserves preferences. Correct countdown calculations remain; the redundant explanation/new-tab button are removed.
- Email input accepts and normalizes valid addresses. Ordinary public sends remain disabled. A private, server-configured operator grant permits one approved inbox, one OTP and one verified immediate reminder within 30 minutes; consent, spending authority, rate limits and provider idempotency apply. Automated verification uses mocks. **No new live email was sent**, and cloud receipt is not yet verified.
- Weekly + urgent, Daily and Important dates update the readable plan immediately. Downloaded ICS matches frequency, local time/time zone and DST, with reminder alarms and a separate deadline marker. Calendar import/notification permissions remain client controlled.
- Urgent flights, cancellation, hospitalization, bond airports/refunds, departure evidence and visitor requirements retrieve relevant official sources. Local dates stay local; Gemini receives canonical public topics. No live flight search, automatic grace period or guaranteed bond refund is claimed.
- **334 tests passed; 94.37% business statement coverage.** Ruff, dependency consistency and runtime/development vulnerability audits pass. Actual local cloud-entry desktop and mobile/iframe journeys pass, including ten guidance questions, isolation and deletion. SMS remains disabled; continuous scheduled email remains inactive.

**Publication/live status:** reviewed update is ready for final history audit and push to the existing main branch. The owner's additional dev-container commit is preserved. Updated HTTPS acceptance follows publication; a local iframe pass does not establish a specific Google Sites deployment.

**Owner actions:** merge the complete placeholder [Streamlit Secrets template](deployment/secrets.example.toml) into private Cloud Settings, preserving working Gemini values. Keep repository `AJ-7-7/visaguard-ai`, branch `main`, entry `cloud_app.py`, Python `3.13`, and base URL `https://visaguard-ai.streamlit.app`. Never upload `.env`.

For optional cloud email, privately add the existing Resend key/sender. Immediately before the presentation run:

```powershell
.\.venv\Scripts\python.exe scripts\prepare_demo_access.py --authorize-send --authorize-cost
```

Enter the approved inbox at the hidden prompt, merge the generated seven settings from ignored `.runtime/cloud-demo-settings.toml`, then open `https://visaguard-ai.streamlit.app/?view=presentation` and enter the code from ignored `.runtime/presentation-access.txt`. Complete consent, OTP and test-reminder receipt in that same session; delete its data and disable the grant afterward. Existing ordinary send, scheduling and SMS flags stay false. [Exact setup and limits](docs/deployment/streamlit-cloud.md).

Remaining checks: actual updated HTTPS app; published Google Sites page (URL not supplied); owner-authorized cloud email receipt; calendar import and notification permissions in the chosen calendar client. Earlier owner-confirmed private email delivery is preserved evidence, not proof of cloud or future scheduled delivery. No new providers, persistent stores or background workers were introduced.
