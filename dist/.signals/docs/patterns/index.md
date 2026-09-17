# Signals pattern index

Open one pattern card after the decision tree has identified the concern. The card gives the implementation obligations and points to the smallest relevant skill and canonical example; it does not repeat the framework manual.

`CANONICAL` is preferred for new work. `ACCEPTABLE` describes an existing shape that may be maintained, but its card names the stronger required target for new work. Never promote an acceptable shape by copying it.

| # | Classification | Pattern | Primary skill |
|---:|---|---|---|
| 1 | CANONICAL | [Explicit HTTP adapter](explicit-http-adapter.md) | [`signals-api-process`](../../../.agents/skills/signals-api-process/SKILL.md) |
| 2 | CANONICAL | [API-to-Core through `Continue`](api-to-core-continue.md) | [`signals-api-process`](../../../.agents/skills/signals-api-process/SKILL.md) |
| 3 | CANONICAL | [Security at public and directly callable Core boundaries](duplicate-boundary-security.md) | [`signals-authorization`](../../../.agents/skills/signals-authorization/SKILL.md) |
| 4 | CANONICAL | [Named reusable Core use-case process](core-business-process.md) | [`signals-business-process`](../../../.agents/skills/signals-business-process/SKILL.md) |
| 5 | CANONICAL | [Explicit semantic cache-aside](semantic-cache-aside.md) | [`signals-implement-feature`](../../../.agents/skills/signals-implement-feature/SKILL.md) |
| 6 | CANONICAL | [Host-owned typed configuration](host-owned-configuration.md) | [`signals-implement-feature`](../../../.agents/skills/signals-implement-feature/SKILL.md) |
| 7 | ACCEPTABLE | [Compensation/outcome markers without durable protocol](compensation-without-durable-protocol.md) | [`signals-distributed-process`](../../../.agents/skills/signals-distributed-process/SKILL.md) |
| 8 | CANONICAL | [Create adapter plus aggregate command](create-aggregate.md) | [`signals-implement-feature`](../../../.agents/skills/signals-implement-feature/SKILL.md) |
| 9 | CANONICAL | [Domain-named removal lifecycle](lifecycle-removal.md) | [`signals-business-process`](../../../.agents/skills/signals-business-process/SKILL.md) |
| 10 | CANONICAL | [Per-executable DI composition root](executable-composition-root.md) | [`signals-implement-feature`](../../../.agents/skills/signals-implement-feature/SKILL.md) |
| 11 | ACCEPTABLE | [Identifier-only distributed work without reliability envelope](identifier-only-distributed-work.md) | [`signals-distributed-process`](../../../.agents/skills/signals-distributed-process/SKILL.md) |
| 12 | CANONICAL | [Sanitized transport DTO and allow-listed mapping](transport-dto-mapping.md) | [`signals-api-process`](../../../.agents/skills/signals-api-process/SKILL.md) |
| 13 | ACCEPTABLE | [Inheritance-based shared external-client base](shared-external-client-base.md) | [`signals-external-integration`](../../../.agents/skills/signals-external-integration/SKILL.md) |
| 14 | ACCEPTABLE | [Staged file processing with incomplete controls](staged-file-processing.md) | [`signals-implement-feature`](../../../.agents/skills/signals-implement-feature/SKILL.md) |
| 15 | CANONICAL | [Allow-listed filtering with mandatory scope](safe-filtering.md) | [`signals-data-access`](../../../.agents/skills/signals-data-access/SKILL.md) |
| 16 | CANONICAL | [Secured and scoped details query](secured-details-query.md) | [`signals-implement-feature`](../../../.agents/skills/signals-implement-feature/SKILL.md) |
| 17 | ACCEPTABLE | [Tracked notification relay without durable intent](tracked-notification-relay.md) | [`signals-distributed-process`](../../../.agents/skills/signals-distributed-process/SKILL.md) |
| 18 | CANONICAL | [Lifecycle telemetry plus redacted operational records](operational-observability.md) | [`signals-implement-feature`](../../../.agents/skills/signals-implement-feature/SKILL.md) |
| 19 | CANONICAL | [Repository-owned offset pagination and count](offset-pagination.md) | [`signals-data-access`](../../../.agents/skills/signals-data-access/SKILL.md) |
| 20 | CANONICAL | [`Continue` composition with explicit failure policy](process-composition.md) | [`signals-business-process`](../../../.agents/skills/signals-business-process/SKILL.md) |
| 21 | ACCEPTABLE | [Durable recurring poller without atomic lease convention](durable-recurring-poller-without-lease.md) | [`signals-recurring-process`](../../../.agents/skills/signals-recurring-process/SKILL.md) |
| 22 | CANONICAL | [Inward capability port and exported adapter](capability-ports-and-adapters.md) | [`signals-data-access`](../../../.agents/skills/signals-data-access/SKILL.md) / [`signals-external-integration`](../../../.agents/skills/signals-external-integration/SKILL.md) |
| 23 | CANONICAL | [Typed expected faults and centralized unexpected errors](typed-results-and-errors.md) | [`signals-business-process`](../../../.agents/skills/signals-business-process/SKILL.md) |
| 24 | CANONICAL | [Database-owned search/filter/order/page/count](database-owned-search.md) | [`signals-data-access`](../../../.agents/skills/signals-data-access/SKILL.md) |
| 25 | CANONICAL | [Layered tests with Signals static-state isolation](layered-testing.md) | [`signals-testing`](../../../.agents/skills/signals-testing/SKILL.md) |
| 26 | CANONICAL | [Repository-scoped local transaction](repository-local-transaction.md) | [`signals-data-access`](../../../.agents/skills/signals-data-access/SKILL.md) |
| 27 | CANONICAL | [Narrow update command](narrow-update-command.md) | [`signals-implement-feature`](../../../.agents/skills/signals-implement-feature/SKILL.md) |
| 28 | CANONICAL | [Transport, Core, Domain, and storage validation](layered-validation.md) | [`signals-validation`](../../../.agents/skills/signals-validation/SKILL.md) |
| 29 | CANONICAL | [Layered solution with inward dependencies](layered-solution-structure.md) | [`signals-implement-feature`](../../../.agents/skills/signals-implement-feature/SKILL.md) |
| 30 | CANONICAL | [Descriptive process names and stable identity](process-naming-and-identity.md) | [`signals-code-review`](../../../.agents/skills/signals-code-review/SKILL.md) |
| 31 | CANONICAL | [Ordered host startup and graceful lifecycle](host-startup-and-lifecycle.md) | [`signals-implement-feature`](../../../.agents/skills/signals-implement-feature/SKILL.md) |

For prohibited historical shapes, use [the anti-pattern catalogue](../agent/anti-patterns.md) and [legacy pattern guide](../references/legacy-patterns.md).
