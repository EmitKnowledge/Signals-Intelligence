# Domain-named removal lifecycle

**Classification:** CANONICAL (approved pattern 9).

Model removal as the domain transition—deactivate, archive, cancel, revoke, or hard-delete. Validate existence, ownership, current state, dependents, repeat behavior, audit/retention obligations, and credential/cache effects. Keep all local dependent changes atomic.

Prefer reversible state when retention/recovery requires it. Use hard deletion only for an explicit legal/domain lifecycle and defined foreign-key/dependent behavior. Under current Signals, expose the command as POST.

Do not use a generic client-supplied entity delete, silent null/absence success by accident, delete-then-renumber outside one transaction, or HTTP DELETE expecting the body to run.

Apply [`signals-business-process`](../../../.agents/skills/signals-business-process/SKILL.md) and inspect [canonical examples](../references/canonical-examples.md).
