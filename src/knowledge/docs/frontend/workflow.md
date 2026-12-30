# Frontend workflow

Start with the requested user action and its normal entry point. Identify the page, embedded component or separately deployed application responsible for that action. Investigate only the boundaries needed for the task.

## Choose the scope

| Request | Work and stopping point |
|---|---|
| Explain a screen | Trace the flow in memory. Cite paths, symbols and uncertainties. Leave project notes unchanged. |
| Review a frontend diff | Use `signals-frontend-code-review`. Return supported findings and verification gaps separately. Leave application files and project notes unchanged. |
| Map a frontend application or module or refresh frontend notes | Use `signals-frontend-onboarding`. Inspect temporarily for route questions. Only frontend onboarding or an explicit refresh writes frontend notes. |
| Onboard or refresh the entire project | Follow the installed project onboarding procedure and its write boundary. Record observed ownership and conflicts. Leave implementation for a separate request. |
| Clarify behavior | Investigate what users can do today and which decisions remain open. Use Signals requirement clarification before proposing a design. |
| Audit UI consistency | Use `signals-frontend-ui-design` and [UI consistency](ui-consistency.md). Compare equivalent screens, identify exceptions and report gaps without editing the application. |
| Design a screen or interaction | Use `signals-frontend-ui-design` and [UI design guidance](ui-design.md). Reuse approved components and describe relevant states, focus, layout and recovery. |
| Design a technical change | Use `signals-frontend-solution-design` to map agreed criteria to evidence, interactions, state, contracts, tasks and tests. For a formal or combined design, contribute to one `signals-solution-design` document. Leave the application unchanged. |
| Implement a feature or fix | Use `signals-frontend-implement-feature` and apply the [guardrails](guardrails.md). For combined changes, `signals-implement-feature` coordinates both sides. Share criteria and the contract without repeating work. |
| Verify behavior | Use `signals-frontend-verification` and the [verification guide](verification.md) to select checks by risk. Separate observed failures from missing evidence. Verification alone does not authorize fixing defects. |
| Plan or execute a migration | Establish the requested mode and affected routes. Compare current behavior, target owners, coexistence and rollback. A planning request stops before conversion. |

Missing project notes do not require persistent onboarding. If a request spans stages, carry the same acceptance criteria through the requested stages.

## Locate the owner

1. Start with a URL or user event, including the relevant role and navigation path. Follow the host base path, redirects, route registrations and layout to the page or component. Distinguish production entries from samples and generated output.
2. Trace the event through local or shared state, validation, transport and the server operation when present. Identify who starts the request, consumes its result and releases listeners or pending work on navigation.
3. Confirm active build inputs, installed versions, rendering mode and deployment target using the relevant manifest, lockfile, entry point and host configuration. Inspect existing tests and nearby consumers of shared code. Reuse the established owner.
4. If two implementations appear to serve the same route, check route precedence and published entry points. Cite the evidence for the selection. If ownership remains uncertain, hold changes to that boundary and continue independent work.

## Select guidance by behavior

Several rows may apply to one interaction. Select framework-specific rules only after verifying the relevant runtime and version. When there is no matching guide, use the target's code, tests and observed behavior.

| Evidence in the affected path | Decisions to verify |
|---|---|
| Client router updates a view without a document load | Who handles route changes, history, state reuse and cleanup? Which host serves a direct refresh? |
| Server renders initial markup and the client takes over | Which data is serialized? Does client initialization preserve markup and avoid duplicate requests? |
| Navigation loads independent documents | Which layout composes each document? What state survives navigation? How are base paths and assets resolved? |
| An embedded widget has a separate entry point | Which contract connects host and widget? Who owns identity, styles, initialization and disposal? |
| Static pages or bundles are generated | Which source produces the artifact? Which build and publish steps deliver it to the browser? |

For example, a server-rendered account page may embed a separately built address selector. Trace a missing suggestion through the selector's input and request owner. Inspect the host when it supplies the wrong account or fails to load the widget. A change to the selector need not alter the host's routing.

## Select supporting guidance

For a changed component or interaction, consult [component architecture](component-architecture.md) or [state management](state-management.md) as needed. Check [performance evidence](performance.md) before drawing conclusions about cost. Use [anti-patterns](anti-patterns.md) to test suspected failures. For verified Nuxt 2 or Vue 2 code, apply the [framework guidance](frameworks/nuxt-2-vue-2.md) only to the affected application.

## Shared API handoff

Use `signals-frontend-api-consumption` to trace or change the client side. Follow [API consumption](api-consumption.md) for ownership, serialization and recovery. Keep the requested inspection, design, review or implementation scope.

For an affected contract, capture the following once in the task's design, change summary or review. Reuse existing requirement identifiers.

| Boundary | Evidence to capture |
|---|---|
| Frontend | Trigger, state owner, calling client and other affected consumers |
| Request | Route, method, credentials policy, serialized fields, omitted values and contract source |
| Server | Owning Signals operation, access checks, validation and repeat behavior |
| Outcome | Success shape, expected faults, cancellation, unknown outcome and visible response where relevant |
| Verification | One scenario per changed behavior with the expected frontend and backend behavior |

Reuse a compatible operation directly. If public behavior changes, apply the Signals version and API process rules, establish compatibility for existing callers and verify both sides. Resolve decisions that change access, published contracts or user-visible behavior before changing the affected boundary.
