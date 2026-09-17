# Data access

Signals does not replace application-owned persistence or integration design. It supplies process lifecycle and dependency composition; the application must keep data ownership, query semantics, atomicity, and provider behavior explicit.

## Ownership

- Core Processes own use-case policy and depend on capability-focused interfaces in Core Contracts.
- Domain owns pure invariants and models that do not depend on storage/provider mechanics.
- Infrastructure implements database ports; Integrations implements external-provider ports.
- Web and Worker compose Core processes rather than querying repositories or provider SDKs for reusable feature behavior.
- Hosts select concrete exports and scan roots. Core must not reference concrete adapters.

See [layer responsibilities](../architecture/layer-responsibilities.md) and [dependency rules](../architecture/dependency-rules.md).

## Repository contracts

Prefer contracts that express application capabilities or aggregate operations. Avoid making a generic repository the home of business policy.

Use [Dapper](https://github.com/DapperLib/Dapper/tree/main/Dapper) for application database queries and commands. In C# repository code, declare each SQL string as a local value inside the exact method that passes it to Dapper. Keep the declaration beside its `Query*`, `Execute*`, or related Dapper call. Do not place SQL in class/static fields, properties, shared constants, query-holder classes, catalogs, or another method/file. A repository method may use one local SQL value for several Dapper calls within that method when they implement the same operation.

Open and manage the required connection/transaction at the repository boundary, but execute database commands through Dapper. Dapper is the only permitted ORM/application data-access library. Do not use Entity Framework, any other ORM or data-access framework, or direct `DbCommand`/`IDbCommand` execution for application database operations.

For reads:

- enforce mandatory tenant/ownership scope independently of optional filters;
- code-select filter/order identifiers and parameterize values;
- apply deterministic ordering with a unique tie-breaker;
- keep row and count predicates identical;
- cap/normalize paging at an owned boundary;
- project only data needed by Core or the public response.

For writes:

- expose one repository operation for one invariant-bearing local change;
- share one explicit connection/transaction across all local statements in that operation;
- enforce race-sensitive correctness with constraints or atomic predicates;
- keep remote effects and message delivery outside the local database transaction unless a specifically approved protocol says otherwise.

## Integrations

Core contracts and request/result models remain provider-neutral. Outward adapters translate provider status and errors, apply timeouts, redact telemetry, and use operation-specific retry policy. Do not retry a non-idempotent mutation merely because a generic retry aspect exists.

When durable cross-boundary intent, deduplication, reconciliation, or a lease is required, apply the [reliability design gate](../architecture/reliability-design-gate.md); do not invent infrastructure from generic guidance.

## Dependency injection

Import the Core contract and export exactly one implementation in the effective host scan graph. Verify the real one-hop discovery closure and project references; a supplied root may discover directly referenced assemblies.

See [dependency injection](dependency-injection.md).

## Approved patterns

- [Capability ports and adapters](../../patterns/capability-ports-and-adapters.md)
- [Database-owned search](../../patterns/database-owned-search.md)
- [Safe filtering](../../patterns/safe-filtering.md)
- [Offset pagination](../../patterns/offset-pagination.md)
- [Repository-local transaction](../../patterns/repository-local-transaction.md)

## Required tests

Use real isolated database tests for Dapper SQL mapping, parameters, filters, mandatory scope, stable paging/count, constraints, rollback, and concurrency. Architecture checks should reject SQL declarations outside repository methods and non-Dapper command execution. Use local-stub contract tests plus opt-in live smoke tests for provider adapters. Mediator tests prove orchestration and fault propagation but do not replace provider-boundary tests.
