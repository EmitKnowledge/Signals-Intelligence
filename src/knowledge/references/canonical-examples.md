# Canonical examples

Use this index only after the decision tree identifies the concern. Each example is deliberately small, framework-neutral at the business level, and self-contained inside this package. It illustrates a boundary or flow, not a production module to copy wholesale.

## HTTP adapter to Core

- Curated example: [HTTP-to-Core feature slice](../examples/http-to-core-feature.md)
- Required cards: [explicit HTTP adapter](../patterns/explicit-http-adapter.md), [API-to-Core continuation](../patterns/api-to-core-continue.md), [transport DTO mapping](../patterns/transport-dto-mapping.md), and [secured details query](../patterns/secured-details-query.md)
- Preserve: explicit GET/POST policy, trusted actor derivation, separate public/Core contracts, immediate child-fault handling, and public projection.

## Core composition and expected faults

- Curated example: [Core process composition](../examples/core-process-composition.md)
- Required cards: [Core business process](../patterns/core-business-process.md), [process composition](../patterns/process-composition.md), and [typed results/errors](../patterns/typed-results-and-errors.md)
- Preserve: a named use case, lifecycle execution, explicit required-versus-best-effort policy, and no payload access after a child fault.

## Port, adapter, search, and local transaction

- Curated example: [Data-access boundary](../examples/data-access-boundary.md)
- Required cards: [capability ports/adapters](../patterns/capability-ports-and-adapters.md), [database-owned search](../patterns/database-owned-search.md), [safe filtering](../patterns/safe-filtering.md), [offset pagination](../patterns/offset-pagination.md), and [repository-local transaction](../patterns/repository-local-transaction.md)
- Preserve: Core-owned capability contracts, outward implementations, allow-listed query vocabulary, mandatory scope, stable ordering, matching count predicates, and one explicit local transaction for one invariant.

## Validation and authorization

- Use [layered validation](../patterns/layered-validation.md) and [boundary security](../patterns/duplicate-boundary-security.md).
- Keep public-shape checks in Web, reusable business rules in Core, pure invariants in Domain, and race-sensitive correctness in storage.
- Treat a scanned Core process as directly callable unless the documented internal-only exception is proved.

## Create, update, and removal lifecycle

- Use [create aggregate](../patterns/create-aggregate.md), [narrow update](../patterns/narrow-update-command.md), and [lifecycle removal](../patterns/lifecycle-removal.md).
- Reload authoritative state, derive server-owned values, preserve compatibility contracts, and keep invariant-bearing local writes atomic.

## Distributed and recurring work

- Use [identifier-only distributed work](../patterns/identifier-only-distributed-work.md) and [durable recurring poller](../patterns/durable-recurring-poller-without-lease.md) only with their `ACCEPTABLE` caveats.
- Apply the [reliability design gate](../docs/architecture/reliability-design-gate.md). Compact identifiers and durable pending inventory are useful components, not a complete delivery, retry, deduplication, or lease protocol.

## Host composition and testing

- Use [executable composition root](../patterns/executable-composition-root.md), [host startup/lifecycle](../patterns/host-startup-and-lifecycle.md), and [layered testing](../patterns/layered-testing.md).
- Each executable owns its selected aspects and explicit scan roots. Tests prove the real changed boundary and isolate Signals process-wide bootstrap state.

## Selection rule

Copy only the approved boundary and flow. Adapt names, contracts, authorization, invariants, failure policy, and tests to the current project. When an example conflicts with exact-version behavior, the [version compatibility gate](../docs/architecture/signals-version-compatibility.md) wins.
