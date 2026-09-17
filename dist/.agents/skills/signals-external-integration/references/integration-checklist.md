# External integration checklist

## Contents

1. [Capability and requirements](#capability-and-requirements)
2. [Repository discovery](#repository-discovery)
3. [Boundary design](#boundary-design)
4. [Provider implementation](#provider-implementation)
5. [Exposure and orchestration](#exposure-and-orchestration)
6. [Operations and security](#operations-and-security)
7. [Tests and final validation](#tests-and-final-validation)

Use `N/A — reason` for an inapplicable item. Mark an unresolved item as a decision, not as complete.

## Capability and requirements

- [ ] Name the external system and the application capability.
- [ ] Classify direction as outbound, inbound, or bidirectional.
- [ ] Identify the trigger: synchronous call, HTTP callback, message, file, device, schedule, or other.
- [ ] Identify the source of truth and conflict policy.
- [ ] Define success, provider unavailable, partial success, and ambiguous outcome.
- [ ] Decide which effects are required and which are explicitly best effort.
- [ ] Identify synchronous/deferred behavior and caller-visible completion semantics.
- [ ] Define operation idempotency and duplicate handling.
- [ ] Identify affected applications, hosts, and deployment topology.

### Integration/API

- [ ] Confirm protocol: REST, SOAP, GraphQL, gRPC, database, file, messaging, SDK, device, or other.
- [ ] Confirm exact API/schema/SDK/message version and compatibility policy.
- [ ] Confirm environment-specific endpoints and available sandbox/test environment.
- [ ] Confirm authentication, token refresh/signing/certificate behavior, scopes, and required headers.
- [ ] Confirm expected payloads, response/error shapes, pagination/cursors, rate limits, and concurrency rules.
- [ ] Confirm webhook/callback signature, replay, ordering, and acknowledgement behavior when inbound.
- [ ] Confirm correlation-id propagation and provider diagnostic identifiers.

### Data

- [ ] Identify internal and external identifiers and their ownership/lifecycle.
- [ ] Define mandatory/optional fields and missing-data behavior.
- [ ] Define enum/status mappings and unknown-value behavior.
- [ ] Define date, time, timezone, locale, currency, amount, and precision rules.
- [ ] Identify PII, medical/payment/security data, retention, residency, and redaction requirements.

## Repository discovery

- [ ] Read applicable repository instructions.
- [ ] Inventory solution/project files, target frameworks, Signals versions, package references, and project references.
- [ ] Map physical projects to Core, Contracts, Integration Contracts, Business Processes, Distributed Processes, Infrastructure, Integration Infrastructure, API Processes, Composition Roots, and Tests.
- [ ] Search existing capability/provider code across all layers and applications.
- [ ] Trace callers, `Continue` chains, imports/exports, scan roots, configuration, and tests.
- [ ] Inspect several analogous integrations when available.
- [ ] Distinguish canonical conventions from intentional legacy/compatibility and violations.
- [ ] Record why an existing contract/process/adapter is reused or why a new one is required.
- [ ] Confirm the need is not already owned by a Signals/framework provider abstraction that should be configured rather than wrapped.

## Boundary design

- [ ] Define/reuse a Core-owned capability contract in the logical Integration Contracts area.
- [ ] Use application capability names rather than vendor route/SDK names.
- [ ] Keep provider identity in the contract name only when application policy requires it.
- [ ] Use Core/Domain/provider-neutral input and output types.
- [ ] Keep HTTP, SDK, wire DTO, external schema, and vendor exception types out of Core/public contracts.
- [ ] Define cancellation, timeout, pagination, identifiers, expected failures, and partial-result semantics as applicable.
- [ ] Follow existing sync/async and Signals result/error conventions; introduce no competing abstraction.
- [ ] Assign the provider to its own infrastructure integration project.
- [ ] Keep several capabilities together only when they belong to the same external-system boundary.
- [ ] Present the architecture plan with discovered physical paths before substantial edits.

## Provider implementation

- [ ] Reference Core Contracts from the provider project; reference vendor packages only there.
- [ ] Implement endpoint/version/header/authentication/token construction inside the adapter.
- [ ] Keep provider request/response/SDK/database/file/message models inside the adapter.
- [ ] Map explicitly between Core-owned and provider-owned models.
- [ ] Validate transport status and required response fields before returning success.
- [ ] Translate known provider failures into stable established application semantics.
- [ ] Preserve safe internal diagnostic codes/correlation without leaking vendor exceptions to Core.
- [ ] Define connection/request timeouts and propagate cancellation where supported.
- [ ] Implement pagination, throttling, and rate-limit handling where required.
- [ ] Retry only classified transient safe operations.
- [ ] Require verified idempotency or an approved recovery protocol before retrying mutations.
- [ ] Avoid a generic shared provider project/base/helper unless an existing narrow standard justifies it.

## Exposure and orchestration

- [ ] Put the business decision and provider-call timing in a Core Business/Distributed Process.
- [ ] Use a Business Process for cohesive synchronous completion.
- [ ] Use a Distributed Process only when deferred Signals semantics and reliability policy fit, not merely because a provider exists.
- [ ] Keep cross-provider sequencing, required/best-effort choices, partial outcomes, and compensation in Core.
- [ ] Route external exposure through API Process -> Core process -> contract -> adapter.
- [ ] Route inbound calls through API/transport Process -> Core process; keep webhook business logic out of the endpoint.
- [ ] Keep externally accessible controllers/endpoints out of the provider project.
- [ ] Ensure API and Core processes do not reference a concrete adapter, HTTP client, or vendor SDK.

## Operations and security

- [ ] Follow typed configuration and host-owned source/precedence conventions.
- [ ] Validate required configuration at startup.
- [ ] Supply credentials, keys, tokens, certificates, and connection strings from an approved secret mechanism.
- [ ] Commit no secrets or production-only endpoint values.
- [ ] Validate inbound signatures/authentication before applying business effects.
- [ ] Avoid TLS validation bypasses and insecure global callbacks.
- [ ] Emit structured provider/operation/duration/outcome/retry/timeout/rate-limit telemetry.
- [ ] Propagate or create correlation according to repository conventions.
- [ ] Redact secrets, authorization values, payment data, medical payloads, and unnecessary PII.
- [ ] Define operational alerts, sandbox/live-test ownership, and recovery actions when required.

## Tests and final validation

- [ ] Core tests use a fake/mock contract and prove success, failures, mapping, and no later side effect after required failure.
- [ ] Adapter contract tests use a local stub by default and cover request/response mapping, auth headers, statuses/errors, malformed data, cancellation/timeouts, pagination/rate limits, retry classification, and idempotency.
- [ ] API tests prove route/message binding, sanitation, authentication/signature handling, Core continuation, and public mapping when exposed.
- [ ] Distributed/Worker tests prove foreground/message/work/provider acknowledgement/repeat/shutdown behavior when used.
- [ ] Live sandbox tests are opt-in, isolated, non-production, and not required for normal CI unless explicitly supported.
- [ ] Startup tests prove configuration validation and exactly one implementation in each affected effective scan graph.
- [ ] Architecture tests prove forbidden project references and vendor namespaces/packages are absent from Core/API processes.
- [ ] Core, Business Processes, and API Processes do not reference the provider project.
- [ ] One distinct external system owns one provider integration project; unrelated providers are not grouped.
- [ ] Vendor DTOs, SDK types, raw responses, and vendor exceptions do not leak across the adapter boundary.
- [ ] The affected solution builds and focused/relevant broader tests pass.
- [ ] The handoff reports files, commands/results, assumptions, significant existing inconsistencies, compatibility constraints, operational requirements, and unresolved decisions.
