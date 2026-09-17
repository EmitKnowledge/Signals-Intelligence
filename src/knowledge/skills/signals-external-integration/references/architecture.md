# External integration architecture

## Contents

1. [Logical roles, physical evidence](#logical-roles-physical-evidence)
2. [Discovery procedure](#discovery-procedure)
3. [Boundary and dependency rules](#boundary-and-dependency-rules)
4. [Contract and model ownership](#contract-and-model-ownership)
5. [Process and exposure selection](#process-and-exposure-selection)
6. [Provider adapter design](#provider-adapter-design)
7. [Composition and configuration](#composition-and-configuration)
8. [Reliability, errors, and observability](#reliability-errors-and-observability)
9. [Testing architecture](#testing-architecture)
10. [Clarification gates](#clarification-gates)

## Logical roles, physical evidence

Map architecture from dependency evidence before folder names. Numeric Boilerplate paths are defaults, not requirements.

| Logical role | Strong evidence | Possible physical names |
|---|---|---|
| Core Domain | Stable models and pure rules; no host/provider references | `Core/Domain`, `Domain`, feature domain projects |
| Core Contracts | Interfaces consumed by Core; provider-neutral models | `Core/Contracts`, `Application/Abstractions`, `Domain/Ports`, `SharedKernel/Contracts` |
| Integration Contracts | External capability ports within Core Contracts | `Integrations/<Capability>`, `Ports/External`, feature-owned contracts |
| Business Processes | `BusinessProcess` use cases, specifications, Core orchestration | `Core/Processes`, `Application/Processes`, feature application projects |
| Distributed Processes | `DistributedProcess`, `Map`, `Work`, transient message contracts | Usually Core Processes; sometimes a deliberate host-process assembly |
| Integration Infrastructure | Concrete provider protocol/SDK code implementing a Core contract | `Infrastructure/Integrations`, `Integrations.<Provider>`, `Adapters/<Provider>` |
| API/transport Processes | `ApiProcess`/transport binding and public DTOs | Web endpoint/process assembly |
| Composition Root | Executable bootstrap, assembly scan roots, provider selection | Web/Worker `Program`, `Startup`, `SignalsStartup`, host modules |
| Tests | Tests mirroring Core, adapter, Web, Worker, startup, architecture | Dedicated or safely combined test projects |

Rank evidence as: project references, Signals constructs, namespaces, analogous current implementations, project names, then directories. A folder named `Domain` can contain an outward legacy project; a folder named `Infrastructure` can still violate dependencies.

The common Boilerplate-style mapping is:

```text
10 Core/02 Contracts/<Application>.Core.Contracts/Integrations/<Capability>/
20 Infrastructure/03 Integrations/<Application>.Integrations.<Provider>/
```

Some Signals repositories label the second numeric group `30 Integrations`, omit numeric groups, or organize contracts by feature. Treat all of these as physical variants and preserve the repository's proven convention; never calculate a path from this example.

For repositories with several applications or hosts, build a separate role and composition map for each affected executable. Do not assume that one provider implementation or scan set is shared everywhere.

## Discovery procedure

1. Read every applicable `AGENTS.md` from repository root to the files in scope.
2. Inventory `*.sln`, `*.slnx`, `*.csproj`, target frameworks, Signals package cohorts, vendor packages, and project references.
3. List projects through the solution tooling when available; compare solution membership with references on disk.
4. Search for `BusinessProcess`, `DistributedProcess`, `ApiProcess`, `ProxyApiProcess`, `AutoApiProcess`, `[Import]`, `[Export]`, `SystemBootstrapper`, bootstrap configurations, assembly markers, configuration elements, and test bootstraps.
5. Search provider names and synonyms plus capability verbs such as `FindPatient`, `TakePayment`, `SendMessage`, `Import`, `Export`, `Sync`, `Webhook`, and `Callback`.
6. Trace callers and `Continue`/`ContinueWith` chains. Trace all adapter exports to every host that can discover them.
7. Inspect several analogous integrations when present, including project files, contracts, configuration, adapters, host references/scans, and tests.
8. Classify found patterns using current framework behavior and packaged guidance: canonical, acceptable compatibility, legacy, or violation.
9. Write an internal map of logical role -> physical path/project -> evidence. Surface it in the plan when path choices are not obvious.

Search broadly before creating a new type. Similar capability names, old provider names, and feature-local ports can reveal reusable work that a folder-only search misses.

## Boundary and dependency rules

The compile-time direction is inward; runtime control reaches the provider through an injected contract.

```text
Web/API process -> Core Business/Distributed Process -> Core capability contract
                                                        ^
                                                        |
Host composition -> dedicated provider adapter ----------+
                                      |
                                      v
                                External system
```

Allowed references normally include:

```text
Core Process -> Core Contracts
Provider Adapter -> Core Contracts
Provider Adapter -> dependency-light Configuration/Common when needed
Host -> Core Processes + selected provider adapters
```

Forbidden references include:

```text
Core Contracts -> provider adapter or vendor SDK
Core Process -> provider adapter, HTTP client, or vendor SDK
API Process -> concrete provider adapter or vendor SDK
Provider Adapter -> Core Process or Host
One provider adapter -> another provider adapter
```

Create one infrastructure project per distinct external-system boundary. Default to `<Application>.Integrations.<Provider>`, but preserve an equivalent repository convention. One provider project may contain many related capabilities, for example `Epic/Patients`, `Epic/Appointments`, and `Epic/Doctors`. Unrelated systems such as Epic, Stripe, and SendGrid require separate projects.

If an existing generic integration assembly contains several providers, report it as a boundary problem. Put new providers in dedicated projects and migrate existing providers only within the authorized scope; do not perform an unrelated mass move.

Do not wrap a provider that Signals or the selected host framework already abstracts solely to satisfy a diagram. A framework-owned message channel, authentication handler, or host health provider can be selected in the composition root through its established abstraction. Create an application Core contract when a Core process needs an application capability; send account linking, provisioning, authorization decisions, message-triggered work, and other business behavior through Core processes.

## Contract and model ownership

Design the contract around what Signals needs:

```csharp
public interface IPatientRegistry
{
    // Use the repository's established sync/async/result conventions.
    // Express the application capability, not the vendor route.
}
```

Avoid names and signatures such as `ExecuteVendorRequest`, `GetApiV2PatientsResponse`, `HttpResponseMessage`, or an SDK's request/result type. A provider-explicit name such as `IEpicPatientIntegration` is valid when the provider identity is intentionally part of application policy; otherwise prefer capability names such as `IPatientRegistry` or `IPaymentGateway`.

| Model | Owner | Content |
|---|---|---|
| Public request/response | API/transport project | Public fields, binding, serialization, sanitation |
| Core process request/result | Core Processes | Business-use-case vocabulary |
| Integration request/result | Core Contracts | Provider-neutral capability vocabulary and stable external identifiers |
| Domain model | Core Domain | Stable domain state and pure behavior |
| Provider wire DTO/SDK type | Dedicated provider adapter | Vendor JSON/XML/SDK/database/message schema |

Map explicitly at every boundary. Never use inheritance to make Web, Core, Domain, and provider representations share a contract accidentally.

For each contract operation decide:

- required inputs and server-owned context;
- return shape and expected absence/conflict/provider-unavailable semantics;
- external and internal identifier ownership;
- pagination/cursor behavior and partial pages;
- cancellation and timeout behavior;
- safe repeat/idempotency semantics;
- date/time/timezone, currency/precision, enum, mandatory/optional, and PII mappings.

Use the repository's established Signals result/error abstraction. Do not invent a new wrapper only for this provider.

## Process and exposure selection

Use a Business Process when the operation is a cohesive use case that must complete synchronously from the caller's perspective. A remote call does not by itself justify a Distributed Process.

Use a Distributed Process only when the verified Signals lifecycle fits: foreground success can precede deferred completion, a compact versioned message can reconstruct the work, and repeat/delivery behavior has an accepted reliability outcome. Coordinating multiple providers is a reason to inspect distributed needs, not proof that deferral is correct. A synchronous multi-provider workflow can remain a Business Process composing smaller Business Processes.

Keep cross-provider decisions in Core:

- sequence and prerequisites;
- required versus best-effort effects;
- typed partial outcomes;
- compensation or reconciliation policy;
- source-of-truth and conflict resolution.

For outbound public exposure use:

```text
API Process -> Business/Distributed Process -> integration contract -> provider adapter
```

For inbound webhooks or callbacks use:

```text
External system -> API/transport Process -> Business/Distributed Process -> Domain/Core effects
```

Keep the endpoint thin. If provider signature verification or payload interpretation needs provider-specific code, define a Core-owned capability over a neutral raw envelope/result and invoke it from the Core process; the concrete provider verifier/parser remains in the adapter. Do not pass `HttpContext`, vendor SDK types, or a provider exception into Core.

## Provider adapter design

The adapter owns:

- endpoint and API-version construction;
- authentication headers, OAuth/token acquisition/refresh, signing, certificates, or SDK setup;
- transport, serialization/deserialization, wire models, required headers, and correlation propagation;
- response/status/error-envelope validation before success;
- bidirectional mapping between provider and Core-owned models;
- provider paging/cursors, rate-limit interpretation, and throttling;
- explicit connection/request timeouts and supported cancellation;
- operation-specific retry/circuit-breaker behavior;
- redacted logs/traces/metrics and safe diagnostic exception context.

Keep a provider-specific base client inside the provider project when several capabilities share real transport behavior. Prefer composed handlers/policies for new cross-cutting transport behavior. Do not create an inheritance hierarchy or common integration project across unrelated providers without an existing, narrowly justified repository standard.

Treat an external database, file exchange, device, SDK, or broker as the same kind of outward boundary. Its schema/driver/file/message types stay in its provider adapter even when the protocol is not HTTP. For database access, also apply the package's data-access skill and Dapper-only policy.

## Composition and configuration

Follow existing `[Import]`/`[Export]` or verified repository conventions. In current Signals patterns, Core imports a settable contract property and the adapter exports its implementation. The executable host references both sides, selects configuration/providers, and supplies deliberate scan roots.

Prove the effective root-plus-direct-reference discovery graph rather than trusting the marker list. Ensure each affected host discovers exactly one implementation for the contract and no test/unused provider assembly. Keep provider references localized to composition code; an executable's project reference does not authorize an API class to call the adapter.

Use the repository's typed configuration pattern. Keep non-secret typed shape dependency-light; load and validate it before accepting work. Supply secrets through the deployment environment or approved secret store. Never commit production endpoints, connection strings, passwords, API keys, client secrets, certificates, or tokens.

Document configuration precedence and environment-specific URL selection. Sandbox and production must be distinguishable without source edits.

## Reliability, errors, and observability

External systems are failure boundaries. Define timeout, cancellation, rate-limit, transient error, permanent error, malformed response, partial response, and ambiguous mutation outcomes.

Classify each operation:

- Safe read: retry only known transient failures with bounded policy and jitter/backoff matching local conventions.
- Idempotent mutation: retry only when the provider contract and key scope/retention are verified.
- Non-idempotent or ambiguous mutation: do not retry automatically. Require an approved idempotency/reconciliation decision when repetition or lost acknowledgement matters.
- Deferred or inbound repeated delivery: apply the reliability gate before adding deduplication, outbox/inbox, ledger, or reconciliation infrastructure.

Translate known provider statuses and vendor exceptions once at the adapter boundary into established provider-neutral failure semantics. Retain safe provider status/code/correlation information for diagnosis. Let unexpected defects follow centralized system-fault handling; do not expose vendor exception text or secrets to users.

Record structured provider, operation, duration, outcome category, external safe correlation id, retry count, timeout, and rate-limit events as required by project conventions. Redact authorization headers, credentials, tokens, payment data, medical payloads, and unnecessary PII. Logs are not a workflow or idempotency ledger.

## Testing architecture

Select tests by boundary:

| Boundary | Required proof |
|---|---|
| Core process | Contract calls/mapping, validation/security, typed faults, child-fault propagation, required/best-effort/partial behavior |
| Provider adapter | Wire mapping, URI/version/headers/auth, serialization, success/error shapes, timeout/cancellation, retry classification, pagination/rate limits, idempotency key, redaction |
| API/transport | Route/message, binding/sanitation, signature/raw-envelope handling, actor/server fields, Core continuation, public projection |
| Distributed/Worker | Foreground mapping, serialization, rehydration, repeat behavior, provider acknowledgement/retry/dead-letter, shutdown |
| Startup | Configuration validation, exact export, effective scan graph, provider selection per executable |
| Architecture | Project-reference direction, placement, no Core vendor packages/types, no API-to-adapter calls, one provider per integration project |

Use a local stub or fake server for deterministic adapter contract tests. Keep opt-in live sandbox smoke tests separate and credential-safe. A provider mock does not prove TLS, auth compatibility, real rate limiting, delivery acknowledgement, or sandbox contract drift.

## Clarification gates

Ask before contract or substantial implementation when missing facts decide:

- which system owns truth or how conflicts resolve;
- whether success requires the external effect or may be best effort/deferred;
- partial-success and compensation behavior;
- exact provider protocol/version/payload/error contract when it cannot be discovered;
- authentication/signature validation and approved secret source;
- mandatory identifier, time, currency, enum, or PII mapping;
- safe mutation repeat/idempotency semantics;
- delivery, ordering, duplicate, retry, dead-letter, or recovery guarantees;
- target application/host when several composition graphs are plausible.

Do not block on naming, folders, result types, DI attributes, configuration style, or test framework when current repository evidence establishes a safe convention.
