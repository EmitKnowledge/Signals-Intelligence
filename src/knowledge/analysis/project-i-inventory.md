# Project I inventory

## Baseline

**FACT.** Project I has 14 projects, all targeting `net5.0`. Core uses Signals `2.0.6`, Web `2.0.4`, Background `2.0.2`, and aspect packages 2.0.1–2.0.2.

**FACT.** Approximate direct-type counts are 6 explicit API, 13 Auto API, 27 business, no distributed, and 4 no-overlap recurring processes. No Signals authentication or authorization attribute was found in the application source.

## Structure and architecture

**FACT.** The solution separates Common; Infrastructure database repositories, integration repositories, and configuration; Core entities, repository contracts, processes, configuration, and resources; and Clients configuration, Web, Background, Migrations, and Printing Service.

**OBSERVATION.** This is structurally close to Boilerplate’s top-level Infrastructure model, but configuration is split across Infrastructure, Core, and Clients. The specialized printing host is part of normal application flow.

## Application patterns

**API/auth.** Auto API wrappers are the preferred adapter for straightforward commands; explicit APIs handle mapping or direct integration events. No class-level Signals auth was found, suggesting the API is internally trusted, protected outside Signals, or missing process-level access control. The source alone cannot choose among those explanations.

**Processes/validation.** Business processes group ticket, product, customer, and shipping behavior. Validation often uses imperative checks/mutation rather than specifications. DTOs implement `IDtoData` and sanitize nested ticket/string values.

**Repositories.** Core holds contracts for application data and for Economic, RepairShopr, Shipmondo, SparkPost, and OptimoRoute. Infrastructure exports Dapper database and REST integration implementations. Namespace-specific interfaces allow multiple `IShippingOrderRepository` implementations for local DB, Shipmondo, and OptimoRoute.

**Transactions.** The database base opens a new connection for each operation. No `TransactionScope`, `BeginTransaction`, or shared transaction helper was found. Multi-repository operations are not atomic.

**Configuration/caching/messaging.** Hosts load environment/core/infrastructure/client configuration from files, use Autofac, NLog, localization, and in-memory cache. Web/background configure Service Bus despite there being no distributed process; cache is used in RepairShopr settings. Worker/printing use FluentScheduler.

**Background/recurring.** Four no-overlap jobs synchronize products, notify about shipping/new tickets, and clean printing documents. Printing is scheduled through application state/processes rather than Signals distributed work.

**Tests.** No test project exists.

## Feature trace: create shipping order

1. **API.** `04 Clients/01 Web/Processes/Tickets/CreateShippingOrder.cs` is a POST `AutoApiProcess<Core.Processes.Shipping.CreateShippingOrder,CreateShippingOrderDto>`.
2. **Sanitization.** The Core-owned DTO sanitizes shipping time and each nested shipping ticket.
3. **Validation.** `03 Core/03 Processes/Shipping/CreateShippingOrder.cs` requires tickets, normalizes method-specific time/date values, and rejects tickets from more than one customer.
4. **External routing.** `Handle` creates a `ShippingOrder`, starts an activity log, and composes either `HandleOptimoRouteShippingOrderCreation` or `HandleShipmondoShippingOrderCreation`; pickup updates RepairShopr directly.
5. **Adapter work.** The selected process loads RepairShopr customer/contact data, creates the external order, captures tracking data, and updates RepairShopr shipping details.
6. **Local persistence.** The parent inserts `ShippingOrder`, bulk-inserts `ShippingTicket` records, and reloads them.
7. **Documents/printing.** It attaches per-ticket document URLs back to RepairShopr and composes `ScheduleShippingDocumentsPrinting` for each ticket.

**OBSERVATION.** The flow cleanly uses distinct interfaces for local persistence and each external carrier, while an Auto API keeps transport code minimal.

**OBSERVATION.** The external carrier/RepairShopr write occurs before local database insertion. A local insert failure can leave a remote order without corresponding local state; there is no compensation shown.

**FACT.** An outer `catch` records failure on the activity but does not return a fault, after which local persistence and document scheduling continue. Most child exceptions are converted into faulted results by Signals and handled earlier, but an exception escaping the switch can therefore be swallowed. Reference: `Core/Processes/Shipping/CreateShippingOrder.cs`.

## Deviations and judgement points

- **FACT:** Auto API is prominent; Boilerplate shows explicit wrappers.
- **FACT:** There are two specialized background hosts but no distributed process.
- **FACT:** Signals process-level authentication/authorization and tests are absent.
- **FACT:** Configuration ownership is fragmented across three layers.
- **OBSERVATION:** Namespace-separated integration contracts are a useful boundary; external-first write ordering and swallowed exceptions are reliability concerns.
- **RECOMMENDATION:** Human reviewers should confirm the API trust boundary and expected recovery behavior for partial shipping creation before any pattern is recommended.
