# VISAGUARD AI — PHASE 5: REMOVE DEMO INTERFERENCE AND DELIVER A REAL CONSUMER EXPERIENCE

## 1. Critical operating instruction

The existing application is version 0.4.0.

Despite the reported 270 passing tests and 94.29% business logic coverage, manual user testing continues to reveal unacceptable functionality and usability problems.

Stop prioritizing test counts, synthetic scenario demonstrations, extensive documentation and unnecessary architectural expansion.

The objective of this phase is to make the actual application behave correctly when used by an ordinary person.

Do not restart the project.

Do not rebuild working components unnecessarily.

Do not introduce new providers.

Do not add new academic deliverables unless an existing document requires a factual correction.

Inspect the actual application, reproduce the reported problems, identify their causes, implement fixes and verify the real user-facing application.

Read AGENTS.md, PROJECT_STATUS.md, FINAL_DELIVERY_REPORT.md, existing source code, current configuration and Git history.

Preserve all valid existing work.

Never expose or overwrite my .env credentials.

## 2. Remove fictional scenario interference

The application repeatedly displays countdowns associated with predefined fictional scenarios, particularly 30-day and 14-day scenarios.

This behavior must be eliminated from the normal user-facing application.

Remove the fictional scenario selector from the ordinary consumer interface.

Remove automatic synthetic profile initialization from the ordinary application.

Remove automatically generated arrival dates, admission deadlines and countdown values from normal onboarding.

Remove automatic sample-profile loading during navigation, reruns, session recovery and widget initialization.

Do not allow a scenario identifier to override manually entered information.

Do not allow test fixture values to influence the actual application.

Keep synthetic scenarios only in isolated automated tests or an explicitly separate classroom demonstration launcher, if needed.

Do not deploy browser_fixture.py or any frozen-clock fixture as the real application.

Ensure the normal app.py entry point uses the actual current date and the user's confirmed information.

A fresh ordinary session must begin with no selected traveler profile and no existing admission deadline.

## 3. Build simple manual onboarding

When a new user opens the normal application, display a simple onboarding screen.

Required inputs:

- Admission type.
- Arrival date.
- Official I-94 admit-until date.
- Optional visa bond information.
- Time zone, with a sensible default.

Provide an official I-94 retrieval link.

Do not require:

- Permanent account registration.
- Username.
- Password.
- Passport number.
- Visa number.
- Government identification number.
- Telephone number.

Do not prepopulate fictional dates.

Require the user to review and confirm their admission deadline once.

After confirmation, save the profile and open the overview.

The user's confirmed information must become the single authoritative state for the entire session.

If a previously confirmed profile exists, allow editing it without reinitializing any sample scenario.

Retain appropriate public-prototype restrictions against genuine sensitive document uploads.

Manual admission date entry should not require collecting identifying immigration documents.

## 4. Fix the countdown permanently

Investigate why the ordinary application appears stuck at 30 or 14 days.

Do not dismiss the issue merely because previous fixture-based tests passed.

Inspect:

- Normal app.py startup.
- Session initialization.
- Scenario selection.
- Profile defaults.
- Widget keys.
- Session-state values.
- Save callbacks.
- Form submission.
- Cached results.
- Navigation.
- Rerun behavior.
- Reference clock.
- Environment variables.
- Any frozen-clock test configuration.
- Existing browser processes.
- Multiple running Streamlit instances.

Identify the exact source of the displayed deadline and countdown.

Use one authoritative confirmed admission profile.

Calculate remaining days from the actual current date in the selected time zone and the confirmed admit-until date.

Calculate total recorded duration separately.

Do not confuse total duration with remaining days.

When the user changes their confirmed deadline, update:

- Overview deadline.
- Countdown.
- Planning date.
- Remaining-stay visualization.
- Notification schedule.
- Upcoming reminders.
- Calendar exports.
- AI deadline answers.

Prevent stale widgets or old session values from overriding newly saved dates.

Ensure an explicit successful save returns the user to the overview with updated values.

## 5. Test the actual normal application

Previous browser testing used a fixed reference clock and a separate browser fixture.

That is insufficient to reproduce the issue I experience in the normal application.

Run a fresh process using:

.venv\Scripts\python.exe -m streamlit run app.py

Do not use scripts/browser_fixture.py as the only acceptance-testing environment.

Use the actual normal application and its actual clock.

In the browser:

1. Begin with a fresh session.
2. Confirm no sample profile is automatically loaded.
3. Enter an arrival date.
4. Enter an admission deadline 90 days after the actual current date.
5. Save the confirmed information.
6. Open the overview.
7. Verify 90 days remaining.
8. Edit the deadline to 60 days after the current date.
9. Verify 60 days remaining.
10. Edit to 14 days.
11. Verify 14 days remaining.
12. Edit to 3 days.
13. Verify 3 days remaining.
14. Navigate between pages.
15. Verify the saved information does not revert.

Repeat with a custom arrival date and independently calculated total duration.

Test the normal browser flow without relying on synthetic scenario shortcuts.

If a previously running Streamlit process is serving stale code, identify it and restart the relevant project process safely.

Do not terminate unrelated processes.

## 6. Restore real email input

The application currently accepts only visitor@example.invalid in its demonstration reminder records.

This is not suitable for private functional testing.

Implement a normal email setup experience that accepts valid real email addresses in authorized private mode.

The email field must:

- Accept pasted addresses.
- Automatically remove leading whitespace.
- Automatically remove trailing whitespace.
- Handle common accidental surrounding whitespace.
- Normalize the domain appropriately.
- Preserve meaningful characters.
- Validate the normalized address.
- Display concise inline errors.

Examples:

" user@example.com " must normalize to "user@example.com".

A valid address must not be rejected solely because the user accidentally entered a leading or trailing space.

Do not silently correct potentially meaningful spelling errors in email domains.

Do not remove legitimate plus-addressing characters.

Do not arbitrarily lowercase or modify the entire local part in ways that could change the recipient.

Use established email validation libraries.

If an address contains invalid internal whitespace or malformed syntax, display an appropriate error.

Formatting validation must not be confused with mailbox ownership verification.

## 7. Simplify email verification

The email verification workflow should contain:

Email address

Send verification code

Verification code

Verify

Email verified

Do not use technical wording such as:

- Bundled sample destination.
- Provider adapter.
- Simulated execution.
- Synthetic notification payload.
- Verify destination.

Remove developer-only test controls from the normal consumer interface.

In authorized live mode, send the verification code to the email address.

Never display a real verification code on the application page.

Never log the real verification code.

Keep appropriate token expiration, rate limiting, resend cooldowns, consent and verification attempt limits.

For public demonstration mode, retain a clearly identified, separate simulated verification path.

Do not require ordinary private-mode users to enter visitor@example.invalid.

## 8. Enable the authorized private live email experience

The previous delivery report confirms that RESEND_API_KEY and RESEND_FROM are configured.

Actual email delivery remains unverified.

Inspect the current Resend adapter, sender configuration, notification flags, recipient allowlisting and test scripts.

The existing developer-only private testing page is useful, but the actual normal application should also be capable of using authorized live email functionality when appropriately configured.

Integrate the existing secure live-email capability into the normal Reminders workflow under a server-controlled private configuration.

Do not expose this capability to unrestricted public users.

Do not require a production database merely to verify one authorized email address and send a controlled immediate test reminder.

Use transient session state for that specific private testing flow.

Clearly distinguish:

- Immediate test email.
- Verification email.
- Future scheduled reminders.

A successful immediate email test does not establish continuous scheduled delivery.

For continuous reminders, preserve the existing validated storage, encryption, worker and retention requirements.

Respect Resend sender restrictions.

If resend.dev only allows delivery to the registered account inbox, display a concise actionable explanation.

Do not claim that any arbitrary recipient can receive email before the necessary sender domain is verified.

If owner authorization is required, provide one precise instruction identifying the required setting or command.

Do not create another complicated parallel test application unless genuinely necessary.

Do not send arbitrary emails or incur charges without authorization.

## 9. Remove developer simulation controls from the consumer UI

The normal Reminders page currently includes controls such as:

- Simulate email failure.
- Run next sample reminder.
- Simulated: 1. Failed: 0.
- No live messages sent.

These controls belong in developer testing, not a consumer-facing application.

Remove them from the normal application.

Keep the underlying simulation functionality in tests or a restricted demonstration environment.

Replace them with appropriate user-facing controls:

- Send verification code.
- Activate reminders.
- Send test email, when authorized.
- View upcoming reminders.
- Pause reminders.
- Change preferences.
- Stop reminders.

Display only accurate functional statuses.

Never report that real reminders are active when only simulation is operating.

If background infrastructure is unavailable, clearly indicate that scheduled email delivery is not yet active and offer calendar reminders.

Do not flood the interface with explanations.

## 10. Fix the AI assistant's actual intelligence

The previous delivery report confirms that live Gemini generation succeeded twice.

However, the ordinary application still responds to basic conversational messages with repetitive curated-source fallback text.

This is unacceptable.

Investigate why the normal application is not using the available Gemini integration effectively.

Inspect:

- Provider selection.
- Environment loading.
- Live generation flags.
- Configuration caching.
- Model initialization.
- Chat submission.
- Intent classification.
- Public-policy retrieval.
- Question reconstruction.
- Prompt assembly.
- Response handling.
- Error handling.
- Fallback routing.
- Session context.
- Conversation history.

Determine whether an overly restrictive keyword classifier prevents ordinary public-policy questions from reaching Gemini.

Do not force every user message through exact keyword matching.

Do not require every conversational message to retrieve a government policy document.

## 11. Natural conversation handling

The assistant must respond naturally to ordinary conversational messages.

Examples:

User: hello

Expected behavior: A friendly greeting and brief explanation of how the assistant can help.

User: thanks

Expected behavior: A normal acknowledgment.

User: what can you help me with

Expected behavior: A concise explanation of supported functionality.

User: when shiudl i return

Expected behavior: Understand the likely intended question about departure, provide the confirmed recorded deadline when the intent is sufficiently clear, or ask a short clarification.

User: can i wok in america

Expected behavior: Understand the likely employment question and retrieve applicable visitor guidance.

User: how many days do i have

Expected behavior: Read the current confirmed deadline and calculate remaining days through Python.

User: what if i stay longer

Expected behavior: Explain relevant official guidance, with appropriate uncertainty and qualified-help references.

User: tell me more

Expected behavior: Use appropriate temporary conversation context to expand the previous answer.

Do not return "The curated sources do not answer that question reliably" for greetings, acknowledgments, simple navigation questions or ordinary understandable misspellings.

Use natural language understanding rather than expanding a hardcoded dictionary indefinitely.

## 12. Use Gemini where appropriate

The actual generative AI provider should be used for appropriate public-policy conversation when configured and authorized.

Use a privacy-preserving intent and retrieval architecture.

The user should not need to know specific immigration keywords.

Allow Gemini to interpret public, nonidentifying policy questions where privacy safeguards permit.

Do not reconstruct every question so aggressively that its actual meaning is lost.

Use reviewed official source material as context for substantive immigration answers.

Maintain appropriate safeguards against hallucinations.

For simple greetings and conversational acknowledgments, local responses are acceptable.

For confirmed deadline questions, use deterministic Python logic and local session data.

For public immigration policy questions, use source-grounded generative AI.

For ambiguous questions, ask a concise clarification.

For unsupported questions, provide a useful explanation.

For questions containing sensitive personal information, prevent unauthorized external transmission.

Do not transmit:

- Actual immigration documents.
- Passport numbers.
- Visa numbers.
- Government identifiers.
- Email addresses.
- Phone numbers.
- Private traveler records.
- Unredacted sensitive conversations.

Do not weaken the privacy architecture to improve conversational capabilities.

If safe external question processing cannot be established, use local handling or ask the user to rephrase without personal details.

## 13. Improve conversation history and follow-ups

The existing chat history is a positive improvement.

Preserve it.

Improve:

- Contextual follow-up handling.
- Temporary session history.
- Natural conversational continuity.
- Clear processing indicators.
- Error messages.
- Short, readable responses.
- Source presentation.
- Clear conversation action.

Avoid repeating the same educational disclaimer after every response.

Keep one concise disclosure in an appropriate interface location.

Preserve important specific warnings when necessary.

Do not permanently store conversation history.

Clear conversation history when the user deletes their information or ends the relevant session.

## 14. Ensure AI provider status is accurate

For authorized private testing, verify the actual normal application invokes Gemini for appropriate public-policy questions.

Do not verify Gemini only through a standalone script.

Confirm the complete browser interaction:

User enters question.

Application accepts question.

Application prepares an authorized privacy-preserving request.

Gemini generates a response.

Application validates the response.

Application renders the response.

Appropriate official source citations appear.

If Gemini is unavailable, the fallback must remain functional.

Distinguish live AI responses from local public-policy summaries using concise status information.

Do not expose technical diagnostics to ordinary users.

Do not report Gemini success merely because authentication succeeded.

Maintain safe audience and terms eligibility restrictions for public deployment.

## 15. Keep SMS disabled

SMS remains temporarily unavailable.

Keep the existing SMS option greyed out.

Do not request telephone numbers.

Do not integrate additional SMS providers.

Do not make email or AI functionality dependent on SMS configuration.

Preserve reusable international telephone support only for future development.

## 16. Preserve reminder preferences

Maintain:

- Weekly + Urgent Reminders as the default.
- Daily Reminders.
- Important Deadlines Only.
- Calendar export.
- Notification consent.
- Secure email verification.
- Temporary retention.
- Pause and resume.
- Departure-triggered cancellation.
- Manual data deletion.

The reminder schedule must always use the current confirmed deadline rather than a fictional scenario.

Clearly distinguish previewed reminders from active scheduled email delivery.

Do not claim scheduling is operational if the required worker and database are unavailable.

## 17. Preserve security and privacy

Do not remove essential privacy and security protections simply to make the interface easier to use.

Maintain:

- No permanent user accounts.
- Data minimization.
- No unnecessary government identifiers.
- No permanent document storage.
- Secure session isolation.
- Temporary contact information retention where authorized.
- Verified recipient authorization.
- Rate limiting.
- Provider spending controls.
- Automatic retention expiration.
- Departure-triggered deletion.
- Manual deletion.
- Secure notification cancellation.
- Secret management.

When a user confirms departure, delete associated application-controlled personal information and cancel pending reminders.

Preserve the distinction between a private working prototype and a publicly hosted classroom demonstration.

Do not expose unrestricted public real-email sending or sensitive record processing before the relevant security and infrastructure requirements are established.

## 18. Mandatory manual acceptance tests

The following actual user journeys must work before reporting completion.

### Countdown

- Fresh app starts without a fictional profile.
- Enter a custom deadline.
- Confirm and save it.
- Overview shows the correct remaining days.
- Change the deadline.
- Overview changes immediately.
- Navigation does not restore old scenario values.
- AI answers reflect the updated deadline.

### Email

- Email input is visible.
- A valid address with surrounding spaces is normalized.
- A malformed address produces a useful error.
- An authorized real email address is accepted in private mode.
- Real verification is available when correctly configured and authorized.
- No developer simulation controls appear in the ordinary interface.
- Actual provider failures produce useful feedback.

### AI assistant

Submit these exact messages through the normal app.py browser interface:

- hello
- thanks
- what can you do
- when shiudl i return
- when is my deadline
- can i wok while im here
- what is an i94
- can i extend my stay
- what if i stay longer
- tell me more

Verify that each receives an appropriate response.

A greeting must not receive an unsupported immigration-source warning.

A deadline question must use the current confirmed profile.

An understandable misspelled question must not automatically fail.

Verify an actual authorized Gemini-generated response through the ordinary application.

### Privacy

- Confirm departure.
- Verify reminders are canceled.
- Verify private profile information is removed.
- Verify conversation history is cleared.
- Verify the old profile is not automatically recreated by a fictional scenario.

### Interface

- Inspect desktop and mobile.
- Preserve equal-height dashboard cards.
- Preserve clean navigation.
- Remove unnecessary technical wording.
- Remove developer simulation controls.
- Keep SMS greyed out.

## 19. Regression testing

Add focused automated regression tests for the actual defects.

Do not expand the test suite merely to increase the reported test count.

Preserve meaningful existing tests.

Run the complete test suite after corrections.

Test the ordinary application separately from fixture-based tests.

Do not report a defect as fixed unless the relevant actual user journey has been reproduced and verified.

## 20. Scope control

Do not introduce:

- New SMS providers.
- New databases.
- New cloud services.
- Unnecessary architecture layers.
- Additional academic documents.
- Additional marketing materials.
- New application sections.
- More developer controls in the consumer interface.

The objective is to fix the existing application.

Prioritize real behavior over extensive documentation.

## 21. Final delivery

Provide a short, factual delivery report containing:

1. Root cause of the repeated countdown problem.
2. Confirmation that scenario initialization was removed from the ordinary application.
3. Actual normal-app browser test results.
4. Email normalization and validation results.
5. Actual authorized live email status.
6. Actual Gemini response status through the normal interface.
7. Results for the exact conversational test messages.
8. Privacy and deletion verification.
9. Automated regression test results.
10. Any remaining external configuration blockers.
11. Exact minimal actions required from me.

If something remains blocked, explain the precise blocker rather than declaring the feature complete.

Update PROJECT_STATUS.md and preserve a meaningful Git checkpoint.

Do not spend another development phase generating extensive handoff documentation while ordinary user-facing functionality remains broken.

Begin immediately.

The definition of success is that an ordinary person can open VisaGuard AI, enter their own admission dates, see an accurate countdown, communicate naturally with the assistant, configure authorized email reminders and delete their information without encountering fictional scenario interference or unnecessary technical complexity.