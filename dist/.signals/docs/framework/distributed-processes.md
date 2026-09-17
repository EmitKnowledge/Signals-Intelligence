# Distributed processes

## Purpose

A distributed process splits one logical use case into a synchronous foreground `BusinessProcess` phase and a message-triggered background `Work` phase. Signals serializes mapped transient data plus correlation metadata and publishes it to a channel named after the process.

This is a deferral mechanism, not a transaction, outbox, delivery ledger, or saga implementation.

## When to use it

Use a distributed process when foreground work must validate and persist enough state to respond, while slower or externally dependent work can happen in a background host. Good background candidates are notifications, document generation, synchronization, and other work that can be made idempotent and reconstructed from durable identifiers.

## When not to use it

Do not use it when the caller must know the background action succeeded before receiving success. Do not use it for side effects that cannot tolerate duplicate, missing, or acknowledged-failed delivery without an approved application reliability contract. Do not use it as a substitute for an atomic database commit plus message publish.

Before designing those application-level controls, apply the [reliability design gate](../architecture/reliability-design-gate.md). When neither explicit best-effort semantics nor a repository-specific approved protocol exists, stop at the reliability decision; this framework topic does not authorize inventing an outbox, inbox, ledger, dispatcher, or reconciler.

## Important Signals types

- `DistributedProcess<TTransientData,TResponse>`.
- `DistributedProcess<TTransientData,TRequest,TResponse>`.
- `ITransientData`, `IDistributedProcessContext`, `DistributedProcessContext`.
- `DistributedProcessMetadata`, `IMessageChannel`.
- `BackgroundApplicationBootstrapConfiguration`, `IProcessExecutor.ExecuteBackground`.
- `CancelDistributedExecution()`.

## Lifecycle

Foreground execution runs the normal pipeline and then `Auth` → `Validate` → `Handle`. If the result is successful and distributed execution was not cancelled, Signals calls `Map`, serializes a `DistributedProcessMetadata` containing payload JSON, correlation id, caller process name, and current culture, and calls `Context.Channel.Publish(Name, metadata)`.

The background host subscribes once for every discovered distributed-process type. On receipt it resolves a fresh process, restores correlation id, caller name, and culture, then executes `Work(transientData)` through error logging → auditing → error management → critical notification → background execution. It does not run class-level authentication, authorization, guards, or the foreground `Auth`/`Validate`/`Handle` methods.

## Correct implementation approach

- Complete all foreground validation and authorization before side effects and before publishing.
- Map a small, versionable transient contract, preferably durable identifiers plus immutable execution data. Reload current state in `Work` and re-check time-sensitive/background invariants there.
- Make `Work` safe under the explicitly accepted or approved repeat semantics. When duplicates matter, use the operation/idempotency state defined by the approved reliability contract; do not guess its schema or transaction boundary.
- Inspect every required child result in `Work` and return `Fail(child)` rather than returning success after a failed child.
- Treat foreground persistence and enqueue as separate failure domains. If their relationship must be reliable, apply the reliability design gate and implement only the approved repository-specific mechanism.
- Deploy compatible process, metadata, transient DTO, serialization, and dependency assemblies to both publisher and worker.
- Use `CancelDistributedExecution()` only as an explicit successful-foreground/no-background branch.

## Framework constraints

- `TTransientData` must implement `ITransientData`; the input form accepts at most one request object.
- Channel name defaults to the process class `Name`, not its namespace. Keep distributed process names unique across all scanned worker processes or override names deliberately and consistently.
- The foreground `Execute` method discards the `Task` returned by `PublishNotification`. A null `Context.Channel` is accepted through null propagation. A successful result therefore does not prove enqueue success.
- `Map` and serialization occur after `Handle`; exceptions are inside the managed foreground pipeline, but returned success does not observe asynchronous provider failures.
- Background `Work` returns `VoidResult`. The bootstrap subscriber does not inspect the returned result.
- There is no automatic message schema versioning, cancellation token, retry count, dead-letter policy, or idempotency key in `DistributedProcessMetadata`.

## Common mistakes

- Returning success from `Work` after a required child faulted.
- Carrying complete mutable domain graphs or secrets in transient payloads instead of stable identifiers.
- Depending on an HTTP principal in `Work`; background execution does not restore one.
- Assuming class security/guard attributes protect `Work`.
- Assuming a Polly retry on the process guarantees broker redelivery or exactly-once side effects.
- Changing the process class name or transient DTO shape without coordinating deployed publishers, queues, and workers.
- Adding a check-then-insert “dedup” row, an outbox-shaped table, or retry loop without an approved state machine, atomicity boundary, acknowledgement mapping, and recovery test.

## Interaction with other Signals concepts

The foreground phase is a business process and participates in the foreground pipeline. Composition can establish the correlation copied into message metadata. The worker uses `IMessageChannel` provider semantics, so acknowledgement behavior is the combination of the background error pipeline and the channel implementation. Configuration and DI must be equivalent enough in both hosts to resolve `Work` dependencies. Cross-boundary correctness beyond these facts is governed by the [reliability design gate](../architecture/reliability-design-gate.md).

## Source/Wiki discrepancies

- The Wiki describes mapping and publishing after success but does not state that the publish `Task` is discarded or that a missing channel still permits a successful foreground result.
- The Wiki does not describe acknowledgement interaction. In Service Bus, the subscriber action returns normally even when `Work` returns a fault because the bootstrap ignores that result; the message is then completed. This makes ordinary converted background faults likely to be acknowledged rather than retried.
- The reliability statement above follows current source composition. Provider-level behavior should still be covered by an integration test for the deployed versions.

## Relevant framework source references

- [DistributedProcess.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processes/Distributed/DistributedProcess.cs>)
- [DistributedProcessMetadata.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processes/Distributed/DistributedProcessMetadata.cs>)
- [DistributedProcessContext.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processes/Distributed/DistributedProcessContext.cs>)
- [BackgroundApplicationBootstrapConfiguration.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/15%20Hosting/Signals.Core.Background/Configuration/Bootstrapping/BackgroundApplicationBootstrapConfiguration.cs>)
- [ProcessExecutor.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processing/Execution/ProcessExecutor.cs>)

## Relevant Wiki references

- [Distributed process](https://github.com/EmitKnowledge/Signals/wiki/1.3-Distributed-process)
- [Communication channels](https://github.com/EmitKnowledge/Signals/wiki/2.8-Communication-channels)
- [Hosting](https://github.com/EmitKnowledge/Signals/wiki/3.-Hosting)
