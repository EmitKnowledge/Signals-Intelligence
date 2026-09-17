# Signals Boilerplate inventory

## Scope

`Signals-Boilerplate/` is the supplied reference application. It contains 12 projects, targets `net10.0`, and uses Signals `4.0.0` except `Signals.Core.Web` `4.0.1`. This inventory describes what is present; it does not turn every example choice into a final architectural rule.

## Solution structure and layer responsibilities

| Area/project | Observed responsibility | Direct dependency direction |
|---|---|---|
| `01 Common/App.Common` | Date/time, encoding, URL, localization, and serialization helpers | Utility packages and localization contracts; no application project dependency |
| `02 Configuration/App.Configuration` | Typed environment/domain/database/web/notification/localization configuration objects | Signals configuration contract only |
| `03 Resources/App.Resources` | Embedded/static application resources | No application project dependency |
| `10 Core/01 Domain/App.Core.Domain` | Entities, base entity contracts, user roles, and query options | No application project dependency |
| `10 Core/02 Contracts/App.Core.Contracts` | Repository and integration interfaces plus integration request/response contracts | Domain |
| `10 Core/03 Processes/App.Core.Processes` | Business/distributed/recurring processes and specifications | Common, Configuration, Domain, Contracts, Signals Core |
| `20 Infrastructure/01 Repositories/App.Infrastructure.Repositories` | Dapper/SQLinq repository implementations, mappings, and SQL connection helpers | Configuration, Domain, Contracts |
| `20 Infrastructure/03 Integrations/App.Integrations.Example` | Exported implementation of an external integration contract | Contracts |
| `30 Hosts/01 Web/App.Web` | ASP.NET Core host, Signals bootstrap, auth, middleware, API processes and API DTOs | Configuration, Resources, Domain, Processes, repository/integration implementations |
| `30 Hosts/02 Worker/App.Worker` | Generic worker host and background Signals bootstrap | Same composition dependencies as Web |
| `30 Hosts/03 Migrator/App.Migrator` | Simple.Migrations runner and schema migrations | Configuration |
| `40 Tests/App.Tests.Integration` | Signals test bootstrap placeholder | Configuration, Resources, Domain, Processes, repository/integration implementations |

References: all `.csproj` files under the paths above and `Signals-Boilerplate/00 Solution/App.sln`.

**FACT.** Dependencies mostly point inward through contracts: hosts compose implementations; repositories and integrations implement Core contracts; processes consume contracts. Domain has no application dependency.

**OBSERVATION.** The Processes project also references Common and concrete Configuration. This is pragmatic layering rather than a strictly infrastructure-independent domain/application core.

## Organisation conventions

### Processes

**FACT.** Business behavior is grouped by feature under `App.Core.Processes/<Feature>`. Each class derives from a Signals process type and implements the `Auth`, `Validate`, and `Handle` stages. Feature specifications are placed under `<Feature>/Specification`; generic specifications are under `Generic/Specification`.

**FACT.** HTTP adapters live separately under `App.Web/Endpoints/<Feature>`. Endpoints typically validate/map the transport DTO, obtain current-user context if required, then use `Continue<CoreProcess>().With(...)`.

**FACT.** The example contains business processes (`Users/Details`, `List`, `Login`), a distributed process (`Users/Register`), and a recurring process (`Users/SendWeeklyEmail`). API endpoint styles are explicit `ApiProcess`; the reference does not demonstrate `AutoApiProcess` or `ProxyApiProcess`.

### Repositories and integrations

**FACT.** Interfaces are in `App.Core.Contracts`, while implementations are `[Export]` classes in Infrastructure. `BaseDbRepository<T>` opens a new SQL connection inside each operation and uses Dapper, DapperExtensions, and SQLinq. `UserRepository` owns user-specific SQL and mapping behavior.

**FACT.** The example integration follows the same inversion: request/response/interface in Contracts and `[Export(typeof(IExampleIntegration))]` implementation in `App.Integrations.Example/ExampleIntegration.cs`.

**OBSERVATION.** There is no application unit of work. A multi-repository business process would not automatically share connection/transaction state. Repository methods may implement their own transaction where needed.

### DTOs

**FACT.** Transport DTOs are colocated with Web endpoints, mainly under `Endpoints/<Feature>/Dtos`. Input DTOs implement `IDtoData` and provide `Sanitize(HtmlSanitizer)`. Output DTOs may be in the same folder or directly under the feature endpoint folder. Business-process inputs can be domain entities or process-owned transient types.

**FACT.** Mappings are often expressed with implicit conversion operators on DTOs/entities. Examples are `RegisterUserDto` to `User` and `User` to `UserDto`.

### Configuration

**FACT.** Typed application configuration is centralized in `App.Configuration`; host-specific Signals bootstrap code remains in each host. JSON files are copied per environment (`development`, `qa`, `production`) and are selected after loading `env.json`. `DomainConfiguration` aggregates application/database/localization/notification/web elements and uses DataAnnotations for required values.

**FACT.** The Signals framework’s own `ApplicationConfiguration`, `WebApplicationConfiguration`, and `BackgroundApplicationConfiguration` are loaded from those application files in host bootstrap code.

### Hosts and bootstrap

**FACT.** Web uses ASP.NET Core `Startup`, Autofac, cookie authentication, `UseSignalsAuth`, and `UseSignals`. `Signals.Startup.cs` configures in-memory cache, NLog database logging, file localization, MsSql message channel, Polly strategy with automatic process handling disabled, and Newtonsoft/NodaTime serialization. It explicitly scans application and Signals assemblies.

**FACT.** Worker uses the Generic Host plus an `IHostedService` (`BackgroundServiceService`). It loads the same configuration families, configures FluentScheduler and MsSql messaging, and calls `BackgroundApplicationBootstrapConfiguration.Bootstrap`. `StopAsync` performs no explicit channel/scheduler shutdown.

**FACT.** Migrator uses a separate executable with Simple.Migrations/Dapper and only the configuration project; it is not a Signals background host.

### Testing

**FACT.** `App.Tests.Integration` has a comprehensive bootstrap fixture in `BaseProcesses.Test.cs` but no `[Fact]`/`[Theory]` test methods. The fixture loads live configuration, scans output DLLs, configures application providers, and exposes the mediator.

**OBSERVATION.** The structure demonstrates how a host-like integration fixture can be assembled, but it does not demonstrate assertion style, test data isolation, repository substitution, API dispatch, or distributed/recurring testing.

## Representative end-to-end feature: user registration

### Request and API adapter

**FACT.** `30 Hosts/01 Web/App.Web/Endpoints/Users/Register.cs` is a POST `ApiProcess<RegisterUserDto, MethodResult<UserDto>>` decorated with `[SignalsAuthenticate]` and `[SignalsAuthorize(UserType.SystemAdmin, UserType.CompanyAdmin)]`.

1. `RegisterUserDto` is deserialized and sanitized; its current implementation sanitizes `Name`.
2. API `Validate` checks the DTO is non-null.
3. `Handle` implicitly maps the DTO to `User` and composes `App.Core.Processes.Users.Register`.
4. The returned user is mapped to `UserDto`.

### Business/distributed process

**FACT.** `10 Core/03 Processes/App.Core.Processes/Users/Register.cs` derives from `DistributedProcess<RegisterTranisentData, User, MethodResult<User>>` and repeats critical/authentication/authorization attributes.

1. Foreground validation checks user data and unique email through specifications. If the current caller is a company admin, it stamps the new user with the caller’s company id before validating.
2. `Handle` generates salt, hashes the password, generates a username, and calls `IUserRepository.Insert`.
3. `Map` produces transient mail data.
4. On successful foreground completion, Signals publishes that transient data to the distributed-process channel.
5. The background `Work` method is the intended welcome-email step, but currently contains only a placeholder comment and returns success.

### Persistence

**FACT.** `10 Core/02 Contracts/App.Core.Contracts/IUserRepository.cs` defines the persistence boundary. `20 Infrastructure/01 Repositories/.../Users/UserRepository.cs` is its `[Export]` implementation and inherits `BaseDbRepository<User>`. The base repository creates a SQL connection for the insert and returns the generated id.

**OBSERVATION.** This trace clearly separates HTTP concerns, reusable business validation/mutation, persistence, and deferred work. It also demonstrates that class-level security may be duplicated on the API and business process to preserve protection when the business process is dispatched from elsewhere.

**OBSERVATION.** The registration endpoint is an authenticated administrator operation, not public self-registration. This is a product behavior in the example, not a general framework requirement.

## Naming and namespace conventions

**FACT.** Project/namespace prefixes follow `App.<Area>[.<Subarea>]`. Physical layers use numbered top-level folders and descriptive project names. Types generally use singular entity names and verb-oriented process names: `Register`, `List`, `Details`, `Login`.

**FACT.** API routes are consequently derived from endpoint namespaces beneath the Web assembly root. The endpoint name can match the business-process name because they occupy distinct namespaces.

**OBSERVATION.** Some spelling artifacts are embedded in the reference (`Localizaiton`, `RegisterTranisentData`, `Configuraiton`). They should be treated as observed identifiers, not inferred naming guidance.

## Areas requiring judgement before later codification

- **OBSERVATION:** DTO location differs by boundary: Web DTOs are host-owned while transient/background DTOs are process-owned. This is coherent but should be tested against larger production features.
- **OBSERVATION:** Endpoint and core process repeat security attributes. That provides defense on direct dispatch but creates two maintenance points.
- **OBSERVATION:** Database logging and live configuration are used in the test bootstrap, making “integration” literal and environment-dependent.
- **INFERENCE:** The explicit API-wrapper style is likely intended to protect transport/domain separation, but production projects also use Auto/Proxy wrappers extensively; Auto/Proxy should be used when we only expose a business process, basically calling ContinueWith only.
- **RECOMMENDATION:** Human reviewers should decide which reference choices are intentional targets versus minimal scaffolding, especially the empty background work, empty test suite, host shutdown behavior, transaction strategy, and duplicate authorization declarations.
