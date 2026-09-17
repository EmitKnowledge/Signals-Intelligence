# Authentication and authorization

## Purpose

Signals separates three access-control mechanisms:

- `[SignalsAuthenticate]` requires an authenticated current principal.
- `[SignalsAuthorize(...roles)]` requires the principal to be in at least one supplied enum role.
- `IPermissionManager.HasPermission(feature)` can perform provider-backed user/role feature checks when called without an explicit roles array.

The process `Auth` stage remains available for request-aware ownership, participation, token, or other application authorization rules.

## When to use it

Use `[SignalsAuthenticate]` for processes that require identity. Use `[SignalsAuthorize(Role.A, Role.B)]` for simple OR-based role access. Use `Context.PermissionManager.HasPermission("Feature.Name")` in `Auth` when database/provider-backed feature permissions are intended. Express resource ownership, participation, and other request-specific access preconditions as named specifications invoked from `Auth`, preserving the approved 401/403/404 semantics.

Apply security to every process entry point that must be safe when dispatched directly, not only to its current API wrapper.

## When not to use it

Do not use `[SignalsAuthorize]` with no roles expecting provider-backed feature permission lookup; current source denies it. Do not assume authorization implies authentication unless the configured permission manager/principal behavior has been verified; apply both attributes when both are required.

Do not rely on class attributes to protect distributed `Work`, which uses the background pipeline. Do not use validation errors for authorization when callers need correct 401/403 semantics.

## Core caller and trust classification

Signals does not provide a process-level visibility boundary: a concrete process in the effective host discovery graph is mediator-resolvable even if its current code path reaches it only through `Continue`. Classify every Core process in scope from an inventory of API wrappers, direct mediator dispatches, parent continuations, distributed/recurring entry paths, and host scan graphs.

| Classification | Operational definition | Required security treatment |
|---|---|---|
| Public entry process | A public endpoint can dispatch it directly, including Auto/Proxy exposure or another public adapter that does not enforce the complete Core policy. | Enforce transport authentication/roles at the edge and the required caller-independent coarse/resource policy in Core. |
| Trusted-host entry process | A Worker, CLI, Migrator, administrative host, or service account starts it as a top-level operation. | Document the host/service identity and trust establishment. Enforce the business authorization invariant in Core with durable inputs; do not assume HTTP attributes establish this trust. |
| Reusable secured child | More than one parent/trust class can compose it, any code directly mediator-dispatches it, or it represents an independently meaningful secured operation. | Make the process safe for every inventoried caller. Apply required authentication/role or equivalent coarse policy in Core and enforce request/resource policy in `Auth`. |
| Private implementation detail | A step has no independent lifecycle/security/observability value and is not a top-level or reusable operation. | Prefer a private method or Domain behavior, not a process. If it remains a process, the internal-only exception below is mandatory. |

When classification is uncertain or the caller inventory is incomplete, treat the Core process as directly callable. If doing so would break an unattended or service caller, stop and obtain an explicit trust-policy decision instead of silently omitting protection or copying HTTP-user attributes.

### Internal-only exception

A Core process may omit duplicated coarse edge checks only when all of the following evidence exists:

1. Every caller is named, including reflection/type-based mediator dispatch and host entry paths.
2. No route, Auto/Proxy wrapper, message subscription, schedule, CLI/admin path, or lifetime service can start it top-level.
3. Every parent establishes the documented trust invariant before `Continue`/`ContinueWith`.
4. A repository-owned trust-policy record explains why Core duplication is unnecessary and how new callers must be reviewed.
5. An architecture/startup test fails if a forbidden top-level adapter/caller is added and a process test proves parent short-circuiting.

Namespace, C# visibility, naming, or “currently called once” is not evidence of internal-only status. When the exception cannot be mechanically protected, keep the required policy in Core or make the step a non-process implementation detail.

### Enforcement matrix

| Boundary | Security responsibility |
|---|---|
| HTTP API | Authenticate the public caller, apply transport-level roles/policy, derive trusted actor/tenant/server fields, reject spoofed public input, and map 401/403/404 semantics. |
| Core foreground `Auth` | Enforce caller-independent feature, ownership, participation, and token rules from trusted inputs through named access specifications/policies. Use an equivalent policy for HTTP, service, and composed callers; it need not be the same attribute mechanism for every trust class. |
| Repository | Apply mandatory tenant/owner/resource scope and atomic authorization-sensitive predicates so a caller cannot widen access. |
| Distributed `Work` | Rehydrate durable actor/resource/operation state and re-check time-sensitive authorization. Foreground principal and class attributes do not protect `Work`. |
| Recurring execution | Define the unattended/service identity and permitted scope. Recurring class attributes execute, but a missing ambient principal or user-only rule is not a trust design. |

## Important Signals types

- `Signals.Core.Processing.Authentication.SignalsAuthenticateAttribute`.
- `Signals.Core.Processing.Authorization.SignalsAuthorizeAttribute`.
- `IAuthenticationManager`, `IAuthorizationManager`, `IPermissionManager`.
- `Signals.Core.Processing.Authorization.PermissionManager` and `Signals.Aspects.Auth.PermissionManager`.
- `IPermissionProvider`, database `PermissionProvider`, `DatabaseSecurityConfiguration`.
- `AuthenticationErrorInfo`, `AuthorizationErrorInfo`.
- `IBaseProcessContext.CurrentUserPrincipal`.

## Lifecycle

The foreground executor checks authentication first and authorization second. A failed check immediately returns the matching error result before guards, logging, auditing, error management, or process execution.

`[SignalsAuthorize]` passes the runtime process class name as `feature` and its enum roles as a non-null array. With explicit roles, the core permission manager tests `ClaimsPrincipal.IsInRole` and does not query `IPermissionProvider`. A direct `HasPermission(feature)` call passes `roles = null`, enabling the configured provider-backed user/role lookup.

The NetCore authentication manager reads the ASP.NET `HttpContext.User` when available and otherwise falls back to `Thread.CurrentPrincipal`. Login stores optional user data in claims and also updates the thread principal.

## Correct implementation approach

- Configure ASP.NET authentication and call `UseSignalsAuth()` before `UseSignals()`.
- Construct identities with a real authentication type; otherwise `IsAuthenticated` is false.
- Use enum roles in `[SignalsAuthorize]` and ensure their `ToString()` values exactly match role claim values.
- Put resource-aware decisions in named specifications invoked from the process `Auth` stage and return a suitable authorization/not-found fault. Order any disclosed existence prerequisite before access, or use a scoped existence/access specification when disclosure is forbidden.
- Call `Context.PermissionManager.HasPermission("Stable.Feature.Name")` directly for database permissions; do not depend on a role-less attribute.
- Keep feature names stable. Attribute authorization uses only the class name, so duplicate process names are unsuitable as unique permission identifiers.
- Re-check any authorization invariant required by background work using durable data, not a missing HTTP principal.
- Record each in-scope Core process classification and the evidence for any internal-only exception.

## Framework constraints

- Both core process attributes are class-only and non-inherited. Each permits only one instance, while one authorization attribute may contain multiple roles.
- Multiple roles are ORed.
- Authentication/authorization rejections bypass automatic logging and auditing because of pipeline order.
- A role-less `[SignalsAuthorize]` passes an empty, non-null role array; `Any(...)` returns false and the provider fallback is not reached.
- An authorization attribute with roles requires an `IPermissionManager`. Without one, the authorization handler dereferences `null` before error management and the exception escapes instead of becoming a typed forbidden result.
- When `SecurityConfiguration` is absent, the default aspect permission manager supports role checks only; its mutation methods throw `NotSupportedException`.
- Database permissions are synchronous SQL calls. Provider construction creates the permissions table.
- Background distributed work has no class-level authentication/authorization pass. Recurring processes do have one.

## Common mistakes

- Writing `[SignalsAuthorize]` without roles and expecting the process class name to be looked up in the database.
- Applying authorization attributes without configuring a path that registers `IPermissionManager`.
- Supplying strings instead of enum values to the process authorization attribute.
- Protecting only the API adapter even though other code dispatches the core process directly.
- Treating a scanned Core process as private based only on namespace, C# visibility, or its current single caller.
- Expecting denied calls to appear automatically in process logs/audit records.
- Dereferencing `Context.Authentication.GetCurrentUser<T>()` without accounting for missing/stale serialized claim data.
- Treating role membership as resource ownership.

## Interaction with other Signals concepts

Authorization is the first portion of the foreground process pipeline. The `Auth` lifecycle stage runs later, inside logging/auditing and error management. Web handlers map `AuthenticationErrorInfo` to 401 and `AuthorizationErrorInfo` to 403. Composition re-applies child security attributes. Discovery makes scanned Core processes technically mediator-resolvable, so direct-callability is a caller/trust classification rather than a C# visibility assumption. Distributed `Work` must enforce its own durable invariants.

## Source/Wiki discrepancies

The Wiki says the authorization attribute delegates to permission checking and explains provider-backed feature permissions, but it does not expose the role-less behavior. Current source always passes an array from the attribute; an empty array denies access without consulting the database provider. Use an explicit `HasPermission(feature)` call for feature permission checks.

The Wiki's broad logging/auditing statements do not apply to authentication or authorization rejections, which return before those handlers.

## Relevant framework source references

- [SignalsAuthenticateAttribute.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processing/Authentication/SignalsAuthenticateAttribute.cs>)
- [SignalsAuthorizeAttribute.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processing/Authorization/SignalsAuthorizeAttribute.cs>)
- [PermissionManager.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processing/Authorization/PermissionManager.cs>)
- [AuthenticationHandler.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processing/Execution/ExecutionHandlers/AuthenticationHandler.cs>)
- [AuthorizingHandler.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processing/Execution/ExecutionHandlers/AuthorizingHandler.cs>)
- [AuthenticationManager.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src-extensibility/05%20Aspects/09%20Authentication%20and%20authorization/Signals.Aspects.Auth.NetCore/AuthenticationManager.cs>)
- [PermissionProvider.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src-extensibility/05%20Aspects/12%20Security/Signals.Aspects.Security.Database/PermissionProvider.cs>)

## Relevant Wiki references

- [Authentication and authorization](https://github.com/EmitKnowledge/Signals/wiki/2.9-Authentication-and-authorization)
- [Security](https://github.com/EmitKnowledge/Signals/wiki/2.10-Security)
- [Processes](https://github.com/EmitKnowledge/Signals/wiki/1.-Processes)
