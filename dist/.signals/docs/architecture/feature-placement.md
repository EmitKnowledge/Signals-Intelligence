# Feature placement

## Placement decision

For each piece of a requirement, ask what kind of concern it is:

1. **Public HTTP representation or actor extraction?** Put it in Web: API process and transport DTO.
2. **Reusable business decision, command, query, or orchestration?** Put it in Core Processes.
3. **Stable domain state or pure behavior?** Put it in Core Domain.
4. **Capability Core needs from storage or another system?** Define the abstraction in Core Contracts.
5. **SQL/database mechanics?** Implement it in Infrastructure Repositories.
6. **External protocol/SDK mechanics?** Implement it in a provider Integration project.
7. **Deployment/runtime selection?** Put typed shape in Configuration and selection/bootstrap in the Host.
8. **Schema evolution?** Put it in Migrator.
9. **Verification?** Put the test beside the boundary it proves under `40 Tests`.

One requirement usually crosses several layers. “Keep features together” means use the same feature name in each owning layer; it does not mean collapse all concerns into one project.

## Example: add a new patient search endpoint

### Requirement

Add an authenticated endpoint that searches patients by name and status, scopes results to the caller's organization, returns a page plus total count, and never exposes clinical/internal fields.

### Normal participating files

```text
10 Core/01 Domain/App.Core.Domain/
  Patients/Patient.cs                         # existing or new stable entity/model
  Patients/PatientStatus.cs

10 Core/02 Contracts/App.Core.Contracts/
  Repositories/IPatientRepository.cs          # Search + count capability

10 Core/03 Processes/App.Core.Processes/
  Patients/SearchPatients.cs                  # BusinessProcess use case
  Patients/Models/SearchPatientsRequest.cs    # internal business/query contract
  Patients/Specification/
    IsValidPatientSearchSpecification.cs      # reusable business validation

20 Infrastructure/01 Repositories/App.Infrastructure.Repositories/
  Patients/PatientRepository.cs               # allow-list -> parameterized SQL

30 Hosts/01 Web/App.Web/
  Endpoints/Patients/SearchPatients.cs         # GET ApiProcess boundary
  Endpoints/Patients/Dtos/
    SearchPatientsDto.cs                       # public query DTO + sanitization
    PatientSummaryDto.cs                       # public response projection

40 Tests/
  App.Core.Processes.Tests/Patients/SearchPatientsTests.cs
  App.Infrastructure.Repositories.IntegrationTests/Patients/PatientSearchTests.cs
  App.Web.IntegrationTests/Patients/SearchPatientsEndpointTests.cs
```

Add configuration or integration files only if the requirement actually needs them. A local database search does not justify a new integration project or configuration key.

### Responsibility by layer

**Web API process**

- Declares `[SignalsApi(HttpMethod = SignalsApiMethod.GET)]` and the public security attributes.
- Accepts `SearchPatientsDto : IDtoData`; sanitizes the search string and nested untrusted filter values.
- Validates transport shape: DTO exists, supported public status value, sensible raw lengths.
- Reads the authenticated user and derives the trusted organization/tenant id. It never accepts that id from the client as authoritative.
- Maps to `SearchPatientsRequest` and calls `Continue<Core.Processes.Patients.SearchPatients>().With(request)`.
- Returns immediately on a fault, then maps results to `PatientSummaryDto` and copies `TotalCount`.

**Core process**

- Is the reusable `BusinessProcess<SearchPatientsRequest, ListResult<Patient>>` (or returns a Core-owned summary model when the entity is too broad).
- Repeats directly required authentication/authorization if the process can be dispatched independently under the application's trust policy.
- Validates page/page-size, supported business filters, and actor scope before querying.
- Normalizes one-based pagination and caps page size using application policy.
- Calls only `IPatientRepository`; it does not know Dapper or HTTP.
- Produces a typed not-authorized/invalid fault rather than an empty success that hides a policy failure.

**Repository contract**

- Exposes a capability using Core-owned types. It can return one result containing rows and total, or paired search/count methods with documented consistency semantics.
- Does not accept raw order-by SQL, column names, `HttpContext`, or the public DTO.

**Repository implementation**

- Uses Dapper for every database query/command and declares each SQL string locally inside the repository method that executes it.
- Maps a fixed set of filter/order identifiers to SQL expressions and parameterizes every value.
- Applies organization scope as a mandatory predicate separate from optional user filters.
- Uses the same predicate for data and count.
- Applies a deterministic order with a unique tie-breaker before paging.
- Selects only needed columns and does not hydrate/expose secret or clinical fields unnecessarily.

**Tests**

- Process: invalid page, cap behavior, mandatory caller scope, repository fault propagation, list/total mapping.
- Repository: name/status combinations, organization isolation, deterministic paging, identical count predicate, injection-like input treated as data.
- Web: route and GET binding, sanitation, unauthenticated/unauthorized response, client tenant spoof ignored, public projection and total count.

### What must not happen

- Do not put SQL or Dapper in the API/Core process.
- Do not let the API call `PatientRepository` directly.
- Do not place the tenant decision in a client-controlled filter.
- Do not return `Patient` directly as the public response merely because mapping is easy.
- Do not construct SQL field/order fragments from arbitrary DTO strings.
- Do not store SQL in fields, shared constants, query-holder classes/catalogs, or separate files. Dapper is the only permitted ORM/application data-access library; do not introduce any alternative database execution path.
- Do not page an unbounded in-memory list unless this is a measured, documented exception with defined total semantics.
- Do not use `AutoApiProcess` here: actor derivation, public DTO mapping, and response projection make the boundary non-transparent.

## Example: expose an existing Core lookup

### Requirement

Expose an existing `ListCountries` Core query as a public, non-personalized GET. Its request and result are already deliberately public, and no actor, boundary rule, or response transformation is needed.

### Placement

- Keep `ListCountries` in `App.Core.Processes/ReferenceData`.
- Add an API wrapper in `App.Web/Endpoints/ReferenceData`.
- `AutoApiProcess` is an intentional option only if the runtime result typing/documentation is adequate and the direct Core process is safe under the same trust model.
- Use `ProxyApiProcess` if a typed public response or simple mapping is required.
- Use an explicit `ApiProcess` as soon as authentication, locale, cache identity, compatibility mapping, or fault transformation appears.

Do not move the business query into Web simply because only one endpoint currently calls it.

## Example: integrate with a national patient registry

### Requirement

During patient registration, verify an external identity and retain the provider reference.

### Placement

```text
App.Core.Contracts/Integrations/PatientRegistry/
  IPatientRegistry.cs
  PatientRegistryLookupRequest.cs
  PatientRegistryLookupResult.cs

App.Integrations.NationalRegistry/
  NationalRegistryClient.cs
  Dtos/NationalRegistryLookupRequest.cs
  Dtos/NationalRegistryLookupResponse.cs

App.Configuration/Integrations/
  NationalRegistryConfigurationElement.cs

App.Core.Processes/Patients/
  RegisterPatient.cs
```

- Core decides when verification is required, how a mismatch affects registration, and whether provider failure is retryable to the user.
- The Core contract is provider-neutral.
- The adapter owns URL/authentication/serialization/status handling and maps its wire DTO to the Core result.
- The host loads the provider configuration and scans/registers the adapter.
- Provider credentials are deployment secrets, not committed domain configuration values.

Do not return `HttpResponseMessage` to Core or embed the registry SDK in Domain. Do not retry a non-idempotent provider mutation merely because the HTTP library supports retries.

## Example: create a patient and send a welcome notification later

### Requirement

Create the patient synchronously, then send a notification in the Worker.

### Placement

- `App.Web/Endpoints/Patients/RegisterPatient.cs`: public POST DTO, actor derivation, mapping.
- `App.Core.Processes/Patients/RegisterPatient.cs`: `DistributedProcess<RegisterPatientMessage, RegisterPatientRequest, MethodResult<Patient>>`.
- `App.Core.Contracts/Repositories/IPatientRepository.cs`: persistence port.
- `App.Infrastructure.Repositories/Patients/PatientRepository.cs`: atomic local creation.
- `App.Core.Contracts/Integrations/Notifications/INotificationSender.cs`: external capability.
- `App.Integrations.<Provider>`: notification implementation.
- `App.Worker`: scans Core process and integration assemblies and configures the channel.

`Map` should send the patient id and a version/operation key, not the full mutable patient graph. `Work` reloads current state, revalidates time-sensitive conditions, and is idempotent.

A successful foreground Signals result does not prove enqueue or background success in the current framework. If create-plus-notification intent must be durable, apply the [reliability design gate](reliability-design-gate.md). Reuse an approved repository-specific outbox/ledger/reconciliation contract or stop for a design decision; do not improvise one or hide the requirement in the message provider.

## Example: synchronize patients every hour

### Requirement

Pull remote patient changes on a schedule and update local state.

### Placement

- The recurring process normally lives in `App.Core.Processes/Patients/SynchronizePatients.cs`.
- The remote capability contract lives in Core Contracts and the provider client in `App.Integrations.<Provider>`.
- Local persistence remains behind `IPatientRepository` with its Infrastructure implementation.
- The Worker owns scheduler/channel/bootstrap configuration.
- When approved by the reliability design gate, durable cursor, claim/lease, attempt, and error state belongs in application storage behind that contract.

Use `NoOverlapRecurringProcess` only for the scope actually guaranteed by its log provider. The default is in-process, not cross-replica. For several Worker instances, apply the [reliability design gate](reliability-design-gate.md) and use only an approved atomic lease/claim or persistent-provider contract; otherwise stop at the design decision.

An intentional large-application variant may place the recurring adapter in `App.Worker.Processes`, especially when its schedule is host-specific. That process should still compose Core commands and contracts instead of owning provider/database mechanics.

Do not have the Worker call its own public HTTP API. That introduces routing, TLS, authentication, and availability failure modes without adding a business boundary.

## Example: add a configurable patient-search page limit

### Requirement

Operations must be able to cap page size per deployment.

### Placement

- Add a typed value to `App.Configuration`, with range validation and an explicit default.
- Each host loads and validates the configuration before Signals bootstrap.
- `SearchPatients` applies the cap in Core because “what page sizes the application permits” is application policy.
- If Core should not depend on a static configuration type, define a narrow `ISearchPolicy` in Core Contracts and bind an implementation in the host.
- Tests supply the value/contract explicitly.

Do not read an environment variable directly inside the process or enforce the cap only in the API; a non-HTTP caller must receive the same policy.

## Example: add a patient uniqueness rule

### Requirement

External patient id must be unique within an organization.

### Placement

- API validates only public input shape.
- A Core specification can check likely duplication and return a useful business error.
- Domain may normalize/encapsulate the external id if that is pure behavior.
- The repository writes through an atomic operation.
- A database unique constraint is the final concurrency-safe enforcement.
- Migrator adds the constraint and handles existing duplicates through an explicit migration plan.
- Process and repository integration tests cover both normal and concurrent/conflict behavior.

Do not rely on `Exists(...)` followed by `Insert(...)` as the only uniqueness mechanism.

## Example: change the patient table schema only

### Requirement

Add an indexed nullable `PreferredName` column without changing behavior yet.

### Placement

- Add a migration in `App.Migrator/Migrations`.
- Update Infrastructure mappings when the code begins reading/writing it.
- Update Domain only when `PreferredName` becomes part of domain state.
- Update API DTO/Core Processes only when a use case exposes or modifies it.

A schema change does not automatically require an endpoint, process, configuration key, or integration change.

## Example: health/readiness endpoint

### Requirement

Expose host readiness and selected provider connectivity.

### Placement

- HTTP representation belongs in Web/host health infrastructure.
- A pure process is unnecessary for static liveness.
- If readiness checks an application capability, define a narrow diagnostic contract and provider-specific implementation; keep credentials/results redacted.
- Do not run patient workflows or mutate business state from readiness probes.

This is one of the few endpoints that may legitimately remain host-only.

## Change checklist

Before completing a feature, verify:

- The API boundary owns public DTOs, sanitation, binding, actor extraction, and response mapping.
- Core owns business authorization, validation, state transitions, and orchestration.
- Core depends on abstractions, never concrete storage/provider code.
- Storage and provider models do not leak inward or into the public API.
- Required child faults are returned before payload access.
- Local atomicity is explicit; cross-system work records the reliability-gate outcome and uses no unapproved compensation/outbox/idempotency/retry protocol.
- Web and Worker explicit roots plus direct-reference closures include every required process/export and no unrelated implementation.
- Tests cover the layers that changed, including the real boundary for SQL, HTTP, messaging, or scheduling behavior.
- Public route names, configuration keys, distributed channel names, and message shapes are treated as compatibility contracts.

## Evidence

- [`Layer responsibilities`](layer-responsibilities.md)
- [`Dependency rules`](dependency-rules.md)
- [`Distributed processes`](../framework/distributed-processes.md)
- [`Recurring processes`](../framework/recurring-processes.md)
- [`Pattern index`](../patterns/index.md)
- [`Source provenance`](../../metadata/SOURCES.md)
