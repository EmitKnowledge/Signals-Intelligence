# Signals documentation review

## Scope and method

This review compares every Markdown topic in `Signals-Wiki/` with the current source in `Signals/`. “Aligned” means the described mechanism exists and its important execution shape matches source; it does not mean every edge case is documented.

Labels: **FACT** is source/document text, **OBSERVATION** is a comparison, **INFERENCE** needs confirmation, and **RECOMMENDATION** is a follow-up for later work rather than final policy.

## Coverage map

| Wiki area | Source checked | Assessment |
|---|---|---|
| Processes and business lifecycle | `Signals-Wiki/1.-Processes.md`, `1.1-Business-process.md`; `Signals.Core/Processes/Base`, `Business` | Broadly aligned |
| API processes/hosting | `1.2-API-process.md`, `3.-Hosting.md`; `Signals.Core.Web/Execution` | Aligned on the GET/POST limitation; custom binding example is inconsistent |
| Distributed processes/channels | `1.3-Distributed-process.md`, `2.8-Communication-channels.md`; `DistributedProcess.cs`, background bootstrap, channel providers | Lifecycle aligned; delivery/failure semantics materially underdocumented |
| Recurring processes/scheduling | `1.4-Recurring-process.md`, `2.11-Scheduled-tasks.md`; recurring classes, FluentScheduler provider | Broadly aligned; default no-overlap scope is underdocumented |
| Guards | `1.5-Guards.md`; guard attribute/handler | Strong alignment, including pipeline bypass warning |
| DI | `2.1-Dependency-injection.md`; core DI and three providers | One material lifetime overstatement |
| Configuration | `2.2-Configuration.md`, `6.-Configuration-reference-and-examples.md`; core/File/MsSql providers | Broadly aligned |
| Logging/auditing | `2.3-Logging.md`, `2.4-Audit-trailing.md`; execution handlers/providers | General description overstates “every” failure/call |
| Localization/storage/cache | `2.5`–`2.7`; contracts/providers | Public shape aligned; provider edge cases absent |
| Authentication/authorization/security | `2.9`, `2.10`; auth/security providers and execution handlers | Public shape aligned; zero-role behavior absent |
| Error handling/benchmarking | `2.12`, `2.13`; handlers and providers | Broadly aligned |
| Architecture/import/export | `5.-Architecture-and-solution-structure.md`, `7.-Import-and-export-extensions.md`; project tree and extension packages | Broadly aligned |
| Testing | `4.-Testing.md`; mediator/web APIs and test projects | Repository description useful; samples contain compile/type errors |

## Where documentation matches implementation particularly well

**FACT.** The Wiki explicitly describes the foreground and background handler order, the `Auth` → `Validate` → `Handle` lifecycle, the fact that distributed `Work` does not run guards, and the fact that recurring wrappers do run the foreground pipeline. These statements match `Processing/Execution/ProcessExecutor.cs`, `DistributedProcess.cs`, and `RecurringTaskWrapper.cs`.

**FACT.** The Wiki correctly warns that the current web dispatcher executes only `GET` and `POST`, even though other verbs exist in enums, binding tables, and OpenAPI generation. See `1.2-API-process.md`, `3.-Hosting.md`, and `5.-Architecture-and-solution-structure.md` versus `Signals.Core.Web/Execution/WebMediator.cs` (`ExecuteGetOrPostMethod`).

**FACT.** `1.5-Guards.md` closely matches source: class-only, non-inherited, multiple attributes, `Activator` construction, context/argument passing, code-specific error response, and bypass of later logging/auditing.

**FACT.** The provider lists, required host configuration documents, process discovery, conventional routes, result types, configuration validation, and background discovery are substantially consistent with source.

## Explicit discrepancies

### Custom parameter-binding attribute is shown on the wrong class

**FACT (documentation).** `Signals-Wiki/1.2-API-process.md` says to put `SignalsParameterBindingAttribute` on the request DTO and shows `[SignalsParameterBinding(typeof(FromForm))]` on `UploadMetadataDto`.

**FACT (implementation).** `WebMediator.ExecuteGetOrPostMethod` calls `processType.GetCachedAttributes<SignalsParameterBindingAttribute>()`. It never inspects the request DTO type. The attribute permits any class, so the example compiles but is ignored at runtime. References: `Signals/src/15 Hosting/Signals.Core.Web/Execution/WebMediator.cs`; `Signals/src/10 Core/Signals.Core/Processing/Input/Http/ModelBinding/SignalsParameterBindingAttribute.cs`.

**OBSERVATION.** The attribute must be on the API process class for current source behavior.

### DI lifetime statement is too broad

**FACT (documentation).** `Signals-Wiki/2.1-Dependency-injection.md` states both all `[Export]` types and all internally registered Signals aspects are transient.

**FACT (implementation).** Exported implementation types, processes, contexts, mediator, factory, and executor use type registrations with transient defaults. Configured aspect factories are invoked during bootstrap, and the returned object is passed to the instance-registration overload. Autofac and SimpleInjector register that object as an instance. DotNetCore labels the descriptor transient but its factory returns the same captured instance. References: `Signals.Core/Configuration/Bootstrapping/ConfigurationBootstrapper.cs`; the three `Signals.Aspects.DI.*/RegistrationService.cs` implementations.

**OBSERVATION.** “All aspects are transient” is behaviorally false for configured logging, cache, channel, localization, storage, authentication, authorization, scheduling, permissions, and benchmarking objects.

### Testing examples are not valid against the shown API

**FACT (documentation).** In `Signals-Wiki/4.-Testing.md`, the unit example stores `Mediator.For<MyProcess>().With(request)` in `result`, then assigns `var response = result.Result`, then accesses `response.IsFaulted` and `response.Result`. `With` returns the process result synchronously; if that is `MethodResult<int>`, the intermediate `.Result` is the `int`, so the later members do not exist.

**FACT (implementation).** `Mediator.For<TProcess>()` returns a process instance and the `With` extension synchronously dispatches it. `WebMediator.Dispatch` is asynchronous. References: `Signals.Core/Processes/Mediator.cs` and `MediatorExtensions.cs`.

**OBSERVATION.** The repository test inventory and restore warning in the Wiki remain useful, but the copyable examples cannot compile as written.

### Consumer-defined process-type example crosses internal boundaries

**FACT (documentation).** `Signals-Wiki/1.-Processes.md` calls custom process types an advanced extension point for framework maintainers, then shows a derived `BaseProcess<TResponse>` overriding `internal BaseContext` and calling internal `BaseProcessContext.SetProcess`.

**FACT (implementation).** `BaseProcess<TResponse>.BaseContext`, `ExecuteProcess`, and `BaseProcessContext.SetProcess` are internal. A normal external application assembly cannot override/call those members.

**OBSERVATION.** The text’s “framework maintainers” qualification is important, but the example should not be interpreted as an application extension mechanism. Without friend-assembly access or source changes, it is not usable from a consumer project.

### “Every” logged/audited call is contradicted by pipeline order

**FACT (documentation).** `2.3-Logging.md` says every failed result or exception in a process is logged automatically. `2.4-Audit-trailing.md` says every process call is automatically audited.

**FACT (implementation).** Authentication, authorization, and guard handlers precede error logging and auditing and return immediately on failure. Those rejected calls do not reach either handler. `1.5-Guards.md` correctly documents this for guards, but the broader logging/auditing pages do not qualify their “every” statements. References: `ProcessExecutor.cs`, `AuthenticationHandler.cs`, `AuthorizingHandler.cs`, and `GuardsHandler.cs`.

**OBSERVATION.** This is both a documentation/source discrepancy and an internal documentation inconsistency.

## Material implementation behavior that the Wiki omits or understates

These are not always direct contradictions, but they would affect an experienced developer’s decisions.

### Distributed publish acknowledgement

**FACT.** The Wiki says the distributed process maps and publishes after successful foreground execution. It does not state that current `DistributedProcess.Execute` discards the `Task` returned by `PublishNotification`, or that a null channel leaves the foreground result successful.

**OBSERVATION.** The documented sequence is structurally correct but stronger delivery wording could be read as an enqueue guarantee that source does not provide.

### Background failure acknowledgement

**FACT.** `ServiceBusMessageChannel` invokes a synchronous subscriber action and then completes the message. Background execution normally converts exceptions into a faulted `VoidResult`; the bootstrap action does not throw based on that result. The Wiki describes provider mechanics but not this interaction.

**INFERENCE.** Many ordinary `Work` failures will be acknowledged rather than retried by Service Bus. This should be verified with a focused integration test before becoming a definitive operational statement.

### No-overlap scope

**FACT.** The Wiki explains default in-memory recurring logs and no-overlap checks. It does not emphasize that the default provider is static in-process memory and is not a cross-host lock.

**OBSERVATION.** “No overlap” can be read too broadly in a multi-instance deployment.

### Web route/binder caches

**FACT.** The Wiki documents route filtering and binders. It does not mention that `UrlTypeCache` is keyed only by raw URL although selection also considers HTTP method, or that the default binder cache is keyed only by process type.

**INFERENCE.** Applications with shared routes or `ANY` methods may receive order-dependent resolution/binding.

### Output-cache identity

**FACT.** The Wiki says keys use process type and optional `VaryByQueryParams`. Source uses only the selected query values (ordered by key), not the key names, request body, HTTP method, or current user. Client caching is emitted as `public`. References: `IsCachedFactoryFilter.cs` and `CacheResultHandler.cs`.

**OBSERVATION.** The Wiki describes the implemented key at a high level but does not make the personalization and POST-collision consequences visible.

### Redis expiry/invalidation

**FACT.** The caching page documents Redis, sliding/absolute policies, and defaults. It does not cover that `RedisCache.Get` re-saves an entry and resets `CreatedOn`, extending absolute expiry, or that expired `Get` → `Invalidate` → `Get` is recursive. References: `Signals.Aspects.Caching.Redis/RedisCache.cs` and `Caching/Entries/CacheEntry.cs`.

### Role-less authorization

**FACT.** The Wiki says `SignalsAuthorizeAttribute` accepts enum roles and delegates to permission checking. It does not state that an attribute with no roles passes a non-null empty array, causing `PermissionManager` to return `false` without consulting the permission provider.

**INFERENCE.** This may be an implementation defect or an intentionally unsupported form; human intent is required.

### MsSql channel concurrency

**FACT.** The Wiki documents pending/processing/processed rows and broker/long-poll strategies. Startup replay processes pending rows without first locking them. Normal locking selects and then conditionally updates in a default transaction without explicit locking hints. See `MsSqlMessageChannel.cs`.

**INFERENCE.** Multiple subscribers can plausibly execute the same row under races. A concurrency test is required to distinguish theoretical from observed behavior.

## Documentation quality observations

**OBSERVATION.** The Wiki appears to have been substantially refreshed for the 4.x source: it includes current project names, net10, guards, background pipeline distinctions, generated docs, current configuration tables, and known solution restore problems. It is not simply historical 1.x/2.x documentation.

**OBSERVATION.** Several pages mix conceptual guidance, API reference, runnable examples, and implementation caveats. The caveats are often accurate, but contradictions arise when older general prose says “every” or “automatic” and newer caveats describe exceptions.

**RECOMMENDATION.** Before deriving final Codex instructions, have framework maintainers decide intended behavior for: custom binding placement, role-less authorization, distributed publish acknowledgement, background retry/acknowledgement, output-cache identity, Redis invalidation, and cross-instance recurring locks. Frequency in production code cannot resolve those framework-intent questions.
