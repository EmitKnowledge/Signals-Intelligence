# Signals skills usage guide

This guide covers the primary Signals project lifecycle skills. Invoke a skill by writing its exact name with a `$` prefix in your prompt.

```text
Use $signals-testing to add boundary-aligned tests for the CreateCustomer feature.
```

Skills can inspect the current workspace automatically, but prompts work best when they include the target repository, requested outcome, scope, acceptance criteria, and known constraints. Never include credentials or secret values.

## Recommended workflow

| Situation | Skill |
|---|---|
| Create a new Signals application | `$signals-bootstrap-project` |
| Document an existing application | `$signals-project-onboarding` |
| Identify backend owners or refresh backend notes | `$signals-backend-onboarding` |
| Identify frontend route owners or refresh frontend notes | `$signals-frontend-onboarding` |
| Investigate and clarify a requirement before design | `$signals-requirement-analysis-and-clarification` |
| Produce a technical design from agreed requirements | `$signals-solution-design` |
| Implement a frontend feature or fix | `$signals-frontend-implement-feature` |
| Implement an approved feature or cross-layer change | `$signals-implement-feature` |
| Add, run, or diagnose tests | `$signals-testing` |
| Review code or a proposed design | `$signals-code-review` |
| Review a frontend diff or user interaction | `$signals-frontend-code-review` |
| Trace or change frontend API calls | `$signals-frontend-api-consumption` |
| Plan frontend technical changes and tasks | `$signals-frontend-solution-design` |
| Design a screen or interaction | `$signals-frontend-ui-design` |
| Verify UI behavior or diagnose frontend tests | `$signals-frontend-verification` |
| Integrate an external service or provider | `$signals-external-integration` |

## Workflow selection

Start at the requested stage. Use `$signals-project-onboarding` for a requested whole-project onboarding or refresh. Inspect temporarily for other tasks. Use `$signals-requirement-analysis-and-clarification` when behavior is unresolved. Carry the same criteria and decisions forward without repeating questions.

| Stage | Frontend only | Backend only | Combined |
|---|---|---|---|
| Technical design | `$signals-frontend-solution-design` for focused plans | `$signals-solution-design` | One `$signals-solution-design` with frontend contributions |
| Implementation | `$signals-frontend-implement-feature` | `$signals-implement-feature` or the relevant specialist | `$signals-implement-feature` coordinates the frontend specialist and server owners |
| Verification | `$signals-frontend-verification` | `$signals-testing` | Both check the same scenarios and distinguish simulated from connected results |
| Review | `$signals-frontend-code-review` | `$signals-code-review` | Both contribute to one review with shared findings reported once |

Use `$signals-frontend-ui-design` for interaction proposals. Pair `$signals-frontend-api-consumption` with `$signals-api-process` when both sides of a public operation change. A design-only request stops before implementation. Verification and review alone leave product code unchanged.

Use `$signals-external-integration` alongside solution design or implementation whenever the change crosses an external-system boundary.

## `$signals-bootstrap-project`

Use this skill to create a new Signals solution from the pinned official Boilerplate. Do not use it to add a feature to an established application.

Provide:

- Destination repository or directory.
- Application name, root namespace, and display name.
- Required hosts: Web, Worker, and/or Migrator.
- Target .NET and Signals version.
- Database, authentication, DI, messaging, scheduler, cache, and logging choices.
- Sample features to retain, adapt, or remove.
- Deployment topology and approved secret-management mechanism.

Example:

```text
Use $signals-bootstrap-project to create a new EMIT Signals application.

Destination: /path/to/Acme.Billing
Application name: Acme Billing
Root namespace: Acme.Billing
Hosts: Web, Worker, Migrator
Target: the Signals and .NET versions pinned by this knowledge package
Database: SQL Server
Authentication: existing company OpenID Connect provider
Sample functionality: remove the Example integration; retain Users only if required by authentication
Secrets: use the repository's local user-secrets and deployment secret store

Build and test the renamed baseline, then report remaining provider and deployment decisions.
```

Expected result: a safely renamed and sanitized solution, selected hosts, intentional provider configuration, baseline verification, and a handoff listing unresolved decisions. The skill refuses to overlay an existing application.

## `$signals-backend-onboarding`

Use inspection to answer an ownership question without saving files. A backend-only refresh writes under `.signals/project/backend/` and preserves frontend and shared notes.

```text
Use $signals-backend-onboarding to trace order submission from API to worker. Return evidence in chat only.
```

```text
Use $signals-backend-onboarding to refresh backend notes for the order worker. Report delivery assumptions, verification gaps and the guard result.
```

## `$signals-frontend-onboarding`

Use inspection for an ownership question. Request a refresh to persist findings. Full application onboarding remains a separate workflow.

```text
Use $signals-frontend-onboarding to trace /orders from the serving host to the UI, state and API. Return evidence in chat only.
```

```text
Use $signals-frontend-onboarding to refresh the frontend notes for the order editor. Preserve other surfaces and report the guard result.
```

Expect cited owners, unresolved conflicts and unverified runtime behavior. The frontend guard checks file changes outside `.signals/project/frontend/` and leaves project certification to a separate review.

## `$signals-project-onboarding`

One invocation covers the whole application. The workflow selects backend, frontend or both from the active implementations and reports skipped areas. For a partial refresh, use the corresponding specialist directly.

Use this skill to inspect an existing application and create or refresh evidence-backed Project Intelligence under `.signals/project/`.

The application is treated as read-only evidence. The skill must not implement features, fix code, run mutating project commands, or write outside `.signals/project/`.

Provide:

- The application or repository root.
- Any relevant repository boundaries when multiple repositories are involved.
- Available local requirements, ADRs, or history to include in discovery.
- Any known human-authored overrides under `.signals/project/overrides/`.

Example:

```text
Use $signals-project-onboarding to inspect this existing Signals solution and create or refresh its Project Intelligence.

Application root: /path/to/Acme.Billing
Scope: all projects in the solution and their deployment hosts
History: use locally available Git history, ADRs, and requirements

Do not modify application code. Preserve every human override and report conflicts or knowledge gaps.
```

Expected result: architecture, domain, engineering, requirements, history, conflict, and onboarding-status files beneath `.signals/project/`, normally ending at `READY_FOR_CERTIFICATION`. Onboarding does not certify the generated intelligence.

## `$signals-requirement-analysis-and-clarification`

Use this skill to investigate and clarify a user story, bug, task, feature request, investigation, change request, or loosely written requirement before solution design or implementation planning.

The skill reconstructs current behavior from repository evidence before asking questions. It does not edit files, design the solution, create implementation tasks, or write code. You may provide a structured ticket or informal prose; reformatting the request first is unnecessary.

Provide:

- The original requirement, ticket, or problem statement.
- Any acceptance criteria, exclusions, and confirmed product decisions.
- The target repository or application when it is not the current workspace.
- Known actors, ownership rules, workflows, and compatibility constraints.
- Relevant supporting documents or issue references that are locally available.

Example:

```text
Use $signals-requirement-analysis-and-clarification to investigate and clarify this requirement before solution design.

Ticket: BILL-142 — Cancel a pending invoice

Users need to cancel invoices that were created by mistake. A cancelled invoice must not be paid, and the existing invoice API must remain compatible.

Known acceptance criteria:
- The operation must be auditable.
- Existing clients must continue to work.

Inspect the repository before asking questions. Reconstruct the existing invoice lifecycle, authorization, validation, persistence, payment flow, public contracts, and tests. Identify contradictions and ask only material unresolved questions.
```

Expected result:

- A capability breakdown and status matrix using `EXISTS`, `PARTIALLY EXISTS`, `DOES NOT EXIST`, or `UNCLEAR`.
- Evidence-backed current behavior, execution flow, constraints, similar implementations, risks, contradictions, and impact areas.
- Prioritized clarification questions marked `BLOCKING`, `IMPORTANT`, or `OPTIONAL`.
- A readiness status of `NOT READY`, `PARTIALLY READY`, or `READY FOR IMPLEMENTATION PLANNING` after every round.
- When ready, a structured `Clarified Requirement` containing functional, authorization, validation, business, data, failure, integration, compatibility, and technical requirements for direct handoff to `$signals-solution-design`.

Continue in the same task when answering questions so the skill can preserve confirmed decisions and avoid repeating resolved issues.

## `$signals-solution-design`

Use this skill to turn a clarified ticket and agreed business requirements into an implementation-ready, repository-evidenced technical design. It produces design and executable tasks only; it does not implement the feature or discover business requirements.

The prompt must include both ticket details and a numbered `Business requirements covered` list.

Example:

```text
Use $signals-solution-design to create an implementation-ready design for this repository.

## Ticket details

- Ticket ID: BILL-142
- Ticket Title: Cancel a pending invoice
- Ticket Type: Feature
- Description: Allow an authorized account owner to cancel an invoice before payment processing begins.

## Business requirements covered

1. An account owner can cancel an invoice in Pending state.
2. A cancelled invoice cannot be submitted for payment.
3. Existing invoice API contracts must remain backward compatible.
4. Every successful and rejected cancellation must be auditable.
```

Expected result: an evidence-backed current-state analysis, proposed architectural delta, affected components, target data flow, traceability from each `BR-n` to tests and implementation tasks, compatibility analysis, risks, and open questions.

## `$signals-frontend-implement-feature`

Give the affected action, agreed outcome and allowed changes. Supply existing design decisions when available.

```text
Use $signals-frontend-implement-feature to fix the editor reopening with the previous record. Preserve the existing service and shared dialog. Add regression coverage for late responses and repeated opens.
```

For a combined feature, keep `$signals-implement-feature` as the coordinator. Pass the same criteria and contract decisions to both sides.

## `$signals-implement-feature`

Use this skill to implement an end-to-end feature, cross-layer bug fix, or refactor that may affect Web, Core, contracts, repositories or integrations, hosts, and tests.

Provide:

- The requested behavior and acceptance criteria.
- The entry trigger, actors, tenants, and authorization expectations.
- Business invariants and expected faults.
- Compatibility constraints.
- Affected hosts and deployment topology.
- Reliability expectations for transactions, retries, idempotency, background work, or overlap.
- An approved Solution Design when one exists.

Example:

```text
Use $signals-implement-feature to implement the approved BILL-142 Solution Design.

Acceptance criteria:
- Only the account owner or Billing Administrator can cancel an invoice.
- Cancellation is allowed only while the invoice is Pending.
- Payment submission must reject cancelled invoices with the approved typed fault.
- Preserve the existing route and serialized response contract.
- Add all required Domain, process, repository, Web, startup, and architecture tests.

Run focused verification and report every changed boundary, command result, and unresolved decision.
```

Expected result: the smallest coherent implementation across every required boundary, with explicit validation, authorization, failure, consistency, compatibility, host-discovery, and test behavior.

## `$signals-testing`

Use this skill to design, add, run, diagnose, or review Signals tests. It selects test layers from the behavior and boundaries being changed.

Provide:

- Changed behavior and affected boundaries.
- Important risks, invariants, and expected faults.
- Signals version and host graph.
- Existing test framework and relevant test projects.
- Available isolated database, stub, broker, or scheduler resources.
- Whether Codex should only diagnose tests or may modify them.

Example:

```text
Use $signals-testing to add and run the missing tests for invoice cancellation.

Cover:
- Domain state transition rules.
- Authorization and every validation fault.
- Mediated process lifecycle and child-fault propagation.
- Repository commit, rollback, and concurrency behavior.
- HTTP route, method, binding, trusted actor mapping, and fault response.
- Host discovery and architecture constraints.

Use isolated resources, avoid unbounded sleeps, and report skipped infrastructure-dependent tests.
```

Expected result: deterministic tests at the lowest adequate layers, plus integration or contract tests for every real changed boundary. A direct lifecycle-method test is not accepted as the only proof of mediated behavior.

## `$signals-frontend-api-consumption`

Identify the action, target client and desired outcome. The skill traces the real contract, reuses existing transport and distinguishes local UI proof from server verification.

```text
Use $signals-frontend-api-consumption to trace this export from the filter form to the endpoint. Explain which filters are serialized. Do not edit files or regenerate clients.
```

```text
Use $signals-frontend-api-consumption to fix stale search results. Preserve the existing client and endpoint. Verify that an older response or error cannot replace newer results.
```

Use `$signals-api-process` for authorized server changes. A client investigation does not authorize regeneration or a server contract migration.

## `$signals-frontend-solution-design`

Use agreed criteria and the current application to plan technical changes. For layout and interaction decisions alone use `$signals-frontend-ui-design`.

```text
Use $signals-frontend-solution-design to plan the editor change. AC-7 Keep the draft after a conflict. AC-8 Responses for a closed editor cannot change the reopened editor. Identify the state owner, affected callers, tasks and tests. Design only.
```

```text
Use $signals-solution-design with $signals-frontend-solution-design for the ticket and numbered requirements already supplied. Include the caller, endpoint, failure behavior and compatibility checks in one technical design. Preserve the original identifiers.
```

## `$signals-frontend-ui-design`

Identify the user, action, existing entry point and agreed constraints. The skill proposes the interaction and acceptance checks without changing application files.

```text
Use $signals-frontend-ui-design to design an inline editor for the display name. Reuse the current form controls. Show how users recover from validation errors and what happens when they leave with unsaved changes. Flag open policy decisions.
```

```text
Use $signals-frontend-ui-design to adapt the existing navigation for narrow screens. Preserve destinations and describe keyboard use, long translations and focus after selecting a link.
```

```text
Use $signals-frontend-ui-design to audit UI consistency across the application. Compare layout dimensions, margins, padding and color variables. Inventory button, pill, toggle and checkbox variants. Report deviations and explicitly approved exceptions without making changes.
```

For a full technical plan, combine with `$signals-solution-design` and keep one set of requirements and decisions.

## `$signals-frontend-verification`

Identify the changed action, expected result, permitted environment and whether you want a plan, a test run or new coverage.

```text
Use $signals-frontend-verification to plan checks for a translated button label on mobile and desktop. Do not run tests or edit files.
```

```text
Use $signals-frontend-verification to run the existing checkout tests with isolated fixtures. Check duplicate activation and lost responses. Report attempts, confirmed effects and remaining uncertainty. Do not fix defects.
```

Pair with `$signals-testing` for real Signals host checks. A simulated response verifies only the behavior exercised with that fixture.

## `$signals-frontend-code-review`

Identify the diff or user flow, intended behavior and available evidence. The review follows the affected interaction and expands to other consumers when shared behavior changes. Each finding includes severity, category, location, trigger, evidence, impact, correction and a regression check. Missing evidence and unresolved decisions appear separately.

```text
Use $signals-frontend-code-review to review the changes to the search dialog. Check keyboard dismissal and late responses when the user switches records. Return findings only.
```

```text
Review the changes to the order editor and save endpoint with $signals-frontend-code-review and $signals-code-review. Compare the submitted payload and conflict handling. Report each issue once without editing files.
```

## `$signals-code-review`

Use this skill for an evidence-backed review of code, a design, a branch, a diff, or a pull request. It is review-only unless the prompt explicitly authorizes fixes.

Provide:

- The review scope: files, branch, diff, commit range, or design.
- Intended behavior and acceptance criteria.
- Target Signals version.
- Affected hosts and operational constraints.
- Available build and test results.

Example:

```text
Use $signals-code-review to review the current branch for BILL-142.

Review scope: all changes relative to the main branch
Intent: implement authorized invoice cancellation without breaking existing API contracts
Target: the Signals version installed by this repository

Check architecture, security, validation, fault propagation, data access, transactions, host discovery, compatibility, and test coverage. Do not modify files. Report only actionable, risk-ranked findings with exact evidence and the smallest safe correction.
```

Expected result: findings ordered by severity, each tied to a precise location, failure scenario, violated Signals rule, and recommended correction. If no findings exist, the result states that explicitly and identifies residual test risks.

To request fixes after reviewing:

```text
Use $signals-code-review to review the current branch. After reporting the findings, fix only confirmed P1 and P2 findings, run the relevant tests, and summarize the changes.
```

## `$signals-external-integration`

Use this skill whenever a Signals application communicates with an external API, SaaS platform, database, message broker, device, SDK, webhook, callback, identity provider, payment provider, email provider, or other external system.

Provide:

- External system and business capability.
- Direction: outbound, inbound, or bidirectional.
- Trigger: synchronous request, message, webhook, schedule, file, or device event.
- Source of truth and identifier ownership.
- Protocol/API/SDK version and available documentation.
- Authentication mechanism and approved secret source—never secret values.
- Success, partial-success, unavailable-provider, and ambiguous-outcome behavior.
- Timeout, retry, idempotency, duplicate, and reconciliation expectations.
- Affected hosts and deployment topology.

Example:

```text
Use $signals-external-integration to integrate this application with Stripe payment notifications.

Direction: inbound webhook
Business capability: apply confirmed payment events to the existing invoice workflow
Source of truth: Stripe owns the payment event; Signals owns invoice state
Authentication: verify Stripe signatures using a deployment-supplied secret
Reliability: define duplicate-event, acknowledgement, retry, and ambiguous-failure behavior before implementing side effects
Compatibility: preserve the existing invoice API and process identities

Inspect the repository first. Design the Core capability contract, Stripe adapter, transport-to-Core flow, configuration, host registration, telemetry, and local-stub tests. Do not expose Stripe wire models or exceptions to Core.
```

Expected result: a provider-neutral Core contract, a dedicated outward adapter, correct process orchestration, typed configuration, safe error translation and telemetry, explicit reliability semantics, host wiring, and boundary-aligned tests.

This skill can be combined with feature implementation:

```text
Use $signals-external-integration and $signals-implement-feature to implement the approved Stripe webhook design across Web, Core, the Stripe adapter, host configuration, and tests.
```

## Combined lifecycle example

```text
1. Use $signals-project-onboarding to document this existing application without changing its code.
2. Use $signals-requirement-analysis-and-clarification to investigate the request and resolve blocking ambiguities.
3. Use $signals-solution-design with the resulting clarified requirement and numbered business requirements.
4. After design approval, use $signals-implement-feature and any applicable specialist skill such as $signals-external-integration.
5. Use $signals-testing to close coverage across every changed boundary.
6. Use $signals-code-review to perform a final evidence-backed review without modifying files.
```

Keep requirement decisions, design approval, implementation authorization, external-system decisions, and review/fix authorization explicit. Calling one skill does not automatically authorize the next lifecycle stage.
