# Inward capability port and exported adapter

**Classification:** CANONICAL (approved pattern 22).

Define repository/external capabilities in Core Contracts with Domain or provider-neutral types. Import contracts into Core. Implement database operations outward with Dapper and expose exactly one implementation per scanned graph through `[Export]`. Declare each SQL string locally inside the repository method that passes it to Dapper; do not store SQL in fields, properties, shared constants, query holders/catalogs, or separate files.

Use aggregate-level repository methods for local atomic invariants. State absence, conflict, partial-result, latency/failure, and retry semantics in the capability. Keep SQL/HTTP/SDK/wire types inside the adapter.

Do not import concrete implementations into Core, resolve them through `SystemBootstrapper`, expose raw connections/SQL/HTTP responses, use any ORM/application data-access library other than Dapper, or call remote adapters repositories by default.

Consult [dependency rules](../architecture/dependency-rules.md), then apply [`signals-data-access`](../../../.agents/skills/signals-data-access/SKILL.md) for database repositories or [`signals-external-integration`](../../../.agents/skills/signals-external-integration/SKILL.md) for external systems.
