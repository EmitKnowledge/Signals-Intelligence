# Project D inventory

## Baseline

**FACT.** Project D has 13 projects and targets `net8.0`. Main application projects use Signals `3.0.0` (`ServiceBus 3.0.2`), but the integration-test project still references Signals Core `2.0.12` and 2.x aspects. That test-version split is explicit in the `.csproj` files.

**FACT.** Approximate direct-type counts are 26 API, 32 business, 1 distributed, 1 recurring, and 1 no-overlap recurring process.

## Structure and architecture

**FACT.** The solution follows Common and a `20 Domain` group containing Configuration, Entities, repository contracts/implementations, Processes, Resources, and integrations. Clients contain Background, Web, and Migrations; a separate integration-test project completes the solution.

**OBSERVATION.** Its folder family resembles Project C, but APIs use current-style `[SignalsApi]`/`[SignalsAuthenticate]`/`[SignalsAuthorize]`, file-scoped namespaces are common, and explicit integration projects exist for OHD and shared integration contracts.

## Application patterns

**API/auth.** Explicit API wrappers dominate. Most endpoints are authenticated and role-authorized, with SystemAdmin common. API `Validate` sometimes runs transport/domain specifications before mapping to an entity and composing a Domain process.

**Processes/validation.** Domain business processes tend to be small command/query units. Specifications are feature-local. `[Critical]` appears on several processes, including background jobs.

**Repositories/transactions.** Contracts and `[Export]` Dapper repositories are separated. Generic operations are connection-per-call; `AppSettingsRepository` explicitly uses a SQL transaction for its multi-step work. No general process transaction/unit of work is visible.

**Configuration/caching/messaging.** Web and Worker use Autofac, file configuration, NLog, file localization, in-memory cache, Polly, Service Bus, and database security in Web. No substantive manual/output cache usage was found. Worker uses FluentScheduler.

**Integrations.** OHD integration code includes repositories, Google services, and integration entities. Insight processing embeds Python.NET (`Python.Runtime`) in the background path. SMTP/notifications are used by the lone distributed process.

**Recurring/background.** `Background/.../Alerts/ProcessAlerts.cs` runs daily with `RunNow`, loads due alerts, and composes a processor for each. `Insights/ProcessInsights.cs` is no-overlap, runs monthly with `RunNow`, and uses database state plus Python runtime state. `Users/SendWeeklyEmail.cs` is a recurring placeholder that returns success.

**Tests.** The test project contains only `BaseProcesses.Test.cs`; no test method was found. Its 2.x package references also differ from the 3.x application under test.

## Feature trace: add and process an alert

1. **API request.** `30 Client/32 Web and Api/App.Client.Web/Endpoints/Alerts/Add.cs` is an authenticated SystemAdmin POST `ApiProcess<AlertDto,VoidResult>`.
2. **API validation.** `AlertSubTypeSpecification` checks subtype/type compatibility.
3. **Mapping/context.** `Handle` reads the logged user, stamps `dto.UserId`, casts the DTO to `Alert`, and composes `Domain.Processes.Alerts.Add`.
4. **Business write.** `20 Domain/24 Processes/.../Alerts/Add.cs` calculates `NextRun` from frequency and inserts through `IAlertRepository`.
5. **Recurring consumption.** `Background/.../Alerts/ProcessAlerts.cs` periodically calls `GetAlertsForProcessing()` and composes `ProcessAlert` per item.

**OBSERVATION.** This trace spans HTTP creation, identity stamping, validation, persistence, and recurring execution. It is a good example of separating scheduling from the command that creates schedulable state.

**OBSERVATION.** The recurring loop does not inspect each `Continue<ProcessAlert>` result. Unless `ProcessAlert` independently records/retries failure, the parent can return success after child faults.

## Deviations and judgement points

- **FACT:** Main code is Signals 3/net8, while tests remain on Signals 2 packages.
- **FACT:** Domain grouping includes concrete data and integration projects, unlike Boilerplate’s top-level Infrastructure area.
- **FACT:** API validation is sometimes duplicated with trivial Domain `Validate`, as in alert creation.
- **FACT:** Background processing includes embedded Python and explicit alert scheduling.
- **OBSERVATION:** The alert design is cohesive, but child-result handling and multi-instance recurring semantics need operational review.
- **RECOMMENDATION:** Human judgement is required on whether the test-version split is intentional compatibility coverage or stale scaffolding, and whether placeholder recurring code belongs to the maintained application surface.
