# Create adapter plus aggregate command

**Classification:** CANONICAL (approved pattern 8).

Use a POST Web adapter for public DTO sanitation, validation, mapping, and trusted actor derivation. Use a reusable secured Core create command for invariants, server-owned fields, expected faults, and orchestration. Put all local writes required for one aggregate behind one atomic repository operation.

When work is deferred, publish only identifiers plus operation/version data and rehydrate in `Work`. If enqueue loss, duplicate effects, or ambiguity is unacceptable, apply the [reliability design gate](../architecture/reliability-design-gate.md) and implement only an approved protocol.

Do not use count-plus-one identifiers, accept entity-shaped public writes, perform independent invariant-bearing inserts, or report success after unchecked remote effects.

Consult [feature placement](../architecture/feature-placement.md) and apply [`signals-implement-feature`](../../../.agents/skills/signals-implement-feature/SKILL.md).
