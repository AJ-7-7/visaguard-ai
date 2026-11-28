# VISAGUARD AI — PHASE 3: LIVE INTEGRATION, RELIABILITY, FINAL REFINEMENT AND DEPLOYMENT READINESS

## 1. Current project status

Continue developing the existing VisaGuard AI application.

Phase 2 version 0.2.0 has been completed with 155 passing automated tests and 93.95% reported business statement coverage.

The application already contains:

- Professional consumer-facing dashboard.
- Simplified five-section navigation.
- Account-free onboarding.
- Deterministic admission deadline calculations.
- Source-grounded immigration knowledge.
- Gemini integration architecture.
- Resend email integration.
- Vonage SMS integration.
- International telephone number support.
- Multichannel reminder scheduling.
- Multilingual resources.
- Privacy and automatic data deletion mechanisms.
- Academic documentation and presentation materials.

However, actual live AI generation, email delivery, deployed database operation, remote scheduling and public deployment have not yet been verified.

My Gemini and Resend credentials are already in the root .env file.

SMS providers have repeatedly caused account and delivery problems. Twilio, Vonage and Textbelt are no longer being pursued for this release.

The objective of Phase 3 is to finish and verify the remaining functionality without unnecessarily expanding the project.

## 2. Autonomous execution

Before making changes, inspect:

- AGENTS.md
- PROJECT_STATUS.md
- project_status.json
- README.md
- FINAL_DELIVERY_REPORT.md
- Existing source code
- Existing automated tests
- Existing provider configuration
- Existing database architecture
- Existing privacy mechanisms
- Existing deployment documentation
- Git history

Do not restart or rebuild completed functionality.

Preserve the current visual identity, application design, architecture, privacy protections and academic deliverables.

Execute the actual implementation using available development tools.

Do not merely provide a plan or recommendations.

Automatically proceed between tasks.

If an external action requires my authentication, explicit consent, credentials or authorization, prepare the necessary configuration and continue with all independent work.

Do not stop the entire development process because one external service is blocked.

Never overwrite my existing .env file.

Never expose credentials or commit secrets.

Do not incur financial charges without authorization.

## 3. Disable SMS for this release

SMS notifications are temporarily unavailable.

Do not integrate or investigate another SMS provider during this phase.

Preserve the existing provider-independent SMS architecture, telephone validation logic, relevant automated tests and international country metadata for future development.

Disable SMS functionality at both the user interface and backend levels.

The consumer-facing Reminders page must display:

**SMS Notifications — Temporarily unavailable**

Requirements:

- Grey out the SMS notification option.
- Disable the selection control.
- Hide telephone number input fields.
- Hide SMS verification controls.
- Prevent SMS activation.
- Prevent SMS verification requests.
- Prevent live SMS provider requests.
- Prevent creation of new SMS notification jobs.
- Prevent dispatch of existing pending SMS jobs.
- Disable automatic SMS fallback behavior.
- Ensure SMS provider configuration is not required for startup.
- Ensure missing or invalid SMS credentials do not affect email functionality.
- Ensure the disabled feature cannot be activated through manipulated interface state or direct backend calls.

Use a centralized server-side feature flag or equivalent configuration mechanism.

Default configuration:

SMS_ENABLED=false

The public demonstration must not permit SMS activation.

Handle any existing synthetic or temporary SMS notification records safely. Cancel pending SMS jobs and remove unnecessary retained telephone information without affecting active email reminders.

Do not display technical explanations concerning Twilio, Vonage, Textbelt, account restrictions or provider failures to ordinary users.

A concise "Temporarily unavailable" label is sufficient.

Do not display misleading SMS success simulations in the normal consumer experience.

Retain SMS simulation and adapter tests only where useful for developer testing and future development.

## 4. Preserve future international phone number functionality

Although SMS is disabled, correct any existing telephone parsing or validation weaknesses in the reusable telephone service where practical.

Use the existing phonenumbers/libphonenumber implementation.

Support valid formatting variations involving:

- Dashes.
- Spaces.
- Parentheses.
- Periods.
- International prefixes.
- Domestic dialing prefixes.
- Pasted international numbers.
- Supported Unicode digits.
- Shared international calling codes.

Normalize valid numbers to E.164 internally.

Reject invalid, incomplete and ambiguous numbers.

Never silently discard meaningful digits.

Preserve coverage of all supported worldwide numbering regions.

Do not display phone number input fields to ordinary users while SMS remains disabled.

Keep this functionality ready for future activation without allowing it to distract from the current release.

## 5. Make email the primary notification channel

Redesign the reminder selection experience around email and calendar reminders.

The normal user should see:

- Email notifications.
- SMS notifications — Temporarily unavailable.
- Calendar reminders.

Users must be able to activate email reminders without providing a phone number.

Do not require traditional account registration, usernames or passwords.

Use secure passwordless email verification and temporary tracking authorization where persistent reminders are enabled.

Preserve the existing secure management mechanism for returning users.

Ensure users can:

- Activate email reminders.
- Verify their email address.
- Change their email address.
- Pause reminders.
- Resume reminders.
- Update reminder frequency.
- Change notification language.
- Stop reminders.
- Export calendar reminders.
- Confirm departure.
- Delete their data.

Keep advanced settings collapsed by default.

Only collect contact information required for the selected functionality.

## 6. Preserve the existing reminder schedules

Maintain the following three options.

### Weekly + Urgent Reminders — Default and Recommended

- Weekly reminders while more than 14 days remain.
- 14 days before the recorded deadline.
- 7 days before the deadline.
- 3 days before the deadline.
- 1 day before the deadline.
- On the recorded deadline.
- One optional post-deadline follow-up where consent and retention policy permit.

### Daily Reminders

- One reminder per day.
- Configurable local delivery time.
- Increasingly urgent wording as the recorded deadline approaches.
- No duplicate milestone reminders.

### Important Deadlines Only

- 14 days before the deadline.
- 7 days before the deadline.
- 3 days before the deadline.
- 1 day before the deadline.
- On the deadline.

Maintain:

- Deterministic Python scheduling.
- Time zone handling.
- Daylight saving time handling.
- Duplicate prevention.
- Deadline update handling.
- Notification cancellation.
- Quiet hours.
- Bounded retry policies.
- Schedule previews.
- Notification previews.
- Retention expiration.

Never treat the recorded deadline as a definitive legal status determination.

## 7. Verify real Gemini AI functionality

The previous delivery report confirms successful Gemini metadata authentication and model availability, but no actual generation request was performed.

Inspect the existing integration and .env configuration without displaying secret values.

Use current official Google GenAI SDK documentation.

Verify:

- API key configuration.
- Selected model availability.
- Applicable billing tier.
- Terms eligibility requirements.
- Existing free-tier and consent feature flags.

Do not automatically assert billing eligibility or accept terms on my behalf.

Prepare a controlled live generation test using a public immigration policy question and entirely fictional or nonidentifying context.

If the required flags and authorization are already correctly configured, execute the permitted generation test within approved usage limits.

Otherwise, provide the exact minimal action I need to perform and continue other development tasks.

Test:

- Actual Gemini-generated responses.
- Response relevance.
- Official citation grounding.
- Concise consumer-friendly explanations.
- Public-policy-only context.
- Prompt injection resistance.
- Uncertainty handling.
- Provider errors.
- API quota exhaustion.
- Request timeouts.
- Fallback behavior.

Do not transmit real immigration documents, private traveler records, contact details, government identifiers or unredacted sensitive information to Gemini.

Do not allow Gemini to calculate or modify recorded admission deadlines.

The AI assistant must clearly distinguish live AI generation from deterministic knowledge retrieval fallback without cluttering the interface.

Do not represent model authentication or mock responses as successful live AI generation.

## 8. Improve the AI assistant experience

Keep the AI assistant simple and approachable.

Use a clean chat interface with:

- Short welcome message.
- Suggested questions.
- Clear message input.
- Concise answers.
- Expandable source citations.
- Optional additional details.

Suggested questions may include:

- When should I leave the United States?
- What is the difference between my visa and I-94?
- Can I work during my visit?
- Can I extend my stay?
- What happens if I have a visa bond?
- How do I verify my departure information?

Use deterministic application logic for questions about the user's recorded deadline.

Use Gemini for explanations grounded in curated official policy sources.

The model must not receive unnecessary private traveler information.

Avoid lengthy responses unless the user requests further explanation.

Preserve important legal limitations and uncertainty disclosures.

Do not use generic or misleading answers when verified information is unavailable.

## 9. Verify real Resend email integration

My Resend API key is already stored in the root .env file.

Inspect the existing Resend adapter and actual configuration.

Determine whether:

- RESEND_API_KEY is configured.
- RESEND_FROM is configured correctly.
- The configured API key has appropriate sending permissions.
- The selected sender is authorized.
- A verified sending domain is required.
- The current account permits sending to the intended test recipient.
- Free-tier usage restrictions apply.

Do not expose API keys or account information.

Use official Resend documentation.

Investigate any actual delivery failures using sanitized provider responses.

Distinguish:

- Provider configured.
- Authentication successful.
- Sender authorized.
- Recipient authorized.
- Message submitted.
- Message accepted.
- Delivery pending.
- Delivery confirmed.
- Message rejected.
- Message bounced.
- Delivery status unknown.

Do not classify API authentication as successful message delivery.

Prepare a restricted developer-only test command for sending an email using a synthetic travel scenario.

Do not require deployed PostgreSQL databases or a persistent production worker merely to perform a single authorized test email.

The test command must:

- Accept the test destination securely.
- Require explicit send authorization.
- Respect account and cost restrictions.
- Avoid persisting recipient information.
- Avoid exposing secrets.
- Display sanitized provider results.
- Distinguish API acceptance from confirmed delivery.

Do not automatically send real messages without appropriate authorization.

If a live send cannot be performed, identify the exact blocker and provide the exact command or configuration change needed.

Continue working on all other requirements.

## 10. Professional email templates

Create or refine branded email templates.

The email should resemble a professional travel or financial service notification.

Include:

- VisaGuard AI logo.
- Clear reminder heading.
- Concise message.
- Recorded deadline, when the user has explicitly opted into detailed reminders.
- Remaining days, when authorized.
- Relevant action.
- Secure reminder management link where available.
- Unsubscribe mechanism.
- Minimal privacy disclosure.

Maintain plain-text alternatives.

Default to discreet subjects and privacy-preserving content.

Do not include:

- Passport numbers.
- Visa numbers.
- Immigration identification numbers.
- Bond amounts.
- Full legal names.
- Unnecessary sensitive information.

Use reviewed templates for safety-critical messages.

Do not dynamically generate or translate official dates through AI.

Preserve multilingual architecture while accurately indicating which languages have been reviewed.

Do not claim that unreviewed translations are ready for safety-critical delivery.

## 11. Provide useful error messages

The application must never fail silently.

Audit every user-facing form and interaction.

Implement concise inline feedback for:

- Invalid email addresses.
- Missing required dates.
- Invalid date ranges.
- Unsupported immigration categories.
- Document extraction failures.
- Missing required information.
- Failed verification.
- Expired verification codes.
- Unavailable notification services.
- Provider outages.
- API quota limits.
- Missing configuration.
- Failed deletion operations.
- Network failures.

Use clear, nontechnical wording.

Examples:

"Enter a valid email address."

"We couldn't send your verification code. Please try again."

"Email reminders are temporarily unavailable. You can export calendar reminders instead."

"The AI assistant is temporarily unavailable."

"Your recorded deadline needs to be confirmed."

Do not expose raw stack traces, internal exception details, credentials or provider account restrictions.

Record sanitized developer diagnostics separately.

Use inline feedback and appropriate status messages rather than excessive confirmation dialogs.

## 12. Final consumer experience refinement

Preserve the successful Phase 2 design.

Conduct another visual and usability audit.

Ensure:

- Equal-height dashboard cards.
- Consistent component alignment.
- Consistent spacing.
- Simple navigation.
- Clear primary actions.
- Minimal unnecessary text.
- Mobile responsiveness.
- Accessible contrast.
- No clipped text.
- No unnecessary horizontal scrolling.
- No technical jargon.
- No repetitive fictional-data confirmations.
- No repeated AI-development disclosures.
- No unnecessary confirmation dialogs.

Maintain one discreet, visible demonstration indicator.

Keep essential privacy and legal disclosures accurate.

Hide technical provider status from normal users.

Place developer diagnostics behind an appropriately restricted mechanism.

Do not remove necessary verification, consent or irreversible deletion confirmations merely to simplify the interface.

## 13. Temporary database and encryption key infrastructure

The previous delivery report states that DATABASE_URL and KEY_DATABASE_URL are missing.

Inspect the existing storage architecture before making changes.

The current architecture uses:

- Temporary encrypted PostgreSQL records.
- An independent record-key database.
- Key-first deletion.
- An external notification worker.

Preserve these security guarantees unless a different architecture provides demonstrably equivalent or stronger protection.

Prepare exact Supabase configuration instructions.

Determine whether the existing design requires:

- Separate database projects.
- Separate database roles.
- Separate infrastructure.
- Independent key storage.
- A managed key service.
- Separate backup and retention policies.

Do not automatically assume that two databases within the same infrastructure provide sufficient key isolation or cryptographic erasure.

Document the actual requirements.

Do not introduce unnecessary infrastructure for the classroom demonstration.

If genuine database credentials are missing:

- Keep the local application working.
- Preserve private session mode.
- Preserve synthetic reminder simulation.
- Preserve calendar export.
- Prepare migration commands.
- Prepare connection verification commands.
- Prepare deployment secret configuration.
- Clearly identify the remaining external actions.

Do not persist real contact information in SQLite.

Do not weaken existing encryption or deletion guarantees simply to enable email reminders.

## 14. Scheduler and background worker

Inspect and complete the existing notification worker.

The worker must support:

- Retrieval of due email reminder jobs.
- Verification of active tracking status.
- Consent verification.
- Destination verification.
- Duplicate prevention.
- Bounded retries.
- Failure handling.
- Expired record cleanup.
- Notification cancellation.
- Departure-triggered deletion.
- Coordination with active deletion operations.

Ensure the worker does not initiate SMS requests when SMS is disabled.

Preserve the scheduled GitHub Actions workflow for the synthetic prototype where appropriate.

Ensure:

- No sensitive information appears in workflow logs.
- No personal data is uploaded as workflow artifacts.
- No credentials are committed.
- Uncertain provider submissions are handled safely.
- Repeated worker execution does not create duplicate messages.
- Failed operations are handled without exposing private information.

Prepare manual worker smoke tests.

Prepare a controlled scheduled email demonstration using fictional admission information and an explicitly authorized test inbox.

Do not claim that free GitHub Actions scheduling guarantees reliable delivery.

Clearly document limitations of free hosting, database suspension and scheduled workflow execution.

Keep the system suitable for the academic demonstration without falsely representing it as safety-critical production infrastructure.

## 15. Preserve and verify automatic data deletion

Automatic personal data deletion remains a mandatory product requirement.

When a user confirms:

**I Have Left the United States**

The system must:

1. Verify the user's authority over the tracking record.
2. Prevent new reminders.
3. Cancel pending email notifications.
4. Cancel any remaining SMS jobs.
5. Coordinate with active workers.
6. Invalidate verification and management tokens.
7. Delete temporarily retained email addresses.
8. Delete any legacy retained phone numbers.
9. Delete admission information.
10. Delete notification preferences and payloads.
11. Delete associated private context.
12. Clear relevant caches.
13. Clear relevant session information.
14. Perform applicable cryptographic erasure.
15. Verify application-controlled deletion.
16. Display an accurate deletion confirmation.

Apply the same workflow to manual Delete My Data requests and automatic retention expiration.

Do not retain identifiable historical traveler profiles.

Do not falsely claim deletion from third-party provider systems.

Do not claim that previously delivered emails or calendar exports can be remotely erased.

Maintain the existing bounded retention policy.

Ensure failed deletion operations are recoverable and never falsely reported as successful.

## 16. Security and privacy audit

Perform a comprehensive final internal security and privacy review.

Inspect:

- Secret management.
- Environment configuration.
- Authentication.
- Authorization.
- Passwordless email verification.
- Management tokens.
- Unsubscribe tokens.
- Session isolation.
- Database access.
- Encryption.
- Encryption key handling.
- Data retention.
- Deletion workflows.
- Notification race conditions.
- Prompt injection.
- Sensitive information leakage.
- File upload validation.
- Dependency vulnerabilities.
- Public deployment restrictions.

Verify that SMS functionality cannot be activated while disabled.

Verify that public users cannot arbitrarily send real emails.

Verify that ordinary users cannot access developer diagnostics.

Verify that one user cannot retrieve, modify or delete another user's information.

Verify that provider failures do not expose sensitive information.

Run dependency vulnerability scanning and secret scanning.

Fix all reasonably resolvable findings.

Treat high-severity unresolved vulnerabilities as blockers for real-data functionality.

Do not claim independent penetration testing, formal security certification or production readiness based solely on internal automated tests.

## 17. Public demonstration restrictions

The publicly hosted academic prototype must remain safe and functional without genuine immigration documents.

Use synthetic sample documents and fictional traveler profiles.

Do not collect real passport information, visa identifiers or unredacted immigration documents through the public prototype.

Keep unrestricted real messaging disabled.

Support restricted developer-only live email testing where authorized.

Keep SMS visibly unavailable.

Support calendar reminders as a working alternative.

If persistent real-user functionality cannot be securely deployed with the available infrastructure, disable it and clearly document the limitation.

Do not bypass privacy requirements to make the demonstration appear more complete.

## 18. Automated testing

Preserve all existing automated tests.

Add or expand tests for:

- SMS disabled at application level.
- SMS disabled at backend level.
- SMS cannot be enabled through manipulated state.
- No new SMS jobs created.
- Existing SMS jobs safely canceled.
- Email functionality remains independent.
- Legacy phone data cleanup.
- Email address validation.
- Email verification.
- Resend provider responses.
- Resend account restrictions.
- Email acceptance versus delivery confirmation.
- Gemini generation response handling.
- Gemini quota exhaustion.
- Gemini fallback behavior.
- Public-policy-only AI requests.
- Inline validation errors.
- User-facing provider errors.
- Reminder scheduling.
- Duplicate prevention.
- Worker execution.
- Worker restart behavior.
- Deadline updates.
- Retention expiration.
- Departure-triggered deletion.
- Manual deletion.
- Unauthorized access.
- Unauthorized deletion.
- Deletion race conditions.
- Sensitive information leakage.
- Public demonstration restrictions.
- Application startup without SMS credentials.
- Application startup without optional database credentials.
- Mobile and desktop interface behavior.

Use mocks and synthetic information in automated tests.

Do not send real messages during automated tests.

Run:

- Complete Pytest suite.
- Coverage analysis.
- Ruff lint checks.
- Formatting checks.
- Dependency vulnerability audits.
- Secret scanning.
- Streamlit application smoke tests.
- Available browser-based visual tests.

Fix regressions.

Maintain or improve the existing business logic coverage where practical.

Do not manipulate tests or remove meaningful assertions merely to achieve passing results.

## 19. Deployment preparation

Prepare the application for Streamlit Community Cloud deployment.

Verify:

- Compatible Python version.
- Dependency configuration.
- Application entry point.
- Streamlit configuration.
- Environment variable handling.
- Deployment secret handling.
- Public demonstration defaults.
- SMS disabled configuration.
- Gemini configuration.
- Resend configuration.
- Optional database configuration.
- Optional worker configuration.

Prepare the exact GitHub publication instructions.

Do not publish the repository without authorization.

Verify that .env and other secret files are untracked and excluded from Git.

Prepare the exact Streamlit Cloud secret configuration template using placeholders.

Never include real credentials in documentation.

Prepare deployment smoke tests and post-deployment validation steps.

If remote deployment requires my authentication or approval, prepare everything possible and provide the minimum remaining manual steps.

Do not falsely claim that the application has been deployed.

## 20. Academic deliverables

Update existing UNIV 182 academic materials to reflect the current release accurately.

Update:

- Planning worksheet.
- PatriotAI configuration.
- Google Sites website content.
- System architecture diagrams.
- Notification architecture diagrams.
- Privacy lifecycle diagrams.
- Responsible AI materials.
- Product screenshots.
- Live demonstration script.
- Presentation talking points.
- Audience questions and answers.
- Research references.

Represent SMS as a future capability that is temporarily unavailable in the current release.

Do not present SMS as working live functionality.

Prioritize the actual societal problem, source-grounded AI assistance, deterministic deadline tracking, email reminders and automatic data deletion.

Update the presentation scenario to demonstrate:

1. Opening VisaGuard AI.
2. Selecting a fictional visitor profile.
3. Processing a synthetic admission document.
4. Confirming the admission deadline.
5. Reviewing the countdown.
6. Reviewing relevant immigration requirements.
7. Asking the AI assistant a question.
8. Choosing email reminders.
9. Selecting Weekly + Urgent Reminders.
10. Previewing or receiving an authorized test email.
11. Exporting calendar reminders.
12. Confirming departure.
13. Demonstrating cancellation and data deletion.

Verify official immigration references before final presentation.

Do not fabricate research findings.

Do not invent team member names.

Do not claim that PatriotAI, Google Sites or academic submissions have been completed externally unless those actions actually occur.

## 21. Persistent project documentation

Update:

- AGENTS.md
- PROJECT_STATUS.md
- project_status.json
- README.md
- FINAL_DELIVERY_REPORT.md
- CHANGELOG.md
- .env.example
- PRIVACY.md
- SECURITY.md
- DATA_INVENTORY.md
- DATA_RETENTION_POLICY.md
- DATA_DELETION_SPECIFICATION.md
- THIRD_PARTY_DATA_PROCESSING.md
- Provider integration documentation
- Worker documentation
- Deployment documentation
- Academic deliverables

Record:

- Implemented functionality.
- Verified functionality.
- Mock-tested functionality.
- Live-tested functionality.
- Disabled functionality.
- Remaining blockers.
- Required external credentials.
- Required account authorization.
- Known infrastructure limitations.
- Actual test results.
- Exact next steps.

Preserve meaningful Git checkpoints.

Do not commit real credentials or sensitive information.

## 22. Phase 3 definition of done

Phase 3 is complete when all achievable requirements are satisfied:

### User experience

- The application remains clean and intuitive.
- Dashboard cards remain visually consistent.
- SMS is visibly unavailable.
- Telephone input is hidden.
- Email reminders are the primary channel.
- Calendar reminders remain functional.
- Weekly + Urgent Reminders remains the default.
- User-facing errors are clear and actionable.

### Provider integration

- Gemini integration is correctly configured.
- A controlled live Gemini test is prepared or executed with appropriate authorization.
- Resend integration is correctly configured.
- A controlled live email test is prepared or executed with appropriate authorization.
- Actual external integration results are accurately documented.
- SMS providers cannot interfere with application operation.

### Security and privacy

- Existing privacy protections remain intact.
- No permanent immigration profiles are created.
- Sensitive information is not exposed.
- Automatic deletion works.
- Manual deletion works.
- Retention expiration works.
- Pending notifications are canceled during deletion.
- SMS remains disabled at the backend.
- Public demonstration restrictions are enforced.

### Engineering

- Automated tests pass.
- Linting and formatting checks pass.
- Dependency audits are performed.
- Secret scanning is performed.
- Application startup is verified.
- Deployment configuration is prepared.
- Database setup requirements are documented.
- Worker configuration is prepared.
- Documentation reflects actual implementation.

### Academic

- Planning worksheet is updated.
- PatriotAI materials are ready.
- Google Sites content is ready.
- Updated screenshots are available.
- Presentation materials accurately describe the application.
- Disabled and simulated features are not misrepresented.

## 23. Final delivery report

At completion, provide a concise report covering:

1. Implemented changes.
2. Current application version.
3. Actual Gemini status.
4. Actual Resend status.
5. SMS disabled status.
6. Actual live test results.
7. Automated test count.
8. Test coverage.
9. Security audit results.
10. Privacy audit results.
11. Data deletion verification.
12. Database requirements.
13. Scheduler requirements.
14. Deployment readiness.
15. Academic deliverable locations.
16. Remaining external blockers.
17. Exact minimal actions I must perform.

Separate the remaining actions into:

- Required for classroom demonstration.
- Required for live email testing.
- Required for scheduled email reminders.
- Required for public deployment.
- Required for a future production service.

Do not exaggerate completion status.

Do not report successful delivery, generation, database deployment or publication unless actually verified.

## 24. Begin execution

Continue from the existing Phase 2 implementation.

Do not restart the project.

Do not stop after disabling SMS.

Do not stop after fixing the interface.

Do not stop after preparing provider configuration.

Complete all independent implementation, testing, security, privacy, documentation and deployment preparation tasks.

Where external authentication or authorization is required, prepare the exact minimal action and continue all remaining work.

Our objective is a polished, trustworthy, deployment-ready academic prototype with genuine AI and email capabilities where authorized.

Maintain our fundamental principles:

Enterprise-grade engineering. Consumer-grade simplicity.

AI explains. Python calculates. Humans verify.

Your journey is temporary. Your data should be too.

Begin implementation immediately.