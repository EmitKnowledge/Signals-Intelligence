# Explicit semantic cache-aside

**Classification:** CANONICAL when measurement or availability requirements demonstrate a need (approved pattern 5).

Keep new work uncached by default. When justified, cache small, stable, non-personalized data with application-owned keys that include every business identity dimension, explicit TTL/staleness/invalidation ownership, safe miss behavior, and provider-level tests.

Do not output-cache authenticated, personalized, body-dependent, or side-effecting results. Do not use cache or process-local locks as durable state, an idempotency ledger, or cross-host coordination.

Consult [caching](../framework/caching.md) and [canonical examples](../references/canonical-examples.md). Use [`signals-implement-feature`](../../../.agents/skills/signals-implement-feature/SKILL.md) for a cross-layer cache change.
