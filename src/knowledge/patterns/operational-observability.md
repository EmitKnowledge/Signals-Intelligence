# Lifecycle telemetry plus redacted operational records

**Classification:** CANONICAL (approved pattern 18).

Use Signals lifecycle logging for process execution, structured/redacted adapter telemetry for remote exchanges, and durable business outcome records when recovery depends on them. Join them with correlation and stable operation/business identifiers.

Define success, partial success, and failure consistently. Instrument authentication/authorization/guard rejections at the gateway/security boundary because they occur before normal process logging/auditing. Define retention and access for PII.

Do not duplicate raw payload logs at every layer, use logs as the idempotency/workflow ledger, expose secrets, or log a required failure and return success.

Consult [results/errors](../docs/signals/results-and-errors.md), [execution context](../docs/signals/execution-context.md), and [testing architecture](../docs/architecture/testing-architecture.md).
