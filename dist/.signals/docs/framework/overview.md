# Signals developer overview

## Purpose

This knowledge base is an implementation guide for the checked-in Signals 4.x source. It records only behavior that changes how application code should be written. It complements the Signals Wiki; it does not repeat the Wiki's conceptual explanations, provider tutorials, or application architecture advice.

Signals is a process-oriented .NET framework. Application work is modeled as discoverable process classes, executed through a fixed handler pipeline, and supplied with optional infrastructure through process contexts. The core is synchronous even where a host or provider exposes `Task`-returning APIs.

This guide is framework-only. Project layout, repository patterns, transaction boundaries, and other application architecture remain application decisions unless Signals source imposes a constraint.

## When to use it

Use Signals when the application benefits from explicit process boundaries and from a common pipeline for authentication, authorization, guards, logging, auditing, error conversion, critical notification, and process execution. Choose the process type by execution boundary:

- `BusinessProcess` for reusable synchronous application work.
- `ApiProcess`, `AutoApiProcess`, or `ProxyApiProcess` for an HTTP endpoint.
- `DistributedProcess` for foreground work followed by a message-triggered background phase.
- `RecurringProcess` or `NoOverlapRecurringProcess` for scheduled work.

Use optional aspects only when their provider is configured and its operational behavior fits the application.

## When not to use it

Do not invent a custom process family in an application assembly. Important `BaseProcess` extension members are `internal`, so the Wiki's custom-process example is a framework-maintainer technique, not a supported consumer extension point.

Do not treat Signals as an ORM, repository abstraction, unit of work, transaction manager, saga, outbox, or general distributed-consistency layer. Those facilities do not exist in the current framework. `IStorageProvider` stores files/blobs; it is not application data access.

Do not assume provider names listed in the repository README are implemented. The current source contains MsSql and Service Bus messaging and FluentScheduler scheduling; it does not contain the README's Azure Event Grid, MSMQ, or Hangfire providers.

## Important Signals types

- Process model: `IBaseProcess`, `BaseProcess<TResponse>`, `BusinessProcess<...>`, `ApiProcess<...>`, `DistributedProcess<...>`, `RecurringProcess<TResponse>`.
- Invocation: `Mediator`, `IProcessFactory`, `IProcessExecutor`, `ProcessRepository`.
- Results: `VoidResult`, `MethodResult<T>`, `ListResult<T>`, `FileResult`, `IErrorInfo`.
- Context: `IBaseProcessContext` and the business, API, distributed, and recurring specializations.
- Bootstrap: `ApplicationBootstrapConfiguration`, `FluentWebApplicationBootstrapConfiguration`, `BackgroundApplicationBootstrapConfiguration`, `SystemBootstrapper`.
- Extension contracts: `IRegistrationService`, `ICache`, `IMessageChannel`, `IAuthenticationManager`, `IPermissionManager`, and the other aspect interfaces.

## Lifecycle

1. Load required static configuration objects with `UseProvider(...)`.
2. Configure a web, background, or base bootstrap object and pass deliberate assembly roots whose verified direct-reference closure contains the required processes, provider implementations, and `[Export]` services.
3. Bootstrap registers configured aspect objects, framework services and contexts, discovered processes, and `[Export]` implementations in a process-wide static container.
4. A mediator or host resolves a fresh process and runs it through the foreground pipeline. Distributed `Work` uses a shorter background pipeline; scheduled processes use the foreground pipeline.
5. The process returns a `VoidResult` subtype. Exceptions inside the managed part of the pipeline are normally converted into fault results.

## Correct implementation approach

1. Select the narrowest built-in process type that matches the boundary.
2. Make all expected failure paths return a typed fault result; do not use exceptions for ordinary business outcomes.
3. Compose child work through `Continue`/`ContinueWith` when correlation and execution-stack continuity matter, and inspect every child result before using its payload.
4. Put transport binding and sanitization in API processes, reusable rules in business processes/specifications, and scheduled or deferred orchestration in the corresponding process type.
5. Configure and scan the same distributed process/transient-data assemblies in publisher and worker deployments.
6. Add application-level transactions, idempotency, concurrency control, and delivery tracking where the business invariant requires them; Signals does not supply them.

## Framework constraints

- Process result types must derive from `VoidResult` and have a public parameterless constructor.
- Built-in business-process inputs are limited to zero through three arguments; API and distributed request forms accept at most one request object.
- Current discovery inspects supplied root assemblies plus each root's direct references; it is a one-hop closure, not a recursive graph. Process, convention-selected aspect, and `[Export]` filters differ as documented in [dependency injection](dependency-injection.md).
- The execution model is synchronous. `WebMediator.Dispatch` merely wraps synchronous work in `Task.Run`.
- Static container/configuration state, reflection caches, route caches, per-process locks, and recurring logs are process-wide.
- Missing optional aspect providers generally appear as `null` in a context. Code that uses an optional aspect must account for that.
- Most current projects target `net10.0` and declare 4.0.0; `Signals.Core.Web` declares 4.0.1. Release project references still include internal 3.0 wildcard packages, so source behavior must not be projected blindly onto older packaged applications.

## Common mistakes

- Calling process methods directly instead of going through a mediator/executor, thereby bypassing the framework pipeline.
- Assuming `Context.Mediator.Dispatch` preserves a caller's correlation metadata; only `Continue`/`ContinueWith` explicitly do so.
- Treating `SpinLock` or no-overlap scheduling as cross-host coordination. Both defaults are in-process only.
- Relying on unconfigured context services without a null check.
- Treating a successful distributed foreground result as proof that a message was enqueued or background work succeeded.
- Treating the Signals Wiki or README as stronger evidence than current source for edge behavior.

## Interaction with other Signals concepts

All process types share result/error conventions and the base context. Business and API lifecycles run inside the foreground handler pipeline. Distributed processes combine the business lifecycle with messaging and a separate background pipeline. Recurring processes combine scheduling with the foreground pipeline. DI and configuration determine which context services exist. Web result handling turns process faults into HTTP responses.

## Source/Wiki discrepancies

- The Wiki's custom-process example accesses `internal` members and cannot be implemented by a normal consumer assembly.
- The README advertises providers not present in current source. Use the provider projects under `src-extensibility` as the supported set.
- The Wiki generally describes current 4.x behavior, but individual discrepancies are recorded in the topic documents where they affect implementation.

## Relevant framework source references

- [BaseProcess.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processes/Base/BaseProcess.cs>)
- [ProcessExecutor.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processing/Execution/ProcessExecutor.cs>)
- [ConfigurationBootstrapper.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Configuration/Bootstrapping/ConfigurationBootstrapper.cs>)
- [ApplicationBootstrapConfiguration.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Configuration/Bootstrapping/ApplicationBootstrapConfiguration.cs>)
- [Signals.Core.csproj](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Signals.Core.csproj>)
- [Signals.Core.Web.csproj](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/15%20Hosting/Signals.Core.Web/Signals.Core.Web.csproj>)

## Relevant Wiki references

- [Home](https://github.com/EmitKnowledge/Signals/wiki/Home)
- [Processes](https://github.com/EmitKnowledge/Signals/wiki/1.-Processes)
- [Aspects](https://github.com/EmitKnowledge/Signals/wiki/2.-Aspects)
- [Hosting](https://github.com/EmitKnowledge/Signals/wiki/3.-Hosting)
- [Architecture and solution structure](https://github.com/EmitKnowledge/Signals/wiki/5.-Architecture-and-solution-structure)
