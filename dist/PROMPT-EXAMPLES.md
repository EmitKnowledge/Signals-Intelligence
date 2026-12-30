# Prompt examples

The project `AGENTS.md` selects the relevant Signals Skills and documentation. Developers do not need to name them manually.

## Analyze and Clarify a Requirement

```text
Analyze and clarify this requirement before solution design:

<user story, bug, task, investigation, feature description, or acceptance criteria>

Use the $signals-requirement-analysis-and-clarification skill. Inspect the repository before asking questions, cite every material current-state finding, identify existing behavior and constraints, and ask only questions that require human judgment. Do not implement the change or produce an implementation plan.
```

## Trace or document an existing backend

```text
Use $signals-backend-onboarding to trace the scheduled synchronization job and its dependencies. Return evidence without writing files.
```

```text
Use $signals-backend-onboarding to refresh only the backend notes. Verify API and worker ownership and report unresolved contracts.
```

## Investigate frontend API behavior

```text
Use $signals-frontend-api-consumption to trace a save that times out. Check the existing client, interceptors and server repeat policy. Explain whether recovery can repeat the effect. Inspect only.
```

## Implement a frontend change

```text
Use $signals-frontend-implement-feature to fix stale detail responses when switching records. Preserve the public API, use the existing view owner and demonstrate late success, late failure and cleanup on close.
```

## Plan a frontend change

```text
Use $signals-frontend-solution-design for a focused technical plan. AC-1 Search results must match the latest selection. AC-2 An earlier failure must not replace those results. Trace the existing request owner, propose tasks and plan regression checks. Leave files unchanged.
```

## Design a frontend interaction

```text
Use $signals-frontend-ui-design to propose a confirmation dialog for removing a saved filter. Reuse our existing modal and theme. Cover keyboard dismissal, a failed removal and focus when the trigger disappears. Design only.
```

## Audit visual consistency

```text
Use $signals-frontend-ui-design to compare the settings and profile screens. Trace the layout, spacing, theme variables and switch styles to their shared sources. List supported button and pill variants by size, tone and state. Separate approved exceptions from unexplained differences. No edits.
```

## Verify a frontend interaction

```text
Use $signals-frontend-verification to check the editor after a conflict. Confirm the draft survives and focus reaches the error. Run the existing local tests and identify what still needs a connected host. Do not change files.
```

## Review frontend changes

```text
Use $signals-frontend-code-review to review the working-tree changes to the order editor. Trace save, validation and conflict recovery. Separate verified defects from missing coverage. Do not change files.
```

## Trace or document an existing frontend

```text
Use $signals-frontend-onboarding to identify which host handles a direct visit to /orders and which component controls navigation. Return evidence without writing files.
```

```text
Use $signals-frontend-onboarding to refresh only frontend project notes. Map each frontend application and any separately built widgets. Report conflicts, runtime evidence gaps and the guard result.
```

## Onboard an Existing Project

```text
Onboard this existing project for Signals Intelligence.

Use the $signals-project-onboarding skill. Discover the active hosts and frontend applications, apply the relevant onboarding workflows and consolidate their evidence.

Analyze the project in read-only mode.

Generate or refresh Project Intelligence under `.signals/project/`.

Describe how the application actually works.

Do not modify production source code.

Do not ask questions that can be answered by inspecting the project.

Report only conflicts or unknowns that require human judgment.
```

## Start a New Project

```text
Create a new EMIT Signals project from the approved Signals Boilerplate.

Application name: <name>
Root namespace: <Company.Product>
Required hosts: <Web / Worker / Migrator>
Database and providers: <choices>
Initial domains: <domains>

Use the signals-bootstrap-project workflow. Preserve the installed Signals knowledge package, sanitize all sample configuration, build the renamed baseline, remove or adapt example functionality deliberately, and report unresolved provider or deployment decisions.
```

## Implement a Task

```text
Implement task DEV-1234:

<task description / acceptance criteria>

Follow the project AGENTS.md and the Signals development instructions.

Before changing code:

1. inspect the affected module;
2. search for existing equivalent or analogous functionality;
3. identify functionality that can be reused;
4. determine the correct Signals architecture and process types.

Implement the complete task, including appropriate automated tests.

Run the relevant build and tests.

Before completion, review the final diff against the Signals code-review and definition-of-done requirements.

Report:
- implementation approach;
- files changed;
- existing functionality reused;
- tests added or changed;
- commands run;
- test results;
- unresolved concerns.
```

## Create a Solution Design

```text
Create an implementation-ready Signals Solution Design. Do not implement it.

## Ticket details

- **Ticket ID**: <id>
- **Ticket Title**: <title>
- **Ticket Type**: <type>
- **Description**:

<full clarified ticket description>

---

## Business requirements covered

1. <agreed requirement>
2. <agreed requirement>

Use the signals-solution-design workflow. Inspect the actual repository, cite every material current-state claim, distinguish observed evidence from inference and proposed design, and trace every requirement through architecture, components, data flow, tests, and implementation tasks.
```

## Fix a Bug

```text
Investigate and fix:

<bug description>

Identify the root cause before modifying code.

Search for related Signals processes and similar functionality.

Make the smallest correct fix.

Add or update regression tests.

Run the relevant tests and review the final diff.
```

## Integrate an External System

```text
Integrate this Signals application with <external system> to <business capability>.

Direction/trigger: <outbound, inbound, or bidirectional; synchronous, webhook, message, file, or scheduled>
Provider documentation/version: <reference>
Source of truth: <system>
Success and partial-success behavior: <requirements>
Authentication/secret source: <approved mechanism>
Reliability/idempotency requirements: <requirements>

Use the signals-external-integration workflow. Discover the repository's logical architecture before selecting paths, present the architecture plan before substantial implementation, isolate vendor details in a dedicated provider project, and add boundary-aligned tests.
```

## Implement from an Azure DevOps / GitHub Ticket

```text
Implement the following task exactly according to its acceptance criteria:

<task>

Follow AGENTS.md and the Signals development workflow.

Inspect existing project patterns before writing new functionality.

Reuse existing Signals processes and abstractions whenever appropriate.

Implement, test and self-review the complete change.
```

## Review Existing Code

```text
Review the current branch changes against:

- project AGENTS.md;
- Signals architecture;
- Signals canonical patterns;
- Signals anti-patterns;
- Signals definition of done.

Do not modify code initially.

Identify:
- functional issues;
- incorrect Signals usage;
- duplicated business logic;
- wrong layer placement;
- missed reuse opportunities;
- authorization/validation issues;
- missing tests;
- unnecessary abstractions.

Classify findings by severity.
```

## Add Tests

```text
Analyse the current implementation and add the missing automated tests.

Follow the Signals testing guidance.

Cover:
- successful behaviour;
- validation failures;
- authorization failures where applicable;
- important business-rule failures;
- regression cases;
- relevant boundary conditions.

Do not change production behaviour unless you identify a confirmed bug.
```
