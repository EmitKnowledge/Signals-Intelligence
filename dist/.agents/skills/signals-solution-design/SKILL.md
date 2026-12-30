---
name: signals-solution-design
description: Create or update an implementation-ready, evidence-backed technical Solution Design for an existing EMIT Signals application from an already clarified ticket and agreed business requirements. Use when asked to propose implementation, prepare a technical design or implementation plan, analyze the current solution for a user story, bug, or investigation, or revise a Signals design after requirements change. Inspect the actual repository, cite every material current-state claim, and produce design and executable tasks only; never implement the feature or perform business-requirements discovery.
---

# Signals solution design

## Purpose

Turn agreed business requirements into a repository-grounded technical design that another developer or coding agent can implement. Preserve the supplied scope, distinguish observed evidence from inference and proposed design, and do not modify application source, tests, configuration, schemas, or behavior.

## Require the design input

Require both ticket details and a numbered `Business requirements covered` list. Accept them from the current request or conversation without asking again. Preserve their wording and internally label the requirements `BR-1`, `BR-2`, and so on.

If only part is missing, request only that part. If the complete input is missing, return:

```markdown
Please provide the ticket using the following format:

## Ticket details

- **Ticket ID**:
- **Ticket Title**:
- **Ticket Type**:
- **Description**:

[Paste the full description]

---

## Business requirements covered

1.
2.
3.
```

Do not start solution-design analysis until the required input is available. Do not discover, add, remove, merge, or silently reinterpret business requirements. Mark repository-exposed gaps as `OPEN QUESTION:`, `ASSUMPTION:`, or `INFERENCE:` instead.

## Establish the evidence boundary

1. Locate the application and repository roots from actual solution, project, source, test, deployment, Git, and instruction boundaries.
2. Read every applicable `AGENTS.md`, `instructions.md`, package manifest, architecture rule, coding standard, and project-specific knowledge file before analyzing implementation.
3. Identify the installed Signals knowledge version and target application Signals version. Apply the [version compatibility gate](../../../.signals/docs/architecture/signals-version-compatibility.md) and [source precedence](../../../.signals/docs/agent/source-precedence.md).
4. Read existing **.signals/project/** intelligence and human overrides when present, but verify material task-specific claims against the current repository. Treat stale or conflicting intelligence as a discrepancy, not proof.
5. Keep analysis read-only. Do not invoke implementation, formatting, generation, migration, or package commands that can change the application. Repository search and other non-mutating inspection are allowed.

If the repository or relevant source is unavailable, stop and explain that evidence-based design cannot begin. Never design only from the ticket.

## Consult existing Signals guidance

Read [`AGENTS.md`](../../../AGENTS.md), the [decision tree](../../../.signals/docs/agent/decision-tree.md), [search-before-create](../../../.signals/docs/agent/search-before-create.md), and only the architecture pages, pattern cards, examples, and specialist skill instructions relevant to the affected flow.

Use the existing skills as focused architecture references:

- `signals-project-onboarding` for existing Project Intelligence conventions; do not run onboarding or write **.signals/project/** unless separately requested.
- `signals-business-process`, `signals-api-process`, `signals-distributed-process`, and `signals-recurring-process` for process-family decisions.
- `signals-data-access`, `signals-external-integration`, `signals-validation`, and `signals-authorization` for their boundaries.
- [Frontend solution design](../signals-frontend-solution-design/SKILL.md) for affected UI, state and client boundaries. Incorporate its decisions into this design under the same BR identifiers. Keep one input check, flow, task list and validation plan.
- `signals-testing` for the validation strategy.
- `signals-implement-feature` only as the downstream implementation handoff boundary; do not execute its implementation steps.
- `signals-code-review` as a final design-quality lens.

Do not duplicate those skills' detailed implementation guidance in the design. Link the proposal to the applicable construct, rule, or pattern and explain the repository-specific delta.

In design mode, reading a specialist `SKILL.md` does not require executing its implementation workflow or recursively loading every document it links. Load only the specific linked page, pattern, or example needed to decide an affected boundary; skip specialist guidance for unaffected boundaries.

## Inspect and trace the current solution

Search semantically with `rg`/`rg --files`, not only with ticket terminology. Search business verbs, domain synonyms, routes, process identities, DTOs, entities, tables, migrations, repositories, contracts, integrations, configuration keys, UI or bot text, resources, prompts, and tests.

Trace every relevant flow end to end:

```text
entry point
    -> API / UI / bot / scheduler / message trigger
    -> Signals process graph
    -> entities and business rules
    -> contracts and repositories / integrations
    -> persistence or external effects
    -> host registration and configuration
    -> error and compatibility behavior
    -> tests
```

Determine where the flow starts, which process owns it, which child processes it composes, what it reads and writes, how validation and authorization work, how failures propagate, and how configuration, transactions, concurrency, retries, or background delivery affect it.

Actively search for reusable behavior before proposing a new process, abstraction, repository, entity, project, or infrastructure component. Use the smallest coherent architectural delta that satisfies the supplied requirements.

## Record evidence precisely

Support every material claim about the existing solution with repository evidence. Prefer evidence in this order: implementation code, schema or migrations, automated tests, project architecture instructions, project documentation, comments, then naming or convention inference.

Use repository-relative citations:

```text
[Evidence: path/to/File.cs:L42-L78]
[Evidence: path/to/File.cs:L42-L78 — ClassName.MethodName]
[Evidence:
- path/to/Process.cs:L20-L86
- path/to/Repository.cs:L110-L145
]
```

Obtain real line numbers with line-aware tools such as `rg -n` or `nl -ba`. If stable line numbers cannot be obtained, cite the repository-relative file and symbol. Never fabricate a path, line number, symbol, relationship, or current behavior.

Cite the factual claim or paragraph the evidence supports; do not cite a merely related file or overload every sentence. If evidence is absent, write `Evidence not found in the inspected repository.` and classify the conclusion as an assumption, inference, open question, or proposal.

When documentation conflicts with code, cite both, state the discrepancy, and apply source precedence explicitly. A repository-wide absence claim must list the scopes or searches inspected and be labelled `INFERENCE:`.

Keep these categories distinct:

- **Observed current state**: evidence-backed repository fact.
- **Inference**: reasoned conclusion from identified evidence or searches.
- **Proposed design**: target state that does not yet exist.

## Design the architectural delta

Reason in this order:

```text
Observed current state
        -> agreed BR
        -> required technical delta
        -> proposed target state
```

Classify every significant affected artifact as `[CREATE]`, `[CHANGE]`, `[DELETE]`, `[MERGE]`, `[SPLIT]`, `[RENAME]`, or `[REUSE]`. Mark new artifacts `[CREATE - proposed]`. Cite evidence proving every non-create artifact exists and supports the proposed classification.

For every relevant Signals process, specify its name, classification, repository-relative path or justified path uncertainty, current responsibility, target responsibility, inputs, outputs, caller, child processes, dependencies, validation, authorization, persistence, integration and error behavior, plus transaction, concurrency, retry, idempotency, or compatibility implications where relevant. Treat processes as primary design units.

Cover only applicable categories, but inspect each before omitting it:

- entities, enums, value objects, ownership, lifecycle, relationships, and archive/delete behavior;
- database tables, columns, keys, indexes, constraints, defaults, nullability, migrations, existing-data handling, and mapper changes;
- repository contracts and implementations, queries, filters, paging, mapping, and transaction behavior;
- API processes or endpoints, DTOs, methods, auth, validation, errors, idempotency, paging, and compatibility;
- frontend views/components and bot dialogs, controls, visibility, API calls, state restoration, validation, and errors;
- integration contracts and implementations, endpoints, models, auth, configuration, normalization, retries, and timeouts;
- configuration definitions and consumers without exposing secret values;
- resources, Razor templates, prompts, file handling, scheduled work, background workers, logging, and host discovery;
- tests at each changed boundary.

Propose an exact new path only when repository conventions support it with evidence. Otherwise describe the intended owner and say that the exact path cannot be established confidently.

## Preserve traceability

Trace every requirement through:

```text
BR -> architecture decision -> affected components -> data flow -> test scenario -> implementation task
```

Reference `BR-n` in architecture decisions, component changes, validation scenarios, and tasks. Include a compact traceability table in the architecture overview when it makes missing coverage easier to detect.

Every significant create/change/delete/merge/split/rename must map to an executable development task. Every BR must map to at least one validation scenario and task. Do not hide a missing technical decision by changing the BR.

## Define target flow and validation

Provide one end-to-end target-state data flow in a fenced `text` block. Make proposed components visibly proposed and follow the flow with supporting current-state or reuse citations where applicable.

Describe concrete tests for success, validation and authorization faults, short-circuit/no-side-effect behavior, persistence and migration, repository/provider contracts, API or UI/bot behavior, concurrency/retry/idempotency where relevant, backward compatibility, and regression. Cite any existing test framework, fixture, convention, or analogous test referenced.

Analyze compatibility for existing records, configuration, executions, routes, process or message identities, scheduled jobs, integrations, and historical data. Mark all migration and compatibility behavior as proposed.

## Produce the Solution Design

Read and use [the solution-design template](references/solution-design-template.md). Preserve the supplied ticket description and business requirements verbatim. Include only relevant affected-area subsections, but do not omit a materially affected boundary.

Return the Solution Design, not an implementation or a requirements-analysis report. Do not edit application files.

## Apply the quality gates

Before finalizing, verify:

- every material current-state claim has supporting evidence nearby;
- every `[CHANGE]`, `[DELETE]`, `[MERGE]`, `[SPLIT]`, `[RENAME]`, and `[REUSE]` item has evidence;
- every `[CREATE]` item is explicitly proposed;
- citations exist, use real paths and line numbers or symbols, and support the preceding claim;
- observed facts, inferences, assumptions, open questions, and proposals remain distinct;
- implementation/documentation conflicts are disclosed;
- each BR reaches architecture, components, flow, tests, and tasks;
- every significant architectural delta has a task;
- processes are first-class and all affected boundaries were inspected;
- existing data and public compatibility surfaces are addressed;
- the design introduces no unnecessary abstraction;
- `Evidence summary` contains the primary sources and supplements rather than replaces inline citations;
- another developer can implement and independently verify the proposal from the design.

If a check fails, inspect further or expose the exact uncertainty. Do not fill evidence gaps with plausible prose.
