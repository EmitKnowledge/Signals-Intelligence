# Process composition

## Purpose

Signals process composition invokes another process through the same execution pipeline while optionally preserving the parent's logical execution metadata. `Continue` and `ContinueWith` are the framework's correlation-preserving composition mechanisms.

## When to use it

Use composition when one process needs a separately reusable, independently authorized/validated operation. Use `Continue<TProcess>().With(...)` when type inference makes the fluent form convenient. Use `ContinueWith<TProcess,...>(...)` when an explicit response type or direct call is clearer.

Use a top-level `Mediator.Dispatch` when intentionally starting a new logical execution rather than a child span/process chain.

## When not to use it

Do not split ordinary private implementation steps into child processes unless their independent lifecycle/pipeline is useful. Do not use composition to imply atomicity: each child can perform irreversible work before a later child faults. Do not call a child's lifecycle methods directly.

## Important Signals types

- `BaseProcess<TResponse>.Continue<TProcess>()`.
- `BaseProcess<TResponse>.ContinueWith<...>(...)`.
- `Mediator`, `MediatorExtensions.With(...)`.
- `IProcessFactory`, `IProcessExecutor`.
- `CorrelationId`, `CallerProcessName`, `ExecutionStack`, `ProcessExecutionStackEntry`.

## Lifecycle

`Continue`/`ContinueWith` resolve a fresh child through the process factory, assign the parent's `CorrelationId`, set `CallerProcessName` to the parent `Name`, and share the same `ExecutionStack`. The child then runs through the full foreground pipeline. Its explicit execution entry pushes its process/payload, and the executor pops the current entry after completion.

Direct `Mediator.Dispatch` also resolves and executes a fresh process, but retains the new correlation id and empty stack created by that process constructor.

## Correct implementation approach

```csharp
var child = Continue<CreateInvoice>().With(request);
if (child.IsFaulted)
    return Fail(child);

return child.Result;
```

- Check `IsFaulted` before consuming `Result` or starting a dependent child.
- Propagate required failures with `Fail(child)`; it copies error messages into the parent's result type.
- State explicitly when a child fault is best-effort and intentionally ignored, and log/measure it yourself.
- Keep orchestration synchronous in design; Signals has no asynchronous process contract.
- Use application transactions or compensation around process graphs according to real resource boundaries.

## Framework constraints

- Composition overloads support zero through three arguments.
- `Continue<TProcess>()` is constrained to `IBaseProcess<VoidResult>`; covariance of `IBaseProcess<out TResponse>` permits result subtypes, but compile-time inference can be less obvious than `ContinueWith`.
- Each child runs authentication, authorization, guards, logging, auditing, error handling, and critical notification again.
- The execution stack supports diagnostics only; it does not enforce cycle prevention. Recursive composition can recurse indefinitely.
- A direct mediator dispatch does not inherit caller metadata.

## Common mistakes

- Writing `Fail(child);` without `return`, then dereferencing a missing/faulted payload.
- Assuming exceptions from a child will escape to the parent; the error handler commonly converts them into returned faults.
- Ignoring a returned fault because no exception was thrown.
- Using `Context.Mediator.Dispatch` inside a process while expecting one correlation/stack.
- Creating cycles between orchestrator processes.
- Assuming child processes share a database transaction or lock.

## Interaction with other Signals concepts

Composition re-enters the foreground execution pipeline. It therefore re-applies child attributes and records child payloads in logging/auditing execution metadata. Distributed `Work` can compose foreground child processes even though its own entry used the background pipeline. Auto/Proxy APIs use a direct mediator dispatch and therefore create a separate correlation rather than a shared child chain.

## Source/Wiki discrepancies

The Wiki says `ContinueWith`, `Continue`, or `Context.Mediator` carry correlation id, caller name, and stack. Source only copies those fields in `BaseProcess.Dispatch` and `Continue`; direct `Mediator.Dispatch` does not. Use the continuation APIs when correlation continuity matters.

## Relevant framework source references

- [BaseProcess.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processes/Base/BaseProcess.cs>)
- [Mediator.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processes/Mediator.cs>)
- [MediatorExtensions.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processes/MediatorExtensions.cs>)
- [ProcessExecutor.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processing/Execution/ProcessExecutor.cs>)
- [ProcessExecutionStackEntry.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processing/Execution/ProcessExecutionStackEntry.cs>)

## Relevant Wiki references

- [Processes](https://github.com/EmitKnowledge/Signals/wiki/1.-Processes)
- [Business process](https://github.com/EmitKnowledge/Signals/wiki/1.1-Business-process)
- [Testing](https://github.com/EmitKnowledge/Signals/wiki/4.-Testing)

