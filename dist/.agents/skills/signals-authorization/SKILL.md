---
name: signals-authorization
description: Implement, modify, diagnose, or review Signals authentication and authorization across public endpoints, directly callable Core processes, ownership or participation rules, feature permissions, tokens, and background execution. Use for SignalsAuthenticate, SignalsAuthorize, request-aware Auth, actor or tenant scoping, 401/403 policy, permission providers, token security, or distributed and recurring revalidation.
---

# Signals authorization

## Purpose

Make every callable trust boundary explicit and keep resource authorization in Core using trusted identity and durable state.

## Gather inputs

- Identify every entry point and caller, the effective host scan graph, and the Core caller/trust classification.
- Identify the trusted identity or tenant source, roles, resource rule, and 401/403/404 policy.
- Identify background authorization invariants and token expiry, replay, and audit requirements.

## Consult documentation

Read [authorization](../../../.signals/docs/framework/authorization.md), [duplicate boundary security](../../../.signals/docs/patterns/duplicate-boundary-security.md), [secured details](../../../.signals/docs/patterns/secured-details-query.md), and [feature placement](../../../.signals/docs/architecture/feature-placement.md). Read distributed/recurring docs only if those lifecycles participate.

## Search

1. Inventory all API, mediator, composition, message, and schedule callers of the protected Core operation.
2. Search attributes, `Auth` implementations, `CurrentUserPrincipal`, permission calls, actor/tenant fields, repository predicates, guards, tokens, and tests.
3. Verify host configuration registers the required authentication/permission path.

## Implement

1. Apply `[SignalsAuthenticate]` and explicit OR-role `[SignalsAuthorize(...)]` at public entry points as required.
2. Classify each Core process as public entry, trusted-host entry, reusable secured child, or private implementation detail. Treat top-level/direct/reusable/uncertain caller sets as directly callable.
3. Repeat the required caller-independent coarse policy in Core. Use the internal-only exception only with a complete caller inventory, no top-level path, trust-establishing parents, a repository-owned trust record, and an architecture test; otherwise make a non-process private step or keep Core protection.
4. Derive actor/tenant/server fields from trusted context, never from client claims in the DTO.
5. Express ownership/participation and other request-aware access preconditions as named specifications invoked from Core `Auth`; preserve the intended 401/403/404 and non-disclosure policy. Enforce mandatory scope in repository queries.
6. Use explicit `Context.PermissionManager.HasPermission("Stable.Feature")` for provider-backed feature checks.
7. Rehydrate and re-check durable authorization state in distributed `Work`; define unattended recurring principal behavior explicitly.
8. Add separate telemetry for early rejections when auditability is required.

## Avoid

- Do not use role-less `[SignalsAuthorize]` expecting database permission lookup, assume authorization implies authentication, or configure attributes without a permission manager.
- Do not treat roles as ownership, client filters as authorization, generic `Validate` errors/guards as resource policy, or undocumented perimeter security as sufficient. Access specifications belong in `Auth` when denial has authorization semantics.
- Do not rely on an HTTP principal or foreground attributes in distributed `Work`.
- Do not infer internal-only status from namespace, C# visibility, a single current caller, or the absence of a public route in one host.

## Test

Test unauthenticated, wrong-role, each allowed OR-role, every top-level trust class, direct Core dispatch, missing/stale principal data, actor spoofing, cross-tenant/resource access, feature permission, token expiry/replay, 403-versus-404 policy, repository-enforced scope, and background revalidation. For an internal-only exception, add an architecture test that rejects a top-level route/message/schedule/admin caller and a parent-pipeline short-circuit test. Use real pipeline/Web dispatch where attributes matter.

## Verify completion

- Confirm all entry points, Core classifications, and trust assumptions are documented in code or tests and every internal-only exception has the required evidence.
- Confirm actor and resource decisions use trusted data and cannot be bypassed by direct or background execution.
- Confirm expected denials map to the intended typed error and HTTP semantics.
- Confirm host configuration and applicable security tests pass.
