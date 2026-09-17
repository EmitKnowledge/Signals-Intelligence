# Pattern: Transactions

## Projects inspected

All ten production repositories. Explicit transaction evidence was strongest in B, C, D, F, G, and K; no general transaction convention was found in A, H, I, or J.

## Implementation A — repository-scoped callback transaction (Projects B and G)

### Files/classes and architecture

B [`BaseUsingExtensionRepository.cs`](<../../../production/Project-B/04 Infrastructure/01 DatabaseRepositories/Base/BaseUsingExtensionRepository.cs>) wraps a callback in connection/transaction/commit and uses a configured semaphore; [`Users/UserRepository.cs`](<../../../production/Project-B/04 Infrastructure/01 DatabaseRepositories/Users/UserRepository.cs>) passes the transaction to Dapper and bulk operations for access replacement. G [`BaseRepository.Setup.cs`](<../../../production/Project-G/04 Infrastructure/01 Repositories/Base/BaseRepository.Setup.cs>) adds explicit rollback; pathway definition/step writes use the same transaction.

Advantages: one repository method owns one local atomic invariant; transaction propagation is visible; rollback preserves failure. Concerns: a process calling several repository methods is still not atomic; a process-local semaphore is not distributed concurrency control; some multi-statement methods bypass the helper.

## Implementation B — focused manual transaction (Project D)

D [`AppSettingsRepository.cs`](<../../../production/Project-D/20 Domain/23 Repository/App.Domain.DataRepository/Settings/AppSettingsRepository.cs>) begins a transaction, merges each setting with the same transaction, and commits the category. This is easy to audit and correctly scoped, but repeats plumbing and needs consistent disposal/rollback behavior.

## Implementation C — ambient or incomplete transaction (C, K, F)

C [`CostItemRepository.cs`](<../../../production/Project-C/20 Domain/23 Repository/App.Domain.DataRepository/CostItems/CostItemRepository.cs>) and K refugee bulk operations use `TransactionScope`. K also has a callback helper that can swallow failure depending on its error callback. F [`InvoiceRepository.cs`](<../../../production/Project-F/20 Domain/23 Repository/App.Domain.DataRepository/Invoices/InvoiceRepository.cs>) commits a parent SQL transaction before writing items, so the apparent aggregate operation is not atomic.

## Differences

A/B bind one explicit connection/transaction through every command. Ambient scopes reduce plumbing but make enlistment/runtime behavior less obvious. F demonstrates why a transaction's lexical presence is insufficient: all invariant-bearing statements must actually participate.

## Signals mechanisms involved

Signals processes do not create implicit transactions. `[Import]`, `Continue`, distributed publish, retries, and repository execution all remain outside a transaction unless the application explicitly scopes them.

## Relationship to Boilerplate

Boilerplate has repository abstractions but no comprehensive unit-of-work convention. B/G provide the clearest production candidates for local database atomicity.

## Candidate preferred approach

Put single-aggregate atomicity behind one repository method; use one explicit connection/transaction and pass it to every statement/bulk operation; rollback/rethrow without masking the original error; enforce concurrent invariants with database constraints/locking; and never imply that HTTP, queues, email, or remote APIs share the local transaction.

## Possible legacy approaches

Static semaphores as the only concurrency protection, multi-repository process writes assumed atomic, transaction objects not passed to every command, early commit followed by child writes, and helpers that convert rollback failures into success.

## Confidence

**Confidence: HIGH.** Local atomicity findings are direct; callback versus explicit plumbing is an implementation choice.

## Questions requiring human judgement

- Which business operations require cross-repository atomicity?
- Are database schemas enforcing the uniqueness/concurrency assumptions found in validation?
- Is `TransactionScope` supported consistently across deployed providers?
