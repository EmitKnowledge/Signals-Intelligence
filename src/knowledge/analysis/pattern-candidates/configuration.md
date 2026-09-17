# Pattern: Configuration

## Projects inspected

All production repositories and Signals-Boilerplate. Deep comparison: Boilerplate host startup, B environment-selected channels, F web/worker provider sets, H mixed file/database configuration, and J/K startup. Reconciled with [`application-startup.md`](../../docs/architecture/application-startup.md), [`dependency-rules.md`](../../docs/architecture/dependency-rules.md), and [`layer-responsibilities.md`](../../docs/architecture/layer-responsibilities.md).

## Implementation A — host composition root with typed provider groups (Boilerplate, F)

### Files/classes and architecture

Boilerplate [`Signals.Startup.cs`](<../../../upstream/Signals-Boilerplate/30 Hosts/01 Web/App.Web/Signals.Startup.cs>) composes application, database, API, auth, logging, and other framework providers. F web [`Signals.Startup.cs`](<../../../production/Project-F/30 Client/32 Web and Api/App.Client.Web/Signals.Startup.cs>) and worker [`Signals.Startup.cs`](<../../../production/Project-F/30 Client/31 Background/App.Client.Background.Service/Signals.Startup.cs>) use file providers for deployment/application/domain/integration settings and SQL-backed providers where runtime data warrants it.

Advantages: host-specific runtime choices are explicit; Core imports configuration contracts; providers can be validated at startup. Concerns: overlapping sources need precedence rules; provider objects are effectively shared under the static bootstrapper; host configurations can drift.

## Implementation B — environment-selected infrastructure (Project B)

B [`Startup.Signals.cs`](<../../../production/Project-B/06 Clients/01 Web/WebApi/Startup.Signals.cs>) selects an MS SQL distributed channel in development and Service Bus elsewhere while registering layered file configuration. This makes topology environment-aware, but behavior can differ significantly between development and production.

## Implementation C — mixed durable domain configuration (Project H)

H [`Startup.Signals.cs`](<../../../production/Project-H/30 Client/31 Web/App.Client.Web/Startup.Signals.cs>) uses file configuration alongside SQL-backed price-matrix configuration. H's integration [`BaseClient.cs`](<../../../production/Project-H/20 Domain/26 Integrations/App.Domain.Integrations/Infrastructure/BaseClient.cs>) also contains hardcoded Economic configuration, showing drift away from the composition root.

## Differences

File/environment providers fit deployment settings and secret references; database providers fit operator-managed domain settings. Hardcoded provider values and configuration reads deep in integrations weaken substitutability. Static global registration makes order and test isolation material. The architecture rules clarify that Core Processes may reference the dependency-light typed Configuration project; a narrow Core contract is needed when the value is dynamic, substitute-specific, or exposes provider mechanics, not for every setting automatically.

## Signals mechanisms involved

`SystemBootstrapper`, configuration providers/contracts, assembly scanning, `[Import]/[Export]`, distributed channel selection, cache/log/auth providers, and host startup.

## Relationship to Boilerplate

Boilerplate supplies the clearest current composition-root organization. The architecture guidance confirms central typed configuration plus host-owned source/provider selection, documented precedence, startup validation, and minimum required aspect selection. Production extends it with environment and SQL providers but also shows why source ownership/precedence must be explicit.

## Candidate preferred approach

Register dependency-light typed configuration centrally and bind it once per host; separate deployment secrets/endpoints from operator-managed domain settings; validate nested required values before accepting work; document source precedence and environment topology; allow Core to read stable application policy from Configuration; introduce a narrow Core contract for dynamic/substitutable/provider-shaped settings; and isolate incompatible static provider graphs in tests.

## Possible legacy approaches

Hardcoded external credentials/settings, service-locator reads throughout business code, configuration/provider selection inside Core, migrations that bootstrap the full application without need, silent fallback values, `ReloadOnAccess` for hot paths without an IO/concurrency decision, and environment branches that are never parity-tested.

## Confidence

**Confidence: MEDIUM.** Secret stores and deployment manifests are outside the inspected source.

## Questions requiring human judgement

- What is the authoritative source and precedence for each setting family?
- Which environment differences are intentional rather than test gaps?
- How are secrets injected and rotated in deployed hosts?
