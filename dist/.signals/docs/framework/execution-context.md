# Execution context

## Purpose

Process contexts expose configured Signals aspects and boundary-specific runtime state without requiring each process to resolve them manually. A concrete context is associated with its owning process so framework services such as benchmarking, current principal access, and child mediation can use process metadata.

## When to use it

Use the protected `Context` supplied by the process base class for framework concerns: logging, auditing, authentication, authorization, storage, caching, permissions, localization, benchmarking, current principal, and mediation. Use the specialized context only for its boundary data: HTTP context in an API process, channel access in a distributed process, or recurring logs in a recurring process.

## When not to use it

Do not treat context as an application service bag or add application-specific architecture conventions to it. Prefer explicit `[Import]` application dependencies for repositories/clients. Do not assume every optional property is non-null. Do not read API HTTP state from distributed background `Work`.

## Important Signals types

- `IBaseProcessContext`, `BaseProcessContext`.
- `IBusinessProcessContext`, `IApiProcessContext`, `IDistributedProcessContext`, `IRecurringProcessContext`.
- `IHttpContextWrapper`, `IMessageChannel`, `IRecurringTaskLogProvider`.
- `ProcessBenchmarker`, `Mediator`, `ClaimsPrincipal`.

## Lifecycle

DI resolves a fresh typed context as an `[Import]` property of a process. The property setter calls the concrete context's internal `SetProcess`, binding it to that process. API dispatch replaces `IApiProcessContext.HttpContext` with the current wrapped request before cache/process execution. Distributed background bootstrap creates a fresh process/context and restores process metadata, but does not attach an HTTP request or principal.

Most optional providers are injected into `BaseProcessContext`. `CurrentUserPrincipal` asks the authentication manager on access. `Benchmarker` constructs a process-aware wrapper on access when an internal benchmarking provider exists.

## Correct implementation approach

- Use `Context.CurrentUserPrincipal` or `Context.Authentication` only where a principal is valid for the host/lifecycle.
- Null-check optional aspects or make their host configuration mandatory and test bootstrap failure explicitly.
- Use `Context.Mediator` only for intentionally separate top-level dispatch; use `Continue`/`ContinueWith` for child correlation.
- Use `Context.HttpContext` at the API boundary for headers, files, session, cookies, and trusted host state, then map only needed values into reusable process requests.
- Treat context services as potentially shared providers even though the context itself is transient.
- Keep background `Work` dependent on durable/transient data rather than ambient web state.

## Framework constraints

- Context types and setters are framework-managed; custom consumer process/context families cannot access all required internal members.
- Optional aspect registrations can be absent, producing null properties.
- `CurrentUserPrincipal` depends on a non-null `IAuthenticationManager`; in a background host this is often absent or has no authenticated ambient principal.
- `DistributedProcessContext` declares `HttpContext`, but background bootstrap does not register/wrap a request. Its presence in the type does not make HTTP context valid in `Work`.
- The context holds a reference to the current process. Reusing a context/process across executions is unsafe.
- The DotNetCore DI wrapper recursively property-injects object graphs, while other adapters rely on different injection behavior; avoid depending on incidental recursive injection.

## Common mistakes

- Accessing `Context.Cache`, `Context.Logger`, or another optional provider without configuring/null-checking it.
- Passing the entire HTTP wrapper into a business process.
- Expecting an authenticated user in a worker.
- Using `Context.Mediator.Dispatch` and expecting caller correlation metadata.
- Assuming context lifetime controls the lifetime of its provider properties.
- Using `Context.Storage` as an ORM/repository abstraction; it is a file/blob storage contract.

## Interaction with other Signals concepts

DI creates contexts; bootstrap determines which aspect properties are populated. Process composition uses the context mediator/factory. API dispatch attaches HTTP state. Distributed/recurring contexts add messaging/logging behavior. Result/error construction may use context-provided localization, and error logging reads the current principal through the process context.

## Source/Wiki discrepancies

The Wiki presents the context service list as available on every process. The type exposes those properties, but optional aspects are not automatically present; missing configurations resolve to null. The distributed context also exposes HTTP context even though background `Work` does not receive a web request.

## Relevant framework source references

- [BaseProcessContext.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processes/Base/BaseProcessContext.cs>)
- [BusinessProcessContext.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processes/Business/BusinessProcessContext.cs>)
- [ApiProcessContext.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processes/Api/ApiProcessContext.cs>)
- [DistributedProcessContext.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processes/Distributed/DistributedProcessContext.cs>)
- [RecurringProcessContext.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processes/Recurring/RecurringProcessContext.cs>)
- [WebMediator.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/15%20Hosting/Signals.Core.Web/Execution/WebMediator.cs>)

## Relevant Wiki references

- [Processes](https://github.com/EmitKnowledge/Signals/wiki/1.-Processes)
- [API process](https://github.com/EmitKnowledge/Signals/wiki/1.2-API-process)
- [Distributed process](https://github.com/EmitKnowledge/Signals/wiki/1.3-Distributed-process)
- [Aspects](https://github.com/EmitKnowledge/Signals/wiki/2.-Aspects)
