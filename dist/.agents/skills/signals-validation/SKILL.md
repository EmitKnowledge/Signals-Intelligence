---
name: signals-validation
description: Implement, modify, diagnose, or review validation in Signals across API transport checks, Core specifications, Domain invariants, guards, provider validation, and database constraints. Use for input or business rules, referenced-resource existence, access or ownership, current-state eligibility, complex business preconditions, BeginValidation, BaseSpecification types, dependency ordering, failure behavior, localization, side-effect safety, race-sensitive enforcement, or guard-selection questions.
---

# Signals validation

## Purpose

Place each rule at the boundary that has the data and strength to enforce it, using approved Signals validation mechanisms.

## Gather inputs

- Inventory every required process precondition: root/shape, referenced-resource existence, caller access/ownership, current state, relationships, conflicts, limits, and other business rules. Identify each rule's data, owner, dependency order, failure code/message, and concurrency sensitivity.
- Determine whether callers need the first failure or all independent failures.
- Identify public and localization compatibility requirements.

## Consult documentation

Read [validation and guards](../../../.signals/docs/framework/validation.md), the [layer responsibility table](../../../.signals/docs/architecture/layer-responsibilities.md), and [layered validation](../../../.signals/docs/patterns/layered-validation.md). Read [testing architecture](../../../.signals/docs/architecture/testing-architecture.md) before testing specifications.

## Search

1. Search existing specifications/containers, `BeginValidation`, guards, error/localization keys, DTO checks, Domain methods, and database constraints for the invariant.
2. Trace every referenced entity and caller policy so existence, access/ownership, current-state, and business-eligibility rules are not omitted.
3. Search all create/update paths that can bypass the proposed check.
4. Verify whether a race-sensitive rule already has storage enforcement.

## Implement

1. Put binding/public-shape checks in Web after sanitation.
2. Implement every required Core process precondition as a small, positively named, side-effect-free specification, including complex/repository-backed existence, access/ownership, state, and business rules.
3. Order the specification chain as root/shape → existence → access/ownership → current state → remaining business constraints. Use a scoped existence/access specification when disclosure policy forbids revealing existence.
4. Invoke access/ownership specifications from `Auth` or translate failures to the required authorization semantics; do not reduce denial to a generic validation error.
5. Put pure invariant behavior in Domain and let specifications delegate to it; enforce concurrency correctness in database constraints/atomic operations.
6. Use guards only for request-independent context admission that may bypass normal audit/log handling.
7. Use execute-all only when every rule and argument is independent and safe.
8. Preserve precise typed errors/localization keys and keep secret-bearing objects out of fault inputs.

## Avoid

- Do not introduce another validation framework for Signals use cases.
- Do not stop at null/format validation or leave required existence, access, current-state, relationship, conflict, or business checks as inline `Handle` conditions.
- Do not treat sanitation, guards, or a pre-insert lookup as complete business/concurrency validation.
- Do not perform writes/remote side effects in validation, dereference unsafe dependent arguments, hide authorization as generic validation, or rely on guard order.

## Test

Test Domain predicates without bootstrap where possible. Minimally bootstrap every `BaseSpecification` test, including import-free specifications. Cover every inventoried rule independently and through mediated process execution, including missing resource, inaccessible resource, invalid current state, each complex business constraint, dependency ordering/short-circuiting, precise error/localization identity, and no `Handle` side effect after failure. Also cover first/all strategy, guard pipeline/bypass behavior, non-disclosure policy, and database conflict/concurrency enforcement.

## Verify completion

- Confirm each rule has one clear owner plus justified defense-in-depth enforcement.
- Confirm the complete process-precondition inventory is implemented as specifications; no required existence, access, state, or business rule remains only in `Handle`.
- Confirm validation is null-safe, deterministic, side-effect free, and concurrency-safe where required.
- Confirm public error semantics and localization remain compatible or are versioned.
- Confirm relevant process, specification, Domain, and repository tests pass.
