---
name: signals-external-integration
description: Design, implement, modify, diagnose, or review integrations between a Signals application and an external system such as a service, platform, REST/SOAP/GraphQL/gRPC API, database, SaaS product, device, message broker, third-party SDK or AI service, legacy system, EHR/HIS, payment or bank provider, identity provider, SMS provider, or email provider. Use whenever Signals code sends data to, receives data from, authenticates with, imports from, exports to, or otherwise depends on an external system, including inbound webhooks and callbacks.
---

# Signals external integration

## Purpose

Create a provider boundary that keeps business policy in Signals Core and all external protocol, SDK, wire-model, authentication, and endpoint details in a dedicated outward adapter.

Preserve this dependency direction:

```text
API/transport -> Core process -> Core integration contract <- provider integration -> external system
```

Treat numeric folder names and the Boilerplate tree as defaults only. Discover the repository's logical architecture before choosing physical paths.

## Read before editing

1. Read the repository instructions and [`AGENTS.md`](../../../AGENTS.md).
2. Apply [source precedence](../../../.signals/docs/agent/source-precedence.md) and the [Signals version gate](../../../.signals/docs/architecture/signals-version-compatibility.md).
3. Read this skill's [architecture guide](references/architecture.md) and [integration checklist](references/integration-checklist.md).
4. Read [dependency rules](../../../.signals/docs/architecture/dependency-rules.md), [layer responsibilities](../../../.signals/docs/architecture/layer-responsibilities.md), and [feature placement](../../../.signals/docs/architecture/feature-placement.md).
5. Read [application startup](../../../.signals/docs/architecture/application-startup.md) when composition, configuration, or host scan sets change.
6. Read the [reliability design gate](../../../.signals/docs/architecture/reliability-design-gate.md) before inventing mutation retry, durable intent, deduplication, compensation, reconciliation, delivery, or multi-instance coordination.
7. Read [testing architecture](../../../.signals/docs/architecture/testing-architecture.md) before selecting tests.

Use the narrow companion skill when a participating boundary needs it: [`signals-business-process`](../signals-business-process/SKILL.md), [`signals-distributed-process`](../signals-distributed-process/SKILL.md), [`signals-api-process`](../signals-api-process/SKILL.md), [`signals-data-access`](../signals-data-access/SKILL.md) for an external database boundary, or [`signals-testing`](../signals-testing/SKILL.md).

## Frame the capability

Identify:

- the external system and canonical provider name;
- the business capability Signals needs, not merely the vendor endpoint;
- outbound, inbound, or bidirectional direction;
- source of truth and identifier ownership;
- synchronous, deferred, scheduled, or event-driven behavior;
- success, partial success, unavailable-provider behavior, and recovery expectations;
- affected applications, executables, and deployment topology.

For review or diagnosis, inspect and report without changing code unless the user also requests implementation.

## Discover the repository

Use `rg`/`rg --files` first. Do not infer architecture from directory names alone.

1. Locate repository instructions, solution files, project files, target frameworks, and Signals package versions.
2. Trace project references and map physical projects to Core, Contracts, integration contracts, Business Processes, Distributed Processes, Infrastructure, provider integrations, API/transport processes, composition roots, and tests.
3. Search namespaces and Signals constructs: `BusinessProcess`, `DistributedProcess`, `ApiProcess`, `[Import]`, `[Export]`, bootstrap/scan roots, configuration types, and result/error types.
4. Search by provider, capability, domain noun, operation, route/message, configuration key, SDK package, and protocol client.
5. Inspect several current analogous integrations when available. Classify each as canonical, intentional compatibility, or violation; frequency alone is not authority. Report significant inconsistencies and do not propagate them.
6. Trace the complete existing path from every entry point through Core, contracts, adapter, host composition, and tests.
7. Record an evidence-backed role map. Use existing physical conventions unless they violate dependency direction.

## Resolve material unknowns

Discover non-product facts from code and supplied provider documentation. Ask only when an answer would materially change the contract, security boundary, consistency model, or operational behavior.

Do not fabricate endpoints, payloads, authentication, webhook verification, source-of-truth policy, idempotency support, or retry guarantees. Never ask the user to paste a secret; ask which approved secret mechanism supplies it.

Group blocking questions under Business, Integration/API, Data, Security, and Operational. Continue with safe repository discovery, characterization, and design work while a non-blocking answer is outstanding.

## Present the architecture plan

Before substantial edits for a non-trivial integration, present a concise plan using discovered physical paths:

```text
External system:
Direction and trigger:
Business capability and source of truth:
Core contract and owned models:
Provider adapter project:
Business/Distributed Process:
API or transport exposure:
Authentication and secret source:
Configuration owner:
Failure, timeout, retry, idempotency, and partial-success policy:
Host registration/scan changes:
Tests:
Open decisions:
```

Pause only when an open decision blocks a safe implementation. Mark assumptions explicitly.

## Design the boundary

1. Define or reuse a narrow capability contract on the logical Core/Application Contracts side.
2. Reuse a verified Signals/framework provider abstraction when it already owns the technical mechanism, such as a configured message channel or authentication aspect. Do not wrap it merely to imitate an application integration; introduce a Core capability only for application behavior that processes consume.
3. Name operations in application language. Do not mirror vendor routes or SDK methods unless the provider identity is itself meaningful to the application contract.
4. Use Domain or Signals-owned provider-neutral inputs and outputs. Keep HTTP, SDK, database-schema, wire DTO, and vendor exception types outward.
5. State absence, conflict, validation, provider-unavailable, partial-result, external-identifier, pagination, cancellation, and idempotency semantics as applicable.
6. Follow the repository's established `Task`/`ValueTask` and Signals result/error conventions. Prefer cancellable asynchronous I/O when the verified Signals version and calling lifecycle support it; do not introduce fire-and-forget work or blocking-over-async.
7. Give each distinct application-owned external-system boundary its own integration project. Group multiple related capabilities inside that one provider project; never group unrelated providers in a generic integration project.
8. Let the adapter implement mapping, protocol, authentication/token handling, serialization, endpoint/version/header construction, status validation, pagination, throttling, timeout, safe resilience, telemetry, and error translation.

## Select orchestration and exposure

- Use a Core Business Process for a cohesive synchronous application operation, including a single external call or synchronous orchestration that must finish before success.
- Evaluate a Distributed Process when several independently significant effects are deferred and foreground success may correctly precede their completion. Multiple providers alone do not establish Signals distributed semantics; apply the reliability gate and the verified runtime behavior.
- Put cross-provider ordering, required-versus-best-effort decisions, and compensation policy in Core, never in one provider adapter.
- Route outbound exposure through API Process -> Core process -> integration contract. Never call a concrete adapter, SDK, or raw HTTP client from an API Process.
- Route inbound webhooks/callbacks through an API/transport Process -> Core Business/Distributed Process. Keep business logic out of the endpoint and never place externally accessible controllers in the provider project.
- Configure a framework-owned authentication, channel, or hosting provider in the composition root when no application capability is involved. Route any resulting account-linking, provisioning, authorization, or message-triggered business behavior into Core processes.

## Implement and compose

1. Create/update the Core contract and Signals-owned models.
2. Create a dedicated provider integration project using the repository's naming and project-file conventions; default to `<Project>.Integrations.<Provider>` only when no stronger convention exists.
3. Reference Core Contracts from the adapter, and reference vendor packages only from the adapter.
4. Implement mapping and stable error translation at the adapter boundary. Preserve safe diagnostics internally without leaking provider exceptions to Core.
5. Add typed configuration through the established Configuration pattern. Keep production URLs, credentials, keys, tokens, passwords, and connection strings out of source.
6. Import the contract into Core and export/register the implementation using the existing Signals mechanism. Do not add a second DI framework or service-locate through `SystemBootstrapper`.
7. Update only affected executable composition roots and prove their effective root-plus-direct-reference scan graphs contain exactly one implementation for the contract.
8. Implement the owning Business/Distributed Process and any API/transport Process without bypassing the boundary.

## Make failure behavior explicit

- Define connection and request timeouts and propagate cancellation when supported.
- Retry only classified transient operations. Do not retry a mutation unless provider idempotency or an approved application recovery protocol makes repetition safe.
- Translate known vendor outcomes into the application's established stable result/error semantics. Do not make Core catch vendor exception types.
- Let unexpected system failures reach the established centralized error path with safe correlation detail; never catch, log, and return success for a required effect.
- Emit structured, redacted telemetry for provider, operation, duration, result category, retry, timeout, rate limit, and failure. Never log secrets, tokens, unnecessary PII, or full medical/payment payloads.

## Test and validate

1. Test Core processes against fakes/mocks of the contract, including required fault and partial-success policy.
2. Test the real adapter against a local stub by default: request/response mapping, authentication/header construction without secret disclosure, serialization, statuses/error translation, cancellation/timeouts, pagination/throttling, retry classification, and idempotency keys.
3. Add API/transport, distributed/Worker, startup, and architecture tests for every changed boundary.
4. Keep live sandbox smoke tests opt-in and isolated. Never require production credentials or external availability in normal CI.
5. Inspect project/package references and source namespaces for forbidden dependency or vendor-type leakage.
6. Build the affected solution and run focused then required broader tests.
7. Complete the [integration checklist](references/integration-checklist.md) and report commands, outcomes, assumptions, significant existing inconsistencies, compatibility constraints, and unresolved decisions.

## Examples

- [Basic outbound integration](examples/basic-outbound-integration.md)
- [Externally exposed integration](examples/exposed-integration.md)
- [Inbound webhook integration](examples/inbound-webhook-integration.md)
- [Distributed multi-provider integration](examples/distributed-integration.md)

Adapt every example to the discovered repository. Example paths and names illustrate logical ownership, not required folders.

## Prohibitions

- Do not hardcode Boilerplate paths, create empty layers, or mass-move a legacy solution for cosmetic conformity.
- Do not place provider implementation code in Domain, Core Processes, Distributed Processes, or API Processes.
- Do not let Core, business processes, or API processes reference a concrete integration project or vendor package.
- Do not expose provider wire/SDK/database models through Core or public contracts.
- Do not bypass Signals imports/exports, process composition, configuration, or error conventions.
- Do not create a generic multi-provider project, framework, base client, or helper dumping ground.
- Do not claim a mock proves live-provider behavior, or that a successful foreground result proves remote/message completion.
