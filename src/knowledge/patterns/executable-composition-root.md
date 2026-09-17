# Per-executable DI composition root

**Classification:** CANONICAL (approved pattern 10).

Give each Web, Worker, and necessary utility executable one deliberate composition root. Prefer marker-type root lists, then verify the effective root-plus-direct-reference graph for processes, convention-selected aspects, and exports. Keep project references free of unused/test implementations, use one `[Export]` per contract, use settable property `[Import]` on mediated objects, and bootstrap once.

Treat processes/contexts as transient and configured aspect objects/static configuration as process-wide. Isolate incompatible test graphs.

Do not treat marker omission as exclusion when a root still references an adapter, scan every output DLL, use field imports, depend on service-location in ordinary code, include multiple exports, or copy an entire Web graph into Worker/Migrator.

Consult [dependency injection](../docs/signals/dependency-injection.md) and [application startup](../docs/architecture/application-startup.md).
