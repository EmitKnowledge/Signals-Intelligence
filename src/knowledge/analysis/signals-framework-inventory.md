# Signals framework inventory

## Scope and evidence

This inventory describes the checked-in `Signals/` source, not an assumed NuGet contract. Most projects target `net10.0` and declare version `4.0.0`; `Signals.Core.Web` declares `4.0.1`. No source or project file outside `Signals-Agent-Knowledge/analysis/` was changed.

Labels used below:

- **FACT** — directly established by source.
- **OBSERVATION** — a relationship or consequence visible across source files.
- **INFERENCE** — a plausible interpretation that needs confirmation.
- **RECOMMENDATION** — a question or verification action for the later knowledge-system phase, not a final architectural policy.

Primary references are `Signals/src/10 Core/Signals.Core/Processes`, `Signals/src/10 Core/Signals.Core/Processing`, `Signals/src/15 Hosting`, and the provider implementations under `Signals/src-extensibility/05 Aspects`.

## Framework shape

**FACT.** Signals is a process-oriented application framework with a small core and replaceable aspects. The core supplies process abstractions, execution pipelines, result and error types, specifications, a mediator/factory, configuration bootstrapping, and common utilities. Contracts for DI, configuration, logging, auditing, caching, localization, storage, communication channels, authentication, scheduling, error handling, security, and benchmarking live under `Signals/src/05 Aspects`. Concrete implementations live in matching folders under `Signals/src-extensibility/05 Aspects`.

**FACT.** Hosting is split into `Signals.Core.Web` and `Signals.Core.Background`. Example clients are under `Signals/src/20 Clients`. Import/export process extensions are separate packages under `Signals/src-extensibility/10 Core Extensions`.

## Process model

### Common base

**FACT.** `BaseProcess<TResponse>` requires `TResponse : VoidResult, new()` and gives every process a class-name-based `Name`, a new `CorrelationId`, a shared `ExecutionStack`, a per-process-type in-memory `SpinLock`, validation/result helpers, and composition helpers. The explicit `IBaseProcess<TResponse>.ExecuteProcess` entry adds a `ProcessExecutionStackEntry` before invoking the concrete process. See `Processes/Base/BaseProcess.cs` (`BaseProcess<TResponse>`).

**FACT.** Built-in process arity is fixed at zero through three input arguments. Both `BusinessProcess` and mediator/composition APIs repeat overloads for those arities.

### Business processes

**FACT.** `BusinessProcess<TResponse>` and its one-, two-, and three-input variants execute `Auth`, then `Validate`, then `Handle`, stopping on the first faulted result. These three methods are application-overridable lifecycle stages and are distinct from class-level authentication/authorization handlers. See `Processes/Business/BusinessProcess.cs`.

### API processes

**FACT.** `ApiProcess<TResponse>` is a no-input business process. `ApiProcess<TRequest,TResponse>` requires `TRequest : IDtoData`; its entry point accepts a typed DTO or deserializes a string, then invokes `TRequest.Sanitize(HtmlSanitizer)` before the normal business lifecycle. See `Processes/Api/ApiProcess.cs` and `Processing/Input/IDtoData.cs`.

**FACT.** `AutoApiProcess` exposes a business process with minimal wrapper code and returns `VoidResult`. `ProxyApiProcess` additionally maps between API and business request/response types. Both dispatch the underlying process through the mediator/factory rather than directly calling its methods. See `Processes/Api/AutoApiProcess.cs` and `ProxyApiProcess.cs`.

**FACT.** `[SignalsApi]` supplies an HTTP method, documentation visibility, response serialization, and `NativeResponse`; the method enum includes `ANY`, `GET`, `POST`, `PUT`, `PATCH`, `DELETE`, `OPTIONS`, and `HEAD`. See `Processes/Api/ApiProcessAttribute.cs`.

### Distributed processes

**FACT.** `DistributedProcess<TTransient,TResponse>` and `DistributedProcess<TTransient,TRequest,TResponse>` are business processes in the foreground. After a non-faulted `Auth` → `Validate` → `Handle`, they call `Map`, create `DistributedProcessMetadata`, and publish it to a channel named by the process `Name`, unless `CancelDistributedExecution()` was invoked. `TTransient` implements `ITransientData`. See `Processes/Distributed/DistributedProcess.cs`.

**FACT.** Metadata contains the transient JSON, correlation id, caller process name, and current culture. The background bootstrap subscribes once per discovered distributed process class, restores that metadata, resolves a fresh process, and calls the shorter background execution pipeline. See `Signals/src/15 Hosting/Signals.Core.Background/Configuration/Bootstrapping/BackgroundApplicationBootstrapConfiguration.cs`.

**OBSERVATION.** `DistributedProcess.Execute` calls `PublishNotification(...)` without awaiting or otherwise observing its returned `Task`. A missing `Context.Channel` is also accepted through null propagation. Therefore a successful foreground result means foreground business work completed; it does not establish successful enqueueing. This follows from `DistributedProcess.cs` (`Execute` and `PublishNotification`).

**FACT.** The background pipeline omits class-level authentication, authorization, and guards. `Work(...)` is executed after error logging, auditing, error managing, and critical notification handlers. Inner processes invoked from `Work` with `Continue` do use the normal foreground pipeline.

### Recurring processes

**FACT.** `RecurringProcess<TResponse>` executes `ShouldExecute()` and then `Sync()`, records start/end/fault/result information through `IRecurringTaskLogProvider`, and rethrows an exception after updating the log. `NoOverlapRecurringProcess<TResponse>` first checks whether the provider reports an existing task of the same runtime type; if so, it returns a successful empty result. See `Processes/Recurring/RecurringProcess.cs`.

**FACT.** The background host discovers recurring processes, reads each `Profile`, wraps it in `RecurringTaskWrapper`, schedules it via `ITaskRegistry`, and starts the registry. The wrapper uses the normal foreground `IProcessExecutor.Execute`, so recurring class attributes do run. See `Signals.Core.Background/.../BackgroundApplicationBootstrapConfiguration.cs` and `Processes/Recurring/RecurringTaskWrapper.cs`.

**FACT.** The default `RecurringTaskLogProvider` is process-local in-memory state capped at 1,000 entries per task type. It is registered only when a task registry is configured. See `Processes/Recurring/RecurringTaskLogProvider.cs` and `Configuration/Bootstrapping/ConfigurationBootstrapper.cs` (`RegisterSyncLogProvider`).

**INFERENCE.** Default no-overlap protection is not distributed across worker instances. A database-backed/custom log provider may change that property and must be assessed independently.

### File import/export processes

**FACT.** `BaseFileImportProcess` and `BaseFileExportProcess` add process contexts and result conventions for tabular file conversion. Concrete CSV/Excel-style behavior is supplied by the separate `Signals.Core.Extensions.Import` and `.Export` packages. See `Processes/Import`, `Processes/Export`, and `Signals/src-extensibility/10 Core Extensions`.

## Execution and composition

**FACT.** The foreground handler order is:

1. class-level authentication;
2. class-level authorization;
3. guards;
4. error logging;
5. auditing;
6. error management/retry strategy;
7. critical notification;
8. process execution (`Auth` → `Validate` → `Handle`).

The background order is error logging → auditing → error management → critical notification → `Work`. See `Processing/Execution/ProcessExecutor.cs`.

**FACT.** `[SignalsAuthenticate]`, `[SignalsAuthorize]`, and `[SignalsGuard]` failures return before error logging and auditing. A business lifecycle `Auth` or `Validate` failure occurs inside those handlers and is therefore loggable/auditable.

**FACT.** `Continue<TProcess>().With(...)` and `ContinueWith<...>(...)` resolve a fresh child process, copy the parent correlation id, set `CallerProcessName`, and share the same stack. Direct `Mediator.Dispatch` resolves a fresh process with its constructor-created correlation id. See `BaseProcess.cs`, `Mediator.cs`, and `MediatorExtensions.cs`.

**OBSERVATION.** Composition is synchronous. Even the web mediator uses `Task.Run` around synchronous dispatch, and the Polly integration is consumed synchronously through `StrategyResult`. Applications should not assume an end-to-end asynchronous process contract merely because hosting/channel APIs return `Task`.

**FACT.** The execution stack is popped by `ProcessExecutor.Execute` after each foreground call. It is used by `ErrorLoggingHandler` to render the process chain and payload chain.

## Results and faults

**FACT.** `VoidResult` carries `IsFaulted` and `List<IErrorInfo> ErrorMessages`; `IsSystemFault` is intentionally ignored by data-contract serialization. `FaultedResult(Exception)` sets both flags and wraps the exception in `UnmanagedExceptionErrorInfo`. See `Processing/Results/VoidResult.cs`.

**FACT.** `MethodResult<T>` adds one `Result`; `ListResult<T>` adds an initialized list and `Count`; `FileResult` is a `MethodResult<Stream>` with file name and MIME type. Implicit conversions are provided for common result values. See `Processing/Results`.

**FACT.** Error categories include authentication, authorization, specification, general, code-specific HTTP, and unmanaged exception errors. Web handlers map these to 401, 403, 400, an explicit code, and 500 as applicable. See `Processing/Exceptions` and `Signals.Core.Web/Execution/ExecutionHandlers`.

## Validation and guards

**FACT.** `BeginValidation()` creates `RuleEngine<TResult>`. The default `StopAtFirstFailedStrategy` stops executing later specifications after the first invalid result. `ExecuteAllStrategy` runs all. `ValidateIf` and specification containers are supported. Failed `SpecificationResult` values become `SpecificationErrorInfo`. See `Processing/Specifications/RuleEngine.cs` and `SpecificationExecutionStrategy.cs`.

**FACT.** `BaseSpecification` constructors call `SystemBootstrapper.Bootstrap(this)`, enabling `[Import]` property injection in specifications instantiated with `new`. See `Processing/Specifications/BaseSpecification.cs`.

**FACT.** Guards are class attributes evaluated before the process body. A guard type is instantiated by `Activator.CreateInstance`, receives the base process context plus attribute arguments, and returns `CodeSpecificErrorInfo` on failure. The guard object itself is not resolved through DI. See `Processing/Guards/SignalsGuardAttribute.cs` and `ExecutionHandlers/GuardsHandler.cs`.

## Authentication, authorization, and security

**FACT.** Class-level `[SignalsAuthenticate]` checks the current principal. Multiple authentication attributes are ORed. `[SignalsAuthorize]` accepts enum roles, uses the runtime process class name as a feature, and multiple authorization attributes are also ORed. See `ExecutionHandlers/AuthenticationHandler.cs`, `AuthorizingHandler.cs`, and `Processing/Authorization/SignalsAuthorizeAttribute.cs`.

**FACT.** `PermissionManager.HasPermission` chooses role checking whenever its `roles` argument is non-null; provider-based feature permission checking is only the null fallback. Because the attribute always passes an array, `[SignalsAuthorize]` with zero role arguments evaluates `Any(...)` on an empty array and does not call the permission provider. See `Processing/Authorization/PermissionManager.cs`.

**OBSERVATION.** The zero-role behavior appears surprising for a feature-permission API and needs human confirmation before a later knowledge system treats role-less authorization as supported.

**FACT.** `Signals.Aspects.Security.Database` supplies database-backed user/role feature permissions. `Signals.Aspects.Auth.NetCore` supplies ASP.NET Core principal/cookie integration and `UseSignalsAuth`.

## Web API mechanism

**FACT.** `WebMediator` runs custom URL handlers, resolves an API process by route/type/method filters, handles `HEAD` and `OPTIONS`, binds input, executes through the process executor, and runs result handlers. Routes are conventionally `/api/{namespace-with-assembly-prefix-removed}/{class}`. See `Signals.Core.Web/Execution/WebMediator.cs` and `Filters/RouteFilter.cs`.

**FACT.** The current dispatcher executes process bodies only for `GET` and `POST`. Other verbs exist in attributes, filters, binders, generated documentation, and `OPTIONS` metadata but `ExecuteGetOrPostMethod` immediately returns an empty success for them.

**FACT.** Default binders are query for `GET`/`DELETE` and body for `POST`/`PUT`; custom binders include form/header. `SignalsParameterBindingAttribute` is read from the process type, and the binder cache is keyed only by process full name. See `WebMediator.cs` and `Processing/Input/Http/ModelBinding`.

**OBSERVATION.** `UrlTypeCache` is keyed only by raw path, although selection also depends on HTTP method. The first resolution for a path can therefore pin one process type for later methods sharing that path. Similarly, an `ANY` process's first default binder can be reused across later methods.

**FACT.** Result handlers support headers, CORS/CSP wrappers, output cache, files, XML, native `MethodResult<T>`, and JSON fallback. `DocsHandler` serves cached OpenAPI 2.0 JSON/YAML under `api/spec`. See `Signals.Core.Web/Execution/CustomContentHandlers` and `Execution/ExecutionHandlers`.

**OBSERVATION.** Server output-cache keys contain the process full name and selected query values, but not the request body, user identity, or query-key names. `IsCachedFactoryFilter` also resolves `IHttpContextWrapper` globally while handling a cache hit rather than using its method argument. These details materially constrain safe use for personalized or POST responses.

## Dependency injection and bootstrapping

**FACT.** `SystemBootstrapper` is a process-wide static service-container facade. `ConfigurationBootstrapper` registers configured aspects, framework services/contexts, the `ProcessRepository`, and every discovered concrete process. `SystemBootstrapper.Init` additionally scans for `[Export]` types. `[Import]` is property injection. See `Signals.Aspects.DI/SystemBootstrapper.cs`, `PropertyInjector.cs`, and `Signals.Core/Configuration/Bootstrapping/ConfigurationBootstrapper.cs`.

**FACT.** Autofac and SimpleInjector type registrations use their transient defaults; DotNetCore uses `AddTransient`. Instance overloads are true singleton instances in Autofac/SimpleInjector and transient descriptors returning the same captured object in DotNetCore. Configured aspect factories are invoked during bootstrap and their returned objects are passed to the instance overloads.

**OBSERVATION.** Thus process/context registrations are transient, while configured aspect objects behave as shared instances even under DotNetCore's nominal transient descriptor. This distinction matters for mutable providers such as in-memory cache and message channels.

**FACT.** Only properties are processed by the framework `PropertyInjector`; fields are not. Container-specific providers also select `[Import]` properties. Static global bootstrap and static configuration singletons mean tests in one process can influence one another unless isolated.

## Configuration

**FACT.** `BaseConfiguration<T>` exposes a static `Instance` and `UseProvider`; providers validate objects using DataAnnotations. File configuration reads JSON and optionally reloads on access but does not update. MsSql configuration creates its table/initial row when needed and can read/update serialized configuration. See `Signals.Aspects.Configuration` and the File/MsSql extensibility projects.

**FACT.** `ApplicationBootstrapConfiguration` requires application configuration and a DI registration service, accepts optional aspect configurations, scans specified assemblies, and sets `JsonConvert.DefaultSettings` when configured. Web/background fluent configurations turn provider configurations into aspect instances. See `Signals.Core/Configuration/Bootstrapping` and both hosting bootstrap projects.

## Data access and transactions

**FACT.** Signals has no general application repository, ORM, unit-of-work, or transaction abstraction. Database code in the repository belongs to particular aspects (configuration, audit, localization, storage, messaging, security, benchmarking). Application projects choose their own persistence approach.

**RECOMMENDATION.** The later developer knowledge system should keep application data-access guidance separate from framework facts and derive it only after human review of Boilerplate and production tradeoffs.

## Caching

**FACT.** `ICache` provides set/get/invalidate with `CacheEntry` absolute or sliding expiration. `InMemoryCache` uses a per-instance concurrent dictionary. `RedisCache` serializes `CacheEntry` through Newtonsoft JSON. See `Signals.Aspects.Caching` and its InMemory/Redis implementations.

**OBSERVATION.** An entry with neither expiration time nor policy resolves to `DateTime.MinValue` and is immediately expired. Provider defaults normally fill both, but hand-built entries depend on provider configuration.

**OBSERVATION.** On a Redis cache hit, `Get` calls `Set(entry)`, whose `InvokeSet` resets both `CreatedOn` and `LastAccessedOn`. This also extends nominal absolute expiry. On an expired Redis entry, `Get` calls `Invalidate`, while `Invalidate` calls `Get` before deletion; that path is recursive. See `Signals.Aspects.Caching.Redis/RedisCache.cs` and `Caching/Entries/CacheEntry.cs`.

## Messaging and distributed reliability

**FACT.** `IMessageChannel` exposes asynchronous publish/subscribe/close operations. Available providers are Azure Service Bus and MsSql, the latter supporting broker or long polling. See `Signals.Aspects.CommunicationChannels`.

**OBSERVATION.** `ServiceBusMessageChannel` creates clients/senders/processors but does not dispose the client/sender created per operation. Its static `CreatedChannels` key contains only the unprefixed channel name, so multiple differently configured instances in one process can share incorrect creation state. It completes a peek-lock message after invoking the synchronous action. A faulted `VoidResult` from distributed `Work` is not an exception and therefore does not prevent completion.

**OBSERVATION.** MsSql startup recovery reads all pending rows and executes them without first using `GetAndLockSystemMessageById`. The normal lock method performs a `SELECT` then conditional `UPDATE` in one default transaction without explicit update locks and returns the selected record even if the update affected no row. Multiple workers may therefore race; this is an inference from SQL semantics and requires concurrency testing. See `MsSqlMessageChannel.cs` and its `BrokerProcessor`/`LongPollingProcessor`.

## Error, logging, auditing, and critical handling

**FACT.** Without automatic strategy handling, `ErrorManagingHandler` catches exceptions and converts them to system-fault results. With a strategy, it consumes the strategy result and likewise converts the final exception. Polly supplies retry/circuit/timeout strategy construction. See `ExecutionHandlers/ErrorManagingHandler.cs` and `Signals.Aspects.ErrorHandling.Polly`.

**FACT.** Error logging logs system faults at fatal and business/specification faults at info, including process chain and payload chain. Auditing wraps execution and records originator, process, description, correlation id, and payload. Both are optional providers.

**FACT.** `CriticalNotifyingHandler` invokes registered critical callbacks and optionally emails addresses from `[Critical]` when an exception escapes inner execution, then rethrows so error management can convert it. It does not notify for an ordinary returned fault.

## Execution context and ancillary mechanisms

**FACT.** `IBaseProcessContext` exposes logger, audit provider, authentication/authorization, storage, cache, permission manager, localizer, benchmarker, current principal, and mediator. API and distributed contexts add HTTP/channel concerns; recurring contexts add log-provider concerns. See `Processes/Base/BaseProcessContext.cs` and the type-specific contexts.

**FACT.** Storage providers include file, database, and Azure. Localization providers include file and database. Logging providers include NLog and Serilog. Auditing uses Audit.NET; benchmarking and security have database providers. SMTP wrapping, whitelisting, cryptography, Newtonsoft serialization, reflection/attribute caches, and process benchmarking are common supporting mechanisms.

## Testing support and limits

**FACT.** The source has xUnit provider/core tests under `Signals/src-extensibility/20 Tests`. `Mediator.For<TProcess>()` permits resolving a process and replacing injectable properties in tests. `WebMediator.Dispatch` accepts an `IHttpContextWrapper`, supporting constructed HTTP contexts. Specifications can be instantiated directly but auto-bootstrap their imports.

**FACT.** The checked-in Wiki records a restore blocker caused by stale solution paths. This analysis did not build or restore the protected repositories because that would write `obj`/`bin` files inside them.

**INFERENCE.** The static container, static configuration providers, global Newtonsoft defaults, static reflection/route caches, and static per-type locks make parallel test isolation a material concern even where individual classes are injectable.
