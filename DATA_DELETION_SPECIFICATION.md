# Deletion specification — Phase 3

Manual deletion and confirmed self-reported departure delete the entire private session and associated reminder record. Stopping a single channel deletes its contact, challenge and jobs. Stopping all reminders deletes the reminder record while preserving the current private stay. Expiry maintenance uses the same store revocation/removal primitives.

## Authorized aggregate deletion

1. Authenticate the record's private capability before mutating anything. The browser never supplies a trusted-maintenance flag.
2. Acquire the record's lock: in-process RLock in the demo; PostgreSQL session advisory lock for persistence. Hold it across state changes, provider dispatch and deletion.
3. Mark deleting and remove both channels, verification challenges and jobs. If the first write fails, still attempt key revocation and physical cleanup.
4. Revoke the record's AES key. For PostgreSQL this is a committed deletion in the separate key database before removing ciphertext.
5. Remove the encrypted aggregate and capability hash. Verify that neither the key nor record remains. Failed removal preserves retry authority where possible, with no decryptable record after successful key revocation.
6. Clear the owning private session, current answer, extraction result, input widgets and code displays. Show one success message only after verification.

If both key revocation and storage writes are unavailable, deletion cannot be guaranteed and the UI must report failure, not an erasure or cancellation guarantee. Retry after restoring access. No log contains the failed request's private values.

## Worker races and restarts

Workers use the same per-record lock, check expiry, state, channel consent and verification, and persist `sending` before network I/O. They keep the lock until the result is stored. Deletion may wait for a bounded in-flight request. Once deletion has succeeded, later dispatch cannot read the key or aggregate. A provider may already have accepted a message before the deletion lock is acquired; it cannot necessarily be recalled.

An interrupted send is marked unknown on restart and not automatically retried. Resend's stable idempotency key adds provider-side protection within its documented window; SMS requests are disabled. Definite rejection retries are bounded. Deadline updates increment the schedule generation and replace future jobs without resetting retention.

## Verification and limits

Tests cover invalid capabilities, OTP replay, expiry, independent channels, concurrent send/delete, failed state writes, failed row removal, key-first revocation and denied access after removal. SQL transport doubles cover PostgreSQL query contracts; no deployed database test has occurred.

Erasure here means application-controlled records and access are removed. It does not mean forensic destruction of memory/disk, deletion from provider logs, disappearance of delivered messages, or removal of user calendar/download copies. Never restore historical keys with ciphertext backups. The independent key service's backup/WAL/replica policy must support revocation; an active-table deletion alone cannot establish that.

## Phase 3 cleanup

The shared lifecycle applies to manual deletion, confirmed departure and expiry. It removes email, legacy phone/SMS jobs, OTP/request counters, management authorization, admission data, preferences and private session context. Disabled SMS is also removed on authorized reads/updates/status refresh and worker maintenance, without disturbing email. Paused records receive cleanup. Failures retain recoverable state and never display verified success. Provider handoffs, delivered email and calendars remain external. Live database backup/replica erasure remains a deployment prerequisite, not a test-double result.
