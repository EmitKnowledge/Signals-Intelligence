# Identifier-only distributed work without a reliability envelope

**Classification:** ACCEPTABLE for existing code only (approved pattern 11).

Retain small, versioned identifier/operation-key messages, rehydration, and verified existing repeat controls when maintaining this shape. Both publisher and Worker must scan the shared Core process/message and use compatible serialization; `Work` must re-check state and inspect required child results. Apply the reliability gate before adding new persistent deduplication/idempotency infrastructure.

For new critical work, apply the [reliability design gate](../docs/architecture/reliability-design-gate.md). Reuse a specifically approved repository protocol or stop for a decision covering enqueue intent, deduplication, retry/terminal state, per-step progress, acknowledgement/dead-letter mapping, and reconciliation. Identifier rehydration alone is not a delivery protocol.

Do not assume foreground success proves publish or returned `Work` faults trigger redelivery.

Consult [distributed processes](../docs/signals/distributed-processes.md), [messaging](../docs/signals/messaging.md), then apply [`signals-distributed-process`](../skills/signals-distributed-process/SKILL.md).
