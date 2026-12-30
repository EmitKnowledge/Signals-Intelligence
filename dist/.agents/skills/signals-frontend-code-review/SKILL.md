---
name: signals-frontend-code-review
description: Review a frontend diff, pull request or UI flow for regressions in component contracts, state, access, accessibility, performance and API compatibility. Use for frontend code reviews and the UI portion of full-stack reviews. Separate actionable defects from missing proof. Review only unless fixes are explicitly requested.
---

# Signals frontend code review

## Purpose

Identify actionable defects by tracing how a change affects a real user or consumer. Return findings in severity order with evidence and the smallest safe correction. Keep review separate from onboarding, design and implementation.

## Gather inputs

- Establish the requested files, working tree, commit range or pull request and the intended behavior. Use supplied requirements, approved changes and applicable project instructions. Identify the affected roles, entry points and environments.
- Check the comparison base for each repository. For a working-tree review, include relevant staged, unstaged and untracked sources. For a commit review, keep unrelated local work out of the comparison. If the base is unavailable, state the limitation and distinguish current defects from proven regressions.
- Collect existing test results, screenshots and reproduction steps. Record which revision and environment each covers. Ask only for missing context that would change the verdict.

## Consult documentation

Use [source precedence](../../../.signals/docs/agent/source-precedence.md), the [frontend workflow](../../../.signals/docs/frontend/workflow.md) and [frontend guardrails](../../../.signals/docs/frontend/guardrails.md). Consult the [Signals version gate](../../../.signals/docs/architecture/signals-version-compatibility.md) when server behavior matters.

## Choose review depth

Classify each changed behavior by reach and consequences. A one-line change to a shared default can require more investigation than a large markup diff. Use the [review checklist](references/review-checklist.md) to select applicable checks.

| Scope | Minimum useful trace | Expand when |
|---|---|---|
| Local copy, style or markup | Changed state, rendered output and affected locale or keyboard interaction | A selector, key or component is shared, or the change affects access to an action |
| Feature interaction | Entry → event → state change → visible result, plus a relevant failure or interruption | A request, store, event or navigation crosses ownership boundaries |
| Shared or high-impact change | Identify consumers, compare affected and unaffected paths, trace failure and recovery across boundaries | A contract, permission, persisted value or publish rule affects another host, role or release |

Read only the guidance that changes the decision:

- For shared inputs, events, dependencies or reuse, consult [component architecture](../../../.signals/docs/frontend/component-architecture.md).
- For reactive updates, navigation, caching or asynchronous work, consult [state management](../../../.signals/docs/frontend/state-management.md).
- For a suspected increase in work or resource use, consult [performance](../../../.signals/docs/frontend/performance.md).
- For verified Vue 2 or Nuxt 2 code, apply the relevant [framework checks](../../../.signals/docs/frontend/frameworks/nuxt-2-vue-2.md). For other stacks use the installed runtime, local patterns and tests.
- When a familiar defect pattern appears, use [anti-patterns](../../../.signals/docs/frontend/anti-patterns.md) to challenge the hypothesis before reporting it.

## Search

1. Read the diff and surrounding source. Locate the active route, host or embedded entry, framework version and build inputs. Follow the event through the component, state owner, transport and rendered outcome. Inspect without generating project notes.
2. Search for callers, shared component inputs and events, styles, locale keys, generated contract sources and tests. Check a second consumer when a shared default changes. Identify the owning source behind generated output.
3. Compare the old and new paths under the same conditions. Check whether a parent, lifecycle hook, client interceptor or server rule already handles the suspected failure. Separate intentional behavior changes from accidental consequences.
4. For changes spanning repositories, identify the client and server revisions or local changes actually compared. Recheck changed symbols against source when notes are stale. State any missing counterpart before drawing compatibility conclusions.

## Review

For visual changes compare the affected screen with the [shared UI baseline](../../../.signals/docs/frontend/ui-consistency.md). Check component variants, spacing, token bindings and state styles. Respect scoped exceptions. Cite the established rule and concrete impact for findings. Keep subjective preferences separate.

1. Pick a concrete entry, actor and starting state. Trace the normal action and the highest-risk alternate transition. For example, follow a late response after switching records or the focus destination after dismissing a dialog.
2. Verify authority and data handling. Identify where the server enforces access, how the UI handles denial, and whether changed rendering, navigation or storage exposes data. Missing server source leaves enforcement unverified.
3. For API changes compare the actual serialized request, session behavior, result and fault handling with the owning endpoint. For a full-stack review use [Signals code review](../signals-code-review/SKILL.md) for the server portion. Report one finding per root cause with evidence from both sides. A frontend-only review may inspect the contract without expanding into a backend audit.
4. Validate each candidate against a requirement, supported interaction or existing consumer. Establish a reachable trigger, a causal path through the reviewed code and a concrete consequence. Move uncertain assumptions to open questions and missing demonstrations to coverage gaps.
5. Stop expanding a trace when the affected consumers, ownership and outcome are established. Record material unreviewed paths when evidence or scope limits coverage.

## Avoid

- In a review-only task, do not edit files, initialize notes, regenerate clients, install dependencies, update snapshots, submit real mutations or post findings externally. If fixes were also requested, keep them within the explicit scope.
- Do not require a particular directory layout, CSS library, rendering model or build tool because a starter or another application uses it. Report a convention issue only when it breaks an applicable rule or causes a demonstrable maintenance risk.
- Do not label a pre-existing issue as introduced by a diff. Avoid speculative defects, duplicate findings and unrelated refactoring.

## Verify tests

Check whether existing assertions would fail on the suspected regression. Choose a matching [review scenario](references/review-scenarios.md) and pair the risk with an observable check from the [verification guidance](../../../.signals/docs/frontend/guardrails.md#verification). Distinguish source reasoning, mocked responses, actual UI execution and connected host evidence.

Use permitted non-mutating checks only during review. If a check writes artifacts or requires unavailable services, describe the missing proof and the smallest safe reproduction. Do not claim a test ran based on reading its source.

## Verify completion

- Apply the [review output contract](references/review-output-contract.md). Check every finding against the changed lines and the strongest available counterexample.
- Lead with actionable findings in severity order. Keep unverified scenarios and open decisions separate. If none are supported, say so and state the limits of the review.
