# Application startup

## Startup ownership

Every executable is a composition root. It owns:

- Configuration source selection and precedence.
- Signals and provider packages used by that executable.
- The explicit assembly roots, project-reference hygiene, and verified effective discovery graph.
- Registration of concrete repositories/integrations behind Core contracts.
- Serialization compatibility.
- Web middleware or Worker lifetime.
- Startup validation and graceful shutdown.

No library project bootstraps the application as a side effect. Bootstrap once per process.

## Canonical code split

Keep startup in three conceptual parts even when modern hosting combines them in fewer physical files:

| Part | Responsibility |
|---|---|
| `Program.cs` | Create the .NET host, select the host startup module, build, and run |
| `Startup.cs` or host builder module | Register ordinary host services and configure the HTTP/Worker pipeline |
| `Signals.Startup.cs` / `SignalsBootstrap.cs` | Load typed Signals/application configuration, construct aspect/provider configuration, declare scan assemblies, and bootstrap Signals |

The current Boilerplate uses `Program` + ASP.NET `Startup` + `SignalsStartup` for Web and a Generic Host + `IHostedService` for Worker. That separation is canonical. The specific ASP.NET `Startup` API is not mandatory: a modern `WebApplicationBuilder` may be used if the same ownership remains visible and testable.

## Startup sequence shared by hosts

1. Establish the base directory and environment selector.
2. Load `EnvironmentConfiguration`.
3. Resolve the environment-specific configuration directory.
4. Load required Signals configuration:
   - `ApplicationConfiguration` for every Signals host;
   - `WebApplicationConfiguration` for Web;
   - `BackgroundApplicationConfiguration` for Worker.
5. Load application `DomainConfiguration` and any separately owned typed configuration.
6. Validate required values and fail startup clearly. Do not wait for the first request/job.
7. Create the selected `IRegistrationService` and bridge ordinary .NET services into it where required.
8. Construct only the aspects needed by this executable: logging, cache, localization, auth/security, storage, messaging, scheduler, error strategy, auditing, benchmarking, and so on.
9. Set one consistent Newtonsoft/NodaTime serialization policy before Web results or distributed messages use it.
10. Supply deliberate assembly roots, verify their effective one-hop discovery graph, and bootstrap Signals once.
11. Start accepting Web requests or start Worker subscriptions/schedules.
12. On shutdown, stop accepting work, close scheduler/channel/provider resources, then let the host exit.

Configuration and the Signals container are process-wide static state. Startup order is correctness, not cosmetic organization.

## Assembly discovery

Prefer an explicit root list based on marker types:

```csharp
var assemblies = new[]
{
    typeof(Core.Processes.AssemblyMarker).Assembly,
    typeof(Infrastructure.Repositories.AssemblyMarker).Assembly,
    typeof(Integrations.PatientRegistry.AssemblyMarker).Assembly,
    typeof(Web.Endpoints.AssemblyMarker).Assembly
}.Distinct().ToArray();
```

If marker types do not exist, add empty internal/public marker classes in the relevant assembly. The exact visibility depends on how the host references them.

In current 4.x source, a marker array is not the complete discovery set. All three discovery paths inspect each supplied root plus that root's directly referenced assemblies. The closure is one hop, not recursive. Their filters differ:

| Discovery path | Effective one-hop set and filter |
|---|---|
| Processes | `ProcessRepository` calls `LoadAllTypesFromAssembly` for every root, then registers concrete `IBaseProcess<>` implementations found in roots or their direct references. |
| Convention-selected aspect implementations | `ApplicationBootstrapConfiguration` uses the same root-plus-direct-reference helper, filters type full names to the `Signals` prefix, then selects implementations such as authentication/authorization managers. |
| Application `[Export]` implementations | `SystemBootstrapper.AutoRegister` examines all types in every root and its direct references, without the `Signals` namespace filter, then requires one export per definition type. |

Therefore an omitted adapter marker can still be discovered when any supplied root directly references that adapter assembly. Conversely, a process/export reachable only through a reference-of-a-reference is not guaranteed to be discovered. Treat “exact scan graph” as the verified effective graph, not merely the explicit marker array.

Control composition with both the root list and project references. A host/composition assembly must not directly reference unused provider implementations or test doubles. When two executable hosts require different implementations, keep their outward references separate or introduce host-specific composition assemblies rather than expecting marker omission to select one.

The Boilerplate loads DLLs using exact names and controlled prefixes. That is acceptable when the project graph is intentionally extensible and a bootstrap test proves the resulting set. Do not copy the older production pattern of scanning every output DLL: unrelated test/provider assemblies can create duplicate exports, accidental processes, or startup side effects.

The effective discovery graph must include:

- Every concrete process the host can dispatch, subscribe, or schedule.
- Every `[Export]` implementation used by those processes.
- Required Signals provider/aspect assemblies.
- Web API process assemblies in Web.
- The shared distributed process/transient assembly in both Web publisher and Worker consumer.

It must not include:

- Test doubles in production.
- Unused provider implementations for the same contract.
- Other executable hosts merely because their DLL is present.
- Migration assemblies unless the running host actually needs them.

Add a startup test that enumerates the actual process and `[Export]` candidates reached from every root and direct reference, asserts required and forbidden types, resolves representative processes, and verifies one export per contract. Test the effective graph separately for each host.

## Web host

### Service registration

The Web host normally:

- Registers Razor/static/MVC services needed by the application.
- Configures ASP.NET authentication before Signals auth integration.
- Configures data protection and durable key storage appropriate to deployment.
- Populates the chosen DI adapter, then calls the host's Signals bootstrap method.

The Boilerplate returns the `AutofacServiceProvider` constructed by `services.AddSignals()`. Preserve the selected adapter's required registration order.

### Signals composition

Configure:

- Web/Core application configuration.
- Authentication and authorization/security providers.
- Cache only if required; remember that `/api/spec` expects a cache provider in current source.
- Logging/localization/error handling.
- Message channel only if this host publishes distributed work.
- Serialization settings compatible with workers.
- Web endpoint, Core process, repository, integration, resource, and required Signals assemblies.

Web endpoint classes do not register concrete repositories themselves. Assembly scanning/composition is centralized here.

### Middleware

The exact order depends on the ASP.NET version, but preserve these responsibilities:

1. Environment-appropriate exception behavior and HSTS.
2. HTTPS and proxy/forwarded-header policy where deployed.
3. Culture/localization selection.
4. Static/API-documentation endpoints as required.
5. Signals authentication middleware.
6. Signals Web dispatch.

Add security headers, CORS, forwarded headers, and observability according to deployment. Do not place feature decisions in middleware.

The Boilerplate enables synchronous request IO for compatibility. Treat this as a framework/host compatibility setting, not general permission to introduce blocking IO outside the synchronous Signals lifecycle.

## Worker host

The Worker is a Generic Host with a narrow lifetime service or startup module. It normally:

- Loads application/background/domain configuration.
- Configures DI, logging, localization, cache, message channel, error strategy, and task registry.
- Configures the approved persistent recurring log/claim/lease provider when multi-instance no-overlap is required; select that protocol through the [reliability design gate](reliability-design-gate.md).
- Sets compatible serialization.
- Bootstraps the process/export assemblies.
- Starts distributed subscriptions and recurring schedules through Signals background bootstrap.
- Sets an explicit default culture only where unattended work needs it.

Do not copy the entire Web provider set automatically. A Worker usually needs no cookie authentication, Web security middleware, Swagger, data protection, or Web endpoint assembly.

### Shutdown

The host must honor its cancellation token and close/stop the selected channel and scheduler where their APIs require it. Allow in-flight work a bounded grace period defined by operations. The Boilerplate's empty `StopAsync` is a minimal sample, not a canonical production shutdown policy.

Do not store business state in the `IHostedService`. It starts infrastructure; `DistributedProcess.Work` and recurring/Core processes own application work.

## Migrator host

The Migrator should:

1. Load only environment and database/application configuration it needs.
2. Validate the target database identity and connection.
3. Discover migrations from an explicit migration assembly.
4. Apply or deliberately roll back to the requested version.
5. Return a non-zero exit code on failure and preserve diagnostic detail.

Full Signals bootstrap is optional. The Boilerplate builds a base Signals bootstrap before migration, but new migrators should do this only when migrations use Signals-managed imports or serialization. Avoid requiring message brokers, auth stores, cache servers, or external integrations for a database schema operation.

Migrations must not run implicitly in every Web/Worker startup unless deployment policy explicitly requires and serializes that behavior.

## Configuration source policy

Use a documented precedence, for example:

```text
checked-in non-secret defaults
< environment-specific file
< deployment environment / mounted secret reference
< explicit command-line override (approved tools only)
```

Signals file configuration does not itself provide a secret store. Do not commit production passwords/tokens. If database-backed configuration is used for operator-managed domain settings, make its bootstrapping database and failure behavior explicit.

Avoid `ReloadOnAccess` for frequently read values unless per-access IO and concurrency behavior are intended. Do not call `Update` on a file provider.

## Aspect selection

Configure an aspect because the host uses it, not because it appears in another application's startup:

| Aspect | Typical Web | Typical Worker | Notes |
|---|---:|---:|---|
| DI | Yes | Yes | One adapter and one process-wide container |
| Logging/error handling | Yes | Yes | Expected faults remain typed results |
| Localization | Often | Often | Required for localized validation/messages |
| Authentication | Yes | Usually no | Worker has no user principal by default |
| Authorization/security | As required | Rarely | Recurring attributes do run; distributed `Work` security does not |
| Cache | If used | If used | Provider behavior and isolation must be tested |
| Message channel | Publisher only | Consumer/publisher as needed | Same distributed contracts/serialization |
| Task registry | No | When recurring processes exist | No registry, no schedules |
| Auditing/benchmarking | By policy | By policy | Redact payloads and understand pre-pipeline gaps |

Optional aspects can be `null` in process context. Either make an aspect mandatory through startup validation/tests or make consuming code handle absence.

## Multiple hosts and deployments

Separate hosts are intentional when they have different scaling, trust, resource, or operational requirements. Examples include Web, general Worker, print Worker, and migration/administrative tools.

Each host must own:

- Its scan set and exactly one implementation per Core contract.
- Its configuration/provider choices.
- Its schedule/subscription ownership.
- Its graceful shutdown.
- Compatibility with shared distributed message contracts.

Do not share a static bootstrapped container across executable processes conceptually; each process initializes its own. Do not make one Worker call another host's internal HTTP API when both can share a Core contract/process, unless the network boundary is a deliberate service boundary.

## Startup verification

At minimum, automated startup tests should prove:

- Required typed configuration loads and nested validation runs.
- Representative Web, business, distributed, and recurring processes are discovered.
- Each required `[Import]` resolves.
- Duplicate `[Export]` implementations fail the test graph.
- Web and Worker serializers are compatible for distributed messages.
- The Web route/spec starts with the selected cache/docs providers.
- Worker schedules/subscriptions register exactly once.
- Shutdown closes providers cleanly.
- Production does not scan test or unused provider assemblies.

Run differently bootstrapped host tests serially or in separate processes because Signals configuration, container, serializer defaults, and caches are static.

## Intentional differences and legacy deviations

| Shape | Classification | Reason |
|---|---|---|
| ASP.NET `Startup` or modern builder with separate Signals module | Intentional alternatives | Hosting syntax differs; composition responsibilities remain the same |
| Separate `Web.Processes`/`Background.Processes` from executables | Intentional at scale | Narrows host/test scans while retaining layer ownership |
| Environment-selected MsSql vs Service Bus channel | Intentional with tests | Runtime topology is a host/deployment choice |
| File plus database typed configuration | Intentional with precedence | Deployment and operator-owned settings have different lifecycles |
| Treat marker omission as exclusion while a supplied root still references the assembly | Legacy deviation | Current one-hop discovery can still register its processes/exports |
| Scan every `*.dll` in output | Legacy deviation | Accidental discovery and duplicate registration risk |
| Configuration/provider selection inside Core | Legacy deviation | Reverses deployment ownership |
| Worker calls its own Web API | Legacy workaround | Adds unnecessary network/auth/TLS failure modes |
| Global TLS certificate-validation override | Prohibited legacy deviation | Weakens security process-wide |
| Empty Worker shutdown | Boilerplate scaffolding | Does not establish production provider lifecycle |
| Full Web-like bootstrap in Migrator | Legacy unless required | Adds unrelated dependencies and side effects |

## Evidence

- [`Canonical solution structure`](canonical-solution-structure.md)
- [`Signals configuration`](../framework/configuration.md)
- [`Signals dependency injection`](../framework/dependency-injection.md)
- [`Signals distributed processes`](../framework/distributed-processes.md)
- [`Signals recurring processes`](../framework/recurring-processes.md)
- [`Boilerplate Web Signals startup`](<https://github.com/EmitKnowledge/Signals-Boilerplate/blob/f578caa3c3c85563ca95857aa1c5a53c9f1beae1/30%20Hosts/01%20Web/App.Web/Signals.Startup.cs>)
- [`Boilerplate Worker`](<https://github.com/EmitKnowledge/Signals-Boilerplate/blob/f578caa3c3c85563ca95857aa1c5a53c9f1beae1/30%20Hosts/02%20Worker/App.Worker/BackgroundServiceService.cs>)
- [`Source provenance`](../../metadata/SOURCES.md)
