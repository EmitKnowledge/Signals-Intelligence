# Signals Agent Knowledge

Developer guidance and procedural skills for using to build and review applications based on [Signals](https://github.com/EmitKnowledge/Signals).

This repository is a versioned knowledge package, not the Signals runtime and not an application template. It turns framework behavior, architectural constraints, approved implementation patterns, and production-derived lessons into a self-contained bundle that can be installed in a Signals application repository. Once installed, Codex uses the bundled `AGENTS.md` as its entry point and loads only the guidance relevant to the current task.

## What the package provides

- Framework guidance for Signals processes, composition, results, validation, authorization, data access, messaging, recurring work, distributed work, configuration, caching, dependency injection, and testing.
- Architecture rules for layer ownership, dependency direction, feature placement, startup, naming, reliability, compatibility, and test boundaries.
- A search-before-create workflow, source-precedence rules, an implementation decision tree, anti-patterns, and a concrete definition of done.
- Pattern cards and small, self-contained examples for common application shapes.
- Procedural skills for focused implementation, diagnosis, testing, and review tasks.
- A guarded bootstrap workflow based on a pinned revision of the official Signals Boilerplate.
- Build-time validation that checks package structure, internal links, skill dependencies, leaked workspace references, likely secrets, and isolated installability.

The generated package does **not** include the Signals framework source, application source snapshots, internal analysis, or evaluation material.

## Compatibility

The current knowledge release is `1.1.1` and represents this tested cohort:

| Component | Version |
|---|---|
| Signals Core | `4.0.0` |
| Signals Core Web | `4.0.1` |
| .NET target | `net10.0` |

Exact upstream revisions and the knowledge build date are recorded in [`src/knowledge/metadata/build-metadata.json`](src/knowledge/metadata/build-metadata.json) and [`src/knowledge/metadata/SOURCES.md`](src/knowledge/metadata/SOURCES.md). The package includes a compatibility gate for projects on a different Signals cohort; guidance written for 4.x should not be applied blindly to older versions.

## Skills

Codex selects skills from the task context; developers normally do not need to invoke them by name.

| Skill | Use it for |
|---|---|
| `signals-bootstrap-project` | Creating a new application from the pinned Signals Boilerplate and safely renaming, sanitizing, configuring, building, and reconciling it. |
| `signals-implement-feature` | End-to-end changes that cross Web, Core, contracts, adapters, hosts, and tests. |
| `signals-business-process` | Synchronous Core commands, queries, state transitions, orchestration, lifecycle stages, typed results, and composition. |
| `signals-api-process` | HTTP endpoints, transport DTOs, binding, trust-boundary sanitation, API-to-Core continuation, and response projection. |
| `signals-validation` | Transport validation, Core specifications, Domain invariants, guards, database constraints, and ordered business preconditions. |
| `signals-authorization` | Authentication, roles, ownership and participation rules, tenant scoping, permissions, tokens, and background revalidation. |
| `signals-data-access` | Core ports, repositories, SQL, filtering, paging, projections, transactions, provider adapters, and failure semantics. |
| `signals-external-integration` | Outbound providers, inbound webhooks, external APIs, SDKs, brokers, devices, credentials, reliability, and idempotency. |
| `signals-distributed-process` | Foreground/Map/Work flows, message topology, rehydration, retries, acknowledgement, dead letters, and duplicate or lost work. |
| `signals-recurring-process` | Scheduled jobs, polling, synchronization, checkpoints, overlap control, leases, time zones, and Worker lifecycle. |
| `signals-testing` | Domain, process, repository, integration, HTTP, Worker, startup, architecture, and isolation tests. |
| `signals-code-review` | Risk-ranked review of correctness, architecture, security, fault handling, reliability, compatibility, and test coverage. |

Each skill is maintained under [`src/knowledge/skills/`](src/knowledge/skills/) and is installed under `.agents/skills/` in a target repository. Skills link to the exact framework notes, architecture rules, pattern cards, examples, and completion checks they require.

## Install in a Signals repository

Build and validate the package first:

```bash
python3 scripts/build-dist.py
```

Then copy the **contents** of `dist/` into the root of the target application:

```bash
cp -R dist/. /path/to/MySignalsApplication/
```

This produces the following application-local layout:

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

Do not copy `dist/` as a nested directory. If the target already contains `AGENTS.md`, `README.md`, or other files with the same names, merge them deliberately instead of overwriting project-specific guidance. The deployed [`dist/README.md`](dist/README.md) contains the consumer-facing installation notes.

After installation, open the application root in Codex and describe the task and acceptance criteria. The root instructions require Codex to identify the Signals package cohort, search the application before creating abstractions, trace the affected process graph, load only relevant guidance, implement the smallest coherent change, test the changed boundaries, and self-review against the definition of done. Example task prompts are available in [`dist/PROMPT-EXAMPLES.md`](dist/PROMPT-EXAMPLES.md).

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
│   ├── upstream/           # Source material used to maintain the knowledge base
│   └── production/         # Internal evidence; never emitted into dist
├── scripts/                # Build and package-validation utilities
└── dist/                   # Generated, deployable package
```

`src/knowledge/` is the source of truth. Do not edit `dist/` by hand; the next build recreates it.

## Build and validation

Requirements:

- Python 3
- no third-party Python packages

Build the distribution and run all checks:

```bash
python3 scripts/build-dist.py
```

Validate an existing distribution without rebuilding it:

```bash
python3 scripts/validate-dist.py --root dist --self-containment
```

The build process:

1. verifies that release metadata and `VERSION` agree;
2. recreates `dist/` from approved source mappings;
3. rewrites source-tree links to their installed package locations;
4. pins external source links to the recorded upstream revisions;
5. copies skill resources and generates deployed version metadata;
6. validates required files, Markdown targets, local skill dependencies, forbidden internal paths, absolute filesystem paths, evaluation leakage, and likely hardcoded secrets;
7. copies the result to an isolated temporary directory and validates it again.

A successful command exits with status `0` and reports `Self-containment test: PASS`.

## Maintaining the knowledge package

1. Make changes under `src/knowledge/`.
2. Keep guidance narrowly scoped and link skills to existing shared documentation rather than duplicating it.
3. Add or update pattern cards when a rule needs a concrete implementation shape.
4. Update both `src/knowledge/package/VERSION` and `src/knowledge/metadata/build-metadata.json` for a release.
5. Update upstream revisions and the build date when the evidence base changes.
6. Run `python3 scripts/build-dist.py` and inspect the generated diff.

When adding a skill, include a non-empty `SKILL.md` with valid `name` and `description` frontmatter, add the skill to the validator's expected set, and ensure every referenced file is part of the deployed mapping. Keep candidate analysis, audits, benchmark answers, customer-specific code, credentials, and absolute workspace paths out of runtime content.

## Design boundaries

This project intentionally does not:

- replace Signals documentation or framework source;
- generate application code without first inspecting the target repository;
- treat historical production frequency as proof that a pattern is correct;
- hide version compatibility, delivery, idempotency, transaction, retry, lease, or compensation decisions behind generic advice;
- introduce a second mediator, validation framework, result hierarchy, repository framework, or architectural layer for concerns already owned by Signals and the approved application architecture.

The goal is reproducible engineering behavior: source-backed guidance, explicit compatibility limits, small context loads, safe defaults, boundary-aligned tests, and validation that the distributed package works without access to this workspace.
