# VISAGUARD AI — PHASE 2: CONSUMER EXPERIENCE, GLOBAL NOTIFICATIONS AND REAL PROVIDER INTEGRATION

## 1. Execution instructions

Continue developing the existing VisaGuard AI application.

The initial implementation has been completed. The application launches successfully, and the overall visual design is good. However, the user experience requires significant refinement, and real external provider integrations must be completed.

Before making changes, inspect:

- AGENTS.md
- PROJECT_STATUS.md
- README.md
- Existing source code
- Existing UI components
- Existing styles
- Existing notification architecture
- Existing AI architecture
- Existing privacy and security mechanisms
- Existing tests
- Git history
- Existing environment variable configuration

Do not restart or unnecessarily rebuild the application.

Preserve working functionality, existing branding, academic deliverables, security controls and privacy architecture.

I have already created a root .env file containing credentials for:

- Google Gemini
- Resend
- Vonage

Twilio is no longer our primary SMS provider.

Never overwrite my actual .env file, print secret values, expose credentials in logs or commit secrets to Git.

Implement the following improvements autonomously. Do not merely provide recommendations. Modify the actual application, test the results, fix regressions, update documentation and continue until all achievable requirements are satisfied.

## 2. Updated product philosophy

The application currently contains too much text, too many explanations, too many sections and too much technical terminology for ordinary international visitors.

VisaGuard AI must become a simple, intuitive consumer-facing application powered by enterprise-grade engineering.

The user should not need knowledge of:

- Artificial intelligence.
- Software engineering.
- Databases.
- Encryption.
- Immigration technology.
- Notification infrastructure.
- System architecture.
- API integrations.

Keep the complexity behind the interface.

Follow these principles:

- Simplicity.
- Clarity.
- Visual consistency.
- Minimal cognitive load.
- Accessibility.
- Progressive disclosure.
- Privacy by default.
- Clear primary actions.
- Minimal unnecessary interactions.

The application should feel like a polished modern banking, travel or consumer technology product.

The interface must not feel like an AI-generated university assignment or technical documentation website.

## 3. Comprehensive UI/UX audit

Inspect every existing application page using available browser and screenshot tools.

Evaluate:

- Visual hierarchy.
- Text density.
- Card sizing.
- Alignment.
- Spacing.
- Navigation.
- Typography.
- Color consistency.
- Form complexity.
- Accessibility.
- Mobile responsiveness.
- User journey.
- Redundant explanations.
- Unnecessary warnings.
- Repeated confirmations.
- Technical jargon.
- Excessive decorative elements.

Identify problems and fix them.

Do not merely document UI problems.

Perform a second visual inspection after implementing improvements.

## 4. Simplify application navigation

Reduce the number of primary navigation destinations.

Prefer approximately five primary user-facing sections:

1. Overview
2. My Stay
3. My Requirements
4. AI Assistant
5. Reminders

Place privacy controls, language selection, official resources and secondary information in appropriate settings, footer links or contextual menus.

Move academic research, technical architecture, implementation documentation, developer diagnostics and detailed security explanations out of the ordinary traveler experience.

These materials should remain available in the project documentation and Google Sites presentation package.

Do not delete required academic deliverables.

Avoid making the user navigate through unnecessary pages to complete simple tasks.

## 5. Simplify the overview dashboard

The overview must communicate the most important information immediately.

Prioritize:

- Remaining days.
- Confirmed admission deadline.
- Arrival date.
- Admission category.
- Reported visa bond, where applicable.
- Next reminder.
- Notification status.
- Access to immigration requirements.
- Access to the AI assistant.
- Departure confirmation.

Use one prominent countdown component.

Present the recorded deadline using an unambiguous date format.

Avoid displaying multiple competing countdowns or redundant explanations.

If the user does not have a visa bond, hide the bond-specific component or present a consistent appropriate alternative without damaging the layout.

Use concise labels.

Examples:

Instead of:

"Deterministic authorized admission deadline calculation"

Use:

"Time remaining"

Instead of:

"User-confirmed immigration admission classification"

Use:

"Admission type"

Instead of:

"Notification delivery provider configuration"

Use:

"Reminders"

Instead of:

"Data retention and lifecycle management"

Use:

"Privacy"

Instead of:

"Retrieval-augmented generation response"

Use:

"AI answer"

Keep technical implementation details in documentation, not the dashboard.

## 6. Mandatory visual consistency

The current overview contains rectangular cards whose heights change depending on text length. This creates an inconsistent and unprofessional layout.

Correct this throughout the application.

Requirements:

- Cards within the same row must have consistent heights.
- Cards within a dashboard group must have consistent widths.
- Use equal-height grid layouts.
- Use consistent padding.
- Use consistent border radius.
- Use consistent internal spacing.
- Align titles, icons, values and secondary text.
- Maintain consistent typography.
- Prevent shorter content from shrinking individual cards.
- Prevent longer content from unnecessarily expanding a single card.
- Handle long translated labels gracefully.
- Preserve responsiveness on mobile devices.
- Avoid horizontal overflow.

Do not use fixed heights that clip essential content on smaller screens. Use responsive minimum heights, grid alignment and appropriate text handling.

Apply these principles to:

- Overview cards.
- Notification cards.
- Immigration requirement cards.
- Onboarding cards.
- Privacy controls.
- Status indicators.
- Settings.
- Empty states.

Create reusable layout and design components instead of applying inconsistent one-off fixes.

## 7. Reduce unnecessary text

Perform a comprehensive content rewrite throughout the application.

Remove:

- Redundant introductions.
- Repeated feature explanations.
- Excessively long descriptions.
- Technical implementation commentary.
- Repeated AI-related disclaimers.
- Unnecessary developer terminology.
- Duplicate privacy explanations.
- Duplicate demonstration warnings.
- Excessive instructional paragraphs.
- Unnecessary section headings.

Use short, direct, human-friendly language.

Prefer:

- One clear heading.
- One brief supporting sentence when necessary.
- A clear action.

Use expandable sections, contextual help, information icons and source links for additional detail.

Do not hide essential deadline information or important safety information.

Target a user who has never used an immigration assistance application before.

The user should understand what to do without reading lengthy instructions.

## 8. Simplify demonstration disclosures

The application currently repeatedly explains that information is fictional, synthetic, simulated or generated for demonstration purposes.

Consolidate these disclosures.

Use one discreet but clearly visible application-level indicator such as:

"Demo mode — use sample information only."

Do not require repeated confirmation that sample information is fictional.

Do not display the same demonstration warning on every card, form or screen.

Do not repeatedly mention that AI generated the interface, sample data or demonstration materials.

Remove unnecessary AI-development commentary from the consumer-facing application.

However:

- Preserve accurate distinction between real and simulated notification delivery.
- Preserve accurate distinction between live AI answers and fallback retrieval.
- Preserve restrictions against uploading genuine sensitive documents into an insecure public prototype.
- Preserve meaningful legal and privacy disclosures.
- Preserve transparent indication of user-confirmed versus government-verified information.
- Do not misrepresent fictional data as real government information.

Use context-specific status indicators only where the distinction materially affects user understanding.

## 9. Reduce unnecessary confirmations

Remove confirmations for ordinary, reversible and low-risk actions.

Users should not need repeated confirmation to:

- Open a page.
- View requirements.
- Change interface language.
- Load a sample profile.
- Preview a notification.
- Review a schedule.
- Expand additional information.
- Navigate between sections.

Retain concise confirmations only for consequential actions, including:

- Confirming an extracted admission deadline.
- Activating real notifications and providing consent.
- Verifying a notification destination.
- Confirming departure.
- Permanently deleting information.
- Other genuinely irreversible or security-sensitive operations.

Avoid multiple consecutive confirmation dialogs for the same action.

Do not weaken necessary security or informed consent requirements.

## 10. Account-free onboarding

VisaGuard AI must not require a traditional permanent user account.

Do not require:

- Username creation.
- Password creation.
- Permanent profiles.
- Social media login.
- Passport numbers.
- Visa numbers.
- Government identification numbers.

Create a streamlined onboarding experience.

Recommended flow:

Step 1 — Enter or select admission information.

Step 2 — Review and confirm the recorded admission deadline.

Step 3 — Choose whether reminders are desired.

Step 4 — Open the dashboard.

Allow users to skip notification setup.

For persistent reminders, use secure passwordless destination verification and temporary tracking authorization.

Users should be able to return to manage their reminders through a secure management mechanism without creating a traditional account.

Do not allow unauthorized users to view or modify another user's tracking information.

## 11. Global multichannel notifications

Allow users to independently select:

- Email.
- SMS.
- Both email and SMS.
- Neither.

Do not require an email address if only SMS is selected.

Do not require a phone number if only email is selected.

Only display relevant input fields.

Verify each selected destination independently.

Allow individual notification channels to be enabled, disabled and updated.

A failure in one notification channel must not prevent another functioning channel from operating.

Provide calendar export as a free alternative.

## 12. Worldwide phone number support

Implement comprehensive international telephone number support.

Do not hardcode a small list of countries.

Use a maintained library such as phonenumbers or another appropriate libphonenumber implementation.

Include all supported countries, territories and international calling regions.

Implement:

- Searchable country and territory selector.
- Country names.
- International dialing codes.
- Country flags where appropriate.
- Search by country name.
- Search by dialing code.
- Search by ISO country code.
- Country-specific formatting.
- Country-specific number validation.
- E.164 normalization.
- Shared country calling code support.
- Pasted international number support.
- Local dialing format support.
- Appropriate invalid-number error messages.

Ensure the country selector is convenient on both desktop and mobile.

Do not infer nationality, immigration status or physical location from telephone numbers.

Distinguish number validity from SMS provider availability.

If a valid destination is unsupported by Vonage or restricted by local regulations, clearly explain the limitation and offer email or calendar reminders.

Do not promise SMS delivery to every international telephone number.

## 13. Notification frequency

Implement three simple reminder options.

### Weekly + Urgent Reminders

Default and recommended option.

Schedule:

- Weekly reminders while more than 14 days remain.
- 14 days before the recorded deadline.
- 7 days before the recorded deadline.
- 3 days before the recorded deadline.
- 1 day before the recorded deadline.
- On the recorded deadline.
- One optional post-deadline follow-up where consent and retention policy permit.

Prevent duplicate notifications when weekly and milestone schedules overlap.

### Daily Reminders

Send one reminder per day at the user's selected local time while monitoring remains active.

Increase the urgency of wording as the deadline approaches.

Do not send duplicate milestone notifications on the same day.

### Important Deadlines Only

Send reminders:

- 14 days before the deadline.
- 7 days before the deadline.
- 3 days before the deadline.
- 1 day before the deadline.
- On the deadline.

Allow users to preview their upcoming schedule before activation.

Do not send historical reminders for dates that passed before monitoring was activated.

## 14. Notification personalization

Allow users to configure:

- Notification channels.
- Frequency.
- Preferred language.
- Time zone.
- Preferred delivery time.
- Optional quiet hours.
- Whether to include the confirmed deadline.
- Whether to include remaining days.
- Whether to receive a limited post-deadline follow-up.

Keep advanced preferences collapsed by default.

The normal user should only need to select:

1. Email, SMS or both.
2. Their contact information.
3. Reminder frequency.

Use sensible defaults for other settings.

Use deterministic Python scheduling.

Handle leap years, time zones, daylight saving time, deadline updates, missed execution windows and worker restarts.

## 15. Multilingual functionality

Build an extensible multilingual interface and notification architecture.

Prioritize:

- English.
- Arabic.
- Spanish.
- French.
- Chinese.
- Hindi.
- Urdu.
- Portuguese.
- German.
- Russian.
- Turkish.
- Bengali.
- Japanese.
- Korean.

Use structured translation resources.

Support Unicode and right-to-left rendering where applicable.

Use reviewed, deterministic notification templates for safety-critical information.

Do not dynamically generate official dates through AI translation.

Do not claim complete language support where translation resources are incomplete.

Use appropriate reviewed fallback languages.

Make additional languages easy to add.

## 16. Real Google Gemini integration

I have added my Gemini API key to the root .env file.

Inspect the existing AI provider architecture and integrate Google Gemini using the current official SDK and documentation.

Use an available, appropriate, cost-effective model.

Requirements:

- Real generative AI responses when configured.
- Public immigration policy knowledge retrieval.
- Relevant official government citations.
- Contextual educational explanations.
- Clear, concise language.
- Appropriate multilingual support.
- Uncertainty handling.
- Error handling.
- Request timeouts.
- Rate limiting.
- Safe fallback when the API is unavailable.
- Protection against prompt injection.
- Protection against fabricated citations.
- No hardcoded API keys.
- No paid usage without authorization.

The AI assistant should resemble a clean consumer chat interface.

Avoid long default explanations.

Use concise answers and allow users to request more detail.

Do not transmit:

- Immigration documents.
- Passport information.
- Visa identifiers.
- Email addresses.
- Phone numbers.
- Private traveler records.
- Other sensitive personal information.

Restrict the Gemini free API integration to public policy information and synthetic or appropriately nonidentifying educational context.

Prevent the assistant from modifying confirmed deadlines.

Preserve the core principle:

AI explains. Python calculates. Humans verify.

## 17. Real Resend email integration

I have added my Resend API key to the root .env file.

Integrate the official Resend API through the existing notification provider architecture.

Implement:

- Transactional email sending.
- Email address validation.
- Destination verification architecture.
- HTML email templates.
- Plain-text email alternatives.
- Delivery status handling where available.
- Error handling.
- Duplicate prevention.
- Bounded retry policies.
- Consent management.
- Unsubscribe functionality.
- Secure credential handling.

Create attractive, professional email templates consistent with VisaGuard branding.

Keep email content concise.

Use discreet subject lines.

Support detailed deadline reminders only when the user explicitly chooses that option.

Determine the actual sending restrictions of the configured Resend account.

If a verified sending domain is required for unrestricted recipients, document that requirement.

Do not assume unrestricted public email delivery.

Restrict real classroom demonstration emails to explicitly authorized destinations.

Do not automatically send a live message without authorization.

## 18. Real Vonage SMS integration

I have added Vonage credentials to the root .env file.

Vonage replaces Twilio as the primary SMS provider.

Use the official Vonage SDK or official REST API.

Inspect the actual environment variable configuration without exposing credential values.

Expected variables may include:

SMS_PROVIDER=vonage

VONAGE_API_KEY

VONAGE_API_SECRET

VONAGE_FROM

Adapt to existing configuration where appropriate.

Implement:

- International SMS sending.
- E.164 number handling.
- Provider-specific sender configuration.
- International destination restrictions.
- Delivery status handling.
- Error handling.
- Duplicate prevention.
- Bounded retries.
- Destination verification architecture.
- Secure credential management.
- Consent management.

Preserve the existing provider-independent architecture.

Twilio may remain an optional adapter if already implemented, but the application must not depend on it.

Do not assume that the Vonage trial supports unrestricted international messaging.

Check applicable account limitations and verified-recipient requirements.

Do not incur charges without authorization.

Do not automatically send real messages without authorization.

If credentials or account permissions are insufficient, provide accurate diagnostic information without revealing secrets.

Keep simulation mode available.

## 19. Notification content design

Create short, professional notification templates.

Privacy-preserving default:

"VisaGuard: You have an upcoming travel reminder. Please review your travel arrangements."

Detailed reminder, when explicitly enabled:

"VisaGuard: You have 14 days remaining until your recorded admission deadline of December 21, 2026. Please verify your official admission record."

Urgent reminder:

"VisaGuard: Your recorded admission deadline is tomorrow, December 21, 2026. Please review your departure arrangements."

Post-deadline reminder:

"VisaGuard: Your recorded admission deadline has passed. Please verify your latest official record and seek qualified assistance if necessary."

Never include unnecessary sensitive information.

Do not declare that a user has violated immigration law based solely on the recorded deadline.

Do not make unsupported claims about immigration status or bond forfeiture.

## 20. Temporary storage and scheduled execution

Inspect whether the existing project already supports persistent notification scheduling.

Prepare compatibility with Supabase PostgreSQL for temporary encrypted reminder records.

Do not assume that Supabase credentials are currently available.

If DATABASE_URL is absent:

- Keep the application operational.
- Preserve private session mode.
- Preserve simulation functionality.
- Prepare database configuration and migration instructions.
- Clearly identify the missing dependency.
- Continue completing other features.

Implement or improve an independently executable notification worker.

Prepare an appropriate scheduled GitHub Actions workflow for synthetic demonstration records and explicitly authorized test destinations.

The worker should:

- Retrieve eligible pending notification jobs.
- Verify that tracking remains active.
- Send authorized notifications.
- Prevent duplicate delivery.
- Handle provider errors.
- Clean expired temporary records.
- Respect deletion requests.
- Avoid exposing personal information in logs.

Do not represent GitHub Actions or free Streamlit hosting as guaranteed production-grade reminder infrastructure.

Do not expose sensitive database contents in workflow logs, artifacts or repository files.

## 21. Preserve and strengthen privacy

All previous privacy and security requirements remain mandatory.

Maintain:

- No unnecessary personal information collection.
- No permanent immigration history.
- No permanent storage of uploaded immigration documents.
- Temporary encrypted contact information where persistence is enabled.
- Explicit notification consent.
- Secure destination verification.
- Secure access management.
- Automatic retention expiration.
- Manual data deletion.
- Departure-triggered automatic deletion.
- Protection against cross-user information leakage.
- Privacy-preserving application logs.

Do not weaken these controls while simplifying the interface.

When users confirm they have left the United States:

1. Stop monitoring.
2. Prevent new notification generation.
3. Cancel pending email and SMS jobs.
4. Invalidate associated access and verification tokens.
5. Delete contact information.
6. Delete admission information.
7. Delete associated notification data.
8. Clear relevant caches and sessions.
9. Perform applicable cryptographic erasure.
10. Verify application-controlled deletion.

Display one concise confirmation after successful verified deletion.

Do not repeatedly explain the internal deletion process to ordinary users.

Provide additional technical information through a privacy information link.

Disclose limitations concerning externally delivered messages, provider records and exported calendar events.

## 22. Simplify the privacy interface

Create a straightforward privacy settings experience.

Use simple labels:

- What we keep.
- When we delete it.
- Stop reminders.
- Delete my data.

Avoid displaying extensive technical security terminology in the ordinary user interface.

Provide a detailed privacy policy separately.

Make "I Have Left the United States" and "Delete My Data" easy to locate.

Do not use dark patterns.

Do not imply that external records have been erased when only application-controlled storage has been deleted.

## 23. Official immigration information

Preserve verified official government sources.

Improve the presentation of immigration requirements.

Each requirement should initially display:

- A short title.
- A brief plain-language explanation.
- A relevant user action, when applicable.
- An expandable official source link.

Avoid large walls of legal text.

Provide further details on demand.

Keep necessary distinctions between visa expiration, admission deadlines, individual bond requirements and complex immigration situations.

Do not oversimplify information in ways that make it inaccurate.

## 24. Developer configuration and diagnostics

Move technical configuration information away from ordinary users.

Create an appropriate restricted developer diagnostics mechanism where necessary.

Display provider configuration states without exposing credentials:

- Gemini configured.
- Resend configured.
- Vonage configured.
- Database configured or unavailable.
- Scheduler configured or unavailable.

Clearly distinguish:

- Configured.
- Connection verified.
- Simulated.
- Live test passed.
- Restricted by provider.
- Unavailable.

Do not display raw API credentials, database connection strings or private contact information.

Do not expose developer diagnostics publicly.

Update .env.example to reflect the actual required variables.

Never overwrite my actual .env file.

## 25. Live integration testing

Use mocks for automated testing.

For live provider verification:

- Perform safe connection or configuration checks where supported.
- Do not initiate arbitrary real SMS or email messages.
- Do not incur charges.
- Restrict live sends to explicitly authorized test destinations.
- Require my authorization before performing a chargeable or external messaging operation.
- Keep test destinations private.
- Never print secrets.

If live email or SMS sending requires manual authorization, prepare a simple developer-only testing command or interface.

Continue working on all other requirements rather than stopping because a live send requires authorization.

## 26. Responsive design and accessibility

Test the application at representative viewport sizes, including:

- Desktop.
- Laptop.
- Tablet.
- Mobile.

Check:

- Equal-height dashboard cards.
- Consistent card alignment.
- Readable typography.
- Appropriate spacing.
- Navigation usability.
- Form usability.
- Country selector usability.
- Long translated labels.
- Right-to-left text.
- Accessible contrast.
- Keyboard navigation.
- Visible focus states.
- Error messages.
- No horizontal scrolling.
- No clipped content.

Avoid visual clutter.

Do not sacrifice accessibility merely to achieve a compact appearance.

## 27. Testing requirements

Expand automated tests to cover:

- Existing application functionality.
- Gemini provider configuration.
- Gemini response handling.
- Gemini fallback behavior.
- Sensitive information redaction.
- Resend provider configuration.
- Email validation.
- Email delivery mocks.
- Vonage provider configuration.
- International SMS delivery mocks.
- Worldwide telephone metadata.
- E.164 normalization.
- Shared international country codes.
- Unsupported destinations.
- Email-only selection.
- SMS-only selection.
- Combined channel selection.
- No notification selection.
- Independent destination verification.
- Weekly + Urgent scheduling.
- Daily scheduling.
- Important Deadlines Only scheduling.
- Duplicate prevention.
- Notification retries.
- Time zone handling.
- Daylight saving time.
- Deadline updates.
- Multilingual templates.
- Notification cancellation.
- Departure-triggered deletion.
- Manual deletion.
- Automatic retention expiration.
- Unauthorized data access.
- Unauthorized deletion.
- Sensitive information leakage.
- Simulation mode restrictions.

Run all existing tests and new tests.

Fix regressions.

Run linting and formatting checks.

Conduct appropriate security and secret scanning.

Do not claim a test passed unless it actually passed.

## 28. Academic deliverable updates

Preserve and update the existing academic materials to reflect the refined product.

Update:

- UNIV 182 planning worksheet.
- PatriotAI configuration.
- Google Sites presentation content.
- Architecture diagrams.
- User journey diagrams.
- Privacy lifecycle documentation.
- Responsible AI materials.
- Demonstration script.
- Product screenshots.
- Research and references.

Keep detailed engineering and academic information in these materials rather than overcrowding the consumer application.

Update the demonstration to include:

1. Opening the application.
2. Entering or selecting sample admission information.
3. Reviewing the clean overview dashboard.
4. Selecting email, SMS or both.
5. Selecting an international telephone number.
6. Choosing Weekly + Urgent Reminders.
7. Asking the Gemini-powered AI assistant a question.
8. Previewing or performing an authorized test notification.
9. Confirming departure.
10. Demonstrating automatic data deletion.

## 29. Documentation and progress

Update:

- AGENTS.md
- PROJECT_STATUS.md
- README.md
- .env.example
- FINAL_DELIVERY_REPORT.md
- Privacy documentation
- Security documentation
- Provider integration documentation
- Deployment instructions
- Notification worker documentation
- Academic documentation

Document the actual status of each provider.

Clearly identify any missing credentials, sender verification requirements, account limitations or deployment dependencies.

Create meaningful Git checkpoints.

Do not commit .env or other secret files.

## 30. Definition of done

This upgrade is complete when:

- The application is noticeably simpler and cleaner.
- Ordinary travelers can understand the interface without technical knowledge.
- Dashboard cards have consistent sizes and alignment.
- Navigation is simplified.
- Excessive paragraphs and technical terminology are removed.
- Repeated fictional-data warnings are consolidated.
- Unnecessary confirmations are removed.
- Essential legal, privacy and safety disclosures remain accurate.
- No traditional permanent account is required.
- Email, SMS or both can be selected.
- All supported worldwide telephone regions are available.
- International numbers are validated and normalized.
- Weekly + Urgent Reminders is the default.
- Daily and Important Deadlines Only options work.
- Notification previews work.
- Notification schedules work.
- Gemini is integrated with safe handling and fallback.
- Resend is integrated with accurate delivery status.
- Vonage is integrated as the primary SMS provider.
- Provider restrictions are handled gracefully.
- The application remains usable without optional provider credentials.
- Privacy safeguards remain intact.
- Departure-triggered data deletion works.
- Manual deletion works.
- Automatic retention expiration works.
- Existing functionality remains intact.
- Automated tests pass.
- The application is visually inspected.
- Documentation and academic materials reflect actual functionality.

## 31. Final delivery

When finished, provide:

- Summary of improvements.
- Before-and-after UI screenshots where available.
- Actual provider integration status.
- Test results.
- Security and privacy review results.
- Remaining external account requirements.
- Remaining deployment requirements.
- Exact minimal actions I need to perform.
- Application launch command.

Do not classify untested live integrations as verified.

Do not claim successful external message delivery unless confirmed.

Do not stop after improving the design.

Do not stop after integrating a single provider.

Implement, test, refine and document the entire upgrade autonomously.

Our product philosophy is:

Enterprise-grade engineering. Consumer-grade simplicity.

AI explains. Python calculates. Humans verify.

Your journey is temporary. Your data should be too.

Begin implementation immediately.