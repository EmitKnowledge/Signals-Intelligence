# Layered solution with inward dependencies

**Classification:** CANONICAL (approved pattern 29).

Use dependency-light Common/Configuration/Resources foundations; Core Domain/Contracts/Processes; outward Repository and provider Integration adapters; Web/Worker/Migrator composition roots; and boundary-aligned tests. Preserve ownership and dependency direction even when a small solution combines or omits unused projects.

Migrate existing layouts incrementally around changed behavior. A physical legacy folder is not automatically a dependency violation, while a Core reference to a provider SDK is.

Do not create empty/cosmetic layers, mass-move a production application, or let Core/Contracts reference hosts or concrete adapters.

Consult [canonical structure](../docs/architecture/canonical-solution-structure.md) and [dependency rules](../docs/architecture/dependency-rules.md).
