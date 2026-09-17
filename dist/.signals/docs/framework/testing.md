# Testing Signals code

## Purpose

Signals tests must distinguish isolated rule/process behavior from host/pipeline/provider behavior. The framework exposes direct mediator/process resolution and an HTTP context wrapper, but its process-wide static state requires deliberate isolation.

## When to use it

Use direct specification tests for focused predicate behavior. Use `Mediator.For<TProcess>()` plus injectable-property replacement for a process unit test that still needs the execution pipeline. Use `Mediator.Dispatch` for bootstrapped process integration tests. Use `WebMediator.Dispatch(testContext)` for route, binding, sanitization, security, output-cache, and HTTP result behavior. Use real provider infrastructure only for provider semantics that mocks cannot establish.

## When not to use it

Do not call lifecycle stages directly in production orchestration. In a narrow unit test, a direct call to public `Auth`/`Validate`/`Handle`/`Map`/`Work`/`ShouldExecute`/`Sync` behavior is allowed, but it does not prove handlers, metadata, context attachment, serialization, acknowledgement, scheduling, or pipeline order. Do not run differently bootstrapped fixtures concurrently in one process. Do not accept the presence of a test project/fixture as behavioral coverage.

## Important Signals types

- `Mediator.For<TProcess>()`, `Mediator.Dispatch(...)`, `MediatorExtensions.With(...)`.
- `WebMediator.Dispatch(IHttpContextWrapper)`.
- `SystemBootstrapper.Bootstrap(testOrObject)`.
- `IHttpContextWrapper`, `HttpContextWrapper`.
- `IBaseProcessContext`, aspect interfaces, process result/error types.
- The selected `IRegistrationService` adapter.

## Lifecycle

A test fixture must load required static configuration, create a registration service, set bootstrap options, and scan the assemblies containing the process and test doubles/exports. Bootstrap replaces the global Signals container. Resolving with `Mediator.For<TProcess>()` returns a fresh, injected process but does not execute it; `.With(...)` executes synchronously through the pipeline.

For HTTP tests, construct an ASP.NET `DefaultHttpContext`, wrap it (or arrange an accessor), call and await `WebMediator.Dispatch`, then inspect the response body/status/headers. Provider integration tests should set up and clean their own durable state.

## Correct implementation approach

- Test a specification directly when it is pure; bootstrap first when its constructor-injected `[Import]` properties are involved.
- For process tests, replace an `[Import]` dependency on the process returned by `Mediator.For<TProcess>()`, then call `With` and assert the returned `VoidResult` subtype directly.
- Add separate tests for attribute authentication/authorization/guards because direct stage calls do not cover them.
- Pair direct `Auth`/`Validate`/`Handle` tests with mediated execution that proves ordering, short-circuiting, context, and applicable handlers.
- Pair direct `Map` with mediated foreground/channel serialization proof; pair direct `Work` with background provider acknowledgement/retry proof; pair direct `ShouldExecute`/`Sync` with recurring wrapper/Worker scheduling, log/no-overlap, and shutdown proof.
- Test composed fault propagation, correlation metadata, and retry/idempotency on representative orchestrators.
- For distributed work, test foreground mapping and `Work` separately, plus a provider integration covering publish/subscribe acknowledgement and duplicate delivery.
- For recurring work, test `ShouldExecute`, `Sync`, overlap scope, batch result handling, and multi-instance behavior where relevant.
- Serialize static-state tests (for example, a non-parallel xUnit collection) or isolate them in separate processes.

## Framework constraints

- `SystemBootstrapper`, each `BaseConfiguration<T>.Instance`, `JsonConvert.DefaultSettings`, reflection/route/binder caches, process locks, and default recurring logs are static process-wide state.
- There is no public reset API for most of that state.
- `Mediator.For<TProcess>().With(...)` is synchronous; it returns `TResponse`, not `Task<TResponse>`.
- `WebMediator.Dispatch` is asynchronous but wraps synchronous work.
- Route and binder caches can make order-dependent web tests. A shared route used with multiple verbs is especially unsafe.
- In-memory cache/provider instances can leak values across tests sharing one bootstrap.
- Current solution restore is known to fail because some solution/project references use `11 ErrorHandling` while the directory is `11 Error handling`; full-solution execution first requires repository cleanup outside this documentation task.

## Common mistakes

- Copying the Wiki unit example and reading `.Result` twice.
- Copying its integration example with `await` inside a non-async `void` test.
- Bootstrapping by scanning every output DLL, accidentally registering unrelated duplicate exports/processes.
- Sharing real databases/queues/cache keys without per-test isolation and cleanup.
- Asserting only `IsFaulted` and not the error type, user-visible message, payload, or side effects.
- Mocking a channel and concluding that production acknowledgement/retry semantics are correct.
- Reporting a direct lifecycle-stage test as proof of the mediated, distributed, or recurring pipeline.
- Running parallel tests that replace the static container/configuration.

## Interaction with other Signals concepts

Testing must cover both lifecycle code and the execution pipeline. DI enables dependency replacement but also introduces static bootstrapping. Configuration is required before host/bootstrap tests. Provider tests are essential for caching, messaging, recurring no-overlap, security, and data-backed aspects because their important behavior is outside the process class.

## Source/Wiki discrepancies

The Wiki's unit test example assigns `var result = process.With(request)` and then `var response = result.Result`; for `MethodResult<int>`, that second value is the payload `int`, not another result wrapper. Assert `result.IsFaulted` and `result.Result` directly.

The Wiki's integration test example declares a synchronous `void` method but uses `await`; it must be `async Task`. Treat the examples as conceptual, not copyable current code.

## Relevant framework source references

- [Mediator.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processes/Mediator.cs>)
- [MediatorExtensions.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processes/MediatorExtensions.cs>)
- [WebMediator.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/15%20Hosting/Signals.Core.Web/Execution/WebMediator.cs>)
- [MediatorTests.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src-extensibility/20%20Tests/20%20Core/Signals.Tests.Core/MediatorTests.cs>)
- [WebMediatorTests.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src-extensibility/20%20Tests/20%20Core/Signals.Tests.Core/WebMediatorTests.cs>)
- [DI tests](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src-extensibility/20%20Tests/21%20Bootstrapping%20and%20DI>)

## Relevant Wiki references

- [Testing](https://github.com/EmitKnowledge/Signals/wiki/4.-Testing)
- [Dependency injection](https://github.com/EmitKnowledge/Signals/wiki/2.1-Dependency-injection)
- [Hosting](https://github.com/EmitKnowledge/Signals/wiki/3.-Hosting)
