# Notification architecture — Phase 3

The provider-independent NotificationService retains future channel support, but this release enables only email and calendar in the consumer journey. SMS_RELEASE_AVAILABLE=false and SMS_ENABLED=false guard the UI, service, provider factory, direct adapters, status requests and diagnostics. Changing UI/environment state cannot activate SMS. Future SMS tests explicitly patch the release constant inside network-blocked tests only.

```mermaid
flowchart LR
  Person[Confirmed synthetic stay] --> Consent[Email consent and OTP]
  Consent --> Service[Scoped notification service]
  Service --> Calendar[User-controlled ICS export]
  Service --> Store[Encrypted temporary record]
  Store --> Worker[Due jobs / active consent / verified email]
  Worker --> Gate[Explicit inbox and cost authorization]
  Gate --> Resend[Resend email]
  Worker --> Cleanup[Remove legacy SMS and phone data]
  Deletion[Authorized departure / delete / expiry] --> Lock[Same record lock as sends]
  Lock --> Cancel[Cancel all jobs and challenges]
  Cancel --> Keys[Revoke independent record key]
  Keys --> Erase[Delete ciphertext and verify absence]
```

Each channel has encrypted destination, consent, proof and jobs. SMS cleanup removes only disabled-channel state and its verification limits; email survives, including when a record is paused. Changing email invalidates prior verification/jobs, while request limits survive stop/change to prevent reset abuse.

OTPs are random salted/hashed values, single-use, ten minutes and five guesses. Requests are one/minute, five per record/channel. Live codes reach only explicitly allowlisted inboxes and are never returned by the service. Simulation uses reserved destinations and labeled codes.

Python implements weekly + urgent (default), daily and important-date schedules, quiet hours, DST handling, previews and deduplication. Optional detailed date/days are independent consent choices. Notification language uses reviewed English fallback when a translation is unreviewed.

Workers verify state, expiry, consent, proof and authorization, persist intent before network I/O, and hold the same lock used by deletion. Unknown outcomes never automatically resend; definite throttling retries at most three times. Provider identity is bound to jobs, so a configuration change cannot reinterpret another provider's ID or replay its attempt. Resend acceptance and delivery events remain separate.

The memory repository is synthetic-only. Persistent contacts require PostgreSQL data and independent key stores; the worker and app use session advisory locks. SQL doubles verify contract/order, not deployed concurrency. Read-only connection checks expose only connection/TLS/schema/RLS states, not rows. Key backups and restoration need deployment evidence.

Private management codes authorize returning users without account passwords. Stop, pause, change email and deletion require scoped access. No unsigned webhook, bearer URL or tracking pixel is exposed. Previously accepted mail and exported calendars cannot be recalled. See the [runbook](../deployment/providers-and-worker.md).
