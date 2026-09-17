# Project A inventory

## Baseline

**FACT.** Project A has 11 projects, all targeting `net5.0`. Its process project uses `Signals.Core 2.0.12`, Web uses `Signals.Core.Web 2.0.9`, and Worker uses `Signals.Core.Background 2.0.3`; aspect packages are mostly 2.0.1–2.0.3. References: all `Production-Projects/Project-A/**/*.csproj`.

**FACT.** Approximate direct-type counts are 24 `ApiProcess`, 5 `AutoApiProcess`, 7 `ProxyApiProcess`, 44 `BusinessProcess`, no `DistributedProcess`, and one `NoOverlapRecurringProcess`. Counts are descriptive, not quality signals.

## Structure and architecture

**FACT.** The solution follows numbered Common, Resources, Configuration, Infrastructure, Core, and Clients areas:

- Core separates Entities, repository contracts, and Processes.
- Infrastructure separates database and integration repository implementations.
- Clients contain Web API, Background Service, and Migrations executables.

**OBSERVATION.** This is close to the Boilerplate’s dependency shape, but calls external systems “repositories” and places both database and integration contracts under Core Repositories. There is no test project.

## Application patterns

**API and composition.** Endpoint processes live under `06 Clients/01 Web/Processes`, use conventional `[SignalsApi]`, and frequently add `[SignalsAuthenticate]`. No `[SignalsAuthorize]` occurrence was found, so authenticated operations generally do not use Signals role/feature authorization. Explicit, Auto, and Proxy wrappers coexist. Explicit endpoints commonly map current-user state and then `Continue` to a Core process.

**Validation.** DTOs implement `IDtoData` and sanitize string fields. Some Core processes use specifications, but representative write paths also contain `Validate` TODOs returning `Ok`; validation rigor is feature-dependent.

**Repositories/data.** `[Export]` implementations use Dapper for the application database and RestSharp/gRPC-style Qdb clients for external data. Base repositories open connections per operation. No transaction helper or `TransactionScope` use was found.

**Configuration.** Environment, domain, infrastructure, web, application, and background configurations are file-backed. Web/Worker use Autofac, NLog, file localization, and in-memory cache. Worker configures FluentScheduler and an MsSql channel even though no distributed process class was found.

**Caching.** Caching is substantive: instrument/market/metric processes and integration repositories use `Context.Cache`/injected `ICache`; `Caching/RefreshCachedEntries.cs` explicitly invalidates derived keys. There is no output-cache attribute use in the inspected source.

**Integrations.** The integration repository project contains Companies, Instruments, Resources, StockScreener, TechnicalAnalysis, and Users adapters. The instrument adapter uses QDatabase/protobuf and REST calls.

**Background/recurring.** `06 Clients/02 Background Service/Processes/InvokeRefreshCachedEntries.cs` is the single no-overlap recurring process. It calls the application’s own web endpoint with an `X-SelfAccessToken`; the implementation also installs a process-wide TLS certificate validation callback. This is a host-to-self HTTP scheduling pattern rather than direct mediator composition.

**Tests.** No test project is present.

## Feature trace: create watchlist

1. **API request.** `06 Clients/01 Web/Processes/Instruments/CreateWatchlist.cs` is an authenticated POST `ApiProcess<CreateWatchlistDto,VoidResult>`.
2. **Input.** The DTO sanitizes the watchlist name. The API `Validate` returns `Ok` without domain checks.
3. **Mapping/context.** `Handle` reads the current `User`, creates an `InstrumentCollection` with a generated uppercase GUID id, and composes `Core.Processes.Instruments.CreateWatchlist` with user id and entity.
4. **Business process.** `05 Core/03 Processes/Instruments/CreateWatchlist.cs` sets the integration repository’s user from authentication in `Auth`, has a validation TODO, then calls `InsertWatchlist`.
5. **External write.** `04 Infrastructure/02 IntegrationRepositories/Instruments/InstrumentRepository.cs` POSTs the encoded watchlist to the external configuration API (`/hittakv4/api/config2`) using RestSharp. The returned HTTP result is not used to construct the process result.

**OBSERVATION.** The complete flow is HTTP → API process → business process → integration repository → remote persistence, with no local database step.

**OBSERVATION.** `userId` is nullable at the API boundary but the authenticated attribute normally protects it. The business process accepts both a user id and authentication state, yet does not validate their consistency.

**INFERENCE.** Ignoring the RestSharp response may allow a successful Signals result after a remote application-level failure that did not throw. This needs the RestSharp version/client behavior and remote contract to confirm.

## Deviations from Boilerplate and judgement points

- **FACT:** Core and layer arrangement are similar, but Web is named a Client rather than Host and integrations are implemented as repositories.
- **FACT:** Auto and Proxy API wrappers are used; Boilerplate demonstrates only explicit API wrappers.
- **FACT:** There are no distributed processes and no tests.
- **OBSERVATION:** Signals authorization is absent despite widespread authentication.
- **OBSERVATION:** Recurring work crosses the HTTP boundary back into the same system and weakens TLS validation globally.
- **RECOMMENDATION:** Human review should determine whether authentication-only access control, response handling for remote writes, and self-HTTP recurring work are accepted product constraints or historical choices.
