# Superseded request — historical only

The later [Phase 3 requirements](requirements-phase3.md) disable SMS and supersede all SMS activation/provider-selection work below. Do not use this file as current authorization.

# VISAGUARD AI — PHASE 3: REAL INTEGRATION VERIFICATION, PHONE INPUT REFINEMENT AND RELIABILITY

## 1. Continue existing development

Phase 2 version 0.2.0 has been completed.

The delivery report states that 155 tests passed with 93.95% business statement coverage. However, live provider integrations remain unverified, and practical usability issues have been identified.

Inspect the existing application, AGENTS.md, PROJECT_STATUS.md, FINAL_DELIVERY_REPORT.md, Git history, provider adapters and automated tests.

Do not rebuild the application.

Preserve the existing design, simplified navigation, privacy architecture, automatic deletion, multilingual resources and academic deliverables.

Execute the improvements independently, test them and fix regressions.

## 2. Fix telephone number formatting and validation

The current telephone input does not provide sufficient formatting feedback or clear validation errors.

Implement a professional international telephone input using the existing phonenumbers/libphonenumber architecture.

Support all existing 245 calling regions.

Accept common legitimate formatting variations, including:

- Spaces.
- Dashes.
- Parentheses.
- Periods.
- International country prefixes.
- Local dialing formats.
- International dialing prefixes where applicable.
- Pasted numbers.
- Supported Unicode digits.
- Leading domestic trunk prefixes where appropriate.

Normalize valid numbers using official numbering metadata.

Display telephone numbers in an appropriate human-readable international or national format.

Use E.164 internally for notification provider requests.

Apply formatting as the user types where supported, or when the input loses focus or is submitted.

Avoid cursor jumps, disruptive Streamlit reruns and accidental digit removal.

Handle pasted international numbers intelligently. If the explicit international prefix differs from the selected region, update the region where unambiguous or request clarification.

Handle shared calling codes correctly.

Do not blindly remove every nondigit character and accept the result.

Reject invalid characters, incomplete numbers, ambiguous numbers, unsupported extensions and impossible telephone numbers.

Display concise inline validation feedback.

Example errors:

- This phone number is incomplete.
- Enter a valid number for the selected country.
- This number cannot receive SMS.
- SMS is not available for this destination. Try email instead.

Distinguish number formatting, number validity, ownership verification and actual SMS deliverability.

Prevent activation or live sending when the destination is invalid or unverified.

Do not require users to manually understand E.164 formatting.

## 3. Replace Vonage as the active SMS provider

My Twilio account was suspended, and Vonage now displays an account-related error.

Do not spend unnecessary development time attempting to work around provider account restrictions.

Preserve the provider-independent messaging architecture.

Add Textbelt as a supported SMS adapter and make it selectable as the active prototype provider.

Use current official Textbelt documentation:

https://docs.textbelt.com/

Implement:

- SMS submission.
- E.164 destination handling.
- API response parsing.
- Quota information.
- Message identifiers.
- Delivery status retrieval where supported.
- Request timeouts.
- Provider error handling.
- Bounded retry policies.
- Duplicate prevention.
- Uncertain-send handling.
- International destination limitations.
- Simulation mode.

Support environment variables such as:

SMS_PROVIDER=textbelt

TEXTBELT_API_KEY=

Adapt variable names to the existing configuration architecture when appropriate.

The public Textbelt testing key is "textbelt". Treat it as a limited demonstration capability, not an unlimited production messaging service.

Keep live sending disabled by default.

Only allow explicitly authorized test destinations.

Do not expose unrestricted public SMS sending through the free test key.

Do not purchase credits, create paid accounts or incur charges without authorization.

Keep Vonage and Twilio adapters optional if already implemented, but ensure unavailable credentials do not prevent application startup.

Do not silently switch to another provider after an ambiguous send result because that could cause duplicate delivery.

If Textbelt is unsuitable, document the reason and prepare AWS End User Messaging or Sinch as potential alternatives.

## 4. Diagnose the actual live messaging failure

Investigate the existing live notification testing script and notification provider adapters.

Determine whether previous failures occurred because of:

- Live-send feature flags.
- Missing recipient authorization.
- Missing sender configuration.
- Incorrect telephone normalization.
- Invalid provider credentials.
- Account restrictions.
- Trial recipient restrictions.
- Unsupported destination.
- Sender registration requirements.
- Insufficient balance or quota.
- API errors.
- Network timeouts.
- Missing database configuration.
- Missing verification state.
- Application logic errors.

Do not guess the cause.

Obtain actual diagnostic evidence where available.

Create a restricted developer diagnostics tool that reports sanitized information without revealing credentials, full telephone numbers or other sensitive data.

Distinguish:

- Provider configured.
- Authentication successful.
- Recipient format valid.
- Recipient verified.
- Sender authorized.
- Provider account restricted.
- Message submitted.
- Message accepted.
- Delivery confirmed.
- Delivery failed.
- Delivery status unknown.

Preserve safe diagnostic information such as provider error categories, sanitized error messages and nonidentifying request references where appropriate.

Never report "Message sent successfully" merely because authentication succeeded.

## 5. Provide useful user-facing error messages

Users must not experience silent failures.

For notification setup, verification and message sending, implement clear and actionable feedback.

Examples:

"Please check your phone number."

"We couldn't send your verification code. Please try again."

"SMS is temporarily unavailable. You can use email instead."

"Your email reminder was accepted for sending."

"Your message was delivered."

"Delivery has not yet been confirmed."

Use accurate wording based on the actual provider state.

Do not expose raw stack traces, credentials, provider account details or technical diagnostics to ordinary users.

Keep messages concise and preserve the clean consumer interface.

## 6. Verify Gemini integration

The previous delivery report confirms Gemini authentication and model availability but states that no actual generation was requested.

Inspect the existing configuration.

Verify applicable free-tier billing and terms requirements.

Do not automatically set consent or billing eligibility flags on my behalf.

Prepare a controlled live generation test using a public immigration policy question and synthetic context.

Ensure no private traveler information is transmitted.

Once I have confirmed the required conditions and authorized the request, verify:

- Actual generation works.
- Answers are relevant.
- Official citations correspond to retrieved sources.
- Responses are concise.
- Errors are handled gracefully.
- The fallback works when Gemini is unavailable.
- The model cannot change a recorded deadline.

Do not classify mock responses or model metadata authentication as verified live AI generation.

## 7. Verify Resend integration

The Resend API key is already in the root .env file.

Inspect the existing configuration without revealing secret values.

Determine whether RESEND_FROM is correctly configured.

Identify whether a verified sending domain is required.

Prepare a controlled test email to my explicitly authorized test inbox.

Do not automatically send a real email without authorization.

Verify actual provider responses and distinguish API acceptance from confirmed delivery.

Provide an actionable explanation if the account only permits sending to the registered test inbox.

Preserve professional HTML and plain-text templates.

Email must remain independently functional when SMS is unavailable.

## 8. Preserve notification preferences

Do not regress any existing notification functionality.

Preserve:

- Email only.
- SMS only.
- Both channels.
- Neither channel.
- Weekly + Urgent Reminders as the default.
- Daily Reminders.
- Important Deadlines Only.
- Preferred languages.
- Time zones.
- Quiet hours.
- Notification previews.
- Schedule previews.
- Independent channel verification.
- Calendar exports.
- Account-free access.

A failed SMS must not prevent an independently functioning and authorized email reminder.

## 9. Separate provider testing from production scheduling

A developer-only test message should not require deployment of the entire persistent notification database and scheduler.

Create an isolated diagnostic test path using synthetic immigration information and explicitly authorized test destinations.

This test path must:

- Avoid unnecessary persistent data storage.
- Not retain contact information after the test.
- Respect provider limits.
- Prevent unauthorized public use.
- Preserve explicit send authorization.
- Avoid exposing credentials.
- Report actual provider results.
- Never modify genuine traveler records.

Maintain all database, encryption and scheduling requirements for continuous real reminder services.

Do not bypass production security controls merely to make testing easier.

## 10. Privacy and automatic deletion

Preserve all existing privacy and security requirements.

Never permanently retain uploaded immigration documents.

Never store unnecessary personal information.

When tracking ends or the user confirms departure:

- Cancel all pending reminders.
- Prevent new notifications.
- Delete temporarily retained telephone numbers.
- Delete temporarily retained email addresses.
- Delete associated admission information.
- Delete notification payloads.
- Invalidate relevant access tokens.
- Clear associated session information.
- Perform applicable cryptographic erasure.
- Verify application-controlled deletion.

Do not claim that previously delivered messages or external provider records have been erased.

Do not weaken authorization, verification, rate limiting or abuse prevention.

Keep the public classroom prototype restricted to synthetic information.

## 11. Configuration and credentials

I already have an existing .env file.

Never overwrite it.

Never print API keys, database connection strings or authentication tokens.

Update .env.example with the actual supported environment variable names.

Document which provider configuration is:

- Required.
- Optional.
- Deprecated.
- Currently unavailable.
- Verified.
- Unverified.

Remove any unnecessary dependency on unavailable SMS providers.

Ensure the application remains operational when optional integrations are missing.

## 12. Automated testing

Expand tests to cover:

- Telephone numbers containing dashes.
- Telephone numbers containing spaces.
- Parentheses and periods.
- Pasted international numbers.
- Domestic trunk prefixes.
- Shared country calling codes.
- Supported Unicode digits.
- Invalid letters and symbols.
- Incomplete numbers.
- Conflicting country prefixes.
- International formatting.
- E.164 normalization.
- Inline validation feedback.
- Invalid destination blocking.
- Textbelt API success responses.
- Textbelt API error responses.
- Quota exhaustion.
- Provider account restrictions.
- Network timeouts.
- Ambiguous send results.
- Delivery status retrieval.
- Duplicate prevention.
- Independent email and SMS operation.
- Privacy preservation.
- Automatic deletion.
- Existing application functionality.

Use mocks for automated provider tests.

Do not send real messages during automated tests.

Run the complete existing test suite and all new tests.

Fix regressions.

Run linting, formatting, dependency auditing and secret scanning.

Visually inspect the improved phone input on desktop and mobile.

## 13. Deployment readiness

Preserve Streamlit Community Cloud deployment compatibility.

Document remaining infrastructure requirements for:

- Persistent encrypted reminder storage.
- Independent encryption key storage.
- Notification scheduling.
- Retention cleanup.
- Secure verification.
- Real notification delivery.

The current DATABASE_URL and KEY_DATABASE_URL are absent according to the previous delivery report.

Do not pretend these databases have been provisioned.

Do not enable real persistent reminders until the required infrastructure and privacy controls are configured and validated.

Continue completing all independent tasks.

## 14. Final delivery report

Update PROJECT_STATUS.md, AGENTS.md, README.md, FINAL_DELIVERY_REPORT.md and relevant academic documentation.

Provide a concise report containing:

- Phone input improvements.
- Actual cause of previously observed failures, if established.
- Textbelt integration status.
- Gemini integration status.
- Resend integration status.
- Actual live test results.
- Provider restrictions.
- Missing credentials.
- Required manual actions.
- Remaining deployment blockers.
- Automated test results.
- Security and privacy review results.

Clearly distinguish implemented, mock-tested, authenticated, live-tested and delivery-confirmed functionality.

Do not stop after fixing the user interface.

Implement and verify all achievable requirements, document genuine external blockers and preserve meaningful Git checkpoints.

Begin immediately.

Maintain our core principles:

Enterprise-grade engineering. Consumer-grade simplicity.

AI explains. Python calculates. Humans verify.

Your journey is temporary. Your data should be too.