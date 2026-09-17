# Pattern: Filtering

## Projects inspected

A, B, C, D, F, G, H, I, J, K and Signals-Boilerplate; representative comparisons are Boilerplate/D/K query filters, J actor-derived application filters, and C dynamic SQL.

## Implementation A — allow-listed repository filters (Boilerplate, D, K)

### Files/classes and architecture

Boilerplate [`ApiQueryOptions.cs`](<../../../upstream/Signals-Boilerplate/30 Hosts/01 Web/App.Web/Endpoints/Base/Dtos/ApiQueryOptions.cs>) sanitizes nested transport data, Core [`QueryOptions.cs`](<../../../upstream/Signals-Boilerplate/10 Core/01 Domain/App.Core.Domain/Common/QueryOptions.cs>) defines filters, and [`UserRepository.cs`](<../../../upstream/Signals-Boilerplate/20 Infrastructure/01 Repositories/App.Infrastructure.Repositories/Users/UserRepository.cs>) maps known filter names to SQL columns while binding values as parameters. D/K carry the same separation.

Advantages: clients cannot select arbitrary SQL identifiers; values remain parameterized; repository owns storage vocabulary; one query object is reusable. Concerns: string field names are still weakly typed; unknown fields need a consistent reject/ignore policy; operator semantics are limited.

## Implementation B — caller-derived filters (Project J and K)

J [`ListApplications.cs`](<../../../production/Project-J/03 Core/03 Processes/Applications/ListApplications.cs>) augments filters according to the current participant before repository access. K [`Users/List.cs`](<../../../production/Project-K/20 Domain/24 Processes/App.Domain.Processes/Users/List.cs>) excludes the current actor in Core.

Advantages: security scope is server-derived and cannot be widened by request input. Concerns: mixing visibility policy into a generic filter collection can hide authorization semantics; later in-memory filtering complicates count/paging.

## Implementation C — interpolated legacy filters (Project C)

[`AssemblyRepository.cs`](<../../../production/Project-C/20 Domain/23 Repository/App.Domain.DataRepository/Assemblies/AssemblyRepository.cs>) constructs parts of search/order SQL using input text; other early list queries return counts that do not reflect the search. This is flexible but exposes injection and semantic drift.

## Differences

A separates external names, allowed storage columns, and bound values. B adds a prior policy layer. C conflates request text and SQL construction. The critical distinction is not “dynamic SQL versus static SQL,” but whether every identifier is selected from code and every value is parameterized.

## Signals mechanisms involved

Sanitized API DTOs, specifications, `CallerContext`, typed process inputs, and repository boundaries. Signals does not impose filter semantics; these are application conventions.

## Relationship to Boilerplate

Boilerplate provides the clearest baseline: transport sanitization followed by a Core query model and repository allow-listing. Actor-derived filters are a useful production extension when kept distinct from user filters.

## Candidate preferred approach

Model user filters separately from mandatory visibility constraints; validate supported field/operator/value combinations; map field names to fixed expressions; parameterize values; and apply identical effective predicates to data and count queries. Prefer typed filter objects for high-value domains.

## Possible legacy approaches

Raw SQL fragments in DTOs, string interpolation, silent unknown-filter acceptance, client-supplied tenancy/ownership filters, and count queries with different predicates.

## Confidence

**Confidence: HIGH.**

## Questions requiring human judgement

- Should unsupported filters fail or be ignored for backward compatibility?
- Which constraints are authorization policy rather than ordinary filtering?
- Is a typed filter model worth the migration cost for each API family?
