---
name: signals-frontend-api-consumption
description: Trace, design, implement, diagnose or review how a frontend consumes a Signals API. Use for handwritten or generated clients, request serialization, session handling, DTO mapping, cancellation, concurrent reads, submission recovery, structured faults, uploads and downloads. Follow the requested stage and coordinate public contract changes with the server owner.
---

# Signals frontend API consumption

## Purpose

Connect one user interaction to the correct public operation through the established client. Preserve transport policy, compatibility and user input. Demonstrate what the UI does when the operation succeeds, fails or has an unknown outcome.

## Gather inputs

- Identify the requested stage, entry point, actor, selection and expected effect. Classify the operation by its server-side effects. A POST may implement a query.
- Establish the target frontend build, server or gateway, API version and affected consumers. Distinguish local changes from deployed behavior. Resolve technical facts from source before asking for product decisions.
- Identify the observable acceptance criteria, including which failures allow retry and what must survive navigation or rejection.

## Consult documentation

Use the [API handoff](../../../.signals/docs/frontend/workflow.md#shared-api-handoff), [frontend guardrails](../../../.signals/docs/frontend/guardrails.md) and [API consumption guidance](../../../.signals/docs/frontend/api-consumption.md). For overlapping requests or edits, consult [state management](../../../.signals/docs/frontend/state-management.md).

Before relying on Signals runtime behavior, apply the [version gate](../../../.signals/docs/architecture/signals-version-compatibility.md). For a verified matching host, check [API processes](../../../.signals/docs/framework/api-processes.md) and [results and errors](../../../.signals/docs/framework/results-and-errors.md). For other versions use their actual bindings, handlers and tests.

## Search

1. Search the user action, domain synonyms, route fragments and operation IDs with `rg`. Follow the active view through state, hook or service to the actual transport. Check shared clients, generated code, wrappers and other callers before adding an operation.
2. Resolve the base URL, prefix, proxy or rewrite, method, content type and final serialized request. Inspect interceptors and transforms on both success and rejection. Distinguish server-side rendering from client execution when they use different transports or credentials.
3. Trace the request into the public route, binder, DTO, authorization and result mapping. Match the operation by route and method even when several processes share a name. If server code is absent, identify the available specification or fixture and mark server behavior unverified.
4. Compare the installed client with the canonical contract and actual response evidence. If they disagree, isolate the first divergence before changing a caller or generator. Follow the [client selection and generation procedure](references/client-selection.md).

## Select the scope

| Request or evidence | Action and stopping point |
|---|---|
| Explain, investigate or review | Trace in memory. Return cited evidence, uncertainty and a focused reproduction. For review use [frontend code review](../signals-frontend-code-review/SKILL.md). No generated files, persistent notes or external writes. |
| Design only | Return the proposed mapping, owners, compatibility decisions and tests. Leave the application unchanged. |
| Existing operation covers an authorized change | Reuse it and correct the smallest responsible mapping, state transition or caller. |
| Generated artifact differs from its source | Confirm the target schema, generator and allowed scope before regenerating. If unavailable, report the blocked artifact and continue independent work. |
| Public behavior must change | Use [API process](../signals-api-process/SKILL.md) for an authorized server change and [authorization](../signals-authorization/SKILL.md) for access changes. If only frontend work is requested, identify the server dependency without changing it. |

## Implement

1. Keep session, credentials, cancellation and common failure policy in the established transport. Preserve the project's authentication and antiforgery behavior. Keep actor, tenant and resource authorization authoritative on the server.
2. Map inputs explicitly to the public request. Preserve omitted, null, false, zero and empty values according to the contract. Check route encoding, dates, enums and pagination where used. Exclude display-only fields and server-owned values.
3. Give each interaction one request owner. Define which responses may still update data, errors and busy state. Protect keyboard and pointer submission paths. Reconcile uncertain writes before offering a repeat action.
4. Classify transport status and the operation-specific result before consuming data. Preserve structured errors, field associations and correlation information safe for the user. Use the existing localization and display mapping conventions.
5. Handle every applicable branch in the [outcome and verification matrix](references/outcomes-and-tests.md). On success update only the acknowledged operation and relevant cached views. Keep a newer draft intact.

## Avoid

- Do not create a parallel client, hardcode environment hosts, edit generated output by hand or introduce a new result wrapper to hide a mismatch.
- Do not infer a response envelope from another endpoint, treat a missing payload as an empty list by default, or turn a rejected request into successful empty data.
- Do not expose raw exceptions, credentials or sensitive payloads in UI, logs or examples. Do not assume a disabled control enforces authorization.
- Do not replay writes after cancellation, timeout or session renewal without verified repeat semantics. A successful foreground response alone cannot prove background completion.

## Test

Use [frontend verification](../signals-frontend-verification/SKILL.md) for affected client behavior. If the task already has a verification owner, contribute the mapping and recovery cases to its plan once.

Choose checks for the changed boundary. Assert final serialized values and request counts, then exercise state transitions through the UI. For a changed public contract pair frontend tests with real host dispatch using approved test data. Consult [Signals testing](../signals-testing/SKILL.md) for server proof. Run generation or mutating tests only in authorized implementation or test scope.

## Verify completion

- Trace the public operation back to its caller and identify which layer owns each change. Confirm downstream callers still work or describe the agreed migration.
- Report the relevant request and response mapping, observed UI behavior, commands and evidence. Distinguish simulated responses, connected host results and blocked checks.
- Surface unresolved access, compatibility, repeat or recovery decisions. Stop the affected change when guessing could alter user data or public behavior.
