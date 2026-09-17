# Inheritance-based shared external-client base

**Classification:** ACCEPTABLE for existing integrations (approved pattern 13).

Maintain a stable shared base when it already centralizes transport, authentication, throttling, telemetry, and verified operation-specific resilience. Do not rewrite it solely to remove inheritance.

For new integrations, prefer a narrow provider-neutral Core port plus a provider adapter composed with shared transport handlers/policies. Validate every response, redact telemetry, and classify reads versus mutations before retry. When mutation retry needs cross-boundary idempotency or reconciliation, apply the [reliability design gate](../architecture/reliability-design-gate.md).

Do not grow one base class across unrelated providers, leak wire/SDK types inward, bypass TLS, hardcode secrets, or apply one retry policy to all operations.

Consult [layer responsibilities](../architecture/layer-responsibilities.md) and use [`signals-external-integration`](../../../.agents/skills/signals-external-integration/SKILL.md) for the complete provider boundary.
