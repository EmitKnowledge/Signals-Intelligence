# Pattern: Search and list

## Projects inspected

Broad inspection: A, B, C, D, F, G, H, I, J, K, plus Signals-Boilerplate. Deep traces: Boilerplate/D/K user lists, J applications, C assemblies/users, and I product search.

## Implementation A — database-owned query with an explicit adapter (Boilerplate, D, K)

### Files/classes and architecture

- Boilerplate [`Endpoints/Users/List.cs`](<../../../upstream/Signals-Boilerplate/30 Hosts/01 Web/App.Web/Endpoints/Users/List.cs>) sanitizes transport input and composes Core [`Users/List.cs`](<../../../upstream/Signals-Boilerplate/10 Core/03 Processes/App.Core.Processes/Users/List.cs>).
- [`QueryOptions.cs`](<../../../upstream/Signals-Boilerplate/10 Core/01 Domain/App.Core.Domain/Common/QueryOptions.cs>) carries search, page, page size, orders, and filters.
- [`IUserRepository.cs`](<../../../upstream/Signals-Boilerplate/10 Core/02 Contracts/App.Core.Contracts/IUserRepository.cs>) and [`UserRepository.cs`](<../../../upstream/Signals-Boilerplate/20 Infrastructure/01 Repositories/App.Infrastructure.Repositories/Users/UserRepository.cs>) perform parameterized filtering/search, whitelisted ordering, `OFFSET/FETCH`, and a separate count.
- D and K reproduce the same full flow; K Core [`Users/List.cs`](<../../../production/Project-K/20 Domain/24 Processes/App.Domain.Processes/Users/List.cs>) also derives actor-aware exclusion.

Advantages: stable cross-layer query contract; database does the expensive work; sorting/filter names are allow-listed; total count is explicit; host DTO prevents arbitrary nested input. Concerns: data and count are separate statements and can observe different snapshots; duplicated host/Core authorization needs a documented trust boundary; pagination defaults and maximum size remain application policy.

## Implementation B — repository filtering followed by process-side enrichment (Project J)

### Files/classes and architecture

- Proxy API [`Applications/ListApplications.cs`](<../../../production/Project-J/04 Clients/01 Web/Processes/Applications/ListApplications.cs>) maps query and response.
- Core [`Applications/ListApplications.cs`](<../../../production/Project-J/03 Core/03 Processes/Applications/ListApplications.cs>) adds actor-derived filters, retrieves base rows, composes detail processes per row, then applies status filtering/sorting/paging in memory.
- [`IApplicationRepository.cs`](<../../../production/Project-J/03 Core/02 Repositories/Applications/IApplicationRepository.cs>) and [`ApplicationRepository.cs`](<../../../production/Project-J/02 Infrastructure/01 DatabaseRepositories/Applications/ApplicationRepository.cs>) parameterize values and whitelist fields, but intentionally do not own final pagination.

Advantages: authorization-derived filters cannot be supplied by clients; computed status can participate in the final result; the API maps total count. Concerns: N+1 composition, child fault handling is incomplete, memory work grows with the unpaged set, and count/order semantics differ depending on computed filters.

## Implementation C — specialized top-N integration search (Project I)

[`Products/SearchProducts.cs`](<../../../production/Project-I/03 Core/03 Processes/Products/SearchProducts.cs>) calls an integration repository that uses parameterized `LIKE` and `TOP PageSize`; the Auto API is [`Web/Processes/Products/SearchProducts.cs`](<../../../production/Project-I/04 Clients/01 Web/Processes/Products/SearchProducts.cs>). This is compact for an external catalog, but it sorts after truncation and has neither page navigation nor total count.

## Differences

Implementation A exposes a general list contract and pushes set operations down. J must enrich rows before some business filters can be resolved. I is a bounded lookup rather than a paginated list. C's older repositories interpolate query/order fragments and sometimes return an unfiltered count, so their visible contract is materially less safe and less consistent.

## Signals mechanisms involved

Explicit and Proxy `ApiProcess`, `IDtoData`, `BusinessProcess`, `Continue`, `ListResult<T>`, caller context, validation specifications, and imported repository contracts.

## Relationship to Boilerplate

Implementation A is the Boilerplate pattern. D/K demonstrate that it is also current production convention, while J demonstrates the legitimate exception where business-derived data is unavailable to the base SQL query. The architecture patient-search example confirms the full boundary/query design but intentionally prefers a descriptive name such as `SearchUsers` over the generic Boilerplate `List` because process names participate in runtime identity.

## Candidate preferred approach

Use a descriptively named explicit boundary DTO/process; normalize and cap query options; derive security filters from caller context; let a repository perform parameterized search/filter/order/page/count with a unique tie-breaker; return a typed list plus total. If computed fields force process-side filtering, make that exceptional and explicit, batch enrichment, propagate every child fault, and define whether total count is before or after business filtering.

## Possible legacy approaches

Interpolated search/order input, unbounded reads followed by in-memory paging, `TOP` without stable ordering/page identity, counts that ignore active filters, and direct exposure of repository query objects.

## Confidence

**Confidence: HIGH.** General database-backed lists are strongly evidenced; enriched/integration searches remain capability-dependent.

## Questions requiring human judgement

- Is total count defined before or after computed/business filters?
- Which lists require snapshot-consistent data and count?
- What maximum page sizes and stable tie-break ordering are product requirements?
