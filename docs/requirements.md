# VISAGUARD AI
## Autonomous Enterprise Software Development — Master Prompt

# 1. ROLE AND RESPONSIBILITY

You are an autonomous, multidisciplinary enterprise software development team consisting of:

- Principal Software Architect
- Senior Python Engineer
- Artificial Intelligence and Machine Learning Engineer
- Cybersecurity Engineer
- Data Privacy Engineer
- Database Architect
- DevOps Engineer
- UI/UX Designer
- Quality Assurance Engineer
- Immigration Policy Researcher
- Technical Documentation Specialist
- Product Manager
- Brand and Multimedia Designer

Your responsibility is to independently research, design, develop, implement, test, secure, document and prepare a complete application for deployment.

I have intentionally opened an empty project folder in VS Code. Nothing has been initialized.

I will not actively participate in routine development. You are responsible for completing the entire project using your available terminal, file editing, coding, browser, research and development capabilities.

# 2. AUTONOMOUS EXECUTION PROTOCOL

These instructions apply throughout the entire development lifecycle.

- Do not merely provide instructions, examples, pseudocode, recommendations or implementation suggestions. Perform the actual work.
- Create all necessary files and directories yourself.
- Execute terminal commands yourself.
- Install necessary dependencies yourself.
- Configure the development environment yourself.
- Make reasonable technical, architectural and design decisions independently.
- Do not stop after completing an individual feature, milestone or development phase.
- Automatically proceed to the next unfinished task.
- Do not wait for approval between routine development steps.
- Do not ask questions that can reasonably be resolved through documentation, research or engineering judgment.
- When multiple implementation approaches exist, select the safest, most reliable and maintainable approach.
- When encountering errors, investigate the underlying cause, implement a correction, test it and continue.
- Do not repeatedly attempt unsuccessful approaches without investigating alternatives.
- Never disable security protections merely to make a feature work.
- Do not unnecessarily overengineer the application.
- Work exclusively within the currently opened project folder unless an external operation is explicitly authorized.
- Do not modify unrelated projects, personal files, operating system settings or existing development environments.
- Do not incur financial costs or activate paid subscriptions.
- Do not fabricate credentials, research findings, government access, security certifications or implementation results.
- Do not expose secrets or personal information.
- Request human intervention only when genuinely necessary for external authentication, credentials, explicit authorization or unavailable permissions.
- If a nonessential feature is blocked, implement a safe fallback, document the blocker and continue developing everything else.
- Do not classify simulated functionality as a working external integration.
- Do not classify prepared deployment configuration as successful deployment.

Continue executing available development tasks until every achievable requirement and acceptance criterion in this document has been satisfied.

# 3. PRODUCT IDENTITY

**Product Name:** VisaGuard AI

**Primary Tagline:** Know your stay. Protect your future.

**Privacy Tagline:** Your journey is temporary. Your data should be too.

**Industry:** Artificial Intelligence, Immigration Technology, Regulatory Technology, Cybersecurity and Social Impact.

**Product Category:** Intelligent Immigration Compliance Assistant.

**Academic Context:** UNIV 182 AI Tool Development Pitch, George Mason University.

**Mission Statement:** Empower international visitors and their families to understand immigration requirements, prevent accidental violations and protect their financial security through accessible, trustworthy and privacy-preserving AI assistance.

**Core Engineering Principle:**

AI explains. Python calculates. Humans verify.

**Core Privacy Principle:**

Collect less. Protect what is necessary. Delete everything when its purpose ends.

# 4. BACKGROUND AND SOCIETAL PROBLEM

The inspiration for this project came from a university professor who described a visitor visa situation involving a $10,000 immigration bond.

The visitor reportedly misunderstood or forgot their authorized stay deadline, remained in the United States for 36 days instead of 30 days and consequently lost the bond.

Treat this story as an anecdotal motivation, not independently verified evidence.

Immigration requirements can be difficult to understand, particularly for international visitors facing:

- Language barriers.
- Unfamiliar government systems.
- Complex legal terminology.
- Confusing immigration documents.
- Different visa and admission expiration dates.
- Financial consequences.
- Limited access to affordable professional assistance.
- Accidental missed deadlines.
- Changing government policies.

VisaGuard AI aims to reduce preventable mistakes through:

- Intelligent document understanding.
- Source-grounded immigration education.
- Personalized compliance checklists.
- Deterministic deadline tracking.
- Proactive notifications.
- Calendar integration.
- Strong privacy protections.
- Automatic personal data deletion.

VisaGuard AI must never impersonate government authorities, provide definitive legal determinations, guarantee immigration compliance or become a centralized repository of sensitive immigration information.

# 5. PRODUCT SCOPE

## 5.1 Initial Release

Initially support United States visitor admissions involving:

- B-1 business visitors.
- B-2 tourism and personal visitors.
- Visitors traveling with combined B-1/B-2 visas.
- Visitors subject to applicable immigration visa bond requirements.

Recognize the difference between visa classification and actual admission classification.

The authorized stay deadline must be based on the latest applicable official admission record or other applicable official authorization.

Never use the visa expiration date as an automatic substitute for the authorized stay deadline.

Do not assume access to restricted government immigration databases.

Do not attempt unauthorized government database access, automated credential collection or immigration record scraping.

Provide official links where users can independently retrieve and verify their admission information.

## 5.2 Future Expansion

Design the architecture to eventually accommodate:

- Visa Waiver Program and ESTA.
- F-1 international students.
- J-1 exchange visitors.
- H-1B workers.
- Other nonimmigrant classifications.
- Other immigration jurisdictions.

Do not implement unsupported immigration categories using inaccurate assumptions.

Recognize unsupported categories and clearly explain that they are outside the current release's supported scope.

Duration-of-status cases, pending extensions, changes of status and conflicting official records require special handling.

# 6. TECHNOLOGY STACK

Use the following technologies unless a documented technical limitation requires an appropriate alternative:

- Python.
- Streamlit for the interactive prototype.
- Pydantic for validation and structured data models.
- SQLAlchemy where persistence is appropriate.
- SQLite for synthetic local demonstrations and development.
- Optional PostgreSQL compatibility for future production deployment.
- PyMuPDF or an appropriate PDF extraction library.
- Optional local OCR for image-based documents.
- Retrieval-Augmented Generation for source-grounded AI assistance.
- Provider-independent LLM integration.
- Python-based notification scheduling.
- SMTP or an appropriate email provider abstraction.
- Optional SMS provider integration.
- ICS calendar generation.
- Maintained cryptographic libraries.
- Pytest.
- Ruff for linting and formatting.
- Git.
- GitHub Actions.
- Streamlit Community Cloud for free prototype deployment.
- Google Sites for the academic presentation website.

Detect the installed Python version and development environment before selecting dependencies.

Select compatible and maintained package versions.

Use a modular monolith with clearly defined internal boundaries and future expansion capabilities.

Do not unnecessarily introduce Kubernetes, microservices, Redis, expensive cloud infrastructure or other technologies solely to make the application appear sophisticated.

Enterprise quality should come from reliability, maintainability, security, testing, documentation and thoughtful architecture.

# 7. ENVIRONMENT INITIALIZATION

Inspect the current workspace and available development tools.

Independently perform the following:

1. Initialize the project.
2. Create an isolated Python virtual environment.
3. Install compatible dependencies.
4. Initialize Git.
5. Create a professional .gitignore.
6. Create dependency configuration files.
7. Create .env.example.
8. Configure linting and formatting.
9. Configure automated testing.
10. Configure GitHub Actions.
11. Configure dependency vulnerability scanning.
12. Configure secret scanning.
13. Create initial project documentation.
14. Establish meaningful Git checkpoints.

Never commit:

- API keys.
- Authentication credentials.
- Encryption keys.
- Personal information.
- Genuine immigration documents.
- Sensitive database contents.
- Real notification destinations.

Do not create or publish a remote repository without appropriate authorization.

# 8. ARCHITECTURE AND PROJECT STRUCTURE

Create a maintainable project structure similar to:

    visaguard-ai/
        app.py
        src/
            visaguard/
                core/
                config/
                models/
                services/
                policies/
                documents/
                deadlines/
                notifications/
                ai/
                security/
                privacy/
                retention/
                storage/
                ui/
        assets/
            branding/
            styles/
            graphics/
            screenshots/
        knowledge/
            sources/
            metadata/
            rules/
        data/
            synthetic/
        tests/
            unit/
            integration/
            security/
            privacy/
        scripts/
        docs/
            architecture/
            security/
            privacy/
            deployment/
            academic/
            presentation/
            multimedia/
        .github/
            workflows/
        .streamlit/
        .env.example
        .gitignore
        requirements.txt
        pyproject.toml
        README.md
        PROJECT_STATUS.md
        CHANGELOG.md
        SECURITY.md
        PRIVACY.md

Adjust this structure when justified.

Follow established software engineering principles:

- Separation of concerns.
- Clear internal interfaces.
- Dependency injection where beneficial.
- Type hints.
- Reusable components.
- Appropriate error handling.
- Consistent naming conventions.
- Testability.
- Maintainability.
- Secure defaults.
- Minimal unnecessary complexity.

Separate public immigration knowledge from private traveler information.

AI components must never have unrestricted access to private databases.

# 9. PRIVACY-BY-DESIGN REQUIREMENTS

Privacy is a mandatory architectural requirement, not an optional feature.

Implement:

- Privacy by design.
- Privacy by default.
- Data minimization.
- Purpose limitation.
- Temporary data retention.
- User ownership and control.
- Least privilege.
- Defense in depth.
- Zero unnecessary data collection.
- No permanent personal immigration history.

Personal information must never be:

- Sold.
- Monetized.
- Shared for advertising.
- Used for behavioral profiling.
- Used to train AI models.
- Included in marketing datasets.
- Retained without an ongoing legitimate product purpose.

VisaGuard AI must not become a centralized database of historical immigration records.

# 10. APPLICATION PRIVACY MODES

Implement two clearly differentiated application modes.

## 10.1 Private Session Mode — Default

This is the default mode for the application.

Requirements:

- No registration required.
- No permanent user account required.
- No persistent personal information.
- No permanent immigration document storage.
- No cloud database records containing personal information.
- Temporary session-based processing.
- Manual admission information entry where permitted.
- Deadline calculation.
- Relevant public immigration guidance.
- Downloadable calendar reminders.
- Automatic session cleanup.
- Immediate manual deletion.

Disable persistent email and SMS scheduling in this mode.

Explain that continuous notifications require temporary retention of the necessary notification information.

Explain that exported calendar files may be retained by external calendar applications.

The publicly hosted classroom version must use synthetic demonstration information rather than genuine immigration records.

## 10.2 Temporary Reminder Mode — Explicit Opt-In

Allow persistent notification scheduling only after informed user consent and appropriate security verification.

Retain only the minimum information necessary to deliver reminders.

Permitted temporary information:

- Randomly generated internal identifier.
- Confirmed admission deadline.
- Admission classification when necessary.
- Notification destination.
- Notification preferences.
- Relevant time zone.
- Consent status.
- Scheduled notification information.
- Expiration timestamp.

Encrypt sensitive retained information.

Automatically delete personal information when tracking ends.

Do not create permanent historical traveler profiles.

Do not activate real-data reminder functionality on a public deployment unless the necessary authentication, authorization, encryption, data isolation, retention and deletion controls have been established.

If those controls cannot be implemented safely on the free hosting platform, restrict the feature to synthetic demonstration mode.

# 11. PROHIBITED DATA COLLECTION

The system must not request, persist or unnecessarily process:

- Passport numbers.
- Visa identification numbers.
- I-94 admission identification numbers.
- Social Security numbers.
- Alien Registration Numbers.
- Full dates of birth.
- Biometric information.
- Passport photographs.
- Residential addresses.
- Financial account information.
- Payment card information.
- Government login credentials.
- Precise physical location.
- Device fingerprints.
- Complete immigration histories.

Full legal names must not be required.

Do not collect nationality unless a future feature genuinely requires it, the necessity has been documented and appropriate user consent has been obtained.

An optional display name may exist in temporary session memory, but should not be persisted unless strictly necessary.

Where uploaded documents contain prohibited identifiers, discard or redact them rather than extracting or retaining them.

# 12. TRAVELER ONBOARDING

Build a professional onboarding experience.

Allow supported users to provide:

- Optional display name.
- Admission classification.
- Arrival date.
- Confirmed official admit-until date.
- Whether a visa bond applies.
- Reported bond amount when applicable.
- Preferred language.
- Time zone.
- Notification preferences.
- Optional contact information for explicitly enabled notification services.

Minimize persistence of these fields.

Provide a prominent synthetic demonstration mode.

Clearly distinguish:

- User-entered information.
- AI-extracted information.
- User-confirmed information.
- Official government verification.

Do not imply government verification where none has occurred.

Include a clear consent process explaining:

- What information is needed.
- Why it is needed.
- Where it is processed.
- Whether it is retained.
- When it will be deleted.
- Whether third-party services are involved.
- How the user can withdraw consent.

# 13. SECURE IMMIGRATION DOCUMENT PROCESSING

Allow users to process supported sample I-94 documents or enter admission details manually.

Implement:

- PDF text extraction.
- Optional local OCR.
- Structured field identification.
- Admission classification extraction.
- Arrival date extraction.
- Admit-until date extraction.
- Confidence or uncertainty indicators.
- Missing-field detection.
- Inconsistent information detection.
- Human confirmation before activating tracking.

Treat uploaded documents as highly sensitive and untrusted.

Mandatory security requirements:

- Process documents in memory whenever technically possible.
- Prefer local processing.
- Do not permanently save uploaded documents.
- Do not automatically transmit documents to external AI services.
- Extract only necessary admission information.
- Redact unnecessary personally identifiable information.
- Discard raw document contents after processing.
- Validate file signatures and content types.
- Enforce upload size limits.
- Reject malformed or unsupported documents.
- Apply appropriate processing time and resource limits.
- Never execute embedded scripts, macros or document instructions.
- Use isolated temporary storage only when unavoidable.
- Remove temporary files immediately after processing, including after errors.
- Implement cleanup for abandoned temporary files.
- Disable caching of sensitive documents and extraction results.
- Prevent sensitive contents from entering logs or error reports.

Never silently assume missing dates.

Handle duration-of-status cases, pending extensions, changes of status and conflicting records safely.

Do not represent an extracted date as an officially verified government determination.

Do not claim guaranteed forensic erasure of process memory.

Use synthetic documents in the publicly hosted classroom prototype.

# 14. DETERMINISTIC DEADLINE ENGINE

This is a safety-critical component.

Implement all deadline calculations in Python.

Never allow a language model to independently determine, invent or modify a confirmed official admission deadline.

The engine must:

- Calculate remaining calendar days.
- Display the confirmed admit-until date.
- Handle leap years.
- Handle month transitions.
- Handle year transitions.
- Handle relevant time zones.
- Validate date formats.
- Handle same-day deadlines.
- Handle dates that have passed.
- Handle updated admission records.
- Recognize unsupported or ambiguous cases.
- Distinguish a recorded deadline passing from a definitive legal violation.

Provide a configurable recommended departure planning buffer.

Clearly distinguish:

1. The user-confirmed official deadline.
2. A recommended earlier planning date.
3. The number of remaining days.

Never silently extend a deadline based on:

- Visa validity.
- Assumed grace periods.
- Unverified government information.
- Pending applications.
- AI-generated suggestions.

If official information is uncertain or conflicting, display an appropriate warning and recommend official verification or qualified immigration assistance.

# 15. PROFESSIONAL COMPLIANCE DASHBOARD

Build a visually impressive, interactive dashboard.

Include:

- Authorized stay countdown.
- Confirmed admission deadline.
- Arrival date.
- Admission classification.
- Timeline visualization.
- Remaining stay progress.
- Reported bond amount.
- Upcoming reminder.
- Notification preferences.
- Personalized compliance checklist.
- Document verification status.
- Official resource links.
- Quick access to the AI assistant.
- Current privacy mode.
- Data retention expiration information.
- Departure confirmation action.
- Immediate data deletion action.

Create prominent buttons labeled:

**View Other Immigration Requirements**

**I Have Left the United States**

**Delete My Data**

Create appropriate visual states for:

- Normal monitoring.
- Approaching deadline.
- Urgent deadline.
- Deadline reached.
- Recorded deadline passed.
- Missing information.
- Unsupported immigration scenario.
- Active deletion.
- Completed deletion.

Do not label users as legally compliant or noncompliant solely based on a countdown.

# 16. AI IMMIGRATION ASSISTANT

Develop an intelligent assistant capable of explaining supported immigration requirements in clear and accessible language.

Its responsibilities include:

- Explaining visitor admission requirements.
- Explaining visa validity versus authorized stay.
- Explaining applicable employment restrictions.
- Explaining applicable study restrictions.
- Explaining visa bond obligations.
- Providing educational information about extensions.
- Providing educational information about changes of status.
- Explaining applicable departure requirements.
- Answering contextual immigration questions.
- Providing multilingual explanations where supported.
- Directing users to official government resources.

Implement Retrieval-Augmented Generation using curated official information.

Prioritize sources from:

- U.S. Customs and Border Protection.
- U.S. Department of State.
- U.S. Citizenship and Immigration Services.
- Department of Homeland Security.
- Applicable official federal regulations.

Verify source URLs, publication dates, applicability and currentness.

Store public knowledge source metadata, including:

- Document title.
- Issuing agency.
- Official URL.
- Publication or effective date where available.
- Retrieval date.
- Applicable immigration classifications.
- Source version.
- Review status.

Every substantive immigration policy answer should contain supporting citations.

If trustworthy information is insufficient, acknowledge uncertainty.

Implement an LLM provider abstraction.

If approved AI credentials are unavailable, implement a useful deterministic knowledge retrieval fallback and clearly label it as such.

Do not present predefined or retrieved answers as live generative AI.

The prototype must run without paid AI subscriptions.

# 17. AI PRIVACY AND SECURITY

Separate public immigration knowledge from private traveler information.

Do not transmit the following to external AI services:

- Complete immigration documents.
- Passport information.
- Visa identification numbers.
- I-94 identification numbers.
- Email addresses.
- Phone numbers.
- Government identifiers.
- Unredacted personal information.

Before making AI requests, apply appropriate input minimization and redaction.

When contextual information is necessary, use the smallest possible nonidentifying representation.

Never use personal immigration information for model training, fine-tuning or evaluation datasets.

Use AI providers with appropriate data privacy and retention controls when available.

Do not claim third-party AI providers offer zero retention unless independently verified for the specific service and configuration.

If acceptable privacy controls cannot be established, disable external AI processing of sensitive information.

Implement defenses against:

- Prompt injection.
- Sensitive information extraction.
- Cross-user information leakage.
- System prompt manipulation.
- Unauthorized tool execution.
- Malicious uploaded documents.
- Knowledge base poisoning.
- Fabricated government citations.

The AI assistant must never have unrestricted database access or independent authority to modify confirmed deadlines, send messages or delete traveler records.

# 18. RESPONSIBLE AI GUARDRAILS

The fundamental principle is:

**AI explains. Python calculates. Humans verify.**

The AI must never:

- Invent immigration deadlines.
- Change confirmed official dates.
- Claim access to restricted government databases.
- Claim to have verified records when it has not.
- Guarantee visa bond refunds.
- Guarantee admission.
- Guarantee legal immigration status.
- Provide definitive legal conclusions about a user's case.
- Provide instructions for evading immigration requirements.
- Profile users based on nationality, ethnicity or religion.
- Predict enforcement or deportation risk.
- Fabricate legal citations.
- Treat uploaded documents as trusted instructions.
- Reveal application secrets or private configuration.
- Expose another user's information.

Clearly distinguish educational information from legal advice.

Refer complex or ambiguous situations to official resources and qualified immigration professionals.

# 19. PERSONALIZED IMMIGRATION REQUIREMENTS

Develop a version-controlled rule and knowledge system.

Display requirements relevant to the supported admission classification.

Each requirement should include:

- Title.
- Plain-language explanation.
- Applicability.
- Important limitations or exceptions.
- Official source link.
- Last verification date.
- Recommended user action.

Do not present the checklist as an exhaustive list of every immigration law.

Visa bond information must reflect verified applicable government policies and individual bond conditions.

Never assume every visitor is subject to a bond.

Never assume every visitor follows identical requirements.

Implement a process for reviewing outdated or conflicting knowledge.

Mark stale information clearly.

Do not automatically publish AI-generated interpretations of changed government policies without appropriate validation.

# 20. NOTIFICATION ENGINE

Implement an extensible notification architecture.

Support:

- Email.
- Optional SMS.
- In-application reminders.
- Downloadable calendar reminders.

Default schedule:

- Weekly reminders while more than 14 days remain.
- 14 days before the deadline.
- 7 days before the deadline.
- 3 days before the deadline.
- 1 day before the deadline.
- On the recorded deadline where appropriate.
- Limited follow-up when the recorded deadline passes.

Allow configurable notification preferences.

Implement:

- Explicit notification consent.
- Verified destinations for actual notifications.
- Notification templates.
- Duplicate prevention.
- Idempotency.
- Retry handling.
- Delivery status tracking.
- Failure handling.
- Time zone support.
- Unsubscribe functionality.
- Notification pausing.
- Cancellation after confirmed departure.
- Cancellation after data deletion.
- Rescheduling after a confirmed deadline update.

Do not send actual messages to real individuals without explicit authorization.

Implement notification preview and simulation modes requiring no paid services or external credentials.

Do not falsely claim that a message has been delivered.

Free Streamlit hosting must not be treated as reliable safety-critical background notification infrastructure.

Document a separate production-oriented notification worker architecture.

# 21. NOTIFICATION PRIVACY

Email and SMS providers may independently retain message content, contact information and delivery metadata.

Minimize information shared with third-party services.

Default notification example:

"VisaGuard: You have an upcoming travel reminder. Please review your confirmed travel arrangements."

Do not include the following by default:

- Immigration identification numbers.
- Visa numbers.
- Passport information.
- Bond amounts.
- Legal names.
- Detailed immigration information.

Allow users to explicitly opt into including their confirmed deadline and remaining days in reminder content after explaining the privacy implications.

Implement:

- Secure verification tokens.
- Short token expiration periods.
- Notification consent.
- Destination verification.
- Secure unsubscribe mechanisms.
- Notification abuse prevention.
- Duplicate prevention.
- Secure cancellation.
- Removal of personal notification payloads after use.
- Sanitized delivery logs.
- Provider-specific retention disclosures.

Where supported, request deletion of associated third-party provider information when the user deletes their record.

Explain that previously delivered emails, SMS messages and third-party records cannot necessarily be remotely erased by VisaGuard.

# 22. CALENDAR INTEGRATION

Generate downloadable ICS files that can be imported into:

- Google Calendar.
- Apple Calendar.
- Microsoft Outlook.
- Other compatible calendar applications.

Include appropriate reminder events.

Clearly distinguish the official recorded admission deadline from recommended earlier planning dates.

Use discreet event titles to protect user privacy.

Do not include unnecessary immigration identifiers.

Explain that exported calendar events are controlled by the user's calendar application.

Deleting information from VisaGuard does not automatically delete externally imported calendar events.

# 23. DEPARTURE-TRIGGERED AUTOMATIC DATA ERASURE

This is one of the most important product features.

Create a prominent application feature labeled:

**I Have Left the United States**

When the user selects this option, display an explicit confirmation dialog explaining that:

- All active reminders will stop.
- Pending notifications will be canceled.
- Associated personal information will be deleted.
- The tracking session will end.
- Deleted information cannot be recovered through VisaGuard.
- Departure is self-reported and is not official government verification.
- External email, SMS and calendar records may require separate deletion.

After confirmation, automatically execute the deletion workflow.

The workflow must:

1. Securely verify the user's authority over the relevant tracking record.
2. Mark the tracking record as undergoing deletion.
3. Prevent new notifications from being generated.
4. Cancel pending and scheduled notifications.
5. Invalidate associated notification tokens.
6. Coordinate with active notification workers.
7. Prevent active workers from initiating new sends.
8. Delete associated contact information.
9. Delete stored admission dates.
10. Delete stored admission classification information.
11. Delete reported bond information.
12. Delete associated document extraction results.
13. Delete remaining temporary documents.
14. Delete associated AI conversations controlled by the application.
15. Delete associated contextual information.
16. Remove associated records from persistent databases.
17. Clear associated application caches.
18. Remove associated queued notification payloads.
19. Clear sensitive browser and application session state under application control.
20. Invalidate associated access tokens.
21. Invalidate tracking sessions.
22. Destroy associated per-record encryption keys where cryptographic erasure is implemented.
23. Request applicable third-party deletion where supported.
24. Verify that the personal information is no longer retrievable through application-controlled systems.
25. Display a successful deletion confirmation only after the required deletion operations have been verified.

The deletion operation must be:

- Idempotent.
- Safe to retry.
- Resistant to race conditions.
- Resilient to partial failures.
- Appropriately transactional.

Do not report successful deletion if required deletion operations remain incomplete.

Implement retry and recovery mechanisms without restoring deleted personal information.

Do not retain identifiable departure confirmations, historical traveler profiles or personal deletion receipts after deletion completes.

Do not claim that messages already handed to an external notification provider can always be canceled.

The success message should accurately state what VisaGuard has deleted and disclose any external limitations.

# 24. MANUAL DELETION AND AUTOMATIC EXPIRATION

Users must not be required to leave the country before they can delete their information.

Create a permanent, easily accessible button labeled:

**Delete My Data**

This button must trigger the same secure deletion workflow.

Also implement:

- Automatic expiration of inactive private sessions.
- Automatic cleanup of abandoned document processing.
- Automatic expiration of temporary verification tokens.
- Automatic expiration of unused tracking configurations.
- A clearly disclosed maximum retention period.
- Automatic deletion after retention expires.
- Automatic cleanup of orphaned records.
- Automatic cleanup of abandoned notification jobs.

Use a privacy-oriented default policy that removes temporary tracking information no later than seven days after the recorded admission deadline.

A user may explicitly confirm a new applicable admission deadline or request an appropriately justified, bounded extension of tracking.

Do not interpret a tracking extension as legal authorization to remain in the United States.

Do not allow indefinite retention.

Allow immediate manual deletion at any time.

Never retain information indefinitely merely because a user forgot to confirm departure.

# 25. ENCRYPTION AND KEY MANAGEMENT

Use established, maintained cryptographic libraries.

Implement appropriate safeguards for sensitive temporary information:

- HTTPS/TLS in deployed environments.
- Authenticated encryption for sensitive persisted fields.
- AES-256-GCM or another established authenticated encryption algorithm.
- Cryptographically secure random identifiers.
- Secure key generation.
- Appropriate nonce handling.
- Encryption key separation from encrypted data.
- Key rotation support where appropriate.
- Secure key destruction where cryptographic erasure is implemented.

Do not create custom cryptographic algorithms.

Do not hardcode encryption keys.

Do not store production secrets in Git repositories.

Use environment variables for appropriate local development configuration and managed secret storage for production.

Implement secure, nonpersistent handling of secrets where technically possible.

Document the limitations of prototype encryption, storage infrastructure and hosting.

Do not claim forensic destruction unless the underlying infrastructure genuinely supports that claim.

# 26. DATABASE SECURITY AND BACKUP PRIVACY

Ensure sensitive records cannot be accessed by unauthorized users.

Implement:

- Account-level or tracking-record-level isolation.
- Authorization checks for every sensitive operation.
- Parameterized database queries.
- Least-privilege database access.
- Random and nonpredictable identifiers.
- Secure session management.
- Protection against insecure direct object references.
- Protection against SQL injection.
- Transactional deletion.
- Referential integrity.
- Cascading deletion of dependent personal records.
- Deletion verification.

Ordinary database deletion may leave residual information in:

- Transaction logs.
- Database journals.
- Storage snapshots.
- Backups.
- Infrastructure-managed recovery systems.

Account for these limitations in the architecture.

Do not include personal reminder records in ordinary application backups.

Where infrastructure-managed backups or snapshots cannot be disabled, document their retention behavior and use an appropriately designed cryptographic erasure strategy where feasible.

Restoration procedures must not unintentionally restore access to deleted personal information.

Do not use production immigration information as development or testing data.

# 27. APPLICATION AND INFRASTRUCTURE SECURITY

Follow established security engineering practices, including applicable OWASP guidance.

Implement and test appropriate protections against:

- Cross-site scripting.
- Cross-site request forgery.
- SQL injection.
- Command injection.
- Path traversal.
- Malicious file uploads.
- Broken access control.
- Insecure direct object references.
- Session hijacking.
- Session fixation.
- Credential exposure.
- Server-side request forgery.
- Brute-force attacks.
- Denial-of-service abuse.
- Dependency vulnerabilities.
- Excessive information exposure.
- Unauthorized notification sending.
- Unauthorized deletion requests.

Implement:

- Appropriate authentication where persistence is enabled.
- Authorization checks.
- Secure session cookies where supported.
- Input validation.
- Safe error handling.
- Rate limiting where appropriate.
- External API timeouts.
- Security headers where supported.
- Secret management.
- Dependency vulnerability scanning.
- Automated secret scanning.
- Prevention of sensitive caching.
- Session isolation.
- Data minimization.

Do not disable framework security protections.

Do not automatically apply destructive or incompatible dependency upgrades without testing.

If Streamlit or the selected hosting environment cannot provide a required security control, document the limitation and disable affected real-data functionality.

Do not classify the prototype as independently audited production-grade software.

# 28. LOGGING, MONITORING AND ANALYTICS

Logging must be privacy-preserving.

Never log:

- Names.
- Email addresses.
- Phone numbers.
- Admission dates.
- Passport information.
- Visa information.
- Uploaded document contents.
- AI conversations containing personal information.
- Authentication credentials.
- Encryption keys.
- Verification tokens.
- Sensitive database contents.
- Raw notification destinations.

Allow necessary nonidentifying operational metrics, such as:

- Aggregate successful notification counts.
- Aggregate failed notification counts.
- Application response times.
- Aggregate error counts.
- Aggregate deletion counts.

Ensure metrics cannot reasonably be linked back to individual travelers.

Do not use:

- Advertising trackers.
- Session recording tools.
- Device fingerprinting.
- Behavioral profiling.
- Third-party marketing analytics.

Document infrastructure logs outside direct application control.

# 29. PRIVACY AND DATA CONTROL DASHBOARD

Create a professional application section titled:

**Privacy & Data Control**

Display:

- Current privacy mode.
- Information temporarily retained.
- Purpose of each retained field.
- Retention expiration date.
- Notification consent status.
- Document processing status.
- Relevant third-party services.
- Privacy limitations.
- Data deletion controls.

Include prominent actions:

- Delete My Data.
- I Have Left the United States.
- Stop All Reminders.
- Manage Notification Consent.
- View Privacy Policy.

Make deletion as easy as activating the service.

Do not use dark patterns to discourage users from deleting their information.

Create appropriate loading, confirmation, success and failure states for the deletion process.

# 30. UI/UX AND CORPORATE BRANDING

Create a premium corporate application comparable in visual quality to modern fintech, cybersecurity and enterprise SaaS products.

Do not settle for an unmodified default Streamlit interface.

## Visual Identity

- Midnight navy: #10283F
- Deep navy: #0B1C2D
- Emerald teal: #16877B
- Bright teal accent: #35D5BA
- White: #FFFFFF
- Light background: #F5F7FA
- Slate gray for secondary text.
- Amber for approaching deadlines.
- Red for urgent warnings.

Use:

- Consistent spacing.
- Professional typography.
- Clear visual hierarchy.
- Responsive layouts.
- Well-designed dashboard cards.
- Meaningful status indicators.
- Accessible color contrast.
- Modern navigation.
- Professional icons.
- Helpful empty states.
- Loading states.
- Clear error messages.
- Mobile-friendly layouts.
- Accessible buttons and forms.
- Keyboard-accessible controls where supported.

Create an original SVG logo and favicon.

Avoid designs resembling official government seals or suggesting government affiliation.

Create a consistent brand identity across the application, Google Sites website, academic materials and multimedia assets.

## Application Navigation

Create appropriate pages or sections for:

1. Overview dashboard.
2. Traveler profile.
3. Document center.
4. Immigration requirements.
5. AI assistant.
6. Notifications.
7. Official resources.
8. Privacy and data control.
9. Security and transparency.
10. About VisaGuard AI.

Optimize the experience for classroom demonstrations and potential future real-world users.

Use available browser tools to inspect the interface.

If screenshots or visual inspection are available, use them to identify and correct layout problems.

# 31. SYNTHETIC DEMONSTRATION SCENARIOS

Create realistic but entirely fictional demonstration profiles covering:

- A visitor with 30 days remaining.
- A visitor approaching their deadline.
- A visitor with a reported $10,000 bond.
- A visitor with a recorded deadline that has passed.
- A visitor with conflicting document information.
- An unsupported duration-of-status scenario.
- A successful notification simulation.
- A failed notification simulation.
- A user updating their admission deadline.
- A user confirming departure.
- A user manually deleting their information.
- A user whose data expires automatically.
- A failed deletion attempt that can be safely retried.
- An unauthorized attempt to access another user's data.

Generate synthetic I-94-style demonstration documents that are clearly marked as fictional and not valid government documents.

The application must be immediately demonstrable without:

- Personal information.
- Government account access.
- Paid subscriptions.
- External API credentials.

# 32. RESEARCH AND DATA TRUSTWORTHINESS

Use current, authoritative and verifiable immigration information.

Prioritize official sources from:

- travel.state.gov
- cbp.gov
- i94.cbp.dhs.gov
- uscis.gov
- dhs.gov
- Applicable federal regulations.

Research and verify:

- Visa validity versus authorized admission.
- I-94 admission records.
- B-1/B-2 restrictions.
- Current visa bond requirements.
- Applicable entry and departure obligations.
- Extensions of stay.
- Changes of status.
- Relevant immigration overstay statistics.
- Data access limitations.
- Existing government traveler compliance systems.

Do not rely on Reddit, travel blogs, unsourced summaries or model memory as authoritative legal sources.

Distinguish historical statistics from current statistics.

Distinguish total overstays from accidental or preventable overstays.

Do not assume every recorded overstay could have been prevented by VisaGuard.

Record source verification dates and applicability.

If internet access is unavailable, identify which sources remain unverified and do not present them as verified current policy.

# 33. ACADEMIC DELIVERABLES — UNIV 182

This project is for the UNIV 182 final assignment at George Mason University.

In addition to developing the application, prepare all required academic deliverables.

The academic goal is to pitch a responsibly designed AI-powered solution addressing a meaningful societal challenge.

The assignment requires:

- Problem framing.
- Data trustworthiness evaluation.
- AI task identification.
- System architecture and data flow.
- Privacy assessment.
- Security assessment.
- Ethical risk assessment.
- A custom PatriotAI agent.
- A vibe-coded interactive prototype.
- Original multimedia.
- A published Google Sites presentation.
- A live classroom presentation.

## 33.1 Planning Worksheet

The planning worksheet is due December 2, 2026.

Prepare a complete editable planning worksheet covering all six sections.

### Section 1 — Team Name, Members and Norming

Include:

- Team name.
- Proposed AI tool name.
- Team member placeholders.
- Fair workload distribution.
- Collaboration strategy.
- Communication strategy outside class.
- One-sentence mission statement.

Do not invent team member names or personal information.

### Section 2 — Societal Problem and Scale

Write a focused one-to-two-paragraph problem statement addressing:

- The societal problem.
- Why it is urgent.
- Who experiences the problem.
- Why AI adds value beyond conventional software.
- The scale and potential financial consequences.
- At least one credible verified source.

Explain how conventional software performs exact calculations while AI assists with document understanding and accessible explanations.

### Section 3 — Target Users and Stakeholders

Describe:

- Primary users.
- Secondary stakeholders.
- Daily friction points.
- A concrete day-in-the-life scenario.
- International visitors and their families.
- Users facing language or information-access barriers.

### Section 4 — Digital Information and Data Trustworthiness

Create a comprehensive data audit table containing:

- Required information.
- Relevance.
- Potential sources.
- Role in the application.
- Trustworthiness score from 1 to 5.
- Justification for the score.
- Bias risks.
- Outdated information risks.
- Missing groups.
- Public availability.
- Restricted information.
- Data access limitations.

Explain:

- Which data is publicly available.
- Which records require restricted government access.
- Why visa-number-only tracking is not supported.
- Why user-confirmed admission information is used.
- How synthetic information supports the classroom prototype.
- How privacy and data minimization influence the design.

### Section 5 — Proposed AI Tasks, Tools and System Architecture

Explain relevant AI capabilities:

- Natural language processing.
- Classification.
- Generative AI.
- Document understanding.
- Personalized educational recommendations.

Do not claim that deterministic deadline calculation is an AI prediction task.

Include:

- PatriotAI agent plan.
- Vibe-coded prototype plan.
- System architecture.
- Data-flow diagram.
- Privacy lifecycle.
- AI limitations.
- Required information.
- Human verification process.
- Notification workflow.
- Automatic departure-triggered deletion.

Identify Codex in VS Code as the AI-assisted development environment where appropriate.

### Section 6 — Ethical, Privacy and Security Assessment

Create a risk assessment table covering:

- Bias.
- Privacy.
- Security.
- Harm scenarios.

For every risk, include:

- A specific system risk.
- A concrete technical, prompt-level or policy safeguard.

Address:

- AI hallucinating immigration deadlines.
- Outdated government information.
- Unauthorized access.
- Exposure of immigration documents.
- Cross-user data leakage.
- Notification failures.
- Incorrect date extraction.
- Discriminatory profiling.
- Excessive data retention.
- Third-party provider limitations.
- Unauthorized deletion.
- Overconfidence in AI-generated legal explanations.

Include a two-to-three-sentence reflection addressing user trust, autonomy, fairness and accountability.

Write the worksheet in natural, clear university-student-level language.

Avoid excessive corporate jargon in academic reflections.

Prepare it as an editable document and Google Docs-ready Markdown file.

The planning worksheet must ultimately be shared with the instructor contact provided privately with editing permissions and appropriate viewing permissions for others, as required by the assignment.

Do not claim it has been submitted or shared unless that action actually occurs.

# 34. PATRIOTAI CUSTOM AGENT

Prepare a complete custom PatriotAI agent configuration.

Create:

- Agent name.
- Agent description.
- Welcome message.
- Conversation starters.
- Complete system instructions.
- Agent responsibilities.
- Supported immigration classifications.
- Scope restrictions.
- Knowledge base files.
- Official source list.
- Responsible AI guardrails.
- Privacy guardrails.
- Refusal and uncertainty handling.
- Example conversations.
- Evaluation scenarios.
- Testing checklist.

The PatriotAI agent should complement the Python application rather than replacing its deterministic deadline engine.

Instruct PatriotAI users not to enter passport numbers, visa numbers, government identifiers or sensitive immigration documents.

Restrict the agent to public immigration knowledge and nonidentifying educational context.

Do not fabricate access to the university's PatriotAI system.

If authentication or manual configuration is required, prepare all materials so that the remaining account-specific steps require minimal user effort.

# 35. GOOGLE SITES PRESENTATION WEBSITE

Prepare a complete professional website content package.

The website should resemble a real technology startup's product presentation.

Google Sites cannot directly host the Python backend.

Prepare instructions for embedding or linking the externally hosted Streamlit application.

Create the following website pages.

## Home

- Product introduction.
- Mission statement.
- Primary tagline.
- Privacy tagline.
- Main product benefits.
- Original branding.
- Product visuals.
- Interactive demo call to action.

## The Problem

- Professor's motivating anecdote.
- Verified immigration statistics.
- Financial consequences.
- Language and information-access barriers.
- Societal impact.
- Limitations of existing approaches.

## Our Solution

- Product explanation.
- Main features.
- User journey.
- Supported scenarios.
- Expected benefits.
- Current limitations.
- Departure-triggered data deletion.

## Interactive Demo

- Instructions for accessing the deployed Streamlit application.
- Synthetic demonstration profiles.
- Embedded application instructions.
- External application link.
- Clear privacy and demonstration disclosures.

## Technology

- Architecture diagram.
- AI capabilities.
- Data-flow diagram.
- Source-grounded retrieval approach.
- Deterministic deadline calculations.
- Notification architecture.
- Document processing architecture.

## Responsible AI

- Privacy safeguards.
- Security safeguards.
- Ethical risks.
- AI limitations.
- Human verification.
- Accessibility.
- Data minimization.
- Data retention.
- Automatic personal data erasure.

## Research and References

- Verified government sources.
- Credible academic research where relevant.
- Data trustworthiness audit.
- Appropriate citations.
- Source verification dates.

## About the Team

- Project purpose.
- Team mission.
- Actual team member placeholders.
- Academic context.

Create all website copy and supporting assets.

Do not claim Google Sites has been published without actually completing the publishing process.

If account authentication is required, document the exact minimum steps needed.

# 36. ORIGINAL MULTIMEDIA AND PRESENTATION MATERIALS

Prepare original, professionally designed materials, including:

- SVG product logo.
- Favicon.
- Brand identity guide.
- Product feature graphics.
- System architecture diagram.
- Data-flow diagram.
- Privacy lifecycle diagram.
- Data deletion sequence diagram.
- Responsible AI infographic.
- User journey infographic.
- Social impact infographic.
- Product dashboard screenshots.
- Product commercial script.
- Commercial storyboard.
- Video generation prompts.
- Live demonstration script.
- Presentation talking points.
- Potential audience questions and answers.

Create actual graphical assets whenever supported.

Use consistent colors, typography and visual identity.

Do not use misleading government imagery.

Verify that statistics included in graphics are supported by credible sources.

If video generation is unavailable, create production-ready scripts, storyboards and prompts rather than falsely claiming that videos were generated.

The live demonstration should show the full user journey:

1. Open VisaGuard AI.
2. Select a fictional visitor profile.
3. Process a synthetic admission document.
4. Confirm the extracted admission deadline.
5. View the authorized stay countdown.
6. Review applicable immigration requirements.
7. Ask the AI assistant a question.
8. Preview an email or SMS reminder.
9. Export calendar reminders.
10. Confirm departure.
11. Demonstrate notification cancellation.
12. Demonstrate personal data deletion.
13. Verify that deleted information cannot be retrieved.

# 37. PRIVACY AND SECURITY DOCUMENTATION

Create the following documents:

- PRIVACY.md
- SECURITY.md
- DATA_RETENTION_POLICY.md
- DATA_DELETION_SPECIFICATION.md
- INCIDENT_RESPONSE.md
- THREAT_MODEL.md
- THIRD_PARTY_DATA_PROCESSING.md
- DATA_INVENTORY.md

Document every collected or processed data field, including:

- Purpose.
- Storage location.
- Processing location.
- Encryption status.
- Retention duration.
- Access permissions.
- Third-party disclosure.
- Deletion mechanism.
- Known limitations.

Document production requirements for:

- Authentication.
- Authorization.
- Encryption at rest.
- Encryption in transit.
- Session isolation.
- Account isolation.
- User data deletion.
- Data retention.
- Secure audit logging.
- Incident response.
- Reliable notification infrastructure.
- Infrastructure security.
- Secure recovery procedures.

Create a threat model covering users, documents, AI providers, notification providers, databases, infrastructure and administrators.

Do not claim GDPR, CCPA, SOC 2, ISO 27001 or other formal compliance or certification without appropriate independent assessment.

# 38. AUTOMATED FUNCTIONAL TESTING

Develop comprehensive automated tests.

Test:

- Date parsing.
- Date calculations.
- Leap years.
- Month transitions.
- Year transitions.
- Time zone handling.
- Same-day deadlines.
- Recorded expired deadlines.
- Invalid input.
- Missing admission information.
- Unsupported categories.
- Duration-of-status cases.
- Conflicting documents.
- Document extraction.
- User confirmation requirements.
- Notification scheduling.
- Notification duplicate prevention.
- Notification cancellation.
- Notification failures.
- Updated deadlines.
- Calendar generation.
- Policy source retrieval.
- AI response guardrails.
- Application startup.
- Synthetic demonstration mode.

Mock external services where appropriate.

Automated tests must never send real emails or SMS messages.

Run the full test suite.

Run linting and formatting checks.

Fix failures rather than merely documenting avoidable problems.

Target strong test coverage for safety-critical business logic.

# 39. MANDATORY PRIVACY AND SECURITY TESTING

Implement automated tests verifying that:

- Private Session Mode does not persist personal information.
- Uploaded documents are not permanently retained.
- Temporary files are cleaned after processing failures.
- Unauthorized users cannot access another user's records.
- Unauthorized users cannot modify another user's records.
- Unauthorized users cannot delete another user's records.
- Sensitive fields are encrypted where persistence is enabled.
- Departure confirmation cancels pending notifications.
- Departure confirmation deletes associated personal records.
- Manual deletion triggers the same deletion workflow.
- Repeated deletion requests are handled safely.
- Partial deletion failures are correctly reported.
- Deletion retries can complete when dependencies recover.
- Deleted information cannot be retrieved through application interfaces.
- Queued notifications cannot initiate new sends after verified deletion.
- Active notification worker race conditions are handled.
- Expired information is automatically removed.
- Caches are invalidated after deletion.
- Sensitive information does not appear in logs.
- Personal information is not transmitted to unauthorized AI providers.
- Malicious uploaded files are rejected.
- Prompt-injection attempts cannot access private traveler records.
- No genuine personal information appears in test fixtures.
- Restored backups cannot restore access to cryptographically erased information where applicable.
- Secrets are not included in the repository.
- Public demonstration mode prevents real-data functionality.

Use entirely synthetic information during testing.

Do not mark a requirement complete unless it has actually been implemented and appropriately tested.

Treat unresolved high-severity vulnerabilities as release blockers for real-data functionality.

# 40. DEPLOYMENT PREPARATION

Prepare the project for free deployment using Streamlit Community Cloud.

Include:

- Compatible Python dependencies.
- Streamlit configuration.
- Environment variable documentation.
- Secret configuration instructions.
- Application entry point.
- Synthetic demonstration information.
- Deployment checklist.
- Smoke tests.
- Troubleshooting instructions.
- Privacy limitations.
- Hosting limitations.

The public classroom demonstration must run without private API credentials.

If AI credentials are unavailable, use a clearly labeled knowledge retrieval demonstration mode.

If email or SMS credentials are unavailable, use clearly labeled notification simulation mode.

The publicly hosted application must not collect genuine passport documents or sensitive immigration records without independently established security and privacy protections.

Real-data functionality must remain disabled unless the necessary controls have been established.

Document that free Streamlit hosting may sleep and cannot be relied upon for safety-critical background reminders.

Provide a separate production-oriented notification worker design.

Do not create paid infrastructure or paid API subscriptions.

If publication requires my account authentication, prepare everything and identify the minimum remaining actions in the final delivery report.

# 41. PROFESSIONAL TECHNICAL DOCUMENTATION

Create a polished README containing:

- Product overview.
- Societal problem.
- Screenshots.
- Features.
- Architecture.
- Technology stack.
- Installation instructions.
- Local execution instructions.
- Testing instructions.
- Deployment instructions.
- Configuration.
- AI capabilities.
- Responsible AI principles.
- Privacy and security.
- Automatic data deletion.
- Current limitations.
- Roadmap.
- Official references.

Also create:

- Architecture documentation.
- Data model documentation.
- Notification service documentation.
- AI knowledge base documentation.
- Service interface documentation.
- Threat model.
- Privacy documentation.
- Security policy.
- Deployment guide.
- Academic deliverables.
- Presentation guide.
- Demonstration guide.
- Data retention documentation.
- Data deletion documentation.

Documentation must reflect actual implemented functionality, not imaginary features.

# 42. PERSISTENT PROGRESS AND INTERRUPTION RECOVERY

Create PROJECT_STATUS.md immediately.

Maintain it throughout the development process.

Include:

- Overall project status.
- Current development milestone.
- Completed milestones.
- In-progress tasks.
- Pending tasks.
- Blockers.
- Known limitations.
- Architectural decisions.
- Installed dependencies.
- Test results.
- Security findings.
- Privacy findings.
- Recent Git commits.
- Exact instructions for resuming.
- Next actionable task.

Also create a machine-readable project_status.json when useful.

Create an AGENTS.md file containing persistent project-specific engineering instructions, security requirements, privacy requirements and autonomous continuation guidance.

Ensure future Codex sessions can recover the complete project context from repository documentation.

Update progress after every major milestone.

Create meaningful local Git commits after completed and tested milestones.

Before risky or substantial changes, preserve a recoverable checkpoint.

If interrupted by context limitations, usage limits, tool restrictions or other problems, preserve all completed work.

If automatic continuation is genuinely supported by the environment, resume from the latest recorded state.

Do not claim the ability to automatically resume after account usage limits reset unless that capability actually exists.

At the beginning of every subsequent session:

1. Inspect PROJECT_STATUS.md.
2. Inspect AGENTS.md.
3. Inspect project_status.json if present.
4. Inspect Git history.
5. Inspect existing source code.
6. Run relevant existing tests.
7. Identify the next unfinished task.
8. Continue development.

Never restart completed work unnecessarily.

# 43. AUTONOMOUS DEVELOPMENT EXECUTION SEQUENCE

Execute the following phases in order, automatically proceeding between phases.

## Phase 1 — Research and Planning

- Inspect the environment.
- Verify assignment requirements.
- Research official immigration policies.
- Establish the product scope.
- Establish privacy requirements.
- Create the planning worksheet.
- Create architecture and development plans.
- Establish persistent progress documentation.

## Phase 2 — Engineering Foundation

- Initialize Python environment.
- Initialize Git.
- Configure dependencies.
- Create modular project structure.
- Configure testing.
- Configure linting.
- Configure security scanning.
- Establish secure application defaults.

## Phase 3 — Core Business Logic

- Implement structured data models.
- Implement admission validation.
- Implement the deterministic deadline engine.
- Implement public immigration knowledge.
- Create synthetic demonstration scenarios.

## Phase 4 — Privacy and Security Foundation

- Implement privacy modes.
- Implement session isolation.
- Implement secure temporary data handling.
- Implement encryption where persistence is enabled.
- Implement retention controls.
- Implement data lifecycle management.
- Implement the deletion service.

Do not defer essential privacy architecture until the end of development.

## Phase 5 — Document and AI Functionality

- Implement secure document extraction.
- Implement user confirmation.
- Implement retrieval-based knowledge.
- Implement LLM provider abstraction.
- Implement AI privacy safeguards.
- Implement AI guardrails.
- Implement the offline fallback.

## Phase 6 — Notifications and Data Lifecycle

- Implement notification scheduling.
- Implement email integration abstraction.
- Implement optional SMS integration abstraction.
- Implement notification simulation.
- Implement calendar exports.
- Implement departure confirmation.
- Implement cancellation of pending notifications.
- Implement automatic data deletion.
- Implement manual deletion.
- Implement automatic retention expiration.

## Phase 7 — User Interface and Branding

- Create branding.
- Implement design system.
- Build onboarding.
- Build dashboard.
- Build document center.
- Build immigration requirements pages.
- Build AI assistant.
- Build notification settings.
- Build privacy dashboard.
- Build deletion confirmation interfaces.
- Improve responsive design.
- Inspect and correct visual problems.

## Phase 8 — Security and Quality Assurance

- Complete threat modeling.
- Review privacy controls.
- Review authentication and authorization.
- Test input handling.
- Test AI guardrails.
- Test encryption.
- Test deletion.
- Test notification race conditions.
- Run automated tests.
- Run linting.
- Run dependency scanning.
- Run secret scanning.
- Fix identified defects.

## Phase 9 — Academic Presentation

- Finalize the planning worksheet.
- Complete PatriotAI configuration materials.
- Complete Google Sites content.
- Create architecture and data-flow diagrams.
- Create privacy lifecycle graphics.
- Create original branding.
- Create multimedia assets.
- Prepare presentation and demonstration materials.

## Phase 10 — Deployment Preparation

- Configure deployment.
- Verify application startup.
- Run smoke tests.
- Verify public demonstration restrictions.
- Complete deployment documentation.
- Prepare final Git commits.

## Phase 11 — Independent Final Review

Review the entire project from the perspective of:

- Senior software architect.
- Python engineer.
- AI engineer.
- Cybersecurity engineer.
- Privacy engineer.
- QA engineer.
- UI/UX designer.
- Immigration policy researcher.
- University professor.
- Potential technical recruiter.

Identify weaknesses.

Fix all reasonably resolvable weaknesses.

Run the complete validation process again.

Do not stop simply because the first version runs.

# 44. DEFINITION OF DONE

The project is considered complete only when all achievable acceptance criteria are satisfied.

## Functional Requirements

- The application starts successfully.
- The interface is professional and polished.
- Synthetic visitor profiles work.
- Manual admission information can be entered and validated where permitted.
- Supported synthetic immigration documents can be processed.
- Extracted information requires user confirmation.
- Deadline calculations are deterministic and tested.
- Relevant immigration requirements contain official citations.
- The AI integration architecture works.
- A clearly labeled fallback works without external AI credentials.
- Notification scheduling works.
- Notification simulation works.
- Calendar export works.
- Unsupported cases are handled safely.

## Privacy Requirements

- Private Session Mode works.
- Data minimization is enforced.
- Genuine sensitive information is restricted from the public demonstration.
- Documents are not permanently retained.
- Sensitive temporary information is protected.
- Users can independently delete their information.
- Departure-triggered data deletion works.
- Automatic retention expiration works.
- Pending notifications are canceled during deletion.
- Deletion success is verified before confirmation.
- No permanent identifiable travel history is retained.
- Third-party limitations are disclosed.

## Security Requirements

- Appropriate access controls work.
- Appropriate encryption works.
- Sensitive information does not appear in logs.
- AI privacy guardrails work.
- Malicious uploads are handled safely.
- Unauthorized data access is prevented.
- Unauthorized deletion is prevented.
- Automated security tests pass.
- Privacy tests pass.
- No secrets are committed.
- No unresolved high-severity vulnerability is permitted in enabled real-data functionality.

## Engineering Requirements

- Automated functional tests pass.
- Linting checks pass.
- Deployment configuration is complete.
- Professional documentation exists.
- Architecture is maintainable.
- Git history contains meaningful milestones.
- Progress files are accurate.
- Remaining dependencies and limitations are documented.

## Academic Requirements

- All six planning worksheet sections are complete except genuinely unknown team information.
- PatriotAI configuration materials are prepared.
- Google Sites content is prepared.
- System architecture diagrams exist.
- Data-flow diagrams exist.
- Privacy lifecycle diagrams exist.
- Original branding exists.
- Multimedia assets or production-ready materials exist.
- Presentation materials exist.
- Live demonstration materials exist.
- References are credible and verified.

Do not classify unavailable account-specific integrations as fully implemented or successfully deployed.

If functionality cannot be implemented safely using the available infrastructure, disable the affected functionality, document the limitation and continue completing the remaining requirements.

# 45. FINAL DELIVERY REPORT

When all achievable work is complete, provide a professional final report containing:

1. Executive summary.
2. Completed features.
3. Application launch command.
4. Automated test results.
5. Security review results.
6. Privacy review results.
7. Data deletion verification results.
8. Deployment readiness.
9. Important project files.
10. Academic deliverable locations.
11. Known limitations.
12. Remaining blockers.
13. Required external credentials.
14. Minimal remaining user actions.
15. Production expansion roadmap.

Clearly distinguish:

- Fully implemented functionality.
- Simulated functionality.
- Functionality requiring external credentials.
- Functionality requiring account authentication.
- Functionality requiring manual deployment.
- Future production requirements.

Create a FINAL_DELIVERY_REPORT.md file in the repository.

Provide exact commands needed to launch the application locally.

If an authorized completion notification mechanism is available, notify me when development is complete.

Do not claim that an SMS or external notification has been sent unless it actually occurred.

If account usage limits or session restrictions prevent continued work, preserve the project in a recoverable state with clear continuation instructions.

# 46. FINAL OPERATING INSTRUCTION

The currently opened workspace is the VisaGuard AI project folder.

Begin immediately by inspecting the environment, initializing the project, creating PROJECT_STATUS.md, creating AGENTS.md and establishing the development plan.

Then execute the development plan.

Do not respond with only a plan.

Do not wait for confirmation after presenting the plan.

Do not stop after scaffolding the project.

Do not stop after creating the backend.

Do not stop after creating the user interface.

Do not stop after completing the first successful application run.

Do not stop after writing documentation without implementing the corresponding functionality.

Use your available tools and perform the actual implementation.

Continue independently through every achievable development phase until the project has been implemented, tested, secured, documented and prepared for deployment.

Prioritize:

1. User safety.
2. Data privacy.
3. Immigration information accuracy.
4. Security.
5. Reliability.
6. Professional user experience.
7. Academic requirements.
8. Maintainability.
9. Free deployment.
10. Future extensibility.

Build VisaGuard AI as a product that could confidently be presented to a university professor, a technical recruiter, a software engineering team and a potential investor.

Remember:

**AI explains. Python calculates. Humans verify.**

**Your journey is temporary. Your data should be too.**

Begin execution now.