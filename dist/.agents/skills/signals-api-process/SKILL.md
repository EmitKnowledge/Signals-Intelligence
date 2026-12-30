---
name: signals-api-process
description: Create, expose, modify, diagnose, or review Signals HTTP endpoints using ApiProcess, ProxyApiProcess, or narrowly justified AutoApiProcess. Use for any public endpoint or DTO/mapping change involving routes or methods, GET/POST binding, IDtoData sanitation, authentication, actor or tenant derivation, API-to-Core continuation, fault mapping, response projection, or WebMediator contract behavior.
---

# Signals API process

## Purpose

Build a stable Web transport adapter that protects the trust boundary and delegates reusable behavior to Core.

When a frontend consumes the affected operation, use [frontend API consumption](../signals-frontend-api-consumption/SKILL.md) to compare the serialized request, identity, response and faults with the public contract. Establish compatibility and rollout order for existing clients. Keep endpoint policy here and client behavior with its owner. Report unavailable callers or out-of-scope changes as dependencies. Do not regenerate clients or expand write scope through this handoff.

## Gather inputs

- Identify the public route and contract and whether the operation is a read or command.
- Identify the authentication and role policy and the trusted actor or tenant source.
- Identify the Core operation, public-to-Core request/result mappings, and compatibility requirements.

## Consult documentation

Read [API processes](../../../.signals/docs/framework/api-processes.md), [feature placement](../../../.signals/docs/architecture/feature-placement.md), [authorization](../../../.signals/docs/framework/authorization.md) when secured, and pattern cards [explicit adapter](../../../.signals/docs/patterns/explicit-http-adapter.md), [`Continue`](../../../.signals/docs/patterns/api-to-core-continue.md), and [DTO mapping](../../../.signals/docs/patterns/transport-dto-mapping.md).

## Search

1. Search endpoint namespaces/types, convention route, HTTP metadata, binder attributes, DTO serialized names, clients/tests, and matching Core operations.
2. Search for all public/Core mappings and server-owned fields.
3. Determine whether an existing endpoint/process can be reused without altering its contract.
4. Check route/type-name and method compatibility before rename or verb changes.

## Implement

1. Default to an explicit `ApiProcess`; use Proxy only when mapping is essentially the boundary and Auto only when the Core contract is intentionally public and already safe.
2. Put the process in its own matching `.cs` file in Web and declare an explicit GET read or POST command. Keep Domain classes and records out of the process file and process class; define them in separate Domain source files.
3. Put transport DTOs in Web and keep their ownership distinct from Domain types.
4. Put `[SignalsParameterBinding]` on the process class when needed.
5. Implement nested `IDtoData` sanitation, then validate transport shape separately.
6. Derive actor/tenant/server values from trusted host state and allow-list the Core mapping.
7. Call Core with `Continue`/`ContinueWith`, check `IsFaulted`, then map successful payload and metadata to a public projection.
8. Preserve/version route and serialized contracts deliberately.

## Avoid

- Do not make controllers/API processes own reusable business logic, SQL, or provider calls.
- Do not rely on `ANY`, method-shared routes, or current PUT/PATCH/DELETE bodies.
- Do not place the binding attribute on the DTO, equate sanitation with validation, trust client actor/status fields, or expose persistence/provider models.
- Do not use Auto merely to avoid mapping or read a child payload before fault checking.

## Test

Use `WebMediator`/real Signals dispatch to prove convention route, explicit method body execution, binding, nested sanitation, unauthenticated/forbidden behavior, trusted actor mapping, server-field rejection, Core-fault HTTP mapping, public projection/metadata, and files/native/cache behavior when used.

## Verify completion

- Confirm the endpoint is a thin, explicit, compatibility-safe adapter over Core.
- Confirm trust-boundary and DTO ownership are reviewable from source.
- Confirm required Web and Core security and fault behavior is tested through the real dispatcher.
- Confirm applicable definition-of-done items pass.
