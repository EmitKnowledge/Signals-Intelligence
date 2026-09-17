---
name: signals-data-access
description: Implement, modify, diagnose, or review Signals application data and external capability access through Core ports and outward repository or integration adapters. Use for Import/Export wiring, SQL, Dapper, filtering, paging, search, projections, aggregate persistence, transactions, constraints, provider response handling, retries, idempotency, or adapter boundaries.
---

# Signals data access

## Purpose

Keep Core dependent on capability contracts while making storage/provider mechanics, set semantics, atomicity, and failure behavior explicit in outward adapters.

For any external system, API, provider, SDK, broker, device, webhook, or callback, use [`signals-external-integration`](../signals-external-integration/SKILL.md) as the owning workflow and use this skill only for the data-access concerns it delegates.

## Gather inputs

- Identify the Core capability and Domain or provider-neutral contract.
- Identify data scope, projection, absence or conflict semantics, and the local atomic invariant.
- Identify the query, filter, page, and count contract or external provider failure, retry, and idempotency requirements.

## Consult documentation

Read [data access](../../../.signals/docs/framework/data-access.md), [dependency rules](../../../.signals/docs/architecture/dependency-rules.md), [layer responsibilities](../../../.signals/docs/architecture/layer-responsibilities.md), [dependency injection](../../../.signals/docs/framework/dependency-injection.md), and only the relevant cards: [ports/adapters](../../../.signals/docs/patterns/capability-ports-and-adapters.md), [filtering](../../../.signals/docs/patterns/safe-filtering.md), [paging](../../../.signals/docs/patterns/offset-pagination.md), [search](../../../.signals/docs/patterns/database-owned-search.md), or [transaction](../../../.signals/docs/patterns/repository-local-transaction.md).

## Search

1. Search Core consumers, existing capability contracts, all exported implementations, host scan sets, adapter base classes, migrations/constraints, and boundary tests.
2. Trace every query/write caller before changing semantics or transaction scope.
3. For public queries, trace DTO-to-Core-to-storage field mapping and actor-derived scope.
4. For providers, search retry/TLS/authentication/status/idempotency/log-redaction behavior.

## Implement

1. Define/reuse a capability-oriented Core contract using Core-owned types and explicit absence/conflict/partial semantics.
2. Import it into Core through a settable property; export exactly one outward implementation in each host scan graph.
3. Use Dapper—the only permitted ORM/application data-access library—for every application database query and command. Keep Dapper maps and provider wire/SDK types inside adapters.
4. Declare SQL as a local value inside the repository method that passes it to Dapper, beside the `Query*`/`Execute*` call; never store SQL in a field, property, shared constant, query holder/catalog, or another method/file.
5. For queries, separate mandatory scope from user filters, code-select identifiers, parameterize values, use deterministic order/tie-breaker, and share the row/count predicate.
6. For local writes, put the full aggregate invariant behind one method/connection/transaction and add constraints/atomic predicates.
7. For providers, validate every response, use redacted telemetry/timeouts, and classify operations before retry. Apply the [reliability design gate](../../../.signals/docs/architecture/reliability-design-gate.md) before mutation retry needs cross-boundary idempotency/reconciliation.

## Avoid

- Do not use Entity Framework, any ORM or application data-access library other than Dapper, or direct `DbCommand`/`IDbCommand` execution.
- Do not declare SQL outside the repository method that executes it through Dapper, including class/static fields, properties, constants, helper/query-holder classes, catalogs, or separate query files.
- Do not access concrete adapters from Web/Core/Worker business logic, expose raw SQL/connection/HTTP/SDK types, use field imports, or service-locate dependencies.
- Do not interpolate request vocabulary, mismatch row/count scope, page without stable order, or claim several repository calls are atomic.
- Do not bypass TLS, hardcode secrets, ignore provider status, or apply blind retries to mutations.

## Test

Use real isolated repository tests for mapping, parameterization, mandatory scope, ordering/paging/count, constraints, commit/rollback, and concurrency. Use local-stub provider contract tests for request/response mapping, statuses, timeouts, redaction, retry classification, and idempotency keys. Add startup/architecture tests for one export, imports, scan sets, and forbidden references.

## Verify completion

- Confirm Core sees only a clear capability contract and correct projection and semantics.
- Confirm every application database operation uses Dapper and every SQL declaration is local to the repository method that executes it.
- Confirm adapter behavior and local and cross-boundary atomicity limits are explicit.
- Confirm host discovery resolves exactly one implementation.
- Confirm repository, provider, startup, and architecture tests pass and resources are isolated and cleaned.
