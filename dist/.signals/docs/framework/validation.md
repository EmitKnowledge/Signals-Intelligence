# Validation and guards

## Purpose

Signals has two developer-facing precondition mechanisms:

- the `Validate` lifecycle stage and specification rule engine for request/business validity;
- class-level guards for reusable execution conditions that should run before the process body.

Specifications produce `SpecificationErrorInfo`. Guards produce `CodeSpecificErrorInfo` with an explicit HTTP status.

## When to use it

Use specifications for named, reusable predicates, especially those that need `[Import]` dependencies. Use `ValidateIf` for conditional rules and `BaseSpecificationContainer` for a reusable group. Use `ExecuteAllStrategy` only when callers benefit from all independent errors.

Every required process-input precondition must be represented by a named rule specification, including repository-backed existence, caller access/ownership, current-state eligibility, relationships, conflicts, limits, and other complex business rules. A process is not fully validated when it checks only nulls, ranges, or DTO shape and leaves required business conditions as ad hoc checks in `Handle`.

Inventory and order the complete rule chain before implementation. For an edit-appointment process, the chain normally includes:

1. request and appointment identifier are present and structurally valid;
2. the appointment exists;
3. the trusted caller can access or edit that appointment;
4. the appointment's current state permits editing;
5. requested time, service, participant, overlap, and other business constraints hold;
6. race-sensitive invariants are also enforced atomically by storage.

Run dependent rules only after their prerequisites succeed. If disclosing existence before access would leak protected information, use a scoped existence/access specification and the approved not-found/forbidden policy rather than revealing the resource. Access and ownership are still specifications, but invoke them from `Auth` or translate their failure to the required authorization semantics; do not silently turn denial into an ordinary 400 validation error.

Use a guard for a cross-cutting “may this process run now?” condition that does not need the process request, such as a feature/deployment gate.

## When not to use it

Do not use validation to perform writes or remote side effects. Do not use a guard for request-dependent validation: guards receive only `IBaseProcessContext` and static attribute arguments, not the process input. Do not use a guard where failure must be captured by automatic process logging/auditing, because guards run before those handlers.

## Important Signals types

- `RuleEngine<TResult>`, `BaseSpecification<T>`, `BaseSpecification`.
- `BaseSpecificationContainer<T>`, `BaseSpecificationContainer`.
- `SpecificationExecutionStrategy`, `StopAtFirstFailedStrategy`, `ExecuteAllStrategy`.
- `SpecificationResult`, `SpecificationErrorInfo`.
- `SignalsGuardAttribute`, `ISignalsGuard`, `CodeSpecificErrorInfo`.
- `BeginValidation()`.

## Lifecycle

`BeginValidation()` creates a new rule engine with `StopAtFirstFailedStrategy`. Each `Validate` call asks the active strategy to run a specification. A failed result is converted to `SpecificationErrorInfo`; subsequent calls under the default strategy return no result and are skipped. `ReturnResult()` creates the process's `TResult` and marks it faulted when errors exist.

Specifications and containers call `SystemBootstrapper.Bootstrap(this)` in their constructors, so `[Import]` properties can be filled even when application code uses `new`.

Guards run in the foreground pipeline after class authentication/authorization and before logging/auditing. Each attribute constructs its guard with `Activator.CreateInstance`; the first non-null guard error stops execution.

## Correct implementation approach

- Start with null/root/shape rules before rules whose inputs dereference nested values.
- Enumerate every required precondition and implement each as a focused, positively named specification; this includes complex and repository-backed business validation, not only input shape.
- Keep specifications deterministic and side-effect free. Fetching data through an injected read dependency is supported, but never mutate state during validation.
- Order existence before specifications that require the entity, then access/ownership, current state, and remaining business constraints. Use a scoped existence/access rule when security policy must not reveal whether the resource exists.
- Use one rule engine per validation call. Choose the strategy before the set of rules it should control.
- Name specification classes with stable localization keys in mind; the framework localizes by the specification type name with generic arity removed.
- Implement guards with a public parameterless constructor and obtain optional runtime services from the supplied context.
- Return a precise `CodeSpecificErrorInfo` from a failed guard and separately instrument guard rejections when auditability is required.

## Framework constraints

- The default strategy stops after the first failed specification.
- `ExecuteAllStrategy` executes all rules even when earlier root validation failed. C# evaluates arguments before `Validate(...)`, so constructing a later rule input can throw before the rule engine can skip it.
- A specification constructor immediately accesses the static `SystemBootstrapper`; direct unit construction requires a bootstrapped container when imports are present.
- `SpecificationErrorInfo` can serialize the failed input into its internal fault message. Avoid passing secret-bearing objects as specification inputs if logs can expose that payload.
- Guard types are not resolved through DI, guard attributes are not inherited, and guard order is reflection order. Do not rely on order.
- Guard construction and `Check` run before error management. Exceptions from either escape normal result conversion, error logging, and auditing.
- Guard failure bypasses automatic error logging, auditing, error management, and critical notification.
- Distributed background `Work` does not run guards; recurring `Sync` does.

## Common mistakes

- Validating only simple fields while checking existence, access, state, or other required business preconditions ad hoc in `Handle`.
- Running access/state specifications before the existence or root rule they depend on.
- Switching to execute-all for dependent rules and then dereferencing data that an earlier rule was meant to establish.
- Expecting automatic property injection on an arbitrary plain object that was never resolved or bootstrapped.
- Hiding authorization decisions in validation and returning a generic 400 when a 401/403 is intended.
- Putting request values in guard constructor arguments; attribute arguments are static metadata.
- Throwing from a guard constructor or `Check` and expecting a managed failure result.
- Assuming multiple guards execute in source order.
- Returning `Ok()` after manually detecting validation failure.

## Interaction with other Signals concepts

Business and explicit API/distributed foreground processes call `Validate` after `Auth`. The complete rule inventory may span both lifecycle stages: access/ownership specifications belong in `Auth` when they represent authorization, while existence, state, and business-validity specifications run in the dependency-safe stage required by the approved disclosure/error policy. Ordinary specification faults are logged/audited and map to HTTP 400; authorization failures must retain their intended 401/403/404 semantics. Guards execute earlier and use code-specific HTTP mapping. Localization supplies `SpecificationErrorInfo.UserVisibleMessage` from the specification name.

## Source/Wiki discrepancies

The guard Wiki accurately records the pipeline bypass. Broader Wiki statements that every failed process is logged and every call audited do not apply to authentication, authorization, or guard rejections because those handlers return before logging/auditing.

## Relevant framework source references

- [RuleEngine.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processing/Specifications/RuleEngine.cs>)
- [SpecificationExecutionStrategy.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processing/Specifications/SpecificationExecutionStrategy.cs>)
- [BaseSpecification.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processing/Specifications/BaseSpecification.cs>)
- [BaseSpecificationContainer.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processing/Specifications/BaseSpecificationContainer.cs>)
- [SignalsGuardsAttribute.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processing/Guards/SignalsGuardsAttribute.cs>)
- [GuardsHandler.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processing/Execution/ExecutionHandlers/GuardsHandler.cs>)

## Relevant Wiki references

- [Business process](https://github.com/EmitKnowledge/Signals/wiki/1.1-Business-process)
- [Guards](https://github.com/EmitKnowledge/Signals/wiki/1.5-Guards)
- [Localization](https://github.com/EmitKnowledge/Signals/wiki/2.5-Localization)
