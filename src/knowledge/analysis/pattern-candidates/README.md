# Production pattern candidates

## Scope

This directory records candidate implementation patterns found across every repository under `Production-Projects/`: Projects A, B, C, D, F, G, H, I, J, and K. There is no Project E in the workspace. `Signals-Boilerplate` is used as the current reference application, the current Signals 4.x source/documentation distinguishes application convention from framework behavior, and [`docs/architecture`](../../docs/architecture/) defines the target architecture for new work.

The initial review used all files under [`docs/signals`](../../docs/signals/), the existing project inventories, [`cross-project-observations.md`](../cross-project-observations.md), [`signals-framework-inventory.md`](../signals-framework-inventory.md), [`signals-boilerplate-inventory.md`](../signals-boilerplate-inventory.md), and direct production/Boilerplate source traces. On 2026-09-04 the completed catalog was reconciled against all seven newly provided architecture documents. The architecture guidance confirmed the main flow findings and sharpened placement, startup, naming, testing, and configuration conclusions described below.

## Method

The review did not treat isolated files as implementations. Each deep example follows as much of the feature graph as exists: HTTP adapter and input, Signals lifecycle, child composition, specifications, repository/integration contract, exported implementation, persistence or remote call, deferred/scheduled work, output mapping, and relevant tests. Broad searches across all ten projects establish recurrence; named Implementations A/B/C are the representative complete traces used for comparison.

Production applications reference Signals 1.x, 2.x, or 3.x, while the checked-in framework and Boilerplate use 4.x. A production call site proves how an older public API was consumed, but not every internal 4.x runtime detail. Version-sensitive conclusions are called out rather than silently projected backwards.

## Repository coverage snapshot

| Project | Architecture/API cohort | Particularly useful evidence |
|---|---|---|
| A | Signals 2; layered; explicit/Auto/Proxy APIs | remote repositories, explicit cache refresh, self-HTTP recurring job |
| B | Signals 2; largest layered application | explicit APIs, distributed jobs, repository transactions, ETL/files, strongest mixed tests |
| C | Signals 1; Domain-grouped | early attributes, specification chains, QueryMultiple pagination, repository transactions |
| D | Signals 3/net8; Domain-grouped | explicit adapters, alert command-to-recurring flow, focused repository transaction |
| F | Signals 3/net8; integration-decomposed | macros, compensation, rate limiting/retry/logging, tracked notifications, live integration tests |
| G | Signals 2/net8; service/integration split | guards, payment compensation, distributed finalization, granular service contracts |
| H | Signals 2; Domain-grouped | token rehydration, separate recurring printer host, mixed file/database configuration |
| I | Signals 2; Auto-API-led | carrier integration boundaries, imperative normalization, specialized scheduled hosts |
| J | Signals 2; Auto/explicit mix | participation rules, identifier-only submission, caching, PDF/document composition |
| K | Signals 2; explicit APIs | duplicated API/Core security, soft deactivation, Excel import/export, actor-aware requests |

## Candidate documents

- [Create entity](create-entity.md)
- [Update entity](update-entity.md)
- [Get entity](get-entity.md)
- [Delete or deactivate entity](delete-deactivate-entity.md)
- [Search and list](search-list.md)
- [Filtering](filtering.md)
- [Pagination](pagination.md)
- [Business process](business-process.md)
- [API process](api-process.md)
- [API to business process](api-to-business-process.md)
- [Process composition](process-composition.md)
- [Validation](validation.md)
- [Authorization](authorization.md)
- [Repository access](repository-access.md)
- [Transactions](transactions.md)
- [Configuration](configuration.md)
- [Caching](caching.md)
- [External API integration](external-api-integration.md)
- [Notifications](notifications.md)
- [Distributed processing](distributed-processing.md)
- [Recurring processing](recurring-processing.md)
- [File processing](file-processing.md)
- [Testing](testing.md)
- [Results and error handling](results-error-handling.md)
- [Dependency injection and bootstrap](dependency-injection-bootstrap.md)
- [Application startup and host lifecycle](application-startup.md)
- [Naming and process identity](naming-and-process-identity.md)
- [Consistency, compensation, and idempotency](consistency-compensation-idempotency.md)
- [DTO sanitization and mapping](dto-sanitization-mapping.md)
- [Observability](observability.md)

## Classification status

Nothing here is canonical and nothing is finally classified as legacy. “Candidate preferred approach” means the strongest provisional synthesis of current Signals behavior, documentation, Boilerplate boundaries, and demonstrated production practice. “Possible legacy” means “requires human/version review,” not “must be removed.”

## Architecture reconciliation

The detailed audit is in [`architecture-reconciliation.md`](architecture-reconciliation.md). The new architecture material did not overturn a traced production finding. It did make these candidate conclusions more precise:

- Reusable business, distributed, and normally recurring processes belong in Core; Web and Worker are replaceable hosts.
- Core may reference the dependency-light typed `App.Configuration` assembly. A narrow Core contract is preferable when policy is dynamic, substitute-specific, or provider-shaped—not for every setting automatically.
- Explicit marker-type assembly lists are preferred over broad output-directory scans; both publishing Web and consuming Worker hosts must scan compatible distributed contracts and serializers.
- Signals has no general public reset for its process-wide static state, so incompatible test graphs require non-parallel collections or separate processes.
- Process class names participate in authorization feature identity and default channel/lock names. Descriptive, scan-set-unique names are therefore a correctness concern, while existing route/channel names remain compatibility contracts.
- Worker startup includes graceful channel/scheduler shutdown and exact aspect selection; the Boilerplate's empty `StopAsync` is scaffolding.
