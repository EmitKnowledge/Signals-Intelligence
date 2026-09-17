# Sanitized transport DTO and allow-listed mapping

**Classification:** CANONICAL (approved pattern 12).

Own public DTOs in Web whenever identity, compatibility, or representation matters. Sanitize every untrusted nested string, validate shape, map only allowed fields, derive actor/server-owned values, and explicitly map faults, payload, and metadata.

Keep Core requests, Domain types, persistence rows, provider wire DTOs, and transient messages separate according to ownership. Small inheritance is acceptable only while contracts truly share meaning; explicit mapping is safer as they evolve.

Do not return entities/provider DTOs publicly, trust client actor/status fields, use shallow sanitation, or rely on untested positional/reflection mapping.

Consult [API processes](../framework/api-processes.md), [dependency rules](../architecture/dependency-rules.md), then apply [`signals-api-process`](../../../.agents/skills/signals-api-process/SKILL.md).
