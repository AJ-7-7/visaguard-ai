# Phase 3 architecture

VisaGuard remains a Python modular monolith, with a Streamlit UI and a separately executable reminder worker. The validated Phase 1 domain, PDF, calendar, synthetic-vault and lifecycle modules remain covered by regression tests; Phase 3 preserves provider boundaries and the service while release-locking SMS and centering email/calendar.

```mermaid
flowchart LR
  UI[Five-section Streamlit UI] --> Session[PrivateSession]
  Session --> Date[Validated admission / Python dates]
  UI --> Local[Local public topic retrieval]
  Local --> AI[Gemini: public facts only]
  Local --> Fallback[Cited local fallback]
  UI --> Service[NotificationService / capabilities]
  Worker[Independent worker] --> Service
  Service --> Demo[Encrypted ephemeral demo store]
  Service --> Data[PostgreSQL encrypted aggregate]
  Data --> Keys[Independent record-key database]
  Service --> Email[Resend / consent + verification + send gates]
  Service --> Disabled[SMS disabled / remove legacy phone and jobs]
  UI --> LocalDate[Recorded deadline questions / Python only]
```

`models.py`, `deadlines.py` and `documents.py` keep the original authority boundary: a human confirms an explicit supported synthetic admission, then Python calculates. D/S, conflicts, pending cases and unsupported classes block tracking. `calendar.py` exports generic events. `ui/components.py` provides consistent card grids and setup progress. Five stable page codes decouple navigation from translated labels.

`ai.py` supplies an official Google GenAI SDK implementation over `knowledge.py`. It never receives a private session/store object. The only outbound generation content is selected repository-owned public facts, a locale code and length preference. `config.py` reads environment/file configuration without modifying the user's `.env` or printing values. `diagnostics.py` is exposed only through a local developer CLI.

`scheduling.py` implements immutable schedule preferences and deterministic local-to-UTC planning. `notifications.py` handles independent channels, hashed OTPs, management capabilities, state updates and dispatch. `providers.py` owns Resend REST and disabled future SMS contracts, explicit send/cost/recipient gates and network-free simulators. `phone.py` uses maintained global numbering and country metadata; it never infers nationality.

`durable.py` exposes the same locked-record operations for memory and PostgreSQL. The persistent aggregate contains encrypted contacts, date, preferences, challenges, jobs and outcomes. Outside ciphertext are only an opaque ID and management-capability digest. Per-record AES keys reside in an independently controlled database. AES-GCM binds ciphertext to the record ID.

The application caches a service handle and encrypted demo vault, not plaintext per-user profiles or answers. Every UI-originated reminder operation requires the record's capability. The worker alone uses trusted maintenance enumeration. Current private data lives in an isolated `PrivateSession`; persistent reminders may survive private-session expiry only through explicit setup and saved return access.

A PostgreSQL session advisory lock spans attempt commits, network dispatch and deletion. Attempts persist before sending; uncertain outcomes do not automatically retry. Separate key revocation commits before ciphertext deletion. This implementation requires direct/session-pooled PostgreSQL, not transaction pooling. Actual deployed database concurrency, key backups and role policy remain unverified because no database credentials are available. See [runbook](../deployment/providers-and-worker.md).

Fourteen JSON locales cover shared interface labels. Non-English resources remain drafts; approved English notification templates provide the safety fallback. Template placeholders are checked against the English source. Dates never pass through an AI translation step.

`assistant_routing.py` answers recorded-stay questions locally before public-topic generation. `developer_test.py` supports an explicitly authorized, ephemeral email-only test with no database; it is unavailable in the consumer UI. `SMS_RELEASE_AVAILABLE=false` prevents environment or UI state from enabling SMS. Legacy phone data is removed while email survives. See the [notification diagram](../../assets/graphics/notification-architecture.svg).
