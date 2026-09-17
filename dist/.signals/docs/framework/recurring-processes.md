# Recurring processes

## Purpose

Recurring processes expose a `Sync` method to a configured scheduler. The background host discovers them, schedules each process according to its `Profile`, and executes each scheduled occurrence through the normal foreground process pipeline.

`NoOverlapRecurringProcess` adds a log-provider check that skips a run when the same runtime process type has an unfinished execution record.

## When to use it

Use recurring processes for periodic synchronization, cleanup, reconciliation, reminders, and other work whose trigger is time rather than a foreground request. Use `NoOverlapRecurringProcess` when overlapping execution within the scope guaranteed by the configured log provider would be harmful.

## When not to use it

Do not use the default no-overlap type as a distributed lock. Do not use a recurring process for durable one-off work that must execute after a specific foreground transaction. Do not attach user-dependent security attributes to unattended work unless the background host intentionally establishes an authenticated principal.

Apply the [reliability design gate](../architecture/reliability-design-gate.md) before adding restart-safe or multi-instance claims/leases, recovery state, or a reliable queue/outbox replacement. If neither explicit single-instance/best-effort semantics nor an approved repository-specific protocol exists, stop at the design decision.

## Important Signals types

- `RecurringProcess<TResponse>`, `NoOverlapRecurringProcess<TResponse>`.
- `IRecurringProcessContext`, `RecurringTaskWrapper`, `RecurringTaskLog`.
- `IRecurringTaskLogProvider`, default internal `RecurringTaskLogProvider`.
- `ITaskRegistry`, `ISyncTask`, `FluentRegistry`.
- `RecurrencePatternConfiguration` and time-part, daily, weekly, workday, weekend, and monthly variants.

## Lifecycle

During background bootstrap, Signals resolves each discovered recurring process to read its `Profile`, wraps its type in `RecurringTaskWrapper`, calls `ITaskRegistry.ScheduleTask`, and then starts the registry. On a trigger the wrapper resolves a fresh process and uses the foreground executor.

Inside the process, `ShouldExecute()` runs first. `false` returns an empty success and creates no recurring log. Otherwise a recurring log is created, `Sync()` runs, and the log is updated in `finally` with end time, result, and fault state. An exception is recorded as a fault and rethrown to the outer pipeline, which normally converts it to a system-fault result.

For `NoOverlapRecurringProcess`, `Context.Current(runtimeType)` is checked before creating the log. If an unfinished entry exists, the run is silently skipped with success.

## Correct implementation approach

- Express the real schedule in `Profile`; use `RunNow` only when an immediate startup execution is safe.
- Make `Sync` conform to the approved repeat/partial-completion semantics. Use checkpoints/cursors defined by an approved existing protocol; do not infer their ownership or state transitions from this framework lifecycle.
- Inspect required child results inside loops and define whether one failure aborts, accumulates, or is tolerated.
- Use `ShouldExecute` for a cheap runtime gate; put the same durable gate/checkpoint in `Sync` if correctness depends on it.
- When multiple Worker instances must not overlap, use only the approved claim/lease or persistent-provider contract selected through the reliability design gate.
- Ensure worker shutdown calls the configured registry/channel stop APIs in host code when graceful shutdown matters.

## Framework constraints

- Recurring processes take no input arguments and return a `VoidResult` subtype.
- Scheduling exists only when an `ITaskRegistry` is configured in a background host.
- The default recurring log provider stores at most 1,000 entries per task type in static process memory. It is not shared across hosts and is lost on restart.
- The default provider's `UpdateLog` is empty; completion works because the stored log object is mutated by reference.
- A skipped no-overlap run is indistinguishable from an executed successful run to its caller unless the application records separate metrics.
- Recurring class-level authentication, authorization, and guards do execute because the wrapper uses the foreground pipeline.

## Common mistakes

- Assuming `NoOverlapRecurringProcess` prevents overlap across replicas.
- Ignoring results from child processes in a batch loop and then returning `Ok()`.
- Returning from inside the first loop iteration unintentionally.
- Depending only on in-memory logs for operational history or recovery.
- Using `[SignalsAuthenticate]` on a scheduled process without arranging a principal, causing every run to fail before logging/auditing.
- Implementing check-then-claim, an unfenced expiring lease, or retry/poison state from generic guidance without an approved atomic operation and recovery contract.

## Interaction with other Signals concepts

Recurring processes share the base context and use process composition normally. Unlike distributed `Work`, they do run authentication, authorization, and guards. Their result is subject to error logging, auditing, error management, and critical notification. Configuration supplies both the task registry and optional recurring log provider. Restart-safe and multi-instance guarantees remain application protocols governed by the [reliability design gate](../architecture/reliability-design-gate.md).

## Source/Wiki discrepancies

The Wiki explains default in-memory logs and no-overlap checks but does not emphasize that the default protects only one CLR process. Treat “no overlap” as provider-scoped, not system-wide.

The Wiki's main recurring page describes assigning a custom provider but does not stress that no-overlap scope is defined entirely by that provider. A custom provider can be set through `BackgroundApplicationBootstrapConfiguration.RecurringTaskLogProvider` or `FluentBackgroundApplicationBootstrapConfiguration.AddRecurringTaskLogProvider(...)`.

## Relevant framework source references

- [RecurringProcess.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processes/Recurring/RecurringProcess.cs>)
- [RecurringTaskWrapper.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processes/Recurring/RecurringTaskWrapper.cs>)
- [RecurringTaskLogProvider.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processes/Recurring/Logging/RecurringTaskLogProvider.cs>)
- [IRecurringTaskLogProvider.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processes/Recurring/Logging/IRecurringTaskLogProvider.cs>)
- [BackgroundApplicationBootstrapConfiguration.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/15%20Hosting/Signals.Core.Background/Configuration/Bootstrapping/BackgroundApplicationBootstrapConfiguration.cs>)
- [FluentBackgroundApplicationBootstrapConfiguration.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/15%20Hosting/Signals.Core.Background/Configuration/Bootstrapping/FluentBackgroundApplicationBootstrapConfiguration.cs>)
- [RecurrencePatternConfiguration.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/05%20Aspects/10%20Background%20processing/Signals.Aspects.BackgroundProcessing/TaskConfiguration/RecurrencePatternConfiguration.cs>)

## Relevant Wiki references

- [Recurring process](https://github.com/EmitKnowledge/Signals/wiki/1.4-Recurring-process)
- [Scheduled tasks](https://github.com/EmitKnowledge/Signals/wiki/2.11-Scheduled-tasks)
- [Configuration reference and examples](https://github.com/EmitKnowledge/Signals/wiki/6.-Configuration-reference-and-examples)
