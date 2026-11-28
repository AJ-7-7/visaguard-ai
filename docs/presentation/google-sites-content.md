# VisaGuard AI Google Sites Content Package

This is a historical Phase 3 draft for eight Google Sites pages, not a published site or current deployment specification. Do not publish it unchanged: its sample/PDF onboarding, provider status and simulated email descriptions refer to the separate legacy classroom flow.

Version 0.5.1 uses `cloud_app.py` for publication, blank manually entered fictional dates, a working countdown, relevant cited requirements, optional approved public Gemini and calendar previews. Local Gemini generation and one explicitly authorized private email verification/reminder were verified. Public email controls are absent, SMS is disabled, and scheduled delivery/database/worker infrastructure and actual hosting remain pending. Use [the current report](../../FINAL_DELIVERY_REPORT.md), [deployment guide](../deployment/streamlit-cloud.md) and `assets/screenshots/phase5` when updating the public presentation. Historical copy follows for reference.

## Home

**Page title:** VisaGuard AI  
**Hero headline:** Know your stay. Protect your future.  
**Hero text:** Understand the date you need to verify. See a clear planning timeline. Keep control of your information. VisaGuard AI is a classroom prototype for a more understandable, privacy-focused visitor experience.

**Primary button:** Explore the interactive demo — link to the published Streamlit app after deployment.  
**Secondary button:** See how it works — link to Our Solution.

**Hero visual:** Actual dashboard screenshot with the caption “Fictional visitor scenario. No government verification.” Place the original logo above the headline; do not use government seals or stock passport imagery containing real identifiers.

### Clarity at each step

**A date you confirm:** Suggested document fields are reviewed by a person before Python calculates the countdown.  
**Guidance you can check:** Educational explanations link to official public sources and show review limitations.  
**Information you control:** Session-first operation, optional simulated reminders and a clear deletion workflow make the data lifecycle visible.

**Mission:** Empower international visitors and their families to understand immigration requirements, prevent avoidable mistakes and protect financial security through accessible, trustworthy assistance.

**Privacy statement:** Your journey is temporary. Your data should be too.

**Persistent footer:** UNIV 182 project, George Mason University. Independent educational prototype; no government affiliation. Uses fictional information. Not legal advice or a guarantee of admission, status or bond refund.

## The Problem

**Headline:** One journey can come with several confusing dates.

A visa, an admission record and a travel reservation can answer different questions. Visitors may face unfamiliar terminology, limited English proficiency, fragmented information and the stress of planning a family visit. A reminder helps only when it is tied to the correct information and the visitor understands its limits.

**Our starting point:** A professor described a visitor who reportedly stayed 36 days instead of 30 and lost a $10,000 bond. We have not independently verified that story. It motivated the question behind this project: could clearer explanations and a confirmed-date tracker reduce some preventable mistakes?

**Historical scale:** An official 2026 rule cites 269,382 FY2024 overstay events for B-1/B-2 air and sea visitors, excluding Canada, Mexico and Visa Waiver Program participants. This includes departed-late and suspected in-country cases. It is not a count of accidental mistakes or a prediction of how many cases our product could prevent. [Official rule citing DHS](https://www.govinfo.gov/content/pkg/FR-2026-08-03/html/2026-15726.htm). The underlying DHS report was not directly accessible during this review.

**Financial stakes:** Some visitors face individual bond obligations. A timer cannot establish that those obligations have been met or promise a refund. Current conditions must be checked against official instructions. [State Department bond guidance](https://travel.state.gov/en/newsroom/visas/2026/countries-subject-to-visa-bonds.html).

**Existing tools matter:** CBP already offers official record retrieval and some traveler-compliance functions. VisaGuard is designed to help users understand and organize information, while directing them to those official services. It does not replace government records, offer visa-number tracking or promise access to a restricted system. [CBP I-94 service](https://i94.cbp.dhs.gov/).

**Visual:** `social-impact.svg`, captioned “Expected benefits are design goals; effectiveness has not been measured.”

## Our Solution

**Headline:** AI explains. Python calculates. Humans verify.

VisaGuard AI separates tasks according to what each component can safely do. A document processor identifies candidate fields from approved fictional PDFs. A person confirms the relevant information. Python computes calendar days and an earlier planning date. Public-knowledge retrieval explains supported topics with citations.

### The visitor journey

1. Choose a fictional profile or enter supported fictional admission information.
2. Process an approved sample document and inspect the proposed fields.
3. Confirm the class, arrival date and admit-until date.
4. Review the countdown, planning buffer and cited requirements.
5. Preview reminders or download a discreet calendar file.
6. Confirm departure or choose Delete My Data; inspect the verified outcome.

**Visual:** `user-journey.svg`.

### Focused scope

The initial release supports a simple B-1/B-2 visitor demonstration with a confirmed admission date. Actual admission class must be checked separately from a combined visa label. Duration-of-status cases, unsupported classes, conflicting records and unresolved changes or extensions are blocked for individual verification.

### Control when the purpose ends

“I Have Left the United States” is a self-report that ends application tracking. After explicit confirmation, pending reminders are canceled and application-controlled data is removed. Success appears only after verification. The button does not report departure to the government, establish bond satisfaction or erase previously imported calendars.

### What this release demonstrates

The classroom app uses fictional admissions and five simple sections. Gemini and Resend adapters are implemented with strict gates. Gemini metadata authenticates; Resend recognizes a sending-only key, but RESEND_FROM is missing. Live generation and email delivery remain untested. SMS is temporarily unavailable at UI and backend. Database/key-store/worker deployment is unconfigured. Benefits are design goals, not measured prevention findings.

## Interactive Demo

**Headline:** Try a fictional journey from arrival to deletion.

The demonstration runs without paid services, private API credentials or government account access. Do not enter genuine immigration documents, names, contact details or government identifiers.

**Demo link field:** [Paste the actual deployed Streamlit URL here after verifying it.] Until deployment, use the local launch command in the repository README and present the running app directly. Do not publish this placeholder as a working link.

**Start with these scenarios:**

- A fictional visitor with 30 days remaining.
- An approaching or passed recorded deadline.
- A visitor reporting a fictional $10,000 bond.
- Conflicting records and an unsupported D/S example.
- Email consent/verification and disabled SMS; calendar export; uncertain live sends are never blindly retried.
- Departure, manual deletion and automatic expiration.

**Suggested five-minute tour:** Load the fictional visitor, process its sample PDF, confirm the candidate date, view the countdown, ask why visa validity differs from authorized stay, preview a reminder, download the calendar and complete deletion. See the full [live demonstration script](live-demo-script.md) for verification steps.

**Embedding instructions:** In Google Sites, choose the available Embed option and enter the actual deployed HTTPS Streamlit URL. If embedding is blocked or difficult to use on mobile, keep a prominent button that opens the application in a new tab. Google Sites cannot execute this Python backend itself. Test the embed and button while signed out and on a narrow screen before presenting.

**Reliability disclosure:** Free hosting can sleep. This app is not a dependable background reminder service. Calendar exports remain under the calendar application's control after download.

## Technology

**Headline:** A small architecture with clear responsibilities.

**Visual:** `architecture.svg`.

Streamlit provides the interface. Pydantic validates supported structured input. The deterministic Python engine computes the countdown from a confirmed date and selected time zone. Local PDF extraction handles approved synthetic samples. The public knowledge collection contains source URLs, review dates, applicability and uncertainty notes.

**Retrieval and AI:** Local retrieval selects public facts; the official Gemini SDK explains them when free-tier/audience eligibility is confirmed. Raw questions, documents and traveler records never reach Gemini. Structured responses use trusted source IDs; errors and stale sources return a labeled local summary. The model cannot change recorded dates. No live generation was tested.

**Visual:** `data-flow.svg`.

**Reminders:** Choose email and calendar. SMS Notifications — Temporarily unavailable is disabled, and no phone is collected. Email consent and verification are independent of phone data. Weekly + urgent, daily and important-date schedules include local time/DST and previews. Pause, resume, change email, stop, export and delete are available. The public demo simulates a reserved inbox. Authorized local email testing requires no database; continuous live email requires validated PostgreSQL/key infrastructure and a worker.

**Deletion:** The service coordinates authorization, cancellation and cleanup, then checks that the record is no longer retrievable. Deleting a row alone is not a guarantee of forensic erasure; keys, queues, caches, backups and provider systems require separate consideration.

**Engineering evidence:** Link the repository's actual final delivery report and test results after validation. Do not invent a coverage percentage, security certification or uptime claim.

## Responsible AI

**Headline:** Useful assistance starts with clear limits.

**Visual:** `responsible-ai.svg`.

The assistant explains reviewed public information. It cannot decide legal status, invent an admission deadline, guarantee a bond refund or claim government verification. A person confirms extracted fields, and uncertain cases are directed to official resources or qualified assistance.

**Privacy by default:** The classroom release accepts fictional information only. It does not request passport numbers, visa numbers, I-94 identifiers, dates of birth, nationality or complete travel histories. Public knowledge remains separate from temporary traveler state.

**Control over retention:** Private Session Mode avoids persistent personal records. Private and synthetic reminder state expire after 20 minutes of inactivity or process loss. The running process checks inactivity at most every 60 seconds and again on access. The reminder ceiling is the earlier of seven calendar days after the deadline at local midnight or 180 days from original consent. Immediate deletion and departure use the same verified workflow. Previously delivered messages and calendar exports may remain outside application control.

**Visual:** `privacy-lifecycle.svg`.

**Security boundaries:** Untrusted documents do not become instructions. Uploaded demo files must match approved samples. Authorization checks protect record operations, and sensitive retained demo fields are encrypted. Production use would additionally require independent review, trustworthy authentication, isolated infrastructure and a managed retention and recovery design.

**Fairness and access:** VisaGuard does not score people by nationality, ethnicity or religion. Calling-region selection formats a number and does not imply citizenship. Fourteen interface languages include draft translations; Arabic/Urdu support RTL and English safety templates remain the approved fallback. Longer guidance remains English. Qualified language and user review are still needed.

**Accountability:** Source changes and failures should lead to corrections, not silent reinterpretation. Review the [planning worksheet risk assessment](../academic/planning-worksheet.md) and actual security and privacy documentation before presenting the project as more than a classroom prototype.

## Research and References

**Headline:** Evidence visitors can inspect.

We prioritize public government sources and record actual access. State/GovInfo pages were rechecked November 28, 2026; publication/effective dates remain separate. CBP/USCIS pages still had extraction/access failures, so their partial status and earlier review dates remain. See the source review for exact limitations.

| Source | Why it matters | Review limitation |
| --- | --- | --- |
| [State Department visa expiration guidance](https://travel.state.gov/content/travel/en/us-visas/visa-information-resources/visa-expiration-date.html) | Distinguishes visa validity from duration of stay | General guidance, not individual verification |
| [State Department visitor visas](https://travel.state.gov/content/travel/en/us-visas/tourism-visit/visitor.html) | Visitor purposes and activity restrictions | Non-exhaustive; individual situations vary |
| [CBP I-94 FAQ](https://i94.cbp.dhs.gov/help) | Official record retrieval and tool scope | JavaScript shell; official indexed text reviewed |
| [USCIS I-539 instructions](https://www.uscis.gov/sites/default/files/document/forms/i-539instr.pdf) | Extension and change-of-status process | Direct access blocked; indexed edition requires rechecking |
| [State Department bond guidance](https://travel.state.gov/en/newsroom/visas/2026/countries-subject-to-visa-bonds.html) | Current public bond policy | Country lists and individual conditions can change |
| [Official final rule](https://www.govinfo.gov/content/pkg/FR-2026-08-03/html/2026-15726.htm) | Current rule and historical scale context | DHS statistic is an official secondary citation |

The professor's story is an unverified anecdote. Historical counts do not establish how many cases were accidental or could be prevented. We do not fabricate evidence for effectiveness. The full [source review](../research/source-review.md) and [data audit](../academic/planning-worksheet.md) document scope, bias and access limits.

## About the Team

**Headline:** A student project about clarity, privacy and responsibility.

VisaGuard AI is a UNIV 182 AI Tool Development Pitch project at George Mason University. Our mission is to help visitors and their families understand what to check while keeping control of their information.

**Team:** [Actual member names and approved roles.] Do not publish invented names or unapproved personal biographies.

The prototype was built with AI-assisted development in Codex and reviewed through conventional software tests and source checks. AI assistance does not transfer responsibility away from the team. We are responsible for explaining limitations, correcting mistakes and representing the product honestly.

**Closing invitation:** Explore the fictional demo, inspect the public sources, and tell the team which parts of the experience are unclear. Use the course's approved feedback channel; do not submit private immigration details.

## Phase 3 presentation update

Show the five-section navigation and equal-height cards using phase3/desktop.png, phase3/reminders.png, phase3/mobile-reminders.png, phase3/assistant-answer.png and phase3/deletion-verified.png in assets/screenshots. Present SMS as unavailable. Label actual AI/fallback mode and simulated email truthfully. Refer to the final report for current provider evidence.
