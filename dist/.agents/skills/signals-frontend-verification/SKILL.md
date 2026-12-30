---
name: signals-frontend-verification
description: Plan, run, add or diagnose frontend tests for a changed interaction, client mapping, responsive layout, accessibility, integrated Signals operation or published UI. Use when asked to verify behavior, reproduce a UI failure, investigate a flaky test or assess release evidence. Separate simulated UI outcomes from connected host and deployed asset results.
---

# Signals frontend verification

## Purpose

Determine which user-visible claims the evidence supports. Choose the smallest checks that can expose the changed risk and distinguish a product failure from an unavailable environment.

## Gather inputs

- Identify the requested action, acceptance criteria, affected revision, entry point, actor and expected visible outcome. Include what must remain unchanged after failure.
- Establish the requested scope. A test plan or evidence review stops before execution. Verification may run authorized checks. Add or edit tests only when requested or included in implementation scope. Leave product fixes, onboarding notes and deployment outside a verification-only task.
- Identify permitted targets, accounts, effects and cleanup. Keep independent local checks moving when a dependency is unavailable.

## Consult documentation

Use the [frontend workflow](../../../.signals/docs/frontend/workflow.md), [guardrails](../../../.signals/docs/frontend/guardrails.md) and [verification guide](../../../.signals/docs/frontend/verification.md). For request ownership and recovery consult [API consumption](../signals-frontend-api-consumption/SKILL.md). For Signals host claims apply the [version gate](../../../.signals/docs/architecture/signals-version-compatibility.md) and pair with [Signals testing](../signals-testing/SKILL.md). Route a diff review to [frontend code review](../signals-frontend-code-review/SKILL.md).

## Search

1. Locate the owning workspace, package manager, lockfile, test scripts, runner configuration and CI invocation. Inspect setup, teardown, proxies, environment selection, output paths and hooks before running a command. Check for shared services or destructive resets.
2. Follow the action from the real entry point to its component, state, transport and relevant host. Search adjacent tests for the same path, fixtures and assertions. Check where requests are intercepted, whether fixtures match the current contract and which build the tests load.
3. Compare the target revision with the evidence. Label prior runs, different builds and missing provenance. Use the actual target's commands and conventions. Avoid adding another runner to work around a missing prerequisite.

## Select checks

Map each changed claim to a layer in the [verification guide](../../../.signals/docs/frontend/verification.md). Record the trigger, expected observation, dependencies and fixtures before running it. Include a failing or recovery path when relevant. For timing, uncertain writes, rendering, navigation, embedded components, device layouts or deployment follow the applicable [scenario procedures](references/scenarios.md).

For existing and proposed tests, identify the assertion that would fail if the defect returned. Trace it through setup, the actual action and awaited completion. Apply the [assertion checks](../../../.signals/docs/frontend/verification.md#assess-existing-coverage) even when CI is green. Record the runner result separately from each behavior it proves.

## Test

1. Reproduce the affected action with isolated data. When adding regression coverage, demonstrate the failure on the original behavior where feasible without discarding local work. Confirm that the intended assertion detected it.
2. Run the focused check first. Observe the rendered outcome and relevant side effects. Use an independent expectation from the agreed behavior or contract. Verify the intended cases were discovered and executed.
3. For a failure, capture the first divergent observation before retrying. Check fixture validity, target identity and setup separately. Reproduce alone and in suite order where relevant. Record all attempts, including intermittent failures.
4. Expand to affected consumers and the normal suite as risk and scope require. Restore temporary state, close test sessions and report incomplete cleanup. Keep evidence free of credentials, private payloads and identifying screenshots.

## Avoid

- Do not treat compilation, a passing snapshot, an intercepted request or a successful status code as proof of the complete user action.
- Do not loosen assertions, update snapshots blindly, force interactions through disabled controls or add sleeps to hide timing failures.
- Do not replay an uncertain write, publish assets, contact real recipients or reset shared data to obtain a passing result.

## Verify completion

Report each claim using the [evidence format](references/scenarios.md#report-results). Separate observed failures from blocked and unexecuted checks. State which user outcome remains at risk and the smallest next check that would resolve it. Preserve the requested scope even when a fix appears obvious.

When asked about acceptance or release, apply the [SI definition of done](../../../.signals/docs/agent/definition-of-done.md) and the [completion decision](../../../.signals/docs/frontend/verification.md#decide-completion). State whether the candidate meets the requested criteria and list outstanding requirements. For a focused check, limit the conclusion to that check.
