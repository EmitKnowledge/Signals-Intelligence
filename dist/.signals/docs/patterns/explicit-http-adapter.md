# Explicit HTTP adapter

**Classification:** CANONICAL (approved pattern 1).

Use an explicit Web `ApiProcess` whenever HTTP policy, actor derivation, DTO ownership, validation, response mapping, or public-contract stability matters.

Required shape: explicit GET read or POST command; boundary security; `IDtoData` sanitation; transport validation; trusted actor/server fields; allow-listed Core mapping; `Continue`; immediate fault check; public projection. Proxy is limited to mapping-only boundaries. Auto is limited to intentionally public, already-secured transparent Core contracts.

Do not put the reusable use case in Web, trust client actor fields, share method-dependent routes, rely on `ANY`, or assume current PUT/PATCH/DELETE bodies execute.

Consult [API processes](../framework/api-processes.md), [feature placement](../architecture/feature-placement.md), then apply [`signals-api-process`](../../../.agents/skills/signals-api-process/SKILL.md) and inspect [canonical examples](../references/canonical-examples.md).
