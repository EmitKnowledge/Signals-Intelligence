# Canonical Signals solution structure

## Status and evidence policy

This is the canonical structure for new applications built on the current Signals 4.x framework. It is a target architecture, not a claim that every existing application already conforms.

The evidence order used to define it is:

1. Current Signals Boilerplate structure and current Signals 4.x behavior.
2. Current framework constraints documented under [`.signals/docs/framework`](../framework/overview.md).
3. Production applications as evidence for scale, useful extensions, and failure modes.

Production frequency does not override the Boilerplate. A deliberate difference from the Boilerplate is called out below and must have a framework, testability, security, reliability, or operational justification.

## Canonical layout

Replace `App` with the product or bounded-context name. The numeric folders organize the solution; they are not part of namespaces.

```text
00 Solution/
  App.sln

01 Common/
  App.Common/

02 Configuration/
  App.Configuration/
    Application/
    Database/
    Integrations/
    Localization/
    Notifications/
    Web/
    configs/
      environment.config.json
      development/
      qa/
      production/

03 Resources/
  App.Resources/
    system.resources/

10 Core/
  01 Domain/
    App.Core.Domain/
      <Feature>/
  02 Contracts/
    App.Core.Contracts/
      Repositories/
      Integrations/
  03 Processes/
    App.Core.Processes/
      Generic/Specification/
      <Feature>/
        Specification/
        Models/                 # only when the process needs its own contract

20 Infrastructure/
  01 Repositories/
    App.Infrastructure.Repositories/
      Base/
      _Db/
      <Feature>/
  03 Integrations/
    App.Integrations.<Provider>/
      Contracts/                # provider wire models, internal where possible
      <Capability>/

30 Hosts/
  01 Web/
    App.Web/
      Endpoints/
        Base/Dtos/
        <Feature>/
          Dtos/
      Program.cs
      Startup.cs                # or equivalent modern host setup
      Signals.Startup.cs
  02 Worker/
    App.Worker/
      Program.cs
      Signals.Startup.cs        # or a narrowly named hosted bootstrap service
  03 Migrator/
    App.Migrator/
      Migrations/
      Program.cs

40 Tests/
  App.Core.Domain.Tests/
  App.Core.Processes.Tests/
  App.Infrastructure.Repositories.IntegrationTests/
  App.Integrations.<Provider>.ContractTests/
  App.Web.IntegrationTests/
  App.Architecture.Tests/
```

Small applications may combine test projects or omit an unused production project. They must preserve the same ownership and dependency direction. Do not create empty layers merely to match the tree.

## Architectural flow

```mermaid
flowchart LR
    HTTP["HTTP request"] --> API["Web ApiProcess + transport DTO"]
    API -->|"Continue + mapped request"| BP["Core BusinessProcess"]
    BP --> DOMAIN["Domain model and rules"]
    BP --> PORT["Core repository/integration contract"]
    REPO["Infrastructure repository"] -->|implements| PORT
    EXT["Provider integration adapter"] -->|implements| PORT
    REPO --> DB[(Database)]
    EXT --> REMOTE["External system"]
    HOST["Web/Worker composition root"] -. "selects and scans" .-> API
    HOST -. "registers" .-> REPO
    HOST -. "registers" .-> EXT
```

The compile-time arrows point inward: Core knows contracts, not implementations. Runtime control can flow outward through an injected contract.

## Project roles at a glance

| Project | Owns | Must not become |
|---|---|---|
| `App.Common` | Small dependency-light technical helpers | A miscellaneous business-logic bucket |
| `App.Configuration` | Typed configuration documents and deployable configuration files | Host bootstrap or request state |
| `App.Resources` | Localization, templates, and static resources | Executable logic |
| `App.Core.Domain` | Entities, value objects, enums, pure domain behavior | SQL, HTTP, Signals hosting, or provider SDK code |
| `App.Core.Contracts` | Repository ports, integration ports, provider-neutral contract models | Concrete Dapper/HTTP implementations |
| `App.Core.Processes` | Reusable use cases, business decisions, specifications, distributed and normally recurring processes | HTTP binding or provider-specific transport code |
| `App.Infrastructure.Repositories` | Dapper persistence implementations, mappings, method-local SQL, local atomic operations | Business workflow policy or any ORM/application data-access library other than Dapper |
| `App.Integrations.<Provider>` | External-system adapter and provider wire protocol | Public API contract or domain model |
| `App.Web` | HTTP host, API processes, transport DTOs, middleware, composition | Reusable business implementation |
| `App.Worker` | Worker lifecycle and background composition | A duplicate business layer |
| `App.Migrator` | Schema evolution and migration execution | A full application host unless a migration truly needs it |
| Test projects | Verification at the corresponding boundary | Production utilities or shared mutable fixtures |

See [`layer-responsibilities.md`](layer-responsibilities.md) for the detailed rules and [`dependency-rules.md`](dependency-rules.md) for allowed references.

## Required placements

- Give each concrete process a separate `.cs` file whose filename matches the process class. Keep Domain entities, value objects, records, and other Domain types out of process files and process class bodies; define them in the Domain project in separate source files.
- A reusable `BusinessProcess` lives in `App.Core.Processes/<Feature>`.
- A `DistributedProcess` lives in `App.Core.Processes/<Feature>` because its foreground phase is a reusable business use case. Both Web and Worker must deploy and scan that assembly.
- A recurring process normally lives in `App.Core.Processes/<Feature>`. The Worker owns scheduling infrastructure, not the business operation.
- An HTTP `ApiProcess` lives in `App.Web/Endpoints/<Feature>`. It is a transport adapter.
- Repository interfaces live in `App.Core.Contracts/Repositories`.
- Repository implementations live in `App.Infrastructure.Repositories/<Feature>`.
- External integration interfaces and provider-neutral models live in `App.Core.Contracts/Integrations/<Capability>`.
- External provider implementations live in `App.Integrations.<Provider>`.
- Public request/response DTOs live with the Web endpoint. Process-owned requests live with the Core feature. Provider wire DTOs live in the provider adapter.
- Typed configuration lives in `App.Configuration`; the decision about which providers/files/aspects to activate lives in each host's composition root.

## Intentional variants

The following variations preserve the architecture when their reason is explicit:

- **Separate host process assemblies.** A large application may use `App.Web.Processes` and `App.Worker.Processes` beside thin executable hosts. This is useful for scan boundaries and host-focused testing, as seen in a mature production application. These assemblies still belong to the Host layer; Web API processes do not move into Core.
- **Several workers.** A printer, synchronization worker, or other independently deployed host may have its own project and composition root. Share Core use cases, not bootstrap state.
- **Auto or Proxy APIs.** `AutoApiProcess` is valid only for an intentionally public Core contract with no actor derivation, boundary policy, or response mapping. `ProxyApiProcess` is valid when typed mapping is essentially the whole adapter. Explicit APIs remain the default.
- **Database-backed typed configuration.** This is valid for operator-managed settings. Deployment endpoints and secret references normally remain host/file/environment owned. Precedence must be documented.
- **Repository-local transactions.** The Boilerplate is connection-per-operation, but a repository method may own an explicit local transaction when one aggregate invariant spans statements. Signals supplies no unit of work, so this is a justified reliability extension.
- **Dedicated integration projects.** Give each distinct external-system boundary its own provider project. Keep several related capabilities in that project when they belong to the same provider; do not group unrelated external systems in one generic Infrastructure assembly.

## Deliberate refinements to the Boilerplate

These rules intentionally strengthen, rather than copy, a Boilerplate example:

- Prefer globally descriptive process class names such as `SearchPatients` and `GetPatientDetails` over repeated `List` and `Details`. Current Signals uses the unqualified process type name for authorization features and the default process name for channels/locks, so generic names can collide.
- Prefer an explicit assembly list based on marker types over scanning every output DLL. The Boilerplate's name/prefix filter is acceptable for a controlled application graph, but the scan set must be tested.
- Add real layered tests. The Boilerplate's integration-test project demonstrates bootstrap only and contains no behavioral tests.
- Implement graceful Worker shutdown for schedulers and channels where the selected providers require it. The Boilerplate's empty `StopAsync` is scaffolding, not a shutdown policy.
- Keep migrations on the smallest required bootstrap surface. Full Signals/provider bootstrap is justified only when migration code actually uses those services.

## Legacy deviations: understand, do not copy

Existing production code may contain these shapes. They are not canonical for new work:

- Concrete repositories or integrations grouped under a folder named `Domain`, even when they are separate projects.
- Configuration split across Core, Infrastructure, and Clients without one documented ownership and precedence model.
- Provider-specific HTTP models, SDK types, or external configuration leaking into Core.
- Remote HTTP adapters named `Repository` when they do not provide repository semantics. Prefer `Client`, `Gateway`, or `Integration`.
- API processes that call repositories directly for business behavior.
- Core processes that depend on Web/HTTP types or accept public DTOs merely for convenience.
- Worker jobs that call the application's own HTTP endpoint instead of composing a Core process.
- Broad output-directory scanning, global TLS validation callbacks, hardcoded provider settings, and swallowed or ignored child faults.
- Empty/commented tests treated as coverage, or test projects referencing a different Signals major version accidentally.
- Partial `*Processes` container classes and old 1.x attributes copied into current applications without a compatibility requirement.

Do not mass-move a production application simply to match this tree. Preserve public routes, message names, configuration keys, and operational behavior; migrate boundaries incrementally when a feature changes.

## Packaged references

- [`Signals developer overview`](../framework/overview.md)
- [`Layer responsibilities`](layer-responsibilities.md)
- [`Dependency rules`](dependency-rules.md)
- [`Source provenance`](../../metadata/SOURCES.md)
