# Reliability design gate

## Purpose

Prevent an agent from inventing a transactional outbox, inbox/deduplication store, workflow ledger, reconciler, or distributed claim/lease from checklist language alone. Signals does not provide these protocols, and this knowledge base does not yet approve one universal implementation.

Apply this gate before changing distributed or recurring work whenever loss, duplication, ambiguous provider outcome, partial completion, retry, restart, or multi-instance overlap can violate the business contract.

## Allowed outcomes

Choose exactly one outcome and record its evidence:

1. **Explicit best effort:** An authorized product/operational decision accepts the named loss, duplicate, delay, acknowledgement, partial-success, and recovery limits. Implement only those stated semantics and keep them observable.
2. **Existing approved protocol:** A repository-specific architecture decision identifies an existing protocol as the implementation standard for this feature class. Reuse it only after verifying its full state machine, ownership, transaction boundaries, provider acknowledgement mapping, and recovery tests.
3. **Decision required:** No approved protocol or best-effort decision exists. Stop before implementing reliability infrastructure. Produce the caller/effect/topology evidence, failure windows, decision options, and required tests for human approval.

An existing production example, an `ACCEPTABLE` pattern card, or a final status/log row is evidence only; it is not approval of a reliability protocol.

## Required distributed-work decision

Before implementing critical or retryable deferred work, obtain an approved contract that defines:

- business reliability tier and which effects are required versus best effort;
- owner and schema for intent/outbox, inbox/deduplication, and per-step state;
- state transitions, stable operation/idempotency keys, and transaction boundaries;
- dispatcher/claimer concurrency and ordering behavior;
- publish acknowledgement, consumer fault, retry, terminal, and dead-letter mapping for the deployed provider;
- external mutation idempotency or ambiguous-outcome reconciliation;
- recovery queries, operator actions, retention, and observability;
- fault-injection, duplicate, crash-window, replay, and provider integration tests.

Do not translate “add an outbox/ledger” into schema or code until these choices are approved.

## Required recurring-work decision

Before implementing restart-safe or multi-instance exclusion, obtain an approved contract that defines:

- enforced replica topology and whether overlap is forbidden per job, partition, tenant, or item;
- claim/lease owner identity, atomic acquisition operation, fencing token/version, duration, renewal, expiry, and release behavior;
- durable cursor/item state, batch bounds, attempts, backoff, poison/terminal state, and partial-resume semantics;
- clock, timezone, `RunNow`, shutdown, and abandoned-owner recovery behavior;
- operator recovery and observability;
- concurrent two-instance, expiry/fencing, crash, repeat, partial-resume, and provider tests.

Do not implement check-then-claim, cache/static locking, or an unfenced expiring lease as a guessed substitute.

## Scope of autonomous work while blocked

An agent may safely inventory callers/effects, document current failure windows, preserve an existing compatible path, add characterization tests, and prepare decision options. It must not add a new critical retry, outbox/inbox schema, dispatcher, workflow state machine, reconciler, or lease algorithm until outcome 1 or 2 is approved.

After approval, implement the chosen protocol as a repository-owned canonical pattern with code skeletons and mandatory fault/concurrency tests before treating it as reusable precedent.

## Related runtime guidance

- [Distributed process runtime limits](../framework/distributed-processes.md)
- [Recurring process runtime limits](../framework/recurring-processes.md)
- [Messaging provider behavior](../framework/messaging.md)
- [Source precedence](../agent/source-precedence.md)
