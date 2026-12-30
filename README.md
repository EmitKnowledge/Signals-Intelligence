# Signals Intelligence for Agentic Development

Repository-grounded guidance, architecture rules, and reusable Codex skills for building and reviewing applications based on [Signals](https://github.com/EmitKnowledge/Signals).

This repository is a **versioned developer-knowledge package**. It is not the Signals runtime, an application template, or a replacement for the official framework documentation. Its deployable output is installed into a Signals application so Codex can reason about that application using the correct framework semantics, architectural boundaries, and proven implementation patterns.

## Why this project exists

General-purpose coding agents can produce plausible .NET code while still missing the rules that make a Signals application safe and maintainable: process lifecycle semantics, `Continue` fault propagation, trust boundaries, host discovery, delivery guarantees, transaction ownership, version compatibility, and layer-specific testing.

This project turns those concerns into an installable, self-contained knowledge layer. It helps Codex:

- inspect the current application before proposing new abstractions;
- choose the correct Signals process family and architectural layer;
- preserve public contracts and version compatibility;
- make authorization, validation, transactions, retries, idempotency, and recovery explicit;
- test each changed boundary at the appropriate level; and
- review the final change against a concrete definition of done.

The result is more reproducible engineering behavior: less guesswork, smaller context loads, safer defaults, and decisions backed by the repository and pinned framework evidence.

## What the package contains

- Signals framework guidance for business, API, distributed, and recurring processes.
- Architecture rules for ownership, dependencies, placement, startup, naming, reliability, compatibility, and testing.
- A search-before-create workflow, source-precedence rules, an implementation decision tree, anti-patterns, and a definition of done.
- Approved pattern cards and focused examples for common application shapes.
- Nineteen procedural Codex skills covering the development lifecycle and specialist concerns.
- A [frontend workflow](src/knowledge/docs/frontend/workflow.md) and [frontend guardrails](src/knowledge/docs/frontend/guardrails.md) for identifying route ownership, coordinating API changes and verifying user interactions.
- A guarded project-bootstrap workflow based on a pinned Signals Boilerplate revision.
- Build validation for structure, internal links, skill dependencies, leaked workspace paths, likely secrets, and isolated installability.

The generated package intentionally excludes Signals source code, application snapshots, internal analysis, and evaluation material.

## Compatibility

The current knowledge release represents this tested cohort:

| Component | Version |
|---|---|
| Knowledge package | `2.0.0` |
| Signals Core | `4.0.0` |
| Signals Core Web | `4.0.1` |
| .NET target | `net10.0` |

Exact upstream revisions and the knowledge build date are recorded in [`build-metadata.json`](src/knowledge/metadata/build-metadata.json) and [`SOURCES.md`](src/knowledge/metadata/SOURCES.md). Projects on another Signals cohort must pass the included compatibility gate before applying 4.x guidance.

## How it works

1. Build the deployable package from the authoritative content in `src/knowledge/`.
2. Copy the contents of `dist/` into a Signals application repository.
3. Open that application root in Codex and describe the desired outcome and acceptance criteria.
4. The installed `AGENTS.md` directs Codex to inspect the application, select only the relevant guidance and skills, and trace the affected process graph.
5. Codex implements the smallest coherent change, verifies the changed boundaries, and self-reviews the result.

Developers normally describe the task in plain language. Explicit skill names are useful when a specific workflow or stopping point matters.

## Skills

Invoke a skill by writing its exact name with a `$` prefix, for example:

```text
Use $signals-testing to add boundary-aligned tests for the CreateCustomer feature.
```

### Lifecycle skills

| Skill | Use it for |
|---|---|
| `$signals-bootstrap-project` | Create a new application from the pinned official Signals Boilerplate. |
| `$signals-project-onboarding` | Discover the applications, apply the relevant backend and frontend workflows and consolidate Project Intelligence under `.signals/project/`. |
| `$signals-backend-onboarding` | Trace hosts, processes and data ownership or refresh only `.signals/project/backend/`. |
| `$signals-frontend-onboarding` | Trace frontend routes, UI and API owners without writes, or refresh only frontend knowledge under `.signals/project/frontend/`. |
| `$signals-requirement-analysis-and-clarification` | Reconstruct current behavior, identify constraints and contradictions, and clarify a request before technical design. |
| `$signals-solution-design` | Turn agreed, numbered business requirements into an implementation-ready, repository-evidenced technical design. |
| `$signals-implement-feature` | Implement an end-to-end change across Web, Core, contracts, adapters, hosts, and tests. |
| `$signals-testing` | Design, add, run, diagnose, or review tests at the required Domain, process, adapter, HTTP, Worker, startup, and architecture boundaries. |
| `$signals-code-review` | Perform a risk-ranked review of correctness, architecture, security, reliability, compatibility, and coverage. |
| `$signals-frontend-code-review` | Review frontend behavior, accessibility and API compatibility. Separate actionable regressions from verification gaps. |
| `$signals-frontend-api-consumption` | Trace or change handwritten and generated API calls, request mapping, structured faults and recovery. |
| `$signals-frontend-solution-design` | Trace clarified requirements to frontend ownership, contracts, technical changes, tasks and verification. |
| `$signals-frontend-ui-design` | Propose accessible screens and interactions using existing components, themes and recovery patterns. |
| `$signals-frontend-implement-feature` | Implement scoped UI changes with existing owners, lifecycle safeguards and regression checks. |
| `$signals-frontend-verification` | Plan, run and diagnose frontend tests. Distinguish UI behavior, connected operations and published assets. |

### Specialist skills

| Skill | Use it for |
|---|---|
| `$signals-business-process` | Core commands, queries, state transitions, orchestration, typed results, and child-process composition. |
| `$signals-api-process` | HTTP endpoints, transport DTOs, binding, sanitation, trusted identity mapping, Core continuation, and response projection. |
| `$signals-validation` | Transport checks, Core specifications, Domain invariants, guards, database constraints, and rule ordering. |
| `$signals-authorization` | Authentication, roles, ownership, tenant scoping, permissions, tokens, and background revalidation. |
| `$signals-data-access` | Core ports, repositories, Dapper SQL, filtering, paging, projections, transactions, and outward adapters. |
| `$signals-external-integration` | External APIs, SaaS providers, SDKs, brokers, devices, webhooks, credentials, reliability, and idempotency. |
| `$signals-distributed-process` | Foreground/Map/Work flows, message topology, rehydration, acknowledgement, retry, dead-letter, and duplicate/lost-work behavior. |
| `$signals-recurring-process` | Scheduled jobs, polling, synchronization, checkpoints, overlap control, leases, time zones, and Worker lifecycle. |

Each skill lives under [`src/knowledge/skills/`](src/knowledge/skills/) and links to the exact framework notes, architecture rules, patterns, examples, and completion checks it needs.

## Skill chaining

Skills are composable. Start at the requested stage and select specialists for the affected boundaries. Onboarding and clarification are conditional.

```mermaid
flowchart LR
    A["Onboard when requested"] -.-> B["Clarify when needed"]
    B --> C["Create solution design"]
    C --> D["Implement feature"]
    D --> E["Test changed boundaries"]
    E --> F["Review final change"]

    S["Frontend and server specialists"] -.-> C
    S -.-> D
    S -.-> E
    S -.-> F
```

- **Frontend only.** Use `$signals-frontend-solution-design` for a focused technical plan, `$signals-frontend-implement-feature` for implementation, `$signals-frontend-verification` for tests and `$signals-frontend-code-review` for review.
- **Backend only.** Use `$signals-solution-design`, `$signals-implement-feature` or the appropriate narrower specialist, `$signals-testing` and `$signals-code-review` for the requested stages.
- **Combined.** The general skills coordinate frontend and server specialists under one design, shared contract, validation plan and consolidated review. See the [workflow matrix](SIGNALS-SKILLS-USAGE.md#workflow-selection).

Common variations:

- **New application:** `$signals-bootstrap-project` → feature-specific skills → `$signals-testing` → `$signals-code-review`.
- **External integration:** requirement analysis → solution design + `$signals-external-integration` → implementation + `$signals-external-integration` → testing → review.
- **Background messaging:** `$signals-implement-feature` + `$signals-distributed-process` + `$signals-authorization` → `$signals-testing` → `$signals-code-review`.
- **Scheduled synchronization:** `$signals-recurring-process` + `$signals-external-integration` + `$signals-data-access` → `$signals-testing` → `$signals-code-review`.
- **Focused endpoint change:** `$signals-api-process` + relevant business, validation, and authorization skills → `$signals-testing`.

Chaining does not silently broaden authorization. Requirement analysis does not authorize design, design does not authorize implementation, and review does not authorize fixes unless the prompt explicitly says so.

## Usage examples

### Clarify a loosely defined request

```text
Use $signals-requirement-analysis-and-clarification to investigate this request before design:

Allow an account owner to cancel a pending invoice while keeping the existing API compatible.

Inspect the repository first. Reconstruct the invoice lifecycle, callers, authorization,
validation, persistence, payment flow, public contracts, and tests. Identify contradictions,
ask only questions that require human judgment, and do not implement or design the change.
```

### Design and implement an approved feature

First create the design:

```text
Use $signals-solution-design to create an implementation-ready design.

Ticket: BILL-142 — Cancel a pending invoice

Business requirements covered:
1. An account owner can cancel an invoice in Pending state.
2. A cancelled invoice cannot be submitted for payment.
3. Existing API contracts remain backward compatible.
4. Successful and rejected cancellation attempts are auditable.

Inspect the repository, cite current-state evidence, trace every requirement to components,
tests, and implementation tasks, and do not modify application code.
```

After the design is approved:

```text
Use $signals-implement-feature, $signals-business-process, $signals-authorization,
$signals-validation, and $signals-testing to implement the approved BILL-142 design.

Preserve the existing route and response contract. Add the required Domain, process,
repository, Web, startup, and architecture tests. Run focused verification and report
changed boundaries, command results, and unresolved decisions.
```

### Add an external webhook

```text
Use $signals-external-integration and $signals-implement-feature to add Stripe payment webhooks.

Direction: inbound webhook
Source of truth: Stripe owns payment events; Signals owns invoice state
Authentication: verify signatures using a deployment-supplied secret
Reliability: define duplicate-event, acknowledgement, retry, and ambiguous-failure behavior
Compatibility: preserve the existing invoice API and process identities

Inspect the repository first. Keep provider models outside Core, use a provider-neutral Core
contract, add host wiring and telemetry, and verify the boundary with local-stub tests.
```

### Review a branch

```text
Use $signals-code-review to review all current changes against the main branch.

Intent: implement authorized invoice cancellation without breaking existing API contracts.
Check architecture, security, validation, child-fault propagation, data access, transactions,
host discovery, compatibility, and test coverage. Do not modify files. Report only actionable,
risk-ranked findings with exact evidence and the smallest safe correction.
```

More copy-ready prompts are available in [`SIGNALS-SKILLS-USAGE.md`](SIGNALS-SKILLS-USAGE.md) and [`dist/PROMPT-EXAMPLES.md`](dist/PROMPT-EXAMPLES.md).

## Install in a Signals repository

Build and validate the package:

```bash
python3 scripts/build-dist.py
```

Copy the **contents** of `dist/` into the target application root:

```bash
cp -R dist/. /path/to/MySignalsApplication/
```

The target repository will contain:

```text
MySignalsApplication/
├── AGENTS.md
├── .agents/
│   └── skills/
├── .signals/
│   ├── docs/
│   ├── examples/
│   ├── templates/
│   └── metadata/
├── PROMPT-EXAMPLES.md
├── MANIFEST.md
├── VERSION
└── application source...
```

Do not copy `dist/` as a nested directory. If the target already has `AGENTS.md`, `README.md`, or another file with the same name, merge deliberately so project-specific instructions remain intact.

## Repository layout

```text
.
├── src/
│   ├── knowledge/          # Authoritative package sources
│   │   ├── AGENTS.md       # Source form of the Codex entry point
│   │   ├── agent/          # Workflow, precedence, anti-patterns, completion checks
│   │   ├── docs/           # Framework and architecture guidance
│   │   ├── patterns/       # Classified implementation pattern cards
│   │   ├── examples/       # Self-contained teaching examples
│   │   ├── skills/         # Procedural Codex skills and supporting resources
│   │   ├── templates/      # Project and nested AGENTS.md templates
│   │   ├── metadata/       # Version and upstream provenance
│   │   └── package/        # Files emitted at the package root
│   ├── upstream/           # Source material used to maintain the knowledge base([Signals](https://github.com/EmitKnowledge/Signals), [Signals Boilerplate](https://github.com/EmitKnowledge/Signals-Boilerplate), [Signals Wiki](https://github.com/EmitKnowledge/Signals/wiki)
│   └── production/         # Training on exisiting projects, structured: Project-A, Project-B, Project-C...Project-Z
├── scripts/                # Build and validation utilities
└── dist/                   # Generated, deployable package
```

`src/knowledge/` is the source of truth. Do not edit `dist/` manually; the next build recreates it.

## Build and validation

Requirements: Python 3, with no third-party packages.

Build the distribution and run all checks:

```bash
python3 scripts/build-dist.py
```

Validate the existing distribution without rebuilding it:

```bash
python3 scripts/validate-dist.py --root dist --self-containment
```

The build verifies release metadata, regenerates `dist/`, rewrites source links for the installed layout, pins upstream references, copies skill resources, validates the package, and tests an isolated installation. A successful build exits with status `0` and reports `Self-containment test: PASS`.

## Maintaining the package

1. Make changes under `src/knowledge/`.
2. Reuse shared guidance from skills instead of duplicating it.
3. Add or update a pattern card when a rule needs a concrete implementation shape.
4. Update both `src/knowledge/package/VERSION` and `src/knowledge/metadata/build-metadata.json` for a release.
5. Update upstream revisions and the build date when the evidence base changes.
6. Run `python3 scripts/build-dist.py` and inspect the generated output.

When adding a skill, include a non-empty `SKILL.md` with valid `name` and `description` frontmatter, add it to the validator's expected set, and ensure every referenced file is part of the deployed mapping. Keep candidate analysis, audits, customer-specific code, credentials, and absolute workspace paths out of runtime content.

## Design boundaries

This project intentionally does not:

- replace Signals documentation or framework source;
- generate application code before inspecting the target repository;
- treat frequently observed production code as proof that a pattern is correct;
- hide compatibility, delivery, idempotency, transaction, retry, lease, or compensation decisions behind generic advice; or
- introduce a second mediator, validation framework, result hierarchy, repository framework, or architectural layer for concerns already owned by Signals and the approved application architecture.
