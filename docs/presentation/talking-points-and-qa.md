# Presentation Talking Points and Questions

## Seven Minute Presentation Plan

| Time | Topic | Key point | Visual |
| --- | --- | --- | --- |
| 0:00–0:45 | Problem | Multiple dates and unfamiliar systems can create confusion; the professor's story is anecdotal | Social impact graphic |
| 0:45–1:20 | Evidence | Use the historical figure with its year, population and limits; no prevented-case claim | Research and References page |
| 1:20–2:00 | Design | AI explains; Python calculates; people confirm | Responsible AI graphic |
| 2:00–4:45 | Demonstration | Show confirmation, countdown, cited retrieval, simulated reminders and calendar | Live app |
| 4:45–5:30 | Privacy | End the journey with cancellation and verified deletion | Deletion sequence and app |
| 5:30–6:15 | Engineering | Describe tested boundaries and name actual validation results from the final report | Architecture graphic |
| 6:15–7:00 | Limits and next work | Public demo is synthetic-only; account deployment and production controls are separate | Roadmap and Q&A |

Use the final report for actual test counts and security findings. Do not quote a projected coverage, reliability rate or legal-compliance claim.

## Likely Questions

**Why use AI when a calendar already exists?**  
A calendar is useful after a person identifies the right date. AI-assisted explanations can help make unfamiliar terminology more understandable, and document understanding can surface candidate fields for review. Exact date arithmetic remains conventional code. The credential-free prototype demonstrates retrieval rather than live generation.

**Is VisaGuard an immigration lawyer or government service?**  
No. It provides educational guidance and planning tools. It does not verify official records, determine legal status, guarantee admission or guarantee a bond refund.

**How do you know which date to use?**  
The design asks the person to confirm the latest applicable official admission or authorization record. It does not use visa expiration as an automatic substitute. Conflicts and unsupported scenarios block tracking.

**Can you retrieve a person's record using a visa number?**  
No. The app does not collect that identifier or access restricted government databases. It links the person to official retrieval resources.

**What happens if an extension is pending?**  
The app does not infer a new date or decide the legal effect of a pending application. That situation requires individual official or qualified review.

**Does every visitor need a bond?**  
No. Applicability and individual conditions must be checked against current official instructions. The app does not collect nationality to decide applicability or promise a refund.

**Does the professor's story prove the app will save $10,000?**  
No. The story is unverified motivation. We have not measured financial savings or prevented violations and do not claim that the historical overstay count is accidental or preventable.

**What data reaches an AI provider?**  
The app contains a real Gemini SDK adapter that transmits only selected public repository facts, never raw questions or private records. Free-tier and audience eligibility flags remain unset, so the demo uses a labeled public-source fallback. Read-only connectivity is verified; live generation is not. PatriotAI remains a separately configured university agent.

**What does Delete My Data actually mean?**  
It means the application authorizes the request, blocks new notifications, cancels pending work, removes controlled records and keys, clears session state, and verifies that application retrieval fails. It does not promise forensic memory erasure or deletion from a user's calendar or previously used third-party provider.

**Could a worker send a message while deletion is happening?**  
The prototype tests coordination between sending and deletion. The final report describes its exact concurrency boundary. A production multi-process worker needs durable coordination and provider-aware cancellation; a message already handed to a provider may not be retractable.

**Are reminder messages really delivered?**  
The default run simulates a reserved email. Resend is implemented, but actual delivery needs an authorized sender/inbox and explicit cost approval. A private single-email test needs no database; continuous reminders require validated encrypted persistence and a worker. SMS is unavailable. No real message was sent. Accepted does not mean delivered.

**Does Temporary Reminder Mode survive closing the app?**  
The public classroom runtime is an in-memory demonstration with ephemeral encryption keys. It clears state after 20 minutes of inactivity or process loss. It does not provide durable cross-session reminders. Its maximum retention is also bounded by the earlier of seven calendar days after the recorded deadline at local midnight or 180 days after original consent.

**What happens when free hosting sleeps?**  
Background work may stop. Free hosting is useful for a demonstration, not a dependable safety-critical notification service. Calendar exports are available, and production requires a separately operated worker.

**Is it secure or legally compliant?**  
The project implements and tests concrete controls and reports limits. Those tests are not an independent security audit or GDPR, CCPA, SOC 2 or ISO certification. Real-data deployment is disabled pending the required production controls.

**How do you address bias and accessibility?**  
The app avoids protected-characteristic profiling, uses fictional data and exposes evidence and uncertainty. It still needs broader usability research, reviewed translations and accessibility testing with the intended users.

**What is the next responsible milestone?**  
Run a supervised usability study with synthetic scenarios, improve source review and accessibility, and validate the production identity, retention, worker and provider design before considering real records.

**Why is SMS unavailable?**
This release focuses on email and calendar reliability. The disabled option collects no phone and cannot submit messages, even through direct backend calls. Existing metadata/adapters are retained for future offline development; no provider workaround is being pursued.

**What remains external?**
Owner billing/terms confirmation for Gemini; Resend sender/inbox authorization; deployed data/key lifecycle and worker checks; and permission/authentication for publication. No configured credential alone proves generation or delivery.
