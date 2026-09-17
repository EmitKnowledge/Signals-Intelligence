# Tracked notification relay without durable intent

**Classification:** ACCEPTABLE for existing notification flows (approved pattern 17).

Retain recipient/channel attempt records and reusable send processes, but first define whether existing rows mean intent, attempt, acceptance, or confirmed delivery.

For new reliable notification work, apply the [reliability design gate](../docs/architecture/reliability-design-gate.md). Reuse an approved notification-intent protocol or stop for a decision covering stable identity, durable state, per-recipient outcomes, required/best-effort policy, replay, and ambiguous provider outcomes.

Do not treat activity logs as an outbox, mark completion only after sending, ignore individual results, or convert required provider failure into overall success.

Consult [distributed processes](../docs/signals/distributed-processes.md), [messaging](../docs/signals/messaging.md), and [the reliability design gate](../docs/architecture/reliability-design-gate.md); apply [`signals-distributed-process`](../skills/signals-distributed-process/SKILL.md) when deferred.
