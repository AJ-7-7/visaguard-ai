# Threat model — Phase 2

Protect confirmed dates, reminder contacts, private return access, deletion authority and provider credentials. Boundaries separate browser/private session, local PDF parser, public corpus, Gemini, encrypted notification aggregates, independent key store, worker, Resend/Vonage and hosting infrastructure.

| Threat | Implemented control | Residual/deployment limit |
| --- | --- | --- |
| Guess another visitor's record or cancel it | 256-bit capability, constant-time digest comparison on owner operations; private return code | Anyone holding the code has its authority; no recovery through unverified contacts |
| Malicious PDF | Type/size/signature/hash gate, reviewed small samples, local parsing | Genuine PDF/OCR support requires isolated parsing/fuzzing; not enabled |
| Prompt injection or private-context exfiltration | No raw query sent; outbound request rebuilt from trusted public corpus; no tools/private store/date-write access | Generated factual/language errors remain possible; schema/regex is not semantic proof |
| Fabricated citation or stale law | Official host allowlist, trusted source IDs, dated source review and stale fallback | Maintainer changes need review; partial source-access limits remain visible |
| Unauthorized provider cost or spam | Explicit cost/send flags, exact authorized destination hashes, per-channel consent/OTP | Provider dashboard trial/registration rules also apply; public-scale abuse controls not certified |
| OTP guessing/replay | Salted digest, ten-minute expiry, five attempts, single use, bounded requests | No universal phone ownership guarantee; verification proves code access only |
| Duplicate after timeout/restart | Commit send marker before request; unknown outcomes never blindly resent; stable Resend key | At-most-once attempt handling can miss reminders; carrier/provider duplicates are outside control |
| Send races deletion | Same RLock or PostgreSQL session advisory lock across dispatch/deletion | Accepted messages cannot be recalled; actual deployed multiworker behavior remains untested |
| Partial deletion | Key-first revocation, row absence checks, explicit failure and retry | If both stores are unavailable, cancellation/erasure cannot be guaranteed until retry |
| Restored backup exposes deleted data | Independent per-record keys, no keys in ciphertext DB | Historical key backups/WAL/snapshots defeat revocation; deployment must solve this |
| Forged delivery callback | No unsigned callback endpoint; Resend reads authenticated | Signed Vonage receipt service not configured; no delivered claim without evidence |
| Host compromise | Minimal data, no sensitive logs, hidden secrets, bounded queries/timeouts | Server operators can access current keys; independent production audit required |
| XSS or clipped/misleading UI | Escaped HTML, native controls, CORS/XSRF, responsive and keyboard tests | No complete assistive-technology audit or host security-header review |
| Secret/supply-chain exposure | Git ignore, pinned dependencies, scans, read-only CI permissions | Scans have false negatives; review updates and deployment provenance |

This release supports an educational demo and prepared restricted live integrations. It does not establish legal correctness, universal deliverability, production security or compliance. Actual database roles/locks, key restoration, signed receipts, provider routes and infrastructure operations need deployment-specific verification.
