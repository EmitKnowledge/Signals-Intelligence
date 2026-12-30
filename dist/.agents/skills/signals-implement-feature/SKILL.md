---
name: signals-implement-feature
description: Implement or change an end-to-end feature in a Signals application across Web, Core, contracts, repositories or integrations, hosts, and tests. Use for feature requests, cross-layer bug fixes, or refactors that span multiple boundaries or require choosing the owning Signals construct; use a narrower specialist skill for a single known concern.
---

# Signals feature implementation

## Purpose

Orchestrate a minimal, production-ready Signals feature slice while loading only the relevant architecture, pattern, specialist skill, and example.

## Gather inputs

For an affected UI, coordinate the [frontend implementation](../signals-frontend-implement-feature/SKILL.md) against the same criteria. Match changed public contracts with [frontend API consumption](../signals-frontend-api-consumption/SKILL.md) where the client is affected. Keep one plan, assign each change once and combine verification results. For a frontend-only change use the frontend specialist directly. Skip frontend work for unrelated server changes.

- Identify the target application and Signals version.
- Identify the requested behavior and entry trigger.
- Identify known actors and tenants, invariants, expected outcomes, and compatibility constraints.
- Identify affected hosts and deployments and required delivery or concurrency semantics when relevant.

Discover missing non-product facts from the repository. Surface unresolved business decisions; do not invent them.

## Consult documentation

1. Read [`AGENTS.md`](../../../AGENTS.md) and [`decision-tree.md`](../../../.signals/docs/agent/decision-tree.md).
2. Read only the applicable sections of [`feature-placement.md`](../../../.signals/docs/architecture/feature-placement.md), [`dependency-rules.md`](../../../.signals/docs/architecture/dependency-rules.md), and [`application-startup.md`](../../../.signals/docs/architecture/application-startup.md).
3. Select one or more cards from [`patterns/index.md`](../../../.signals/docs/patterns/index.md).
4. Invoke the smallest relevant specialist skill(s).
5. Inspect one matching graph in [`canonical-examples.md`](../../../.signals/docs/references/canonical-examples.md).

## Search

1. Use `rg`/`rg --files` to find the feature, synonyms, business verbs, routes, error codes, DTOs, processes, ports/adapters, configuration keys, and tests.
2. Trace entry → Core → child processes → contracts → adapters/effects → background work → host scan/bootstrap → tests.
3. Find all callers before changing a process contract or compatibility identifier.
4. Decide whether to reuse an existing process, compose an existing sub-operation, or add a distinct process. Record why any new abstraction is needed.

## Implement

1. State the chosen process family, layer owners, trust boundary, child failure policy, atomicity boundary, and compatibility surface.
2. Put every generated process in its own `.cs` file named for the process class. Do not define Domain classes or records in process files or process class bodies; create separate source files in the Domain project.
3. Implement Web transport/adaptation only when HTTP participates.
4. Inventory and implement the complete Core rule-specification chain before `Handle`: root/shape, resource existence, caller access/ownership, current state, relationships/conflicts/limits, and all other complex business preconditions. Preserve authorization/non-disclosure semantics and dependency order.
5. Implement reusable business policy in a descriptive Core process and pure invariants in Domain.
6. Add inward capability contracts and outward adapters only where IO is required.
7. Make expected faults, required-versus-best-effort effects, transactions, retries, idempotency, leases, and recovery explicit.
8. Apply the [reliability design gate](../../../.signals/docs/architecture/reliability-design-gate.md) before implementing cross-boundary reliability infrastructure; stop at a decision when no best-effort policy or repository-specific protocol is approved.
9. Update each affected host's explicit scan roots, project-reference hygiene, verified effective discovery graph, serializer, and lifecycle behavior.
10. Add boundary-aligned tests and run focused verification before broader suites.
11. Check [`definition-of-done.md`](../../../.signals/docs/agent/definition-of-done.md).

## Avoid

- Do not introduce an alternative mediator, validation framework, custom result family, controller-owned use case, repository framework, or unnecessary layer.
- Do not create before searching, collapse layers for convenience, import concrete adapters into Core, or copy `ACCEPTABLE`/`LEGACY` shapes as current-version precedent. Use older-major syntax only through the version gate.
- Do not ignore child faults, assume composition is atomic, or hide delivery/overlap uncertainty.
- Do not invent an outbox/inbox, ledger, reconciler, or claim/lease protocol from generic requirements.
- Do not casually rename routes, process/channel/message/configuration/localization identities.

## Test

Select every changed boundary from [`testing-architecture.md`](../../../.signals/docs/architecture/testing-architecture.md): Domain, specification, mediator process, repository, provider contract, Web, distributed, recurring/Worker, startup, and architecture. Test repeats/concurrency/compatibility where the invariant requires them.

## Verify completion

- Confirm the full feature graph is implemented at the correct owners with no unsupported framework substitute.
- Record search and reuse decisions and unresolved human decisions.
- Confirm applicable definition-of-done items are satisfied.
- Confirm focused builds, tests, and all required boundary suites pass, and name what was run in the handoff.
