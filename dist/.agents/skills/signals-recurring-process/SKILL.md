---
name: signals-recurring-process
description: Implement, modify, diagnose, or review Signals RecurringProcess and NoOverlapRecurringProcess jobs and Worker scheduling lifecycle. Use for periodic polling, synchronization, cleanup, reconciliation, schedules, ShouldExecute or Sync behavior, durable cursors or checkpoints, retries, poison handling, multi-instance claims or leases, timezone and RunNow behavior, overlap guarantees, or Worker startup and shutdown.
---

# Signals recurring process

## Purpose

Build recoverable time-triggered work with explicit scheduling, item state, overlap scope, retries, and Worker lifecycle.

## Gather inputs

- Identify the business operation, schedule, timezone, daylight-saving and clock semantics, and `RunNow` safety.
- Identify the Worker instance count and required overlap guarantee.
- Identify durable item or cursor state, batch size, retry, backoff, poison policy, and shutdown expectations.

## Consult documentation

Read [recurring processes](../../../.signals/docs/framework/recurring-processes.md), [application startup](../../../.signals/docs/architecture/application-startup.md), [feature placement](../../../.signals/docs/architecture/feature-placement.md), and [the recurring target card](../../../.signals/docs/patterns/durable-recurring-poller-without-lease.md). Inspect the recurring section in [`canonical-examples.md`](../../../.signals/docs/references/canonical-examples.md) with its caveats.

Read the [reliability design gate](../../../.signals/docs/architecture/reliability-design-gate.md) before designing restart-safe/multi-instance claims, leases, retry/poison state, or recovery.

## Search

1. Search recurring process names/profiles, `RunNow`, `ShouldExecute`, `Sync`, child calls, due/pending queries, locks/leases/log providers, status fields, and tests.
2. Trace Worker configuration, scan set, scheduler ownership, replica topology, and shutdown.
3. Search for early loop returns, ignored results, unbounded scans, process-local coordination, self-HTTP, and time arithmetic.

## Implement

1. Keep recurring business work normally in Core; keep Worker limited to scheduler/composition/lifetime.
2. Put the process in its own matching `.cs` file. Keep Domain classes and records in separate Domain source files rather than in or nested under the process.
3. Express schedule/timezone explicitly and make `RunNow` safe or disable it.
4. Select the gate outcome for repeat, partial progress, and overlap: explicit single-instance/best effort, an existing specifically approved protocol, or decision required. If decision is required, stop before claim/lease/recovery infrastructure.
5. Persist due/cursor/checkpoint and attempt/terminal state only as defined by the approved protocol. Use `NoOverlapRecurringProcess` only for provider-tested scope.
6. Inspect every child result and define per-item fail-fast, accumulate, or tolerated policy.
7. Implement repeat/resume and poison-item behavior from the accepted best-effort policy or approved protocol, and implement bounded graceful scheduler/provider shutdown.

## Avoid

- Do not use recurring execution for one-off commit-coupled work, assume default no-overlap is distributed, or use cache/static locks as durable coordination.
- Do not call the same application's HTTP endpoint for in-process work, duplicate Core logic in Worker, ignore child faults, return inside the first loop accidentally, or scan/process unbounded data.
- Do not depend on an unattended authenticated principal without explicitly establishing it.
- Do not invent check-then-claim, an unfenced expiring lease, renewal/recovery rules, or retry/poison state when no repository-specific contract is approved.

## Test

Test profile/timezone/DST and `RunNow`, `ShouldExecute`, `Sync` success/fault/child policy, registration exactly once, and bounded shutdown with in-flight work. For an approved recurring reliability protocol, also run its bounded-batch, cursor/checkpoint, repeat, retry/backoff/poison, partial-resume, and two-instance fencing/expiry tests; otherwise report that guarantee as blocked.

## Verify completion

- Confirm schedule, overlap scope, durable work inventory, retry and terminal policy, recovery, and reliability-gate outcome are explicit.
- Confirm business work is reusable outside Worker lifecycle and no self-HTTP or duplicate layer exists.
- Confirm multi-instance and shutdown guarantees match deployed topology.
- Confirm applicable process, repository, startup, and lifecycle tests pass; confirm two-instance tests pass when an approved cross-instance guarantee is claimed.
