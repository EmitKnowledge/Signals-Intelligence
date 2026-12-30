# Frontend guardrails

Use the [frontend workflow](workflow.md) to establish scope and ownership. Apply the checks relevant to the changed behavior. A review reports violations with their trigger, location and user impact. Distinguish missing proof from a demonstrated defect.

## Scope and evidence

- For frontend-only changes such as focus, labels or layout, use the actual frontend runtime and relevant consumers. Investigate Signals versions when server behavior affects the conclusion. Missing server evidence limits those claims only.
- During inspection, review or design, use existing evidence and read-only checks. Do not persist onboarding notes, regenerate clients, run artifact-producing builds or submit writes. Report missing verification separately from proven defects.
- During authorized testing, isolate test identities and data. Prefer controlled responses for retries and concurrency. Exercise writes only on an approved test target with known effects and cleanup. If an action could trigger live messages, charges or other external effects, stop that action until isolation is established.
- Keep customer-specific evidence in the authorized project notes or requested report. Do not include local project notes, real payloads or credentials in shared examples, generated clients or distributable assets.

## Preserve ownership and compatibility

- Keep the existing framework, router, design system, translations, transport and build conventions for routine changes. An example's folder names, libraries and styling choices apply only when the target adopts them.
- Follow [application-wide UI consistency](ui-consistency.md) for visual changes. Reuse the approved layout, margin and padding rules, color variables and shared control variants across equivalent screens. Keep explicit exceptions scoped to the requested surface.
- Check callers before changing shared components, events, URLs, query parameters, translation keys or emitted assets. For a local change, scope styles and behavior to the owning feature.
- Locate the source of generated clients and pages. Regenerate only for an authorized change with the project's command and inspect the diff for unrelated changes.
- For a migration, capture baseline routes, state transitions and server dependencies. Verify required parity, document intentional differences and establish rollback before switching traffic. Check remaining consumers before removing dependencies.

## Respect access and data boundaries

- Preserve server authentication, authorization, antiforgery and validation. A hidden action or client-side route guard cannot establish access. Use the server's trusted actor and tenant context.
- Keep secrets out of client-side bundles and public assets. Minimize sensitive data in URLs, browser storage, logs, test captures and reports. Use safe fixtures and approved test environments.
- Use escaped rendering or text APIs for untrusted content. Apply the project's sanitization and destination validation rules to rich content and external navigation.

## Handle state and failures

- Give each request a clear owner. When a newer selection supersedes an older read, prevent the older completion from changing data, loading indicators or errors. Account for navigation and disposal.
- Prevent duplicate activation of a pending submission through keyboard and pointer paths. A timeout after sending a write can leave the outcome uncertain. Reconcile through the established contract or show the uncertainty. Retry only when repeat behavior is known to be safe.
- Inspect both transport status and application result before using a payload. Distinguish empty data, denial and failure. Preserve valid input on recoverable errors and associate actionable feedback with the affected control.

## Verification

Use the [verification guide](verification.md) to match each claim to a check. Keep simulated results, connected operations and published assets separate. A blocked check limits the affected claim. Continue independent checks within scope.

Select checks from the affected risks and requested scope. In a read-only review, inspect evidence for the scenarios below and recommend missing tests. Record the entry point, action, expected result, actual observation and evidence source. Prefer controlled responses and bounded waits for timing-dependent behavior.

| Changed behavior | Evidence |
|---|---|
| Interaction or form | Exercise relevant loading, empty, success, invalid and recovery states. Check keyboard operation, accessible names, focus after errors or dismissal, narrow layouts and affected locales. |
| Shared component or theme | Check representative consumers, including a different screen or state that could inherit the change. |
| Overlapping reads | Start A, issue B, complete B, then finish or fail A. B's result and status must remain current. |
| Mutation | Exercise repeated activation while pending, observe request counts and verify recovery from a rejected or uncertain outcome. |
| Access or public API | Check relevant allowed and denied cases against the real test host. Compare serialized input, server result and visible outcome. |
| Routing, rendering or publishing | Verify normal navigation, direct entry, refresh and affected assets in the relevant hosted output. Check client takeover when applicable. |

Report passed checks, observed failures and blocked checks separately. Identify whether evidence came from source inspection, a component test, a browser test with mocked responses or a connected host. A mocked response can demonstrate client-side behavior. Host authorization and serialization remain unverified until exercised against the host.
