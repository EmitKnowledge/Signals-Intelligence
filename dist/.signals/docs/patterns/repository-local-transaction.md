# Repository-scoped local transaction

**Classification:** CANONICAL (approved pattern 26).

Put one aggregate's local atomic invariant behind one repository method. Use one explicit connection/transaction and Dapper for every statement/bulk operation, pass the transaction to every Dapper call, commit only after all succeed, and rollback/rethrow without masking the original failure. Declare all SQL locally inside that method. Add database constraints/atomic predicates for concurrency-sensitive invariants.

Keep external APIs, mail, queues, and other databases outside the local transaction. For cross-boundary guarantees, apply the [reliability design gate](../architecture/reliability-design-gate.md) and use only the approved intent, idempotency, compensation, or reconciliation contract.

Do not assume a process or multiple repository calls create a unit of work, commit the parent before children, omit transaction propagation, or use static semaphores as the database guarantee.

Apply [`signals-data-access`](../../../.agents/skills/signals-data-access/SKILL.md) and inspect [canonical examples](../references/canonical-examples.md).
