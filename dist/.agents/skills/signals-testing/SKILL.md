---
name: signals-testing
description: Design, add, run, diagnose, or review tests for Signals applications across Domain, specifications, mediator processes, repositories, integrations, WebMediator, distributed or recurring Workers, startup, and architecture. Use for any Signals process or host test task, test-layer selection, coverage closure, order-dependent fixtures, static bootstrap, provider behavior, HTTP binding, messaging acknowledgement, scheduling, or test isolation.
---

# Signals testing

## Purpose

Prove behavior at each changed boundary while isolating Signals process-wide state and external resources.

For a user interaction affected by the server change, pair with [frontend verification](../signals-frontend-verification/SKILL.md). Match operation, actor, inputs and outcome across layers. Report simulated UI, connected host and blocked checks separately in one result. For UI-only verification use the frontend specialist directly. Keep planning requests at the test design stage.

## Gather inputs

- Identify changed behavior and boundaries, risks, and invariants.
- Identify the Signals version, host graph, selected providers, and existing test framework and CI tiers.
- Identify available isolated database, stub, broker, and scheduler resources.

## Consult documentation

Read [testing architecture](../../../.signals/docs/architecture/testing-architecture.md), [Signals testing behavior](../../../.signals/docs/framework/testing.md), [layered testing](../../../.signals/docs/patterns/layered-testing.md), and [`definition-of-done.md`](../../../.signals/docs/agent/definition-of-done.md). Inspect only the relevant test example in [`canonical-examples.md`](../../../.signals/docs/references/canonical-examples.md).

## Search

1. Search tests/fixtures/collections for the feature, process, result code, repository/provider, endpoint, Worker, and architecture rule.
2. Trace bootstrap configuration, scan assemblies, exports/fakes, shared globals/resources, cleanup, parallelization, and CI categories.
3. Identify which changed behavior is pure, pipeline-managed, or provider/boundary-specific.

## Implement

1. Use container-free Domain tests for pure behavior.
2. Minimally bootstrap every `BaseSpecification` test; extract pure predicates when true container-free testing is desired.
3. Use `Mediator.For<TProcess>()`/mediator dispatch for process lifecycle and injected fakes. Permit direct public-stage calls only as narrow unit tests and pair them with the required mediated/host proof.
4. Use real isolated database tests, local-stub adapter tests, and `WebMediator`/test-host HTTP tests for their boundaries.
5. Split distributed tests into foreground, `Work`, and real provider acknowledgement/replay; split recurring tests into schedule/work, claims, and Worker lifecycle.
6. Add architecture/startup tests for references, placement, names, imports/exports, scan sets, serialization, registration once, and shutdown.
7. Bootstrap once per compatible non-parallel collection; use separate processes for incompatible graphs and unique resource identifiers with cleanup.

## Avoid

- Do not scan every output DLL, share production credentials/data, run incompatible static bootstraps concurrently, or infer provider guarantees from mocks.
- Do not use unbounded sleeps when a controllable clock/probe/bounded poll is possible.
- Do not count commented bodies, unconditional assertions, setup-only fixtures, or `IsFaulted`-only assertions as adequate coverage.

## Select tests

Derive the suite from the changed boundaries. Always cover success, expected fault type/message, short-circuit/no side effect, and compatibility. Pair direct `Auth`/`Validate`/`Handle` with mediated order/handler/context proof; direct `Map` with foreground publish/serialization proof; direct `Work` with background provider acknowledgement/retry proof; and direct `ShouldExecute`/`Sync` with recurring wrapper/Worker proof. Add authorization, mapping, repeat/idempotency, transaction rollback/concurrency, route/method execution, acknowledgement/duplicate/dead-letter, overlap/lease, startup, and shutdown cases where applicable.

## Verify completion

- Prove each risk at the lowest adequate layer and cover every real changed boundary with an integration or contract test.
- Confirm static state and durable or external resources are isolated and cleaned.
- Confirm tests are deterministic, behavioral, correctly categorized, and exercise the target Signals version.
- Confirm focused and required CI suites pass and report skipped live tests explicitly.
