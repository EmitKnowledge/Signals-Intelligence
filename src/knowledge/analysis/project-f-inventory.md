# Project F inventory

## Baseline

**FACT.** Project F contains 26 first-party projects plus four vendored/library projects. First-party code targets `net8.0` and uses Signals `3.0.0` (Service Bus `3.0.2`). Two vendored Pipedrive test projects still target `netcoreapp2.2`.

**FACT.** Approximate direct-type counts across the tree are 170 API, 223 business, 22 distributed, 1 recurring, and 3 no-overlap recurring processes. Vendored library code is included in total file counts but not treated as application architecture.

## Structure and architecture

**FACT.** The solution uses Common and a Domain group with Configuration, Entities, entity Extensions, data repository contracts/implementations, Processes, Resources, a shared integration contract/base project, and separate Bambora, BokaDoktorn, CPR Direct, Economic, FarPay, Ganglion, Pipedrive, Servara, Twilio, and Sundhedspartner integration projects. Clients include separate Web Processes/Web Host, Background Processes/Background Service, Migrations, and a CPR console. There is a first-party integration-test project.

**OBSERVATION.** This is the most integration-decomposed form of the “Domain-grouped” architecture. Separating Web/Background process assemblies from their hosts improves scan/composition boundaries, but the Domain area still contains concrete persistence and integration implementations.

## Application patterns

**API/auth.** Explicit `ApiProcess` is used almost exclusively. Endpoints can be authenticated/role-authorized or deliberately public/token-based. Many processes are `[Critical]`. API DTOs are split into input/output folders for some features and shared with Domain process DTOs for others.

**Processes/composition.** Feature processes include small queries/commands and large macro-orchestrators. Partial containers named `MacroProcesses` or integration-specific process groups are common. Deep `Continue` graphs coordinate local SQL, Pipedrive, Servara, Economic, payment, messaging, SMS, and email operations.

**Validation.** Generic/repository-backed specifications are widely used. Some public/token flows implement custom `Auth` inside the process rather than class attributes. Validation and authorization can appear in both Web and Domain layers.

**Repositories/transactions.** Dapper/SQLinq repositories use a connection-per-operation base. Selected entity aggregates perform transaction-like SQL batches or `TransactionScope` in repository methods. Large macro processes span several repositories and external services; they use locks and compensating/revert processes rather than one atomic transaction.

**Configuration.** Web, Worker, tests, migrations, and console use a mix of file and MsSql configuration. Web/Worker configure Autofac, NLog, file localization, in-memory cache, Service Bus, Polly, Audit.NET, and database benchmarking; Web also uses database security.

**Caching.** Manual caches exist in processes, entity extensions, and Pipedrive/Economic integrations. One endpoint (`Web.Processes/WorkScheduling/GetAllWorkTypes.cs`) uses client `OutputCache`; most caching uses explicit keys/invalidation.

**Background/recurring.** Twenty-two distributed processes defer notifications and integration work. Background process assemblies contain scheduled integration/calendar/event synchronization and performance monitoring. The background service uses FluentScheduler and Service Bus.

**Tests.** Seven first-party test source files provide many active xUnit facts/theories for Servara, Economic, Pipedrive, account email, development cases, and a small user-process test; much of `User.Processes.Test.cs` is commented out. These are configuration/live-integration tests rather than a broad isolated unit suite. Vendored Pipedrive tests are not first-party coverage.

## Feature trace: quick appointment booking

1. **HTTP adapter.** `30 Client/32 Web and Api/App.Client.Web.Processes/QuickBooking/BookQuickAppointment.cs` exposes a POST. Its custom `Auth` allows either a non-empty public token or selected logged-in roles; its `Validate` checks request/person/CPR/token specifications.
2. **Domain process.** It composes `20 Domain/24 Processes/.../Booking/BookQuickAppointment.cs`, which repeats token/role authorization and performs additional organization, slot, token, and deal/person validations.
3. **Preparation.** The process loads deal, products, product/work-type maps, responsible user, and composes `ServaraProcesses.GenerateWorkPlansFromMaps`.
4. **Macro orchestration.** It composes `[Critical] MacroProcesses.ScheduleWorkOrder` (`Integrations/Macro/ScheduleWorkOrder.cs`). That process serializes execution with a static lock and composes organization, person, deal, booking, work-order, invoice, Pipedrive, and Servara steps while writing through several repositories.
5. **Compensation.** If scheduling returns a fault and a deal activity exists, the caller composes `MacroProcesses.RevertDealActivity` with options to delete newly created deal/activity/payment state.
6. **Completion.** The result maps appointment/work-order/person ids and consumes a one-time access token.

**OBSERVATION.** This is the deepest feature trace inspected: API → duplicated auth/validation → data lookup → work-plan process → macro process graph → multiple repositories/external systems → explicit compensation → response.

**OBSERVATION.** The compensating path is intentional and visible, which is stronger than silently accepting partial writes. It is not equivalent to atomicity: external side effects and individual repository calls can still escape or be only partly reverted.

**FACT.** Both API and Domain custom `Auth` dereference `user.Role` when there is no user and the token is empty; that path can throw instead of returning an authorization fault. Their validation chains also access `dto.PersonBookingDetails` while constructing later call arguments, so a null root DTO can throw before stop-first validation can protect it.

**FACT.** In `MacroProcesses.ScheduleWorkOrder`, one branch calls `Fail(dealActivityResult)` without returning it and then reads `dealActivityResult.Result`. This is a concrete fault-propagation defect candidate.

## Deviations and judgement points

- **FACT:** Web and background process assemblies are separated from hosts; Boilerplate colocates Web endpoints in its host and recurring Core processes in Processes.
- **FACT:** Audit, benchmarking, database-backed configuration, many external integrations, and deep macro composition go far beyond Boilerplate.
- **FACT:** Compensation and static locks are important consistency mechanisms; there is no general cross-repository transaction.
- **OBSERVATION:** Some macro implementations are unusually complete, but their size, synchronous external calls, and result-propagation defects show the cost of deep orchestration.
- **INFERENCE:** Process group containers and explicit compensation may represent a mature 3.x application style, but should not be elevated based on scale or frequency.
- **RECOMMENDATION:** Human review should identify which compensation paths have proven operationally safe and which distributed/external steps require idempotency before this project informs final implementation guidance.
