# Repository-owned offset pagination and count

**Classification:** CANONICAL (approved pattern 19).

Normalize one-based page input, cap page size, require deterministic ordering with a unique tie-breaker, execute paging in the repository, and calculate total count from the identical effective predicate.

Define whether data/count need one snapshot. Treat cursor pagination as a separately versioned contract for deep or rapidly changing feeds, not a silent implementation change.

Do not interpolate offsets/order, sort after `TOP`, page unbounded memory by default, omit a tie-breaker, or return counts with different filters.

Consult [feature placement](../architecture/feature-placement.md), then apply [`signals-data-access`](../../../.agents/skills/signals-data-access/SKILL.md).
