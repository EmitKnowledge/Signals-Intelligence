# Pattern: Pagination

## Projects inspected

A–D and F–K, plus Signals-Boilerplate. Deep evidence: Boilerplate/D/K database paging, C `QueryMultiple`, J in-memory paging, and I bounded product search.

## Implementation A — normalized offset paging plus count (Boilerplate, D, K)

### Files/classes and architecture

Boilerplate [`QueryOptions.cs`](<../../../upstream/Signals-Boilerplate/10 Core/01 Domain/App.Core.Domain/Common/QueryOptions.cs>) owns defaults/normalization; [`Users/List.cs`](<../../../upstream/Signals-Boilerplate/10 Core/03 Processes/App.Core.Processes/Users/List.cs>) calls repository search and count; [`UserRepository.cs`](<../../../upstream/Signals-Boilerplate/20 Infrastructure/01 Repositories/App.Infrastructure.Repositories/Users/UserRepository.cs>) applies stable ordering and `OFFSET/FETCH`. D and K follow this form.

Advantages: conventional API contract and efficient normal-size pages; total is explicit; repository can optimize. Concerns: separate count/data snapshots, offset cost on deep pages, and unstable results unless a unique tie-breaker is always appended.

## Implementation B — one round trip with multiple result sets (Project C)

C [`UserRepository.cs`](<../../../production/Project-C/20 Domain/23 Repository/App.Domain.DataRepository/Users/UserRepository.cs>) uses Dapper `QueryMultiple` to obtain page and count together. It reduces round trips, but interpolates ordering/offset and does not consistently apply search to the count, so atomic proximity does not repair contract mismatch.

## Implementation C — page after enrichment (Project J)

[`Applications/ListApplications.cs`](<../../../production/Project-J/03 Core/03 Processes/Applications/ListApplications.cs>) loads repository rows, composes detail data, performs computed filtering and sorting, then pages in memory. This preserves computed-field semantics but creates N+1 and unbounded-memory behavior.

I's product search is a related non-pageable `TOP PageSize` lookup and should not be presented as full pagination.

## Differences

A pages the persisted query; B packages data/count together but has unsafe/inconsistent construction; C can page computed business state but only after materialization. Offset paging is dominant; no consistent production cursor/keyset convention was found.

## Signals mechanisms involved

`ListResult<T>.TotalCount`, API/Core query DTOs, validation, repository contracts, and process composition for enriched rows. Pagination itself is application-owned.

## Relationship to Boilerplate

Boilerplate establishes the present offset/count baseline and sanitizes page inputs at the host. It does not settle snapshot consistency, maximum page size, or cursor pagination.

## Candidate preferred approach

For ordinary lists, normalize one-based page input, cap page size, require deterministic order plus unique tie-breaker, execute filtering/order/page in the repository, and calculate count from the identical predicate. Use a transaction/single statement only where count-page consistency matters. For very deep or changing feeds, consider a separately versioned cursor contract.

## Possible legacy approaches

Zero/negative unnormalized pages, interpolated offsets, `TOP` followed by sorting, in-memory pagination over unbounded datasets, inconsistent counts, and paging without deterministic ordering.

## Confidence

**Confidence: HIGH.** The offset candidate is well evidenced; cursor adoption is an unevidenced future option rather than a discovered production convention.

## Questions requiring human judgement

- Are clients coupled to one-based offset semantics?
- Which endpoints require exact page/count snapshot consistency?
- Which datasets justify a cursor contract?
