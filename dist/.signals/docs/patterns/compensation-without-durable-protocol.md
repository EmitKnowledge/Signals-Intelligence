# Compensation/outcome markers without a durable protocol

**Classification:** ACCEPTABLE for existing code only (approved pattern 7).

Immediate compensation, per-item status, or a final marker is better than invisible partial failure, but it does not make a critical multi-system workflow replay-safe.

For new critical work, apply the [reliability design gate](../architecture/reliability-design-gate.md). Reuse a specifically approved repository protocol or stop for a decision covering operation identity, durable intent/state, step outcomes, compensation, and ambiguous-result reconciliation; do not derive its schema or state machine from this card.

Do not describe process composition, identifier-only messages, logs, or completion-after-send markers as a saga/outbox/idempotency protocol.

Consult [distributed processes](../framework/distributed-processes.md) and [process composition](../framework/process-composition.md), then apply [`signals-distributed-process`](../../../.agents/skills/signals-distributed-process/SKILL.md).
