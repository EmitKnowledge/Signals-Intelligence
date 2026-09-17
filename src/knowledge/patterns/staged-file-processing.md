# Staged file processing with incomplete controls

**Classification:** ACCEPTABLE for existing flows (approved pattern 14).

Retain the separation of HTTP upload, parsing, row validation/domain mapping, persistence, and declarative export. When changing it, preserve/version existing templates and decide compatibility before correcting suspicious mappings.

For new work, also require size/count/content controls, versioned intermediate rows, precise location diagnostics, explicit atomic-versus-partial policy, source/checksum/outcome tracking, bounded streaming/staging, verified export mapping, and licensing/security controls.

Do not trust extensions, silently default enums, couple unversioned headers to column positions, load unbounded files, or collapse every row error to one generic fault.

Consult [API processes](../docs/signals/api-processes.md), [results/errors](../docs/signals/results-and-errors.md), and [feature placement](../docs/architecture/feature-placement.md).
