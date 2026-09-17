# Pattern: Application startup and host lifecycle

## Projects inspected

All Web, Worker, migration, and test hosts in A, B, C, D, F, G, H, I, J, and K, plus Signals-Boilerplate. Deep comparisons: Boilerplate Web/Worker startup, F's distinct Web/Worker graphs, B's environment-selected channel, and H's general/printer worker hosts. Reconciled with [`application-startup.md`](../../docs/architecture/application-startup.md).

## Implementation A — separate Web and Worker composition roots (Signals-Boilerplate)

### Files/classes and architecture

- Web [`Signals.Startup.cs`](<../../../upstream/Signals-Boilerplate/30 Hosts/01 Web/App.Web/Signals.Startup.cs>) loads host/domain configuration, selects Web aspects/providers, sets serialization, discovers assemblies, and bootstraps before dispatch.
- Worker [`BackgroundServiceService.cs`](<../../../upstream/Signals-Boilerplate/30 Hosts/02 Worker/App.Worker/BackgroundServiceService.cs>) is an `IHostedService` that loads background configuration, supplies scheduler/channel/cache/log/localization providers, scans the Core/adapters, and starts Signals.
- [`Program.cs`](<../../../upstream/Signals-Boilerplate/30 Hosts/02 Worker/App.Worker/Program.cs>) owns Generic Host construction.

Advantages: each executable visibly owns configuration and concrete adapter selection; the Worker does not host Web middleware; distributed serialization is configured. Concerns: scan discovery still uses output files/prefixes rather than marker types; `StopAsync` and `Dispose` are empty; all configured objects live in process-wide static state.

## Implementation B — mature host-specific provider graphs (Project F)

F web [`Signals.Startup.cs`](<../../../production/Project-F/30 Client/32 Web and Api/App.Client.Web/Signals.Startup.cs>) and worker [`Signals.Startup.cs`](<../../../production/Project-F/30 Client/31 Background/App.Client.Background.Service/Signals.Startup.cs>) independently select configuration, logging, auditing, benchmarking, caching, channel, task registry, serialization, assemblies, culture, and critical-error callbacks.

Advantages: Web and Worker responsibilities are separate; operational aspects are explicit; serializer/culture compatibility is deliberate. Concerns: `App.*.dll` scanning is broad; the Worker startup clears all locks and registers callbacks as global side effects; lifecycle shutdown is not visible in this static startup module.

## Implementation C — several specialized workers with Web-like configuration (Project H)

H general [`BackgroundService/Service.cs`](<../../../production/Project-H/30 Client/32 Background/App.Client.BackgroundService/Service.cs>) and freight-label printer host each bootstrap their own executable. The general Worker loads integration, background, domain, application, Web, and Web API configurations, selects Service Bus and task registry, and scans all `App.*.dll` files.

Advantages: deployment boundaries can scale and operate independently; specialized hardware/work can have a dedicated host. Concerns: Worker loads unnecessary Web configuration; broad scanning can duplicate registrations; `StopAsync`/`Dispose` are empty; static serializer/culture mutations increase test/order coupling.

## Differences

All three treat executables as composition roots, but scan scope and lifecycle discipline vary. Boilerplate is structurally clearest; F best demonstrates deliberate aspect selection; H proves the value of multiple Workers while also showing provider/configuration overreach. B's environment-selected MS SQL versus Service Bus channel is a legitimate host choice only when serializer and behavior parity are tested.

## Signals mechanisms involved

`ApplicationBootstrapConfiguration`/`BackgroundApplicationBootstrapConfiguration`, `SystemBootstrapper`, registration service, assembly discovery, task registry, message channel, cache/log/localization/error/auth aspects, serializer settings, culture, and provider shutdown.

## Relationship to Boilerplate

Boilerplate establishes the Web/Worker split and startup order. The architecture guidance deliberately strengthens it: prefer marker-based assembly lists, validate configuration/imports at startup, configure only used aspects, test scan graphs, and implement graceful Worker shutdown rather than copying the scaffold's empty method.

## Candidate preferred approach

Make every executable one composition root: load and validate typed configuration with documented precedence; select only host-required aspects; set one compatible serializer before dispatch/subscription; scan explicit marker assemblies with exactly one export per contract; bootstrap once; start requests/subscriptions/schedules only afterward; and on cancellation stop intake, drain bounded in-flight work, and close scheduler/channel/provider resources. Keep Migrator bootstrap minimal.

## Possible legacy approaches

Scanning every output DLL, loading the Web provider set into Workers, configuration/provider selection in Core, self-HTTP between colocated hosts, implicit migrations at every host start, full Signals bootstrap for simple schema changes, empty production shutdown, and startup-time global side effects without tests.

## Confidence

**Confidence: HIGH.** Production startup code, current framework constraints, Boilerplate, and explicit architecture guidance agree on ownership; provider-specific shutdown APIs still require implementation review.

## Questions requiring human judgement

- Which deployed Workers require bounded drain versus immediate shutdown?
- Which host scan graphs intentionally support extension-by-prefix rather than an explicit marker list?
- Are Web and Worker serializer/channel configurations tested for rolling-version compatibility?
