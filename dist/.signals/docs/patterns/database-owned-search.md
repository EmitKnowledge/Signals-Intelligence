# Database-owned search/filter/order/page/count

**Classification:** CANONICAL (approved pattern 24).

Use an explicit sanitized Web query DTO, a Core-owned normalized query contract with actor-derived mandatory scope, and a repository that performs parameterized search/filter/order/page/count through Dapper and returns a typed list plus total. Declare the SQL locally in the repository method that invokes Dapper; never lift it into a field, shared constant, or query catalog.

Select only public-safe columns and use one effective predicate. Process-side computed filtering is an explicit bounded exception: batch enrichment, propagate all child faults, and define total/order semantics.

Do not expose storage vocabulary, interpolate query fragments, hydrate unbounded sets by default, or return a total with different scope/filters.

Consult [feature placement](../architecture/feature-placement.md), then apply [`signals-data-access`](../../../.agents/skills/signals-data-access/SKILL.md).
