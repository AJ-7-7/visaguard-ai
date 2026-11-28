# Security policy — Phase 3

The public admission experience remains synthetic. Optional real provider adapters are implemented but restricted by explicit configuration, destination authorization and cost gates. Do not treat this classroom prototype as a safety-critical immigration service.

## Enforced boundaries

- Validated Pydantic domain models; deterministic Python date arithmetic; no AI write path to deadlines.
- Strict hash-gated, small, local synthetic PDF parsing; no raw PDF persistence or transmission.
- Bounded local public retrieval; Gemini receives only allowlisted repository facts, never raw prompts or private records. Schema validation, trusted citation IDs, timeout/rate controls and fallback.
- Email consent and OTP challenges; ten-minute expiry, five attempts, one request/minute and five requests/record. Changing or stopping an address cannot reset the request limit. SMS is release-locked across UI, service, direct adapters and diagnostics.
- Cryptographic management capabilities with constant-time hash comparison; no passwords, enumerable user directory or token-bearing URL.
- Per-record AES-256-GCM keys and record-ID authenticated encryption; separate PostgreSQL data/key stores for live contacts. No live contacts in SQLite.
- PostgreSQL session advisory locks serialize updates, dispatch and deletion. An attempt is committed before the provider request; interrupted sends remain unknown without blind retry.
- Server-owned RLS tables with public/Supabase client roles revoked during explicit migration. Capability checks enforce application access; worker access is trusted maintenance.
- Live send and spending flags plus exact destination allowlisting; never infer authorization from credentials.
- UI contains no diagnostics, database URLs or raw provider exceptions. Read-only developer probes emit aggregate states only.
- Automated network prohibition, mocked providers, authorization/race/retention tests, lint security rules, pinned dependencies and offline secret scanning.

## Deployment limits

No deployed PostgreSQL system, provider delivery route, signed webhook receiver, remote workflow or public cloud application has been tested here. SQL transport doubles verify ordering/contracts, not actual PostgreSQL lock semantics. The operator must test multiple workers, role permissions, restoration, lock timeouts and failure recovery before enabling contacts.

The separate key store requires a reviewed backup and deletion policy. Standard managed database snapshots/WAL can preserve deleted keys; do not claim cryptographic erasure while restorable keys remain. Production should use an independently managed key lifecycle appropriate to its threat model. Server compromise can expose current keys and outbound messages. Do not serve the prototype behind a transaction-mode database pool.

There is no unsigned delivery callback endpoint. Resend status reads use its authenticated API. All live SMS requests are disabled, including status reads. SMS adapters remain in network-blocked future tests only. Unknown sends are not automatically resent. Free infrastructure offers no exact delivery timing or uptime guarantee.

No guarantee of forensic erasure, universal deliverability, privacy-law compliance or prevention benefit is claimed. Review the [data lifecycle](DATA_DELETION_SPECIFICATION.md) and [provider runbook](docs/deployment/providers-and-worker.md). Report security issues privately to the project owner without including genuine travel records, secrets or management codes.

## Phase 3 internal review

Automated tests cover manipulated SMS state/direct calls, legacy phone cleanup with active email, authorization, session isolation, deletion races/failure recovery, retention, unknown submissions, public-only AI and safe diagnostics. Provider/configuration secrets are not exposed by UI or reports. The local developer email tool requires an interactive hidden destination and explicit send/cost flags; public users cannot invoke it through the interface. Database checks are read-only and do not certify role least privilege or backup erasure. Exact results and remaining deployed checks are in [validation](docs/security/validation.md).
