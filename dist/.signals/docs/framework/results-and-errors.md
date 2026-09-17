# Results and errors

## Purpose

Signals represents successful and expected failed process outcomes with `VoidResult` subtypes. The execution pipeline converts unhandled exceptions into system-fault results, logs eligible faults, optionally audits execution, and maps faults to HTTP responses.

## When to use it

Use `VoidResult` for success/failure without payload, `MethodResult<T>` for one value, `ListResult<T>` for a list plus optional total count, and `FileResult` for a downloadable stream. Use appropriate `IErrorInfo` implementations for expected failures and exceptions only for unexpected system failures.

## When not to use it

Do not return `null` from a process stage. Do not throw for ordinary invalid input, denied business actions, or not-found outcomes that should be an explicit result. Do not expose `FaultMessage` as user-facing text; use `UserVisibleMessage` and configure localization where needed.

## Important Signals types

- `VoidResult`, `MethodResult<T>`, `ListResult<T>`, `FileResult`.
- `IErrorInfo`, `GeneralErrorInfo`, `SpecificationErrorInfo`, `CodeSpecificErrorInfo`.
- `AuthenticationErrorInfo`, `AuthorizationErrorInfo`, `UnmanagedExceptionErrorInfo`.
- `ErrorManagingHandler`, `ErrorLoggingHandler`, `CriticalNotifyingHandler`.
- Web failed-execution result handlers.

## Lifecycle

`Ok()` constructs a new `TResponse`. `Fail(...)` constructs a new faulted `TResponse`, copies supplied errors, or wraps an exception as `UnmanagedExceptionErrorInfo` with `IsSystemFault = true`. Business stages stop on `IsFaulted`.

The error manager wraps concrete execution. With no automatic strategy (or auto handling disabled), it catches an exception and returns a system fault. With a strategy, it executes through that handler and converts the final exception. The outer error-logging handler logs returned faults. The inner critical handler invokes callbacks/sends configured email only when an exception passes through it, then rethrows for error management.

Web handlers choose the first matching category in this order: authentication (401), authorization (403), unmanaged (500), specification (400), code-specific (its status), general (400), then normal file/XML/native/JSON handling.

## Correct implementation approach

- Return `Ok()` or a payload via the implicit conversions on result types for success.
- Return `Fail(new GeneralErrorInfo(internalMessage, userMessage))` for an expected general business failure; use `CodeSpecificErrorInfo` when an exact HTTP status is part of the API contract.
- Propagate child errors with `return Fail(childResult);`.
- Check `IsFaulted` before accessing payloads; implicit result conversions do not validate success.
- Keep internal exception/fault messages free of secrets because error logging can serialize process payload/stack information.
- Use `[Critical]` for unexpected exception notification, not for ordinary returned fault results.
- Configure retry strategies only around idempotent work; the strategy can rerun the complete inner process body.

## Framework constraints

- Result types need a public parameterless constructor.
- `IsSystemFault` has `[IgnoreDataMember]`; it may be absent when using data-contract serialization even though `IsFaulted` and errors are serialized.
- `MethodResult<T>` and `ListResult<T>` implicit conversions do not propagate/check faults automatically.
- `Fail(VoidResult)` copies error messages but does not copy the child's `IsSystemFault` flag. A propagated unmanaged error remains in the error list, but the new result's `IsSystemFault` stays at its default unless set separately.
- Authentication, authorization, and guard failures occur outside error logging/auditing.
- Error logging assumes a non-null returned result and error list; application processes should never return null.
- Critical notification triggers on thrown exceptions only, not returned `IsFaulted` results.
- Process retries re-execute side effects; there is no automatic rollback or idempotency.

## Common mistakes

- Ignoring `IsFaulted` because no exception was thrown.
- Returning `Ok()` after recording/logging an error.
- Propagating a child fault with `Fail(child)` but forgetting `return`.
- Assuming `Fail(child)` preserves the system-fault flag.
- Expecting `[Critical]` to notify on a normal fault result.
- Exposing exception messages to users.
- Enabling automatic retry on non-idempotent writes or external calls.

## Interaction with other Signals concepts

Business lifecycle short-circuiting is result-driven. Specifications and guards create specialized errors. Composition requires explicit fault propagation. The web host maps error types to status codes. Logging/auditing/critical behavior depends on pipeline placement. Distributed channel callbacks ignore returned background results, so a fault result may not cause transport redelivery.

## Source/Wiki discrepancies

The Wiki's broad statement that every failed result or exception is logged and every process call is audited is too strong. Authentication, authorization, and guard failures return before those handlers.

The Wiki testing example treats the synchronous result as if it were a task and then as another result wrapper. `Mediator.For<T>().With(...)` returns the process result directly.

## Relevant framework source references

- [VoidResult.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processing/Results/VoidResult.cs>)
- [MethodResult.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processing/Results/MethodResult.cs>)
- [ListResult.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processing/Results/ListResult.cs>)
- [FileResult.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processing/Results/FileResult.cs>)
- [ErrorManagingHandler.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processing/Execution/ExecutionHandlers/ErrorManagingHandler.cs>)
- [ErrorLoggingHandler.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processing/Execution/ExecutionHandlers/ErrorLoggingHandler.cs>)
- [CriticalNotifyingHandler.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processing/Execution/ExecutionHandlers/CriticalNotifyingHandler.cs>)
- [Failed web execution handlers](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/15%20Hosting/Signals.Core.Web/Execution/ExecutionHandlers/FailedExecution>)

## Relevant Wiki references

- [Error handling](https://github.com/EmitKnowledge/Signals/wiki/2.12-Error-handling)
- [Logging](https://github.com/EmitKnowledge/Signals/wiki/2.3-Logging)
- [Audit trailing](https://github.com/EmitKnowledge/Signals/wiki/2.4-Audit-trailing)
- [Testing](https://github.com/EmitKnowledge/Signals/wiki/4.-Testing)

