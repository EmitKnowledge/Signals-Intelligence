# Curated Signals examples

These examples are intentionally small. They show the boundaries and lifecycle obligations that matter; they are not complete modules and contain no project-specific business logic or configuration.

- [HTTP-to-Core feature](http-to-core-feature.md): explicit transport adapter, trusted mapping, continuation, and fault check.
- [Core process composition](core-process-composition.md): named child operations and explicit required/best-effort policy.
- [Data-access boundary](data-access-boundary.md): inward port, outward adapter, scoped query, and local transaction ownership.

Use the exact public API supported by the target application's Signals package cohort. Follow the linked pattern cards for obligations that do not fit in a short snippet.
