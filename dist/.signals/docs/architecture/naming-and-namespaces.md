# Naming and namespaces

## Base convention

Use one stable product or bounded-context prefix in place of the Boilerplate's `App`:

```text
<Product>.Common
<Product>.Configuration
<Product>.Resources
<Product>.Core.Domain
<Product>.Core.Contracts
<Product>.Core.Processes
<Product>.Infrastructure.Repositories
<Product>.Integrations.<Provider>
<Product>.Web
<Product>.Worker
<Product>.Migrator
```

Physical numeric folders (`10 Core`, `20 Infrastructure`) organize the solution only. Never include the numbers in namespaces.

Namespaces follow project plus feature folders:

```text
Care.Core.Domain.Patients
Care.Core.Contracts.Repositories
Care.Core.Contracts.Integrations.PatientRegistry
Care.Core.Processes.Patients
Care.Core.Processes.Patients.Specification
Care.Infrastructure.Repositories.Patients
Care.Integrations.NationalRegistry.Patients
Care.Web.Endpoints.Patients
Care.Web.Endpoints.Patients.Dtos
```

Do not preserve a misspelled Boilerplate or legacy identifier (`Localizaiton`, `Tranisent`, `Configuraiton`) as a convention. Correct new names; change an existing public/configuration/message identifier only through an explicit compatibility migration.

## Features

Use the same domain term across layers and normally use the plural feature folder for an entity collection: `Patients`, `Appointments`, `Users`. A true bounded capability may use a singular or activity name: `Billing`, `Authentication`, `PatientRegistry`.

Avoid organizational folders such as `Managers`, `Services`, `New`, `Misc`, or `Helpers` when the type has a clear feature owner.

## Process classes

Name a process as an action plus subject:

- Commands: `RegisterUser`, `CreatePatient`, `UpdatePatientContact`, `DeactivateSponsor`.
- Queries: `GetPatientDetails`, `SearchPatients`, `ListDueAlerts`.
- Orchestrations: `ScheduleWorkOrder`, `FinalizeAppointmentCreation`.
- Recurring work: `SynchronizePatients`, `ProcessDueAlerts`, `CleanExpiredTokens`.
- Distributed foreground/background use case: name the business operation, not the transport, for example `RequestPasswordReset`.

Do not suffix process types with `Process`; the base type and namespace already express that. Avoid bare `List`, `Details`, `Add`, `Edit`, or `Sync` in new code.

This is an intentional strengthening of the Boilerplate. Current Signals uses the unqualified process type name as the authorization feature and defaults `Name` to the class name for distributed channels and in-process locks. Repeated generic type names can therefore collide outside their namespace. Descriptive class names also make logs and execution stacks legible. An API adapter and its Core process may deliberately share the same action-subject name when they represent the same secured feature; unrelated operations must not share a generic feature/channel name accidentally.

If an existing public API already uses a generic class name, its namespace-derived route is a public contract. Do not rename it casually. Introduce a versioned endpoint or verify route compatibility; for a distributed process, coordinate publishers, workers, and existing channel messages.

## API process classes and routes

An explicit API adapter may use the same action-subject name as its Core process because its namespace distinguishes the type:

```text
Care.Web.Endpoints.Patients.SearchPatients
Care.Core.Processes.Patients.SearchPatients
```

Aliases in source should make composition clear when both are in scope. Do not add `Api` to every class solely to resolve an import ambiguity.

Signals routes derive from the endpoint type's full name after removing the assembly-name prefix and replacing dots with slashes. For example, in assembly `Care.Web`:

```text
Care.Web.Endpoints.Patients.SearchPatients
-> /api/endpoints/patients/searchpatients
```

Therefore endpoint namespaces and class names are public API design. Keep `Endpoints` and feature segments stable. Always declare `[SignalsApi(HttpMethod = SignalsApiMethod.GET|POST)]`; do not rely on `ANY`. With current source, only GET and POST execute endpoint bodies, so use GET for reads and POST for mutations until a verified framework change permits other verbs.

## Business request and result models

Prefer names that express the use-case contract rather than transport:

- `SearchPatientsRequest`
- `CreatePatientRequest`
- `PatientSearchCriteria`
- `PatientSummary`
- `CreatePatientOutcome`

Place these with the Core feature, commonly under `Models`, `Requests`, or `Results` once there is more than one type. Do not implement `IDtoData` unless the model is intentionally an API input; Core business inputs do not receive automatic sanitation.

Use `Dto` only for a boundary data-transfer type. Avoid calling entities or database rows DTOs.

## Web DTOs

Name public transport types by use and direction:

- `SearchPatientsDto` or, where input/output need distinction, `SearchPatientsRequestDto`.
- `PatientDto`, `PatientSummaryDto`, `PatientDetailsDto`.
- `RegisterUserDto`, `LoginUserDto`.

Place them under `App.Web.Endpoints.<Feature>.Dtos`. Inputs implement `IDtoData` and sanitize every untrusted nested string that requires cleaning.

For a stable shared transport primitive, use `Endpoints.Base.Dtos`, for example `ByIdDto` or `ApiQueryOptions`. Do not move a feature DTO to `Base` merely because two endpoints in the same feature use it.

## Domain types

Use singular nouns for entities/value objects and meaningful plural names for collections only when the collection is itself a concept:

- `Patient`, `Appointment`, `UserType`, `DateRange`.
- `PatientId` when a strongly typed identifier is justified.

Entity names must not include persistence or transport terms such as `PatientTable`, `PatientResponseDto`, or `PatientApiModel`.

## Repository contracts and implementations

Use `I<Aggregate>Repository` for application persistence owned around an aggregate or coherent capability:

```text
IPatientRepository
PatientRepository
```

Name methods in domain/query language: `GetById`, `Search`, `ExistsByExternalId`, `SaveContactDetails`. Prefer an aggregate-level method such as `CreateWithIdentifiers` when several statements must be atomic. Do not expose names such as `ExecutePatientSql` or `GetHttpResponse` through Core.

A generic `IRepository<TEntity>` may supply low-level common operations, as in the Boilerplate, but feature processes should depend on capability-specific contracts when behavior exceeds generic CRUD.

## External integration contracts and adapters

Name the Core port after the capability, not necessarily the vendor:

- `IPatientRegistry`
- `IPaymentGateway`
- `INotificationSender`

Use the provider name in the implementation project/type when it matters:

- `Care.Integrations.NationalRegistry`
- `NationalRegistryPatientClient : IPatientRegistry`

Provider-neutral models use capability names (`PatientRegistryRequest`, `PatientRegistryResult`). Provider wire models use provider/protocol names and remain internal where possible (`NationalRegistrySearchResponse`).

Do not call an HTTP client a repository by default. Some production applications use `IntegrationRepository`; retain that name only for compatibility or when the abstraction genuinely presents repository semantics. New remote adapters should use `Client`, `Gateway`, or `Integration` so latency, failure, and transaction differences remain visible.

## Specifications and guards

Name a specification as a positive predicate that reads naturally at the call site:

- `IsValidPatientSearchSpecification`
- `PatientExistsSpecification`
- `CanEditPatientSpecification`
- `AppointmentExistsSpecification`
- `UserCanEditAppointmentSpecification`
- `AppointmentCanBeEditedSpecification`
- `HasUniqueExternalIdSpecification`

Use `<Feature>/Specification` for feature rules and `Generic/Specification` only for truly generic shape rules such as `NotNullSpecification<T>`, matching the Boilerplate's physical convention.

Name guards after the admission condition, such as `FeatureEnabledGuard` or `AntiSpamGuard`. A request-dependent rule is a specification or Core authorization decision, not a guard.

Specification type names can become localization keys. Rename them only with the corresponding resource update.

## Configuration

Use one root configuration type per coherent document and `ConfigurationElement` for nested shapes where useful:

```text
DomainConfiguration
EnvironmentConfiguration
DatabaseConfigurationElement
PatientRegistryConfigurationElement
```

Configuration keys and file names are deployment contracts. Prefer lowercase environment directories (`development`, `qa`, `production`) and explicit host documents such as `web.application.config.json` and `background.application.config.json`, matching the Boilerplate.

Do not encode an environment name in a type (`ProductionDatabaseConfiguration`) when the shape is shared.

## Distributed and recurring names

- Distributed process class/default `Name` must be unique across the Worker scan set because it determines the channel name.
- Transient data should be named `<Operation>TransientData` or `<Operation>Message` and colocated with the process. Fix the Boilerplate typo; do not copy `Tranisent`.
- Include schema/version metadata in the application message contract when rolling upgrades require it.
- Recurring names describe the durable work, not the schedule. Use `ProcessDueAlerts`, not `DailyJob`.
- A schedule change must not require renaming a process/channel/feature.

## Host bootstrap names

Use conventional, discoverable names:

- `Program` for the entry point.
- `Startup` or a modern equivalent for ASP.NET service/middleware setup.
- `SignalsStartup` or `SignalsBootstrap` for the one host-owned composition module.
- `Worker`/`BackgroundService` for lifetime only, not `*Manager` containing business work.

If Web and Worker need shared bootstrap construction, share small configuration-builder helpers in a neutral hosting-support project only when drift is already a problem. Each executable must still declare its own selected aspects and scan set.

## Tests

Name test projects after the production boundary and test classes after behavior:

```text
Care.Core.Processes.Tests
SearchPatientsTests
SearchPatients_WhenPageSizeExceedsLimit_CapsPageSize
Care.Web.IntegrationTests
SearchPatientsEndpointTests
```

Avoid `BaseProcesses.Test.cs` as the only artifact. A bootstrap fixture is infrastructure, not a test.

## Evidence

- [`Canonical solution structure`](canonical-solution-structure.md)
- [`Signals processes`](../framework/processes.md)
- [`Signals API processes`](../framework/api-processes.md)
- [`Signals distributed processes`](../framework/distributed-processes.md)
- [`Source provenance`](../../metadata/SOURCES.md)
