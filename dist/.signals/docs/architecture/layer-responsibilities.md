# Layer responsibilities

## Guiding rule

Place code in the layer that owns the decision, not the layer that happens to have the data first. HTTP receives input, Core decides what the application should do, and adapters perform database or external-system mechanics.

The canonical request flow is:

```text
transport policy -> application/business policy -> port -> adapter mechanics
App.Web          -> App.Core.Processes        -> Contracts -> Infrastructure/Integration
```

## Common

`App.Common` contains small, stable, technical helpers that are useful across otherwise independent projects: clock conversions, encoding, URL/string utilities, and localization helpers.

It may contain:

- Pure helpers without application workflow decisions.
- Cross-layer primitives that cannot reasonably be owned by Domain or one adapter.
- Extension methods whose dependencies remain light.

It must not contain:

- Patient, order, user, or other feature policy.
- Repository interfaces or implementations.
- Configuration singletons, host initialization, or provider clients.
- A miscellaneous `Helpers` collection used to evade ownership decisions.

Prefer a feature's own layer when only that feature uses the code.

## Configuration

`App.Configuration` owns typed configuration documents, nested configuration elements, validation annotations, and deployable configuration files. Keep it independent so Web, Worker, repositories, integrations, Migrator, and tests can all load the same shape.

It may contain:

- `EnvironmentConfiguration`, `DomainConfiguration`, and feature/provider configuration elements.
- Stable keys, DataAnnotations, and recursive validation metadata.
- Environment-specific JSON copied to host output.

It must not contain:

- The host's aspect/provider selection or assembly scan.
- Request-specific or tenant-specific state.
- Secret values committed as source-controlled defaults.
- Business branching. Configuration supplies values; a Core process or Domain object interprets their business meaning.

The host owns provider selection and load order. For runtime-replaceable policy dependencies, expose a narrow contract in Core Contracts instead of spreading static configuration reads throughout Core.

## Resources

`App.Resources` owns non-code artifacts such as localized validation text, process messages, mail templates, and page content. It is copied into host outputs and configured by the host.

Resource lookup mechanics belong in Common or an adapter; decisions about which notification to send belong in Core.

## Core Domain

`App.Core.Domain` is the application's stable model: entities, value objects, enums, identifiers, and pure domain behavior. A reusable query/options model may live here when it is genuinely part of the application's internal contract, as `QueryOptions` does in the Boilerplate.

It may contain:

- Aggregate/entity state and pure invariant-preserving methods.
- Value objects and domain enums.
- Base entity contracts.
- Domain-owned internal query concepts that contain no HTTP or SQL vocabulary.

It must not contain:

- `ApiProcess`, HTTP context, `IDtoData`, route, status-code, cookie, or claims logic.
- Dapper, SQL, connection strings, external SDKs, or provider wire models.
- Signals bootstrap or optional aspect selection.
- Repository implementations.

Domain is not a folder name for every application project. Concrete persistence and integrations remain outward even if a legacy solution groups them under `20 Domain`.

## Core Contracts

`App.Core.Contracts` defines the ports that Core Processes require from the outside world.

Repository abstractions live under `Repositories`; integration/capability abstractions live under `Integrations/<Capability>`. Provider-neutral request and response models needed by those interfaces live beside the interface.

Good contracts:

- Describe application capabilities: `IPatientRepository.Search`, `INotificationGateway.Send`, `IPatientRegistry.Find`.
- Use Domain or provider-neutral Core types.
- Expose aggregate-level atomic operations when an invariant spans multiple statements.
- State not-found, conflict, partial-result, and failure semantics.

Contracts must not expose:

- `IDbConnection`, Dapper rows, raw SQL fragments, `HttpResponseMessage`, RestSharp results, or provider SDK types.
- Host DTOs or `HttpContext`.
- Concrete configuration/provider types unless configuration itself is the declared capability.

An interface's physical location is determined by who consumes it. A port needed by Core belongs in Core Contracts even though Infrastructure implements it.

## Core Processes

`App.Core.Processes` owns reusable application use cases and business decisions. This is the normal home of:

- `BusinessProcess` commands, queries, calculations, and orchestration.
- `DistributedProcess` foreground behavior, transient message shape, and background `Work` behavior.
- Recurring business jobs and their schedules unless deliberately extracted into a host-process assembly.
- Feature specifications and process-owned request/result models.
- Required child composition and explicit fail-fast, compensating, or best-effort policy.

Use the lifecycle deliberately:

- `Auth`: request-aware access decisions that are not covered by class authentication/role attributes.
- `Validate`: business preconditions before side effects.
- `Handle`: the query, state transition, or orchestration.
- `Map`/`Work`: compact deferred contract and idempotent/revalidated background behavior.
- `ShouldExecute`/`Sync`: scheduled gating and work.

Core Processes may import repository and integration contracts. They must not import concrete repository/integration classes, provider SDKs, Web DTOs, middleware, or host startup.

## Infrastructure repositories

`App.Infrastructure.Repositories` implements Core repository contracts. It owns:

- Connections, method-local SQL, Dapper calls/maps/type handlers, projections, and storage-specific query translation.
- Parameterization and allow-listed mapping from an internal query contract to database fields.
- Secret-free entity projection and persistence mapping.
- An explicit local transaction when one repository operation must update one aggregate atomically.
- Translation of storage exceptions into a stable contract where appropriate, without losing diagnostic detail.

Repositories do not decide:

- Whether an actor may perform a use case.
- Which workflow step comes next.
- Whether an email is required after a write.
- Whether a business status transition is allowed, except by enforcing a database constraint or atomic predicate supplied by Core.

Database constraints are still mandatory for uniqueness and concurrency-sensitive invariants. A pre-write Core specification improves errors but cannot replace a storage constraint.

## Integration adapters

`App.Integrations.<Provider>` implements a provider-neutral Core contract. It owns:

- HTTP/gRPC/SDK calls, authentication headers, endpoints, serialization, and provider wire DTOs.
- Provider response validation and conversion to the Core contract.
- Redacted technical telemetry, timeouts, and operation-appropriate retry mechanics.
- Provider-specific pagination, throttling, and error translation.

It does not own:

- The business decision to call the provider.
- Cross-provider orchestration or local/remote compensation policy.
- Public Web DTOs.
- Domain entities shaped to match a provider response.

Retries for mutations require an idempotency decision in Core/application design; an adapter must not blindly apply a read retry policy to writes.

## Web host and API processes

`App.Web` is both an executable host and the HTTP adapter. An `ApiProcess` lives under `Endpoints/<Feature>` because it owns transport concerns:

- Route and HTTP method metadata.
- Binding and `IDtoData` sanitization.
- Authentication/role attributes at the public boundary.
- Reading the principal and deriving trusted actor/tenant fields.
- Transport-shape validation.
- Mapping public DTOs to Core requests and Core results to public responses.
- Calling a Core process with `Continue`, checking faults, and preserving result metadata.

It must not contain the reusable business implementation, direct SQL, provider calls, or high-level workflow policy. A no-business health/diagnostic endpoint may stay host-only; a feature endpoint should normally delegate to Core even if it begins small.

Public request/response DTOs live with the endpoint, usually in `Endpoints/<Feature>/Dtos`. They are allow-listed views of the public contract, not aliases for persistence entities.

## Worker host

`App.Worker` owns process lifetime and composition for message subscriptions and schedules. It loads Worker configuration, chooses the message channel and task registry, supplies the scan set, bootstraps once, and shuts providers down gracefully.

The Worker does not duplicate `Work`/`Sync` business logic. Those processes normally remain in Core so that the worker is a replaceable host. A separate `App.Worker.Processes` assembly is an intentional large-application variant, but it remains host-adjacent and must compose Core capabilities.

## Migrator host

`App.Migrator` owns ordered schema changes and migration execution. Migrations may use database configuration and migration-only helpers. They must not become runtime repositories or a place to repair ordinary business data on every host start.

Use the smallest bootstrap needed. Loading Web authentication, messaging, caching, or scheduling for a schema migration creates irrelevant startup dependencies.

## Tests

Tests mirror the boundary being proved:

- Domain tests prove pure invariants.
- Process tests prove lifecycle, specifications, orchestration, mapping, and faults.
- Repository integration tests prove SQL, mapping, constraints, and transaction behavior.
- Integration contract tests prove provider translation and failure handling.
- Web integration tests prove route, binding, sanitization, security, and response mapping.
- Architecture tests prove dependency and placement rules.

See [`testing-architecture.md`](testing-architecture.md).

## Where validation belongs

| Rule | Owner | Example |
|---|---|---|
| Input can be bound and has a valid public shape | Web API process/DTO | Required query object, bounded string length |
| Untrusted text is sanitized | Web input DTO | Patient search term and nested filters |
| Referenced resource exists | Core process specification | Appointment exists before edit rules evaluate |
| Caller can access/modify the resource | Core `Auth` specification/policy plus repository scope | User may edit the appointment without disclosing another tenant's resource |
| Reusable state or complex business precondition | Core process specification | Appointment is editable and the requested slot satisfies scheduling rules |
| Pure entity invariant | Domain object/value object | Date range end cannot precede start |
| Race-sensitive invariant | Database constraint/atomic repository method | Unique patient external id |
| Provider response conforms to its protocol | Integration adapter | Required remote patient identifier exists |
| Configuration is complete | Configuration model at host startup | Connection string/endpoint required |
| Request-independent execution gate | Signals guard | Feature disabled for this deployment |

Sanitization is not validation. Validation must be side-effect free. Guards are not a substitute for request-aware validation or authorization: they do not receive typed input and run before normal logging/auditing.

## Where business decisions must not be placed

Do not hide business decisions in:

- API DTO conversion operators or sanitizers.
- ASP.NET middleware, `Program`, `Startup`, or `Signals.Startup`.
- SQL mapping code, generic repository bases, or database row mappers.
- Provider-specific integration clients.
- Configuration getters.
- Mail/template rendering helpers.
- Worker `IHostedService` lifecycle methods.
- Tests or migrations as the only executable form of a rule.

Some enforcement necessarily exists at multiple boundaries: an API can reject malformed input, Core states the business rule, and the database prevents a race. That is defense in depth, not duplicated ownership.

## Packaged references

- [`Business processes`](../framework/business-processes.md)
- [`API processes`](../framework/api-processes.md)
- [`Validation and guards`](../framework/validation.md)
- [`Configuration and bootstrap`](../framework/configuration.md)
- [`Source provenance`](../../metadata/SOURCES.md)
