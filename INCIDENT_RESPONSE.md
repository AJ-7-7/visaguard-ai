# Incident response playbook

For suspected unintended disclosure, incorrect policy output, unexpected sending or deletion failure:

1. Stop the affected demo process or unpublish the hosted instance using the owning account. Disable any future provider worker through its control plane; never paste credentials into a ticket.
2. Preserve only nonidentifying evidence: build/version, failing synthetic scenario, aggregate error type and approximate time. Do not copy documents, destinations, prompts, capabilities or key material into logs or reports.
3. Establish scope: was the deployment synthetic-only, did any real data enter despite the warning, were there external transfers, and which host/provider controls apply? Do not assume no impact from lack of application logs.
4. Revoke any affected provider credentials through the account owner and contain access. Do not restore a data snapshot merely to investigate if it would re-enable deleted information.
5. Correct the defect with a synthetic reproducer. Test access boundaries, retention and deletion; rerun dependency/secret checks and have a second qualified reviewer assess production risks when applicable.
6. Notify affected people and authorities only through the responsible owner after actual scope and applicable obligations are established. Do not invent a legal notification deadline or promise remote deletion outside your control.
7. Record a nonidentifying root-cause report, remediation evidence and a prevention action. Reopen service only when the relevant gate passes. Update source review dates for a policy incident.

If deletion partially fails, the application attempts independent key revocation and reports incomplete cleanup. Successful revocation blocks decryption and sending while physical removal is retried. If both stores are unavailable, do not claim cancellation or erasure; disable the worker through its owning control plane and retry cleanup. Never re-create a removed key or restore historical key backups to resume tracking. This prototype has no external operational alerting integration.
