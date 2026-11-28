# Phase 2 provider research

Reviewed **November 27, 2026** using official provider documentation, official SDK source and PyPI. This is implementation research, not evidence of successful account authentication, a live generation, email delivery or SMS delivery. No `.env` file was read, no credential value was inspected, and no authenticated API request was made for this research. The user authorizes integration work but requires separate authorization for live messages and any paid usage.

## Google Gemini

### SDK and model selection

Use the official `google-genai` package (`from google import genai`, `from google.genai import types`). PyPI lists **3.6.1**, released November 18, 2026, with Python >=3.11. Version 3 changed the default Developer API version to `v1` and the default HTTP transport to `httpx2`; examples copied from earlier versions may have different defaults. Explicitly pin the tested version and API version. Close clients or use their context managers. [Official PyPI package](https://pypi.org/project/google-genai/), [SDK guide](https://googleapis.github.io/python-genai/).

**Recommended candidate:** `gemini-3.5-flash-lite`, subject to availability for the configured account and evaluation on this application's source-grounded questions. Its official model page supports structured outputs. Keep the model configurable and use a specific ID rather than a `latest` alias. [Model documentation](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite).

The pricing page currently gives this model a free input/output tier and paid standard prices of $0.30 input/$2.50 output per million tokens. `gemini-2.5-flash-lite` also remains listed with free-tier access and lower paid rates, but is an older model. A **model with a free tier can still incur charges when used through a paid project**. Never infer cost authorization from the model name or presence of an API key. Avoid paid-only models and optional Search/Maps grounding; provide the project's curated public source excerpts instead. Recheck pricing before changes. [Official pricing](https://aistudio.google.com/docs/pricing).

### Request contract and bounded execution

For the existing `models.generate_content` architecture:

```python
types.HttpOptions(
    api_version="v1beta",
    timeout=15_000,
    retry_options=types.HttpRetryOptions(attempts=1),
)

types.GenerateContentConfig(
    system_instruction=PUBLIC_POLICY_INSTRUCTIONS,
    response_mime_type="application/json",
    response_json_schema=AnswerSchema.model_json_schema(),
    max_output_tokens=700,
    automatic_continuation=False,
)
```

`HttpOptions.timeout` is **milliseconds**, not seconds. Retry `attempts` includes the original request; zero or one disables retries, while the documented default is five. `response_json_schema` is an alternative to `response_schema`; do not supply both, and supply the JSON MIME type. The SDK's automatic continuation can make further requests with separate timeout/retry/billing consequences, so disable it for this bounded educational response. [Official SDK type definitions](https://raw.githubusercontent.com/googleapis/python-genai/main/google/genai/types.py), [HTTP implementation](https://raw.githubusercontent.com/googleapis/python-genai/main/google/genai/_api_client.py).

JSON structure does not prove factual accuracy. Validate the returned schema locally, cap answer length, accept only citation IDs from the retrieved source set, and render URLs from local metadata. Reject fabricated URLs, unsupported deadline calculations or legal determinations. Keep instructions separate from untrusted query text; provide no tools, private database access, uploaded files or personal record context. On timeout, blocked output, empty response, schema failure or unavailable model, return clearly labeled local retrieval. These are application safeguards, not guarantees made by the provider. [Structured-output guide](https://aistudio.google.com/docs/structured-output).

### Read-only diagnostic

`client.models.list(config={"page_size": 10})` lists model metadata. The documented REST route is **GET `https://generativelanguage.googleapis.com/v1beta/models`**, returning `models` and optional `nextPageToken`; model metadata includes `name` and `supportedGenerationMethods`. It does not perform generation or submit a user prompt. Limit pagination and return only an aggregate success/model-availability result, not raw provider objects. This is the appropriate no-generation connectivity check; it does **not** establish a free billing tier, remaining quota, permission to use a model for this purpose, or zero future cost. No explicit per-list charge was identified in the reviewed pricing page. [Models listing API](https://aistudio.google.com/api-reference/models/list-models), [SDK listing examples](https://googleapis.github.io/python-genai/).

Billing status must be verified in the account's AI Studio billing/project settings. The docs describe separate free and paid projects, and projects do not automatically become free when prepaid funds are exhausted. Do not attach billing, add credit or change account configuration during diagnostics. [Billing documentation](https://aistudio.google.com/docs/billing).

### Data processing and regional constraints

The terms effective March 23, 2026 state that unpaid-service prompts and outputs may be used to improve Google products and machine-learning technologies, including human review, and prohibit submitting sensitive, confidential or personal information. Free Gemini therefore receives **public policy material and strictly nonidentifying educational context only**. No claim of zero retention or no training is appropriate. The terms also restrict access to adults and specify paid services for API clients made available to users in the EEA, Switzerland or UK. The billing FAQ says free service is available in those regions; availability is not the same as permission to distribute a free-tier client there. Keep global public live-AI rollout gated pending a review of applicable terms. [Gemini API terms](https://aistudio.google.com/docs/terms), [Billing FAQ](https://aistudio.google.com/docs/billing).

## Resend transactional email

### Request and account diagnostics

Send with **POST `https://api.resend.com/emails`**, `Authorization: Bearer <key>`, JSON content type and fields `from`, `to` (prefer a one-element array), `subject`, `html`, and `text`. Provide the text alternative explicitly. Resend can derive text from HTML, but a deterministic application template is easier to review. Do not add private identifiers, tracking pixels, attachments, CC or BCC. Escape dynamic HTML fields. A returned email ID is a submission result, not proof of inbox delivery. [Send Email API](https://resend.com/docs/api-reference/emails/send-email).

**GET `https://api.resend.com/domains`** is a read-only domain diagnostic, with a paginated object containing `data` and `has_more`; domain fields include `name`, `status` and sending capabilities. Keep the output aggregate/sanitized. Do not create domains or send test messages to discover permissions. [List Domains API](https://resend.com/docs/api-reference/domains/list-domains).

Keys can have `full_access` or `sending_access`, optionally scoped to a domain. A sending-only key may legitimately fail a domain-list diagnostic. The documented error is HTTP 401 with `restricted_api_key`; this means the permission probe is unavailable, not that sending credentials are invalid. Full-access keys are not a prerequisite for sending. [Key permissions](https://resend.com/docs/api-reference/api-keys/create-api-key), [API errors](https://resend.com/docs/api-reference/errors).

The shared `resend.dev` sender is for testing to the account owner's own email. Sending to other people requires a verified domain and a matching `from` address; quota, account review and other restrictions can still apply. A verified-domain result must not be reported as unrestricted worldwide deliverability. Classroom recipients still require explicit authorization and an application allowlist. [Official test-domain restriction](https://resend.com/docs/knowledge-base/403-error-resend-dev-domain).

### Idempotency, retries and delivery state

Use a stable, random `Idempotency-Key` header for each logical message, maximum 256 characters. Resend retains the key for **24 hours** and replays the original result for the same payload. Keep the payload unchanged across retries. A 409 `concurrent_idempotent_requests` may be retried later; 409 `invalid_idempotent_request` means payload mismatch and requires investigation, not a newly generated key to force a send. Never retry an uncertain old submission after the retention window without reconciliation. [Idempotency documentation](https://resend.com/docs/dashboard/emails/idempotency-keys).

HTTP 429 includes distinct `rate_limit_exceeded`, `daily_quota_exceeded` and `monthly_quota_exceeded` cases. Respect `retry-after`/`ratelimit-reset`; quota exhaustion is not a reason for fast retries or an automatic upgrade. Free daily quotas reset at midnight UTC. Read the structured error name, but never log raw error text because it may include recipient addresses. [Usage limits](https://resend.com/docs/api-reference/rate-limit), [Error types](https://resend.com/docs/api-reference/errors).

Engineering recommendation: persist an attempt before sending and the returned provider ID afterward. For transport timeout/5xx, mark outcome uncertain and retry only with the same body/key inside the 24-hour window, after confirming consent, authorization, retention and cancellation state again. If a process restart loses that context, fail closed. Deletion cancels **all future requests**, including a retry that might otherwise reconcile an uncertain send. An email already accepted by the provider cannot be promised canceled.

**GET `/emails/{email_id}`** exposes `last_event` when authorized; retrieving the response may also return message content, so minimize what is retained or logged. Webhook events distinguish `email.sent` from `email.delivered`, `email.bounced`, `email.failed`, `email.delivery_delayed`, `email.suppressed` and complaints. Delivered means acceptance by the recipient's mail server, not that a person read it. [Retrieve email](https://resend.com/docs/api-reference/emails/retrieve-email), [Event types](https://resend.com/docs/webhooks/event-types).

Only accept webhook updates after signature validation using the **raw body**, `svix-id`, `svix-timestamp`, `svix-signature` and the endpoint-specific signing secret. Deduplicate events and reject replays; do not use a normal API key as the webhook secret. A local Streamlit process alone does not provide a reliable public webhook receiver. [Webhook verification](https://resend.com/docs/webhooks/verify-webhooks-requests).

## Vonage SMS

### API choice, auth and payload

The requested API-key/secret integration can use the documented SMS REST API, distinct from the newer Messages API. Send with **POST `https://rest.nexmo.com/sms/json`**, HTTP Basic authentication containing `api_key:api_secret`, and an `application/x-www-form-urlencoded` body. Required message fields are `from`, `to`, `text`; set `type` explicitly to `text` or `unicode`. Normalize phone numbers internally as E.164; serialize the recipient as country-code digits without `+`, consistent with the documented numeric wire format. Sender support varies by country.

Optional `client-ref` supports up to 100 characters and is echoed in responses/receipts. It is a correlation reference; the specification does not promise server-side idempotency. `status-report-req` requests receipts; `callback` overrides the dashboard receipt URL and is limited to 100 characters. Do not enable `trusted-number`, which bypasses Fraud Defender protections. [SMS API reference](https://developer.vonage.com/en/api/sms).

A documentation discrepancy exists: older troubleshooting text mentions credentials in request parameters, while the current API reference explicitly specifies HTTP Basic. Use the current reference; never place secrets in URL query strings. Keep SMS API payloads (`client-ref`) separate from Messages API payloads (`client_ref`, `channel`, `message_type`). The account's selected API type affects webhook format. [Dashboard API settings](https://developer.vonage.com/en/dashboard/control/api-settings).

### Status and safe retry behavior

Check every member of the returned `messages` array. Status is a **string**, and `"0"` means accepted for delivery, not delivered. Relevant errors: `1` throttled; `2` missing parameters; `3` invalid parameters; `4` invalid credentials; `5` platform error; `6` invalid message; `7` barred number; `8` barred account; `9` insufficient credit; `11` SMS HTTP service not enabled; `12` excessive length; `14` invalid signature; `15` unauthorized sender. Do not auto-top-up on status 9. [Troubleshooting reference](https://developer.vonage.com/en/messaging/sms/guides/troubleshooting-sms).

Engineering recommendation: durable uniqueness by logical reminder/channel and a serialized dispatch claim are essential. Retry a definite throttle/rejection only when its documented meaning permits it and within a bounded policy. A timeout, disconnect, malformed success response, 5xx or partially accepted multipart send has an uncertain outcome: preserve `unknown`, stop automatic sends for that job, and reconcile through provider evidence. Reusing `client-ref` is **not** duplicate protection. Never resend an entire multipart message merely because one segment failed.

Delivery receipts use `messageId`, `status`, `err-code` and possibly `client-ref`. States include `accepted`, `delivered`, `buffered`, `expired`, `failed`, `rejected`, `unknown`. Receipts may be per segment, delayed or limited by carriers; even a receipt is not an absolute guarantee of handset receipt. [Delivery receipt guide](https://developer.vonage.com/en/messaging/sms/guides/delivery-receipts).

The SMS API does **not** sign incoming webhooks by default. Vonage says signed receipts/inbound messages require enablement through support and a separate signature secret. Until that is configured and verified, do not treat an unauthenticated callback as authoritative. Reports API can reconcile historical records, but it has its own pricing: do not silently call it as a supposedly free diagnostic. [SMS signatures](https://developer.vonage.com/en/getting-started/concepts/signing-messages), [Reports overview](https://developer.vonage.com/en/reports/overview).

### No-send health check, trial restrictions and international delivery

**GET `https://rest.nexmo.com/account/get-balance`** uses HTTP Basic and returns `value` (EUR) and `autoReload`. This is a balance read, not a message or top-up. A successful result establishes that the credentials can read balance; it does not prove SMS activation, recipient eligibility, sender registration, country routing, free credit availability or delivery. Never call POST `/account/top-up` during setup. [Account API](https://developer.vonage.com/en/api/account).

The official trial article says SMS may go to the registered number plus **up to four additional verified test numbers**. Adding them involves a PIN verification flow in the provider dashboard; merely configuring an application allowlist does not satisfy provider verification. Unlisted numbers may be rejected with code 29. Trial credit, remaining allowance and enabled routes must be checked for the actual account; public documentation is not proof of its current entitlements. [Trial recipients](https://api.support.vonage.com/hc/en-us/articles/204014853-How-do-I-add-test-numbers-during-my-Vonage-API-trial).

Keep number validity separate from delivery availability. National regulations and carrier rules can require particular senders or registration (including US 10DLC), and some countries require entity/content identifiers. Do not promise worldwide SMS delivery or bypass sender/traffic restrictions; offer email/calendar alternatives. [Vonage SMS concepts](https://developer.vonage.com/en/messages/concepts/sms), [SMS API reference](https://developer.vonage.com/en/api/sms).

Use `text` only for GSM standard/extension characters; other scripts need `unicode`. Common single-segment limits are 160 GSM septets or 70 Unicode code units; multipart capacities are lower, and extension characters consume additional space. Preview/count segments and cap them because multiple segments can incur multiple charges. Avoid an ASCII-only test, which misclassifies supported GSM characters and fails to account for extension-table characters. [Encoding guide](https://developer.vonage.com/en/messaging/sms/guides/concatenation-and-encoding).

## Implementation and verification boundaries

- At research time, provider packages were not installed in the project environment; this document does not prescribe a completed installation. REST adapters do not require Resend/Vonage SDKs.
- Mock transport and SDK responses in automated tests. No test sends to a real destination, performs a live generation, buys numbers, adds credit or changes provider settings.
- Gate each channel independently on explicit consent, destination verification, an authorized recipient allowlist and an authorized cost mode. A failed SMS channel must not disable working email.
- Diagnostic results should be distinct: missing configuration, credential rejected, restricted-key probe unavailable, connected but capability unverified, quota exhausted, and provider unavailable. Never print tokens, phone numbers, email addresses, request bodies or raw provider exception objects.
- Authentication success, provider acceptance, delivery evidence and human receipt are separate states. Live provider adapters can be implemented and mocked without claiming a live send occurred.
- Before enabling real reminders, retain the existing pre-send deletion/expiry checks, secure temporary management authorization, durable worker requirements and provider-retention disclosures. Provider-side records and already delivered messages are outside local deletion guarantees.

Re-review all provider contracts, pricing and data terms before deployment or changing the pinned model/SDK. These sources can change independently of this repository.
