# VISAGUARD AI — PHASE 4: FUNCTIONAL BUG FIXES AND LIVE INTEGRATION VERIFICATION

## 1. Current situation

The existing VisaGuard AI application is at Phase 3, version 0.3.0.

The delivery report claims 251 passing automated tests and 94.25% business logic coverage.

However, actual manual user testing has revealed significant usability and functionality issues.

The previous Codex execution was also interrupted by a usage limit while modifying additional files.

Do not assume that the previous delivery report proves that every feature works correctly.

The objective of this phase is to reproduce, diagnose, fix and verify actual user-facing behavior.

Do not add unrelated features.

Do not redesign the entire application.

Do not introduce unnecessary infrastructure.

Do not restart the project.

## 2. Inspect and recover existing work

Before modifying the application:

- Read AGENTS.md.
- Read PROJECT_STATUS.md.
- Read project_status.json.
- Read FINAL_DELIVERY_REPORT.md.
- Read README.md.
- Inspect Git status.
- Inspect recent Git commits.
- Inspect uncommitted changes.
- Inspect partially completed changes from the interrupted Codex session.
- Inspect the existing configuration and provider adapters.
- Run the existing tests.

Preserve valid unfinished work.

Do not discard changes, reset the repository or overwrite existing credentials.

Never print my .env contents or secret values.

I have already configured Gemini and Resend API credentials.

SMS is intentionally unavailable and must remain disabled.

Do not investigate or integrate any additional SMS providers.

## 3. Critical issue: Countdown does not update correctly

During manual testing, the overview appeared to continue displaying 30 days remaining after the admission dates were changed.

Investigate the complete date lifecycle:

- Date inputs.
- Form submission.
- Date confirmation.
- Validation.
- Save operation.
- Session state.
- Profile model.
- Cached values.
- Dashboard rendering.
- Navigation.
- Deadline engine.
- Time zone calculations.
- Sample profile initialization.
- Application reruns.

Determine whether the issue is caused by incorrect calculation, stale state, a hardcoded demonstration value, a failed save or another actual defect.

Do not guess.

The application must distinguish:

- Total authorized stay duration.
- Days already elapsed.
- Days remaining until the recorded deadline.

Example using a controlled reference date of November 28, 2026:

Arrival: September 28, 2026.

Recorded deadline: December 28, 2026.

Days remaining: 30.

That result is correct even though the total authorized stay is longer.

However, changing the recorded deadline to February 26, 2027, with the same reference date must produce 90 days remaining.

After changing and saving the confirmed deadline, the overview must immediately reflect the new date and countdown.

Remove any hardcoded countdown values.

Do not allow a sample profile to silently overwrite a user's saved changes during navigation or Streamlit reruns.

Ensure that changing a confirmed deadline also updates:

- Recommended planning date.
- Reminder schedule.
- Upcoming reminder.
- Calendar exports.
- Deadline status.
- Relevant AI assistant context.

Use the confirmed deadline as the single authoritative application state.

Do not maintain multiple conflicting copies of the same date.

## 4. Improve countdown presentation

Preserve the existing professional overview design.

The large countdown must clearly display:

- Number of days remaining.
- Recorded admission deadline.

Where helpful, display total authorized duration and elapsed days as secondary information without crowding the page.

Do not confuse total stay duration with remaining stay duration.

Use concise wording.

Ensure negative, zero and positive remaining-day states are accurate.

Do not automatically declare an immigration violation merely because the recorded date has passed.

## 5. Critical issue: Missing email input field

The Reminders page currently shows:

"Bundled sample destination. No message leaves this demo."

It displays a sample verification code but does not allow the user to enter an email address.

This is not the intended user experience.

Restore the email address input field.

Use a clear and simple interface:

Email address

[Enter your email address]

[Send verification code]

After the code is requested:

Verification code

[Enter verification code]

[Verify]

After successful verification:

Email verified

Allow users to change their email address later.

Do not require a telephone number.

Do not require permanent account registration.

Use appropriate email validation.

Show clear inline errors for invalid addresses.

Do not remove the input field simply because the application is in demonstration mode.

## 6. Separate demonstration and private live testing

Maintain a secure distinction between public demonstration mode and restricted private live testing mode.

### Public demonstration mode

- Display the email setup interface.
- Accept designated fictional example addresses or safely handled nonpersistent input.
- Do not persist genuine email addresses.
- Do not send arbitrary real emails.
- Do not transmit entered email addresses externally.
- Clearly distinguish simulated verification.
- Provide a simple sample verification experience.

### Private live testing mode

- Allow entry of an explicitly authorized test email address.
- Deliver the actual verification code through Resend.
- Require the received code to complete verification.
- Do not display the actual live verification code in the application interface.
- Permit a controlled test reminder after verification.
- Do not require the entire production database architecture for one-off integration testing.
- Do not retain test contact information unnecessarily.

Use secure server-side configuration to restrict private live testing.

Never expose unrestricted public message sending.

Do not allow users to bypass the recipient authorization, consent or cost controls.

Keep persistent real-user reminder functionality disabled until the required storage and worker infrastructure is configured and validated.

## 7. Simplify the email verification experience

The current process is unnecessarily technical.

Replace wording such as:

- Bundled sample destination.
- Verify destination.
- Provider adapter status.

With normal consumer-facing wording:

- Email address.
- Send verification code.
- Enter your code.
- Email verified.

Display concise feedback when a verification request succeeds or fails.

Implement:

- Resend code.
- Resend cooldown.
- Invalid code feedback.
- Expired code feedback.
- Verification success feedback.
- Appropriate retry limits.

In live mode, never display verification codes in the interface or logs.

In demonstration mode, a clearly identified sample code may be displayed for usability testing.

Keep the experience visually clean.

## 8. Real Resend email delivery

Inspect the existing Resend configuration.

The previous delivery report states that RESEND_FROM is missing.

Support an authorized sender configuration.

For a restricted Resend test account, the appropriate test sender may be:

RESEND_FROM=VisaGuard AI <onboarding@resend.dev>

Verify current official Resend documentation before relying on this sender.

Do not assume that the test sender can deliver to arbitrary recipients.

Respect the configured account's registered inbox and verified-domain restrictions.

Never overwrite my existing .env file.

Identify missing configuration values by variable name only.

Do not print API credentials.

Use the existing developer-only live notification test script where appropriate.

Prepare a controlled verification email test.

Once the exact recipient and send authorization are established, verify actual provider behavior.

Distinguish:

- Missing configuration.
- Invalid email.
- Unauthorized sender.
- Restricted recipient.
- Provider rejection.
- API acceptance.
- Confirmed delivery.
- Unknown delivery status.

Do not merely verify authentication and call the integration complete.

If external authorization remains necessary, provide the exact minimal command I need to execute.

Continue working on the remaining application defects.

## 9. Critical issue: AI assistant does not respond properly

The AI assistant page currently fails to provide useful responses when the user enters questions.

The screenshot also shows a fallback message rather than a normal conversation experience.

Investigate:

- Chat input submission.
- Streamlit widget callbacks.
- Session state.
- Chat history.
- User message handling.
- Assistant message rendering.
- Question classification.
- Knowledge retrieval.
- Gemini provider selection.
- Feature flags.
- Model configuration.
- Prompt construction.
- Response parsing.
- Exception handling.
- Rerun behavior.
- Suggested question buttons.

Reproduce the problem through the actual browser interface.

Do not rely solely on unit tests.

Every submitted message must result in visible feedback.

A user message must not silently disappear.

A user must not be left wondering whether their question was processed.

## 10. Implement a proper conversational AI interface

Preserve the existing clean branding.

Create a normal chat experience containing:

- A short welcome message.
- Suggested questions when the conversation is empty.
- User messages.
- Assistant messages.
- Conversation history during the active private session.
- A visible processing indicator.
- Concise responses.
- Expandable official sources.
- Clear error messages.
- A clear conversation action where appropriate.

The suggested question buttons must actually submit their associated questions.

The chat input must submit questions correctly using Enter or the send button.

The interface must display the user's submitted question.

The interface must display the assistant's answer below it.

Prevent duplicate submissions caused by application reruns.

Preserve conversation history during navigation where appropriate.

Do not permanently store private chat history.

Delete chat history when the private session expires or the user deletes their information.

Avoid excessive disclaimers on every individual response.

Keep one concise educational/legal disclosure in an appropriate location.

## 11. Improve actual AI question handling

The assistant should understand normal conversational questions, including:

- When should I leave?
- How many days do I have left?
- What happens if I stay longer?
- Can I work while visiting?
- Can I study on a visitor visa?
- What is an I-94?
- Is my visa expiration date my departure date?
- Can I extend my stay?
- What are the rules for a tourist visa?
- How do visa bonds work?
- How do I verify my departure?
- What should I do before leaving?

Recognize reasonable variations, spelling errors and natural phrasing.

Do not require users to know the exact terminology in the knowledge base.

Do not make the assistant behave like a rigid keyword search engine.

Improve retrieval and classification using appropriate existing architecture.

For questions about the user's recorded deadline, use deterministic Python application data.

For public immigration policy explanations, use verified source retrieval and Gemini when authorized.

For unsupported or genuinely uncertain questions, provide a helpful explanation and relevant official resources.

Do not fabricate immigration rules.

Do not provide definitive legal determinations.

## 12. Verify actual Gemini generation

The previous delivery report states that Gemini metadata authentication succeeded but actual generation has never been performed.

Inspect the existing environment configuration and provider architecture.

The current implementation requires flags such as:

GEMINI_FREE_TIER_CONFIRMED

GEMINI_TERMS_ELIGIBLE

Do not automatically set these flags to true unless the required conditions have actually been confirmed by the owner.

Prepare the exact minimal configuration required to enable authorized live generation.

Once appropriately authorized, execute a controlled generation test using a public immigration policy question and synthetic or nonidentifying information.

Verify:

- Actual API generation.
- Correct model configuration.
- Response parsing.
- Relevant policy explanations.
- Citation grounding.
- Reasonable response times.
- Error handling.
- Quota handling.
- Fallback behavior.

Do not transmit private immigration records, contact details, uploaded immigration documents or government identifiers.

Review whether the current AI architecture is so restrictive that Gemini cannot understand the actual public-policy question.

The AI provider may receive appropriately sanitized or reconstructed public-policy questions when privacy controls permit.

If a question contains sensitive or identifying information, prevent external transmission and handle it safely.

Do not send raw private conversations to an external model.

Do not classify mock responses or model metadata checks as successful live generation.

## 13. Fix fallback functionality

Even when Gemini is unavailable, the AI assistant must remain useful.

Improve the local public-policy retrieval fallback.

Ensure the fallback can answer common supported visitor visa questions using verified sources.

Include appropriate source citations.

Avoid returning the same generic unsupported-question message for every input.

If the available sources genuinely do not answer a question, state that clearly.

A provider outage or missing API configuration must never cause silent failure.

## 14. Improve user-facing errors

Audit all primary user flows.

Provide clear feedback for:

- Invalid dates.
- Unsaved changes.
- Invalid email addresses.
- Missing required information.
- Verification failures.
- Provider failures.
- Expired codes.
- AI request failures.
- Unavailable services.
- Failed deletion operations.

Never expose raw stack traces, API credentials or sensitive provider details.

Do not use unnecessary technical jargon.

Keep errors actionable and concise.

## 15. SMS remains unavailable

Do not add another SMS provider.

Do not activate Vonage, Twilio, Textbelt or any other SMS integration.

Keep the existing SMS option greyed out.

Display:

"Temporarily unavailable"

Do not request a phone number.

Preserve reusable worldwide telephone validation for future development.

Ensure SMS remains disabled in the backend and cannot interfere with email functionality.

## 16. Preserve privacy and security

All previous privacy and security requirements remain mandatory.

Do not weaken:

- Data minimization.
- Temporary retention.
- Session isolation.
- Destination verification.
- Authorization.
- Consent.
- Automatic expiration.
- Manual deletion.
- Departure-triggered deletion.
- Notification cancellation.
- Secret management.
- Public demonstration restrictions.

Do not permanently retain uploaded immigration documents.

Do not permanently retain private chat conversations.

Do not store genuine contact information in an insecure local database.

When users confirm departure, ensure their associated application-controlled information is deleted and pending reminders are canceled.

Do not introduce unrestricted public live messaging merely to make the application appear functional.

## 17. Mandatory end-to-end browser tests

The earlier test suite passed 251 tests, but actual manual testing exposed problems.

This phase requires real browser-based acceptance testing.

Do not consider a feature fixed merely because an isolated unit test passes.

Run the actual Streamlit application and use available browser automation tools.

### Test A — Countdown updates

1. Open the application.
2. Load a synthetic visitor profile.
3. Record the displayed countdown.
4. Navigate to My Stay.
5. Change the admission deadline.
6. Confirm the new date.
7. Save.
8. Navigate to Overview.
9. Verify the displayed deadline matches the saved deadline.
10. Verify remaining days match an independently calculated expected result.
11. Navigate away and back.
12. Verify the changed date has not reverted.

Repeat with dates representing:

- 90 days remaining.
- 30 days remaining.
- 7 days remaining.
- 1 day remaining.
- Same-day deadline.
- A recorded deadline that has passed.

Use a controlled reference date for reproducible tests.

### Test B — Email configuration

1. Open Reminders.
2. Select email notifications.
3. Verify the email address input is visible.
4. Enter an invalid address.
5. Verify an appropriate inline error.
6. Enter an appropriate test address.
7. Verify consent handling.
8. Request a verification code.
9. Complete the applicable simulated or authorized live verification process.
10. Verify the correct status is displayed.
11. Change the email address.
12. Verify renewed verification is required.

### Test C — AI conversation

1. Open the AI assistant.
2. Enter a public visitor-policy question.
3. Submit it.
4. Verify the user message appears.
5. Verify a processing indicator appears where appropriate.
6. Verify an assistant response appears.
7. Verify supporting sources appear where applicable.
8. Ask a follow-up question.
9. Verify both conversation turns remain visible.
10. Click a suggested question.
11. Verify it submits correctly.
12. Test a recorded deadline question.
13. Verify the answer uses the current saved deadline.
14. Test an unsupported question.
15. Verify a useful response rather than silent failure.

### Test D — Privacy and deletion

1. Create a synthetic tracking session.
2. Configure reminders.
3. Generate AI conversation history.
4. Confirm departure.
5. Verify reminder cancellation.
6. Verify associated session data deletion.
7. Verify private conversation cleanup.
8. Verify the previous tracking information cannot be retrieved.

### Test E — Responsive interface

Inspect desktop and mobile layouts.

Verify:

- Equal-height dashboard cards.
- No clipped information.
- Visible email input.
- Visible chat input.
- Proper conversation rendering.
- Accessible error states.
- Disabled SMS option.
- Clean, uncluttered presentation.

Capture actual screenshots of successful flows.

## 18. Automated regression testing

Add automated regression tests for every defect found.

Include tests for:

- Changed date persistence.
- Countdown recalculation.
- Navigation state persistence.
- Sample profile overwrite prevention.
- Deadline update propagation.
- Email input visibility.
- Invalid email feedback.
- Demo verification.
- Authorized live verification architecture.
- Chat submission.
- User message rendering.
- Assistant message rendering.
- Conversation history.
- Suggested question submission.
- Natural question classification.
- Gemini fallback.
- Provider failures.
- Session cleanup.
- SMS disabled behavior.

Run the entire existing test suite.

Do not remove existing meaningful tests to achieve passing results.

Run linting, formatting and security checks.

## 19. Scope control

Do not spend this phase creating additional:

- Academic documents unrelated to the fixes.
- New diagrams unrelated to actual behavior.
- Marketing materials.
- New SMS integrations.
- New cloud infrastructure.
- Architectural abstractions without demonstrated need.
- Additional user-facing sections.

Prioritize functional software.

Update existing documentation only where required to reflect the implemented fixes.

## 20. Definition of done

This phase is complete only when actual browser testing demonstrates:

- Changing and saving the recorded deadline updates the overview.
- The countdown uses the correct saved deadline.
- Updated dates do not revert during navigation.
- The email input field is visible.
- Invalid email addresses produce clear errors.
- Email verification has a normal user-facing workflow.
- The AI assistant accepts submitted questions.
- User messages appear.
- Assistant responses appear.
- Suggested questions work.
- Common immigration questions receive useful responses.
- Gemini integration is either live-tested or accurately identified as awaiting specific authorization.
- Resend integration is either live-tested or accurately identified as awaiting specific authorization.
- SMS remains unavailable.
- Privacy and deletion protections remain intact.
- Browser-based acceptance tests pass.
- Existing automated tests pass.

Do not report the entire project as fully functional merely because mocked tests pass.

## 21. Final report

Provide a concise report containing:

1. Root cause of each reported defect.
2. Actual fixes implemented.
3. Browser-based evidence of successful behavior.
4. Automated regression test results.
5. Actual Gemini generation status.
6. Actual Resend delivery status.
7. Any remaining external configuration requirements.
8. Exact minimal actions I must perform.
9. Remaining deployment blockers.

Update PROJECT_STATUS.md and AGENTS.md.

Preserve meaningful Git checkpoints.

Do not overwrite my .env file.

Do not claim successful external operations without evidence.

Begin by recovering the interrupted session's work and reproducing the reported defects.

Then fix the application, verify it through actual browser interaction and continue until all achievable requirements have been completed.