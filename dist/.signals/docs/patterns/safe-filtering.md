# Allow-listed filtering with mandatory scope

**Classification:** CANONICAL (approved pattern 15).

Keep user-selected filters separate from server-derived visibility constraints. Validate supported field/operator/value combinations, map identifiers to fixed storage expressions, parameterize all values, and apply the same effective predicate to rows and count.

Derive tenant/owner/participant scope in Core and make the repository enforce it independently of optional filters. Define reject-versus-ignore behavior for unknown public filters as a compatibility decision.

Do not pass SQL fragments/column names from DTOs, interpolate values, let clients weaken scope, or use mismatched count predicates.

Consult [feature placement](../architecture/feature-placement.md), then apply [`signals-data-access`](../../../.agents/skills/signals-data-access/SKILL.md).
