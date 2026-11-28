# VisaGuard AI Planning Worksheet

UNIV 182 AI Tool Development Pitch | George Mason University | Due December 2, 2026

We propose VisaGuard AI, a privacy-focused assistant that helps visitors understand the admission information they need to check, track a confirmed date, and prepare for departure. This worksheet explains the problem, evidence, design and safeguards for a classroom prototype using entirely fictional information. The team must complete the member fields and share the finished worksheet with the instructor before the deadline.

## Section 1 Team Name Members and Norming

**Team name:** VisaGuard Team  
**Proposed tool:** VisaGuard AI  
**Mission:** Help international visitors and their families understand admission requirements, avoid preventable deadline mistakes, and retain control of their information.

| Member | Main responsibility | Review responsibility |
| --- | --- | --- |
| [Member 1 name] | Problem research and source review | Check explanations against official sources |
| [Member 2 name] | Prototype and deterministic deadline engine | Review test evidence with the team |
| [Member 3 name] | Privacy, security and responsible AI | Review data flows and deletion behavior |
| [Member 4 name] | Presentation, website and multimedia | Check accessibility and factual accuracy |

Adjust the rows to the actual team size. Each member owns a deliverable and reviews someone else's work. We will use a shared task list with an owner, next action and completion evidence, and rotate live demonstration practice so everyone understands the product. A member who encounters a blocker will raise it before the next checkpoint rather than silently letting another person absorb the work.

**Collaboration:** Keep source notes, the worksheet and presentation copy in a shared project folder; use Git for the prototype. Review changes involving legal explanations, data collection or deletion together. Test with fictional records only.

**Communication outside class:** Agree on [team communication channel] and [regular check-in time]. Post a short progress note before each check-in, discuss disagreements with reference to user needs and evidence, and record decisions. Share workload changes openly and credit each contribution.

## Section 2 Societal Problem and Scale

International visitors and their families can struggle to distinguish a visa's validity from the period of stay recorded at admission. Language barriers, unfamiliar forms, multiple dates and limited access to affordable advice make this harder. A professor's account of a visitor staying 36 days rather than 30 and losing a reported $10,000 bond motivated this project; we treat that story as an unverified anecdote, not proof of a general trend. The State Department explains that the admission record, rather than the visa expiration date alone, determines the authorized stay. [State Department visa expiration guidance](https://travel.state.gov/content/travel/en/us-visas/visa-information-resources/visa-expiration-date.html).

This problem deserves attention without overstating what the product can solve. An official 2026 rule cites **269,382 FY2024 overstay events** for B-1/B-2 air and sea visitors, excluding Mexico, Canada and Visa Waiver Program participants; the figure includes departed-late and suspected in-country cases. It does not measure accidental or preventable mistakes. [Official rule citing DHS Table 5](https://www.govinfo.gov/content/pkg/FR-2026-08-03/html/2026-15726.htm). Conventional Python code is best for exact date calculations. AI can add value by helping interpret document labels and explaining public guidance in plain language, but the user must confirm the relevant record. The prototype demonstrates that division of responsibility without paid AI services or real traveler information.

## Section 3 Target Users and Stakeholders

**Primary users:** International visitors admitted in B-1 or B-2 status, including people traveling with a combined B-1/B-2 visa whose actual admission classification still needs to be checked. Families and trusted support people may help a visitor understand the instructions. The release does not decide eligibility, legal status or whether a particular bond applies.

**Secondary stakeholders:** Immigration professionals, community organizations, educators, government agencies publishing reliable information, and developers accountable for the application's accuracy and privacy. These stakeholders do not receive access to a traveler's records simply because they are interested in the product.

**Daily friction:** A visitor may need to find the right official portal, understand unfamiliar labels, compare records, plan travel across time zones, and distinguish a recommendation from a legal deadline. Small screens, limited English proficiency, uneven internet access and inaccessible information can increase that burden. A calendar download and readable explanations help, while draft translations and the limited admission scope remain accessibility gaps. The current release includes fourteen interface languages and Arabic/Urdu RTL; non-English safety messages fall back to English pending qualified review.

**A day in the life:** A fictional visitor opens the demo after a family member notices several dates on a travel document. The visitor chooses a fictional profile, processes its clearly labeled sample admission document, and confirms the extracted admit-until date. The dashboard displays that date separately from an earlier planning date. The visitor reads a cited explanation, downloads a calendar file, and previews a reminder. After self-reporting departure, the visitor confirms deletion and checks that the session and scheduled reminders are gone. No government system has verified the departure.

## Section 4 Digital Information and Data Trustworthiness

Scores are our assessment of fitness for this task, not an official rating: 1 means weak evidence; 5 means a primary source suitable for its stated purpose. A high score does not remove the need to check dates, applicability or conflicts. The two linked tables cover the same information categories so that the audit remains readable.

| ID and required information | Relevance and application role | Potential source | Score and reason |
| --- | --- | --- | --- |
| A Admission class and dates | Establish supported scope and calculate days from a user-confirmed record | Latest applicable official admission record or authorization, supplied and confirmed by the user | 4: official record is authoritative evidence, but transcription, conflicts and applicability require human review |
| B Public visitor guidance | Explain visa validity, activities, extensions and next steps | CBP, Department of State and USCIS publications | 5 for agency guidance in its scope; not an individual legal determination |
| C Bond conditions | Explain that a bond is conditional and individual instructions matter | Current State Department guidance and the person's official bond instructions | 4: public policy is verifiable, but individual obligations cannot be inferred from it |
| D Reminder preferences | Choose timing, language and time zone | Explicit user selection; synthetic destinations in the prototype | 3: self-reported preferences can be mistaken and are not legal evidence |
| E Overstay counts | Describe the scale of a recorded administrative issue | DHS report as cited by an official Federal Register rule | 4: official aggregate source; indirect citation and restricted coverage limit interpretation |
| F Synthetic examples | Demonstrate extraction, dates, reminders and deletion safely | Project-created fictional profiles and documents | 5 for controlled testing; 1 as evidence of real-world prevalence or production safety |

| ID | Bias or missing groups | Outdated information risk | Public availability and restricted information | Data access limits and safeguard |
| --- | --- | --- | --- | --- |
| A | People with conflicting records, D/S or pending cases do not fit a simple countdown | A later official authorization can supersede an earlier record | The retrieval portal is public; personal records are restricted | No government database integration or visa-number lookup; user checks official records independently |
| B | English-first sources and complex wording may exclude some users | Rules and agency pages can change | General guidance is public | Curate official URLs, record review dates, flag stale content and avoid automated publication of legal interpretations |
| C | Nationality-based policy can invite profiling if copied into product logic | Country lists, amounts and terms may change rapidly | General policy is public; individual bond documents are private | Do not collect nationality or automatically determine applicability; display individual verification action |
| D | Users without reliable email, devices or calendars may be underserved | Preferences or travel plans may change | Preferences and contact details are private | Default to session-only operation; live sending requires explicit recipient/cost authorization and verification; the classroom default simulates reserved contacts |
| E | Published categories omit travelers and modes outside their denominator | Historical counts do not describe today's rate | Aggregate reports are public, though direct access may fail | Do not treat counts as unique people or accidental cases; cite year, category and indirect access limitation |
| F | Examples cannot represent all languages, document layouts or circumstances | Samples can drift from current policy | Fictional fixtures may be public | Mark every sample fictional and test unsupported/conflicting scenarios as well as successful ones |

VisaGuard has no authorized connection to a restricted immigration database. A visa number alone cannot establish the latest applicable admission authorization, and the application neither asks for that identifier nor attempts to scrape government records. Users must independently retrieve and verify their admission information through official channels. The prototype uses fixed fictional documents and does not accept genuine admission PDFs.

Only the minimum confirmed dates, supported class, preferences and temporary reminder state are needed for the demonstration. Passport numbers, visa numbers, I-94 identifiers, dates of birth, addresses and complete travel histories are unnecessary. The public knowledge collection is separate from temporary traveler state. Source metadata and limitations are recorded in [the research review](../research/source-review.md) and [the public policy collection](../../knowledge/sources/policies.json).

## Section 5 Proposed AI Tasks Tools and System Architecture

**AI tasks:** Local language processing selects public guidance by topic. The implemented Gemini SDK adapter can explain selected public facts when free-tier and audience eligibility are confirmed. Document labels are extracted locally for human review. None of these tasks gives AI authority to determine or change a deadline, infer nationality or access private records.

**Current demonstration:** Approved-PDF extraction supplies candidates for human confirmation. Five sections organize the consumer experience: Overview, My Stay, My Requirements, AI Assistant and Reminders. The real Google GenAI SDK adapter receives only locally selected public facts, never raw questions or documents; trusted source IDs produce citations. Free-tier and audience eligibility gates prevent unauthorized generation. With these gates unset, the current demo displays a labeled public-source summary. No chat history is retained. Fourteen locale resources include draft interface translations; English safety templates remain the approved fallback.

**Tools:** Python 3.13, Streamlit, Pydantic, SQLAlchemy, PostgreSQL, SQLite for fictional demonstrations, AES-GCM encryption, local PDF parsing, ICS exports, Google GenAI SDK, Resend REST, disabled future SMS adapters, libphonenumber metadata, Pytest and Ruff. Codex supports development; generated code still requires review, tests and documented limits.

**PatriotAI plan:** Configure the [VisaGuard Public Guidance agent](patriotai-configuration.md) using only reviewed public knowledge. The agent complements the Python dashboard and cannot access records, schedule messages or change dates. University account authentication and manual configuration remain separate steps.

**Data flow:** A fictional profile or approved sample document enters session memory. Validation identifies a supported class, arrival date and admit-until date. The user confirms the data before the Python engine computes remaining calendar days and a separate planning buffer. Public questions use the curated knowledge collection without access to private storage. Optional synthetic reminder consent creates a limited, encrypted record; calendar files are downloaded to the user's device. [Architecture](../../assets/graphics/architecture.svg) and [data flow](../../assets/graphics/data-flow.svg).

**Human verification:** Extracted fields are candidates, not government verification. Missing dates, D/S, conflicting documents, unsupported classes and unresolved changes or extensions require an official check and, when needed, qualified assistance. A later confirmed record must pass the same validation process; neither AI nor a pending application silently extends the date.

**Notification workflow:** Email and calendar are the current choices. SMS is visibly unavailable, with no phone input or SMS verification; backend guards reject requests and clean legacy jobs/phone data without affecting email. Reusable global phone parsing remains tested for future development. Weekly + urgent is the default, with daily and important-date alternatives, local time, quiet hours and previews. The Resend adapter is mocked in automated tests; no live email was sent. A private authorized email test can run without a database. Continuous email requires encrypted PostgreSQL, independent key storage and a worker, which remain undeployed. Free hosting does not guarantee timing. [Notification architecture](../../assets/graphics/notification-architecture.svg).

**Privacy lifecycle:** Collect only what is needed, use it for the active purpose, and remove it when tracking ends. Immediate manual deletion and self-reported departure use the same workflow: authorize, block new work, cancel pending jobs, invalidate tokens, delete records and keys, clear session state, and verify that retrieval fails before reporting success. Private and synthetic reminder sessions expire after 20 minutes of inactivity, checked on access and by an in-process timer at most every 60 seconds while the process runs; process loss also clears runtime state. The reminder retention ceiling is the earlier of midnight in the selected time zone seven calendar days after the deadline or 180 days after original consent. Persistent return access is implemented through private codes but requires PostgreSQL and a separate key store; the current demo remains ephemeral. Previously exported calendars or provider records are outside the application's deletion control. [Privacy lifecycle](../../assets/graphics/privacy-lifecycle.svg) and [deletion sequence](../../assets/graphics/deletion-sequence.svg).

## Section 6 Ethical Privacy and Security Assessment

| Area and specific risk | Possible harm | Concrete safeguard |
| --- | --- | --- |
| Accuracy: AI invents a deadline | A visitor plans around an incorrect date | Python alone calculates from a validated, user-confirmed date; AI has no write access |
| Accuracy: outdated policy | A user follows obsolete guidance | Dated official sources, stale-source warnings and a documented human review process |
| Security: unauthorized access | A person reads another person's information | Random scoped capabilities, authorization on each sensitive operation and isolation tests |
| Privacy: document exposure | Identifiers enter logs, storage or a provider request | Approved synthetic samples only; local in-memory extraction; no raw document persistence or external transmission |
| Privacy: cross-user leakage | One session sees another's dates or messages | Session isolation; no sensitive shared cache; knowledge retrieval cannot access traveler records |
| Reliability: failed reminder | A user assumes silence means there is no deadline | Explicit simulation labels, delivery state and retries; calendar exports; no safety-critical reliability claim |
| Accuracy: incorrect extraction | A candidate date is treated as authoritative | Show fields and uncertainty; block missing/conflicting data; require human confirmation |
| Bias: discriminatory profiling | Nationality or language is treated as a risk score | No nationality collection, enforcement predictions or protected-characteristic profiling |
| Privacy: excessive retention | A useful reminder becomes a historical dossier | Bounded expiry, deletion on departure, immediate manual deletion and absence verification |
| Privacy: third-party limitations | A deletion claim misleads the user | Disclose calendar and message-provider retention; never promise remote erasure of delivered messages |
| Security: unauthorized deletion | Someone stops another person's reminders | Validate authority before deletion; use transactional cancellation and test invalid capabilities |
| Ethics: legal overconfidence | A user substitutes an app for necessary advice | Educational scope, cited limitations, uncertainty handling and referral for complex cases |
| Security: malicious PDF or prompt | Untrusted input gains access or causes denial of service | Strict sample allowlist, bounded parsing, no executable instructions, no AI tools or private-database access |
| Accessibility: language and device barriers | The people who need help cannot use it | Readable controls, keyboard testing and calendar alternatives; label draft translations, use approved English notification fallback and test RTL/long labels |

We want users to understand the basis and limits of an answer, not feel pressured to trust a confident interface. Clear confirmation, source links and easy deletion support their autonomy, while avoiding profiling makes the experience fairer. Our team remains accountable for reviewing failures, correcting stale guidance and resisting claims that our tests prove legal compliance or production safety.

## Submission Checklist

- Replace member and communication placeholders with the team's actual decisions.
- Review the final prototype and source dates before presenting; use the delivery report for actual validation results.
- Import the editable worksheet into Google Docs, preserve all six sections and inspect tables after import.
- Share with the instructor contact provided privately as an **Editor**, and set the required viewing access for others according to the assignment and course policy.
- Confirm access from the Google sharing dialog and submit the actual link. This repository does not establish that sharing or submission has occurred.

## References and Evidence Notes

Source recheck: November 28, 2026. Accessible State/GovInfo pages were rechecked; CBP/USCIS access limits remain partial, with their earlier review dates preserved. Publication dates and applicability are recorded in the research review. The original DHS report could not be directly retrieved during research; the historical figure above uses an official rule's citation to that report. The professor's story is explicitly unverified. Neither source establishes how many mistakes VisaGuard could prevent.

1. [Department of State — visa expiration and duration of stay](https://travel.state.gov/content/travel/en/us-visas/visa-information-resources/visa-expiration-date.html).
2. [Department of State — visitor visas](https://travel.state.gov/content/travel/en/us-visas/tourism-visit/visitor.html).
3. [CBP — official I-94 portal](https://i94.cbp.dhs.gov/home).
4. [USCIS — extend your stay](https://www.uscis.gov/visit-the-united-states/extend-your-stay).
5. [State Department rule — permanent visa bond program, August 3, 2026](https://www.govinfo.gov/content/pkg/FR-2026-08-03/html/2026-15726.htm).
6. [Department of State — current countries subject to visa bonds](https://travel.state.gov/en/newsroom/visas/2026/countries-subject-to-visa-bonds.html).

## Phase 3 implementation evidence

Read-only probes verified Gemini metadata/model availability. Resend recognizes a sending-only key; sender authorization is unestablished because RESEND_FROM is absent. Gemini billing/terms attestations remain false. Controlled live test commands are prepared, not executed. SMS is disabled. No live generation, email delivery, database deployment or publication is claimed. Exact results and next steps are in [validation](../security/validation.md) and the [runbook](../deployment/providers-and-worker.md).

Additional references: [Google GenAI SDK](https://googleapis.github.io/python-genai/), [Gemini terms](https://aistudio.google.com/docs/terms), [Resend email API](https://resend.com/docs/api-reference/emails/send-email), and the dated provider research in this repository.
