# Narrow update command

**Classification:** CANONICAL (approved pattern 27).

Use a narrow Core command for a named update/transition. Derive actor/tenant from a trusted source and implement the complete precondition chain as named rule specifications: valid input, target existence, caller access/ownership, editable current state, and every relationship/conflict/limit/business rule. Run dependent rules in that order (or use a scoped existence/access rule when disclosure is forbidden), load the aggregate once where the approved design permits, allow-list mutable fields, recompute server-owned state, and persist one local invariant atomically. Return explicit not-found/forbidden/conflict/validation faults.

For local/remote changes, declare the system of record, ordering, idempotency, compensation, and reconciliation before implementation.

Do not replace an entity from a public DTO, leave validation empty, perform independent local writes as if atomic, dereference missing state, or use remote-first mutation with no recovery path.

Consult [feature placement](../architecture/feature-placement.md) and apply [`signals-implement-feature`](../../../.agents/skills/signals-implement-feature/SKILL.md).
