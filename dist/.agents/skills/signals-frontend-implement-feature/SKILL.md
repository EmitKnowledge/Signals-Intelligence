---
name: signals-frontend-implement-feature
description: Implement or fix an approved frontend feature in an existing application. Use for UI changes, forms, client state, navigation, rendering, accessibility, shared components and lifecycle regressions. Trace the current behavior, edit the responsible owner and verify the affected interaction. Coordinate shared contract changes with the Signals feature owner.
---

# Signals frontend feature implementation

## Purpose

Deliver the agreed behavior with the smallest coherent change to the existing frontend. Preserve unrelated consumers, established UI conventions and server authority. Demonstrate the intended outcome and the relevant regression boundary.

## Gather inputs

- Identify the actor, entry point, observed behavior, expected outcome and authorized edits. Reuse acceptance IDs, decisions and exclusions. A clear fix does not require a formal ticket or a new design.
- Confirm implementation is requested. For unresolved business rules use [requirement clarification](../signals-requirement-analysis-and-clarification/SKILL.md). For technical planning alone use [frontend solution design](../signals-frontend-solution-design/SKILL.md). Inspection, design, verification and review alone do not authorize fixes.
- Hold affected work when a missing decision would change access, data loss, repeat behavior or compatibility. Continue independent work. Do not infer policy from control visibility.

## Consult documentation

Start with the [frontend workflow](../../../.signals/docs/frontend/workflow.md), [guardrails](../../../.signals/docs/frontend/guardrails.md) and [source precedence](../../../.signals/docs/agent/source-precedence.md). Use the installed framework and actual lifecycle. Apply the [Signals version gate](../../../.signals/docs/architecture/signals-version-compatibility.md) to server claims. Missing server projects limit those claims while independent frontend work can continue.

## Search and establish a baseline

1. Locate the active workspace, applicable instructions, build inputs, dependency versions, package manager and CI checks. Inspect existing changes and preserve unrelated work. Verify project notes against source without refreshing them.
2. Follow the route or mount point through the rendered control, event, state owner, request and visible completion. Trace the normal and failing paths. Search adjacent features, shared consumers, wrappers, locales and tests before adding code.
3. Identify the source of generated or bundled output. Check the active host, hydration and mount paths when relevant. Avoid editing a generated copy or unused implementation.
4. Reproduce the defect with a safe focused check. For new behavior establish the expected observation and a failing example where practical. Record existing failures and any environment limitations.

## Reconcile the plan before editing

Compare each agreed criterion with the active revision, existing work and baseline observations. Check that the planned owner, contract, feature configuration and reproduction still apply. Follow renamed or replaced components from the live entry point. Preserve the agreed outcome and explain any change to the implementation approach.

| Evidence | Decision |
|---|---|
| Already satisfied | Confirm the intended path and relevant regression with meaningful checks. Leave working product code intact. Add missing coverage only when useful and authorized. If all criteria are satisfied, report the evidence and stop. |
| Partially implemented | Identify what is complete, protect it with existing checks and implement only the remaining behavior. Preserve other contributors' changes. |
| Owner moved or implementation changed | Trace current callers and tests. Adapt a purely technical step within scope. Do not recreate an obsolete component or silently widen an explicit file boundary. |
| Reproduction differs or evidence is missing | Compare the reported build, actor, data, flags and environment. A failed reproduction alone cannot establish a fix. Report what remains unverified and avoid speculative edits. |
| Current behavior contradicts an approved decision | Cite the conflict. If resolution changes policy, compatibility or an explicit constraint, pause that branch and ask for the missing decision. Continue independent work. |

When the change affects independently deployed clients and servers, assess [release compatibility](references/release-compatibility.md) before choosing a contract or rollout strategy.

## Select the owner

| Changed behavior | Implementation boundary |
|---|---|
| Layout, text or controls | Follow approved [UI design](../signals-frontend-ui-design/SKILL.md) decisions and [UI consistency](../../../.signals/docs/frontend/ui-consistency.md). Reuse shared variants, dimensions, spacing and colors. Respect scoped exceptions. |
| Component inputs, events or defaults | Check [component ownership](../../../.signals/docs/frontend/component-architecture.md). Prefer feature composition for local differences. Inspect explicit and default consumers before changing shared behavior. |
| Drafts, asynchronous updates or navigation | Apply [state management](../../../.signals/docs/frontend/state-management.md) and the [lifecycle checks](references/lifecycle-and-regressions.md). Preserve independent work and isolate identities. |
| Client operations | Follow [frontend API consumption](../signals-frontend-api-consumption/SKILL.md) for transport, generated source, session, serialization and outcomes. Keep public behavior unchanged unless authorized. |
| Combined client and server change | [Signals feature implementation](../signals-implement-feature/SKILL.md) coordinates one change. Use [API process](../signals-api-process/SKILL.md) for affected public server operations. Share criteria, actors, fixtures and rollout decisions. Do not restart coordination from a specialist. |

## Implement

1. Map each criterion to the responsible source and planned check. Use existing extension points and project conventions. Limit edits to affected behavior, tests and necessary integrations.
2. Wire the action and relevant empty, pending, error and recovery states. Preserve accessible names, focus, input, localization and responsive behavior. Keep authorization and successful completion authoritative on the server.
3. Ensure only current work updates the intended state. Pair registration with cleanup. Handle late failure as well as success. Prevent duplicate submission and reconcile uncertain writes before offering a repeat.
4. Verify compatibility with existing consumers. For a staged release, implement the agreed compatibility measures and test the reachable version combinations, including rollback. Preserve the working path when a dependency is unavailable and report the gap.

## Avoid

- Do not replace the framework, state system or shared transport for a local fix.
- Do not hide timing defects with sleeps, global flags across independent owners or blanket error suppression.
- Do not overwrite user changes, write onboarding notes, regenerate unrelated artifacts, publish assets or perform live mutations as a side effect of implementation.

## Test

Use [frontend verification](../signals-frontend-verification/SKILL.md) to add or update focused regression coverage within scope. Exercise the normal path, a failure or interruption and a relevant unaffected control. Verify the intended assertion ran. Expand to applicable builds and suites. Pair with [Signals testing](../signals-testing/SKILL.md) for changed host behavior. Distinguish simulated evidence from connected checks.

## Verify completion

Check the final diff against the original scope, [frontend review](../signals-frontend-code-review/SKILL.md) criteria and the [definition of done](../../../.signals/docs/agent/definition-of-done.md). Report each affected criterion, what changed and why, commands and results, remaining uncertainty and outstanding decisions. Limit completion claims to the evidence.

Identify criteria already satisfied and any deviations from the plan. For independent releases, include the supported combinations, blocked checks, release order, rollback limits and responsible owners. Distinguish implementation completion from release readiness.
