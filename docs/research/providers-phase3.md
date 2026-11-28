# Phase 3 provider evidence

Reviewed November 28, 2026. See the [sanitized read-only report](provider-account-status.json). No real message or generation request was performed.

| Component | Observed evidence | Not established |
| --- | --- | --- |
| Gemini | Metadata authentication successful; selected model available | Account billing tier, terms eligibility, actual generation and answer quality |
| Resend | Key recognized as sending-only; domain listing prohibited; RESEND_FROM absent | Authorized sender, recipient eligibility, submission, acceptance and delivery |
| SMS | Disabled, including status and diagnostic network calls | No live SMS capability claimed |
| PostgreSQL | Both database URLs absent | Connectivity, deployed permissions, backup isolation, concurrency and erasure |

## Gemini

The [official Google GenAI SDK](https://googleapis.github.io/python-genai/) is implemented with a bounded timeout and one attempt. [Pricing](https://aistudio.google.com/docs/pricing#gemini-3.5-flash-lite) lists a free standard tier, but does not establish this project's tier. The owner must check [billing](https://aistudio.google.com/docs/billing) privately. Both application attestations remain false.

[Terms effective March 23, 2026](https://aistudio.google.com/docs/terms) include audience, age and region restrictions; API clients offered in the EEA, Switzerland or UK require paid services. Unpaid content may be used for improvement and human review. Do not attest eligibility on another person's behalf. Public deployment defaults to offline summaries.

The prepared fixed-question test uses repository-owned facts about visa validity versus admission. No raw question, contact, document or admission record enters the API request. Automated tests cover constrained citations, length, injected text isolation, timeout/quota failures and fallback. They do not establish actual generated-answer quality.

## Resend

A restricted key cannot enumerate domains; that failure does not establish an invalid sending key. Configure an authorized sender first. The resend.dev test domain can send only to the account's registered inbox; other recipients require a verified domain. [Official restriction](https://resend.com/docs/knowledge-base/403-error-resend-dev-domain).

Documented free account limits are 100 emails/day and 3,000/month; this project's plan and remaining quota were not established. Daily/monthly quota responses are restrictions, not successful or queued mail. [Quotas](https://resend.com/docs/knowledge-base/account-quotas-and-limits).

The adapter separates submission, acceptance and delivery. A stable Idempotency-Key accompanies retries after definite throttling; uncertain submission is never automatically repeated. A status GET can confirm a provider event; restricted access leaves delivery unestablished. Acceptance is not inbox receipt or reading. [Send API](https://resend.com/docs/api-reference/emails/send-email), [retrieve API](https://resend.com/docs/api-reference/emails/retrieve-email).

Branded HTML and plain text use reviewed English templates and discreet subjects. Private management codes support stopping reminders; no bearer link, tracking pixel or public unsubscribe endpoint is invented. Actual mail-client rendering, deliverability and account permission checks remain live-test gaps.

## SMS release decision

The final Phase 3 instruction supersedes the earlier Textbelt investigation. No additional SMS provider is being pursued. Existing adapters and global phone metadata remain for offline compatibility tests only. The source release lock cannot be overridden by environment variables or interface state.

Before that instruction, a Vonage metadata check returned HTTP 401 classified as account restricted. It was not a send and does not explain every historical failure. Current diagnostics skip SMS providers entirely. Legacy phone destinations, verification state and queued jobs are removed on record access or maintenance; email remains intact. No SMS account changes, workaround, credits or live tests occurred.

Exact authorized test commands and storage prerequisites are in the [runbook](../deployment/providers-and-worker.md).
