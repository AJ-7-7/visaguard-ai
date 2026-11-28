# Retention policy — Phase 3

| State | Maximum active lifetime | Cleanup |
| --- | --- | --- |
| Private session | 20 minutes inactive | Timer every ≤60 seconds while running, interaction check, manual/departure reset |
| Demo reminder state | Private-session lifetime or earlier reminder expiry | RAM key revocation and verified row deletion; process loss removes keys |
| Consented persistent reminder | Earlier of local midnight deadline + 7 calendar days or creation + 180 days | Independently running worker; owner can delete sooner |
| Verification challenge | 10 minutes; ≤5 attempts | Consume on success; purge on expiry/replacement/record deletion |
| Return capability | Record lifetime | Hash removed with record; no account history or recovery directory |
| Public knowledge | Versioned evidence | Review status and 30-day staleness controls; contains no traveler records |
| Provider records, exports, host residuals | External policy | Not erased by application deletion; separate operator/user/provider action |

Changing a deadline or schedule does not reset creation time. Unsupported/expired records cannot start tracking. Daily plans are bounded to 180 days; no historical reminder is generated on activation. Quiet-hour/DST shifts remain deterministic. Workers skip expired or old jobs and do not send a backlog.

Persistent reminders deliberately survive the end of a browser session only after setup; the private stay and return capability are cleared from that browser's application session. Return requires the saved code. Demo reminders remain ephemeral and are not durable delivery.

The persistent worker must actually be deployed for timely retention cleanup. GitHub Actions scheduling can be delayed or disabled and is not guaranteed. Expired records are denied on access even before cleanup. No user-facing claim of physical removal is made until deletion succeeds. Cryptographic erasure depends on irreversible record-key revocation and a key store that cannot restore historical deleted keys. Validate backups, WAL, replicas and disaster recovery before live contacts.

## Disabled SMS and developer tests

No new phone data is collected. Reading, updating, refreshing or maintaining a reminder removes legacy SMS destination/challenge/jobs and request-limit state, even while paused, without removing email. Unaccessed persistent records require the worker for eventual cleanup. Local authorized email tests retain proof/contact data only in process memory, for a ten-minute verification window, then clear it on exit. No database is used. Email request counters survive address changes until whole-record deletion/expiry.
