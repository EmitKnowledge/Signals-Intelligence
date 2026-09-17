---
name: signals-distributed-process
description: Implement, modify, diagnose, or review Signals DistributedProcess foreground, Map, and Work flows and their Web/Worker messaging topology. Use for deferred background work, transient message design, rehydration, idempotency, outbox or ledger decisions, acknowledgement, retry, dead-letter behavior, publisher/Worker compatibility, or lost, duplicated, and acknowledged-failed work.
---

# Signals distributed process

## Purpose

Defer work without confusing Signals dispatch with durable delivery, exactly-once execution, or a saga/outbox.

## Gather inputs

- Identify the foreground success contract and whether the caller may succeed before background completion.
- Identify the delivery guarantee, operation or deduplication key, retry, terminal, and dead-letter policy, and ambiguous-outcome recovery.
- Identify publisher and Worker deployments, serializer and version compatibility, and background authorization state.

## Consult documentation

Read [distributed processes](../../../.signals/docs/framework/distributed-processes.md), [messaging](../../../.signals/docs/framework/messaging.md), [feature placement](../../../.signals/docs/architecture/feature-placement.md), [identifier-only work](../../../.signals/docs/patterns/identifier-only-distributed-work.md), and [compensation limits](../../../.signals/docs/patterns/compensation-without-durable-protocol.md). Inspect the distributed section of [`canonical-examples.md`](../../../.signals/docs/references/canonical-examples.md).

Read the [reliability design gate](../../../.signals/docs/architecture/reliability-design-gate.md) before designing durable intent, deduplication, retry/terminal state, a ledger, or reconciliation.

## Search

1. Trace foreground `Auth/Validate/Handle`, `Map`, transient type, channel/process name, `Work`, children/effects, and persisted status/operation state.
2. Search all publishers/consumers, host scan lists, serializer settings, deployed versions, retry/dead-letter configuration, and shutdown paths.
3. Search for duplicate protection, outbox/intent, per-step completion, compensation, and reconciliation before adding retry.

## Implement

1. Use distributed execution only when foreground success is correct without immediate background success.
2. Keep the reusable process/message in Core, put the process in its own matching `.cs` file, and keep Domain classes and records in separate Domain source files rather than in or nested under the process.
3. Complete foreground authorization/validation/durable state before mapping.
4. Map a small versioned identifier plus stable operation key; never ambient HTTP state.
5. Select the gate outcome: explicit best effort, an existing specifically approved protocol, or decision required. If decision is required, stop before reliability infrastructure and provide the evidence/options named by the gate.
6. In `Work`, rehydrate current state, re-check durable invariants, inspect required child results, and implement repeat/progress behavior only to the accepted best-effort semantics or approved protocol.
7. Align exception/fault behavior with verified provider acknowledgement/retry semantics.
8. Keep publisher and Worker scan/process/message/serializer configuration compatible and close channels gracefully.

## Avoid

- Do not claim foreground success proves enqueue/background success or that a returned `Work` fault causes redelivery.
- Do not rely on foreground attributes/principal in `Work`, send rich mutable/secret graphs, or rename channel/message identity casually.
- Do not enable retry around non-idempotent effects, send before durable intent for critical work, use final markers/logs as a complete ledger, or catch/log/`Ok` required failures.
- Do not invent an outbox/inbox schema, dispatcher, deduplication transaction, step state machine, or reconciler when no repository-specific contract is approved.

## Test

Test foreground authorization/validation/state/result/mapping, background rehydration/stale-state/repeat/child-fault/partial-progress, and real provider publish-subscribe acknowledgement, duplicate, retry, terminal/dead-letter, serializer version, and graceful shutdown behavior. For an approved reliability protocol, run its mandatory crash-window, idempotency, progress, and reconciliation tests; otherwise report the unapproved boundary as blocked rather than claiming coverage.

## Verify completion

- Confirm the foreground contract, delivery guarantee, acknowledgement behavior, recovery model, and reliability-gate outcome are explicit.
- Confirm `Work` is safely replayable for required effects or its limitation is an approved best-effort policy.
- Confirm publisher and Worker compatibility and operation identity are stable.
- Confirm process, provider, startup, replay, and shutdown tests pass.
