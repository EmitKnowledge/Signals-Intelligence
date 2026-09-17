# Dependency rules

## Rule of direction

Source dependencies point toward stable application policy. Runtime composition points from hosts to selected adapters.

```mermaid
flowchart BT
    Common["Common"]
    Config["Configuration"]
    Resources["Resources"]
    Domain["Core.Domain"]
    Contracts["Core.Contracts"]
    Processes["Core.Processes"]
    Repositories["Infrastructure.Repositories"]
    Integrations["Integrations.Provider"]
    Web["Host.Web"]
    Worker["Host.Worker"]
    Migrator["Host.Migrator"]

    Domain --> Common
    Contracts --> Domain
    Contracts --> Common
    Processes --> Contracts
    Processes --> Domain
    Processes --> Common
    Processes --> Config
    Repositories --> Contracts
    Repositories --> Domain
    Repositories --> Common
    Repositories --> Config
    Integrations --> Contracts
    Integrations --> Common
    Integrations --> Config
    Web --> Processes
    Web --> Domain
    Web --> Config
    Web --> Resources
    Web --> Repositories
    Web --> Integrations
    Worker --> Processes
    Worker --> Config
    Worker --> Resources
    Worker --> Repositories
    Worker --> Integrations
    Migrator --> Config
```

Arrows mean “may reference,” not “must reference.” Keep every project at the smallest dependency set it actually needs. `Common`, `Configuration`, and `Resources` are independent sibling foundations; they do not depend on Core, Infrastructure, or Hosts.

## Allowed application references

| From | May reference | Reason |
|---|---|---|
| `App.Common` | No application project | Lowest-level technical utilities |
| `App.Configuration` | No application project | Shared typed configuration shape |
| `App.Resources` | No application project | Deployable static content |
| `App.Core.Domain` | `App.Common` only when necessary | Stable domain model remains independent |
| `App.Core.Contracts` | Domain; narrowly Common | Ports speak in Core-owned types |
| `App.Core.Processes` | Domain, Contracts, Common, Configuration | Use cases consume inward ports and typed settings |
| `App.Infrastructure.Repositories` | Contracts, Domain, Configuration, Common | Persistence implements inward contracts |
| `App.Integrations.<Provider>` | Contracts, Configuration, Common | Provider adapter implements an inward port |
| `App.Web` | Core, Configuration, Resources, required implementations | HTTP adapter plus composition root |
| `App.Worker` | Core, Configuration, Resources, required implementations | Background composition root |
| `App.Migrator` | Configuration and migration-only libraries | Small schema-evolution host |
| Tests | Only projects necessary for the boundary under test | Verification is allowed to look inward/outward deliberately |

The Boilerplate's `App.Core.Processes` reference to concrete `App.Configuration` is allowed because that configuration assembly is dependency-light and contains typed documents, not infrastructure. Prefer a narrow Core contract when a setting is dynamic, substitute-specific, or likely to make a business process depend on provider mechanics.

## Forbidden references

- Domain must not reference Contracts, Processes, Infrastructure, Integrations, Hosts, or Signals hosting packages.
- Contracts must not reference Processes, Infrastructure implementations, provider projects, or Hosts.
- Core Processes must not reference Web, Worker, Migrator, concrete repositories, or concrete integrations.
- Repository implementations must not reference Core Processes or Hosts.
- Integration adapters must not reference Core Processes or Hosts.
- One provider integration must not reference another provider implementation. Cross-provider workflow belongs in Core through two contracts.
- Web DTOs must not leak into Core contracts, repositories, or integration adapters.
- Hosts must not be referenced by any non-test application library.
- `App.Common`, `App.Configuration`, and `App.Resources` must not become reverse-dependency shortcuts back into feature code.

## Runtime inversion

Core Processes declare properties such as:

```csharp
[Import]
public IPatientRepository PatientRepository { get; set; }
```

Infrastructure supplies the implementation:

```csharp
[Export(typeof(IPatientRepository))]
internal sealed class PatientRepository : IPatientRepository
{
    // Dapper/SQL implementation
}
```

The host references both assemblies and includes them in the Signals bootstrap scan. This host reference to Infrastructure does not authorize endpoint code to call the concrete repository. It exists to compose the runtime graph.

Use one exported implementation per contract in a scanned graph. `[Import]` is property-based; an imported field is not injected. Do not resolve repositories through `SystemBootstrapper` from ordinary application code.

## Process dependency rules

- A top-level host invokes an entry process through the host mediator.
- A process invokes a logical child with `Continue`/`ContinueWith`, not by calling `Auth`, `Validate`, `Handle`, `Work`, or `Sync` directly.
- Check every required child result before reading its payload or starting dependent side effects.
- Process composition preserves correlation and stack metadata but does not share a database transaction.
- A process may import several contracts for orchestration. If one local invariant spans statements, place an atomic operation behind one repository contract rather than assuming the process creates a unit of work.
- A process must not pass `Context` or host state into Domain, repository, or integration contracts.

## DTO and model dependency rules

The same real-world concept can have several deliberately separate representations:

| Representation | Owner | May know |
|---|---|---|
| Public request/response DTO | Web endpoint | Transport names, serialization, `IDtoData`, Domain/Core mapping |
| Core process request/result model | Core Processes | Domain vocabulary and port contracts |
| Domain entity/value object | Core Domain | Domain state and pure behavior |
| Repository persistence row/map | Infrastructure Repository | Database columns and storage types |
| Provider-neutral integration model | Core Contracts | Capability vocabulary |
| Provider wire DTO | Provider Integration | External JSON/SDK protocol |
| Distributed transient data | Core Processes | Small versionable identifiers/immutable execution data |

Mapping points are explicit boundaries. Avoid inheritance between public DTOs, provider DTOs, and entities merely to reduce properties. The Boilerplate's `ApiQueryOptions : QueryOptions` is an acceptable small example, but composition/explicit mapping is safer once public and Core versions may evolve independently.

## Configuration dependency rules

- Configuration types and files live centrally in `App.Configuration`.
- Every executable selects sources and precedence before Signals bootstrap.
- Core may read stable application settings but must not select file versus database providers.
- Database connection details are consumed by repository implementations; external endpoints/credentials are consumed by the matching integration adapter.
- Secrets are supplied by the deployment environment or secret manager and bound/referenced at startup; source-controlled JSON is not a secret store.
- Configuration does not call Core. A Core process decides what a configured value means for a use case.

## Host dependency rules

Web and Worker are composition roots and may reference concrete implementation projects. Keep this permission localized to startup/registration code.

- Endpoint classes reference Core Processes and public/Core mapping types, not Infrastructure implementations.
- Worker lifecycle code references bootstrap/provider abstractions, not business repositories.
- Migrator references only what its migrations require.
- Host-specific process assemblies, when used, may reference Core but not repository/integration implementations directly; the executable still composes those implementations.

## Package boundaries

- Domain should use only essential value libraries; it does not need `Signals.Core` merely because the application uses Signals.
- Core Processes reference `Signals.Core` and process-related packages.
- Web references `Signals.Core.Web` and HTTP/auth hosting aspects.
- Worker references `Signals.Core.Background`, scheduler, and chosen channel aspects.
- Infrastructure references Dapper and the required underlying database driver packages. Dapper is the only permitted ORM/application data-access library; do not add any alternative.
- Each provider integration references only that provider's transport/SDK packages.

This makes provider replacement and test substitution visible at the project-reference level.

## Architecture enforcement

Add `App.Architecture.Tests` once the solution has more than a few projects. At minimum, verify:

- Forbidden project references are absent.
- Every concrete repository/integration adapter implements a Core contract.
- No `ApiProcess` exists outside a Web/host-process assembly.
- No concrete `BusinessProcess`/`DistributedProcess` exists in Infrastructure.
- No Core assembly references ASP.NET, Dapper, RestSharp, or provider SDK namespaces.
- Repository database operations use Dapper, and embedded SQL declarations are local to the repository methods that execute them.
- `[Import]` is applied to properties, not fields.
- The production scan graph has exactly one `[Export]` per contract.
- Distributed process names are unique in each worker scan set.
- Public route/process names are unique and stable.

## Legacy handling

When changing an existing application, distinguish a physical legacy layout from a dependency violation. A repository project under a solution folder named `Domain` may still have correct project references; moving it has low value unless ownership is genuinely confused. Conversely, a Core project that directly references an SDK is a real boundary violation even if its folder name looks canonical.

Do not perform broad folder migrations while implementing one feature. Add the new dependency in the canonical direction, introduce a Core port around legacy code when needed, and migrate callers incrementally.

## Evidence

- [`Canonical solution structure`](canonical-solution-structure.md)
- [`Dependency injection`](../framework/dependency-injection.md)
- [`Process composition`](../framework/process-composition.md)
- [`Configuration and bootstrap`](../framework/configuration.md)
- [`Data access`](../framework/data-access.md)
- [`Source provenance`](../../metadata/SOURCES.md)
