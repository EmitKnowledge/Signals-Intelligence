# Business processes

## Purpose

`BusinessProcess` models synchronous reusable application work as three ordered stages: `Auth`, `Validate`, and `Handle`. Each stage returns the same process result type, and the first fault stops the lifecycle.

The `Auth` method is an application hook. It is separate from the earlier class-level `[SignalsAuthenticate]` and `[SignalsAuthorize]` handlers.

## When to use it

Use a business process for a command, query, calculation, or orchestration that may be invoked from more than one entry point and should run through the Signals pipeline. Use the zero-, one-, two-, or three-input base class matching the actual contract.

## When not to use it

Do not use a business process as an HTTP endpoint; use an API process wrapper. Do not use it when a successful foreground action must automatically schedule a background `Work` phase or run on a schedule; use a distributed or recurring process.

Do not place transport parsing in a reusable business process. Business-process inputs do not receive automatic `IDtoData.Sanitize` handling.

## Important Signals types

- `BusinessProcess<TResponse>` and `BusinessProcess<T1,...,TResponse>` through three inputs.
- `IBusinessProcess`, `IBusinessProcessContext`, `BusinessProcessContext`.
- `VoidResult`, `MethodResult<T>`, `ListResult<T>`.
- `BeginValidation()`, `Ok()`, `Fail(...)`, `Continue(...)`, `ContinueWith(...)`.

## Lifecycle

After the foreground handler pipeline reaches concrete execution, the business process calls:

1. `Auth(...)`; return immediately if faulted.
2. `Validate(...)`; return immediately if faulted.
3. `Handle(...)`; return its result.

Returned faults remain normal results. Thrown exceptions are handled by the error-management portion of the outer pipeline and normally become system-fault results.

## Correct implementation approach

- Use `Auth` for request-aware access decisions that cannot be expressed by class-level authentication/role attributes. Express required access/ownership decisions as named specifications or an equivalent named policy invoked from `Auth`, and preserve the intended authorization fault; do not mutate authentication state just to pass authorization.
- Before implementing `Handle`, inventory every required input and business precondition. Implement the complete set as focused rule specifications: root/shape, referenced-resource existence, access/ownership, current-state eligibility, relationships/conflicts/limits, and other complex business rules.
- Order dependent specifications as root/shape → existence → access/ownership → current state → remaining business constraints. Use a scoped existence/access specification when the resource must not be disclosed to an unauthorized caller.
- Use `Validate` for preconditions that must hold before side effects. Do not leave required business checks as ad hoc `if` statements in `Handle`; let specifications delegate to pure Domain behavior where appropriate.
- Use `Handle` for the state change, query, or orchestration after authorization and validation have succeeded.
- Return `Fail(childResult)` immediately when a required child faults. Read `childResult.Result` only after that check.
- Use a request DTO when related values form one stable contract instead of consuming all three generic argument slots.

## Framework constraints

- Only zero through three input arguments are implemented.
- Every lifecycle stage returns `TResponse`; it is not an asynchronous contract.
- Stage methods are public because of the base API, but direct calls bypass the framework pipeline.
- A result with `IsFaulted = true` short-circuits only at the business lifecycle boundaries. Signals does not roll back side effects already performed.
- `Context` is property-injected and may contain null optional providers.

## Common mistakes

- Checking only nulls/basic fields in specifications while performing required existence, access, state, or business validation inline in `Handle`.
- Returning `Ok()` after a required child returned a fault.
- Calling `Fail(...)` without returning it, then continuing with a faulted payload.
- Performing writes in `Validate`, making retries and repeated validation unsafe.
- Using exceptions for expected validation or authorization outcomes.
- Assuming multiple repository calls share a transaction because they occur in one process.
- Putting authorization only on an API adapter when the business process can also be dispatched directly, without making that trust boundary explicit.

## Interaction with other Signals concepts

API wrappers usually map/bind input and compose a business process. A distributed process inherits the business lifecycle for its foreground phase. Specifications return faults from `Validate`. Composition shares correlation metadata only through `Continue`/`ContinueWith`. Logging and auditing can see lifecycle faults because these methods execute inside their handlers.

## Source/Wiki discrepancies

The Wiki says `ContinueWith`, `Continue`, or `Context.Mediator` carry correlation id, caller name, and execution stack through chained processes. Current source only copies that metadata in `Continue`/`ContinueWith`; a direct mediator dispatch creates a new top-level correlation.

## Relevant framework source references

- [BusinessProcess.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processes/Business/BusinessProcess.cs>)
- [BusinessProcessContext.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processes/Business/BusinessProcessContext.cs>)
- [BaseProcess.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processes/Base/BaseProcess.cs>)
- [ErrorManagingHandler.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processing/Execution/ExecutionHandlers/ErrorManagingHandler.cs>)

## Relevant Wiki references

- [Business process](https://github.com/EmitKnowledge/Signals/wiki/1.1-Business-process)
- [Processes](https://github.com/EmitKnowledge/Signals/wiki/1.-Processes)
