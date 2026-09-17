---
name: signals-project-onboarding
description: Inspect an existing EMIT Signals application without changing application code, then create or refresh persistent, evidence-backed Project Intelligence under .signals/project. Use when onboarding, documenting, re-onboarding, or refreshing knowledge for an established Signals solution, repository, or multi-repository application; do not use to scaffold a new project, redesign architecture, implement features, fix bugs, or certify the generated intelligence.
---

# Onboard an existing Signals project

## Purpose

Discover how the installed application actually works and persist the durable findings as Project Intelligence. Execute the complete workflow automatically; do not require the developer to invoke phases separately.

Operate with this context model:

```text
GLOBAL SIGNALS INTELLIGENCE
        +
PROJECT INTELLIGENCE
        +
CURRENT TASK CONTEXT
```

- Global Signals Intelligence is the installed architecture, coding, testing, integration, and skill guidance.
- Project Intelligence is evidence-backed knowledge of this existing application.
- Current Task Context is a user story, bug, task, or requirement.

Create or refresh only **Project Intelligence**. Do not reinterpret a current task as permission to implement it, and do not rewrite the application to match current Signals standards.

## Non-negotiable safety boundary

Treat the application as read-only evidence. Write only beneath the verified Signals runtime root's **.signals/project/** directory. Do not modify source, tests, solutions, projects, dependencies, configuration, schemas, migrations, build outputs, package files, root instructions, or application behavior. Do not run restore, build, tests, formatters, generators, migrations, package managers, or other commands that can write outside **.signals/project/**.

Never persist secrets, credential values, private keys, tokens, credential-bearing connection strings, or unnecessary personal data. Describe the mechanism, such as OAuth2 client credentials, without copying values.

Files under **.signals/project/overrides/** are human-authored and authoritative. Create a missing override placeholder only during initialization; never subsequently edit, replace, normalize, or delete an override file. When an override conflicts with inferred knowledge, preserve both sides in the conflict record and apply the override.

Describe reality. Record differences from current Signals guidance; do not migrate them. For example, if integrations live in `Infrastructure/ExternalServices`, record that location, the current standard, and the project rule to preserve the existing layout unless an explicit migration task authorizes a move.

## Establish roots and the guard

1. Locate the Signals runtime root by finding the installed `AGENTS.md`, the signals-project-onboarding skill beneath **.agents/skills/**, and the **.signals/** directory together. Do not assume the current directory or a directory named `dist` is the runtime root.
2. Determine the application root from actual repository, solution, project, package, source, test, deployment, and instruction boundaries. It commonly equals the Signals runtime root, but may be its parent or a multi-repository root. Verify it from evidence.
3. Read every applicable `AGENTS.md`, `MANIFEST.md`, installed Signals instruction, existing **.signals/project/** file, and human override before generating conclusions.
4. Before the first write, create a temporary application-tree snapshot outside the application with [`application_tree_guard.py`](scripts/application_tree_guard.py):

```bash
python3 <signals-root>/.agents/skills/signals-project-onboarding/scripts/application_tree_guard.py \
  snapshot --project-root <application-root> --signals-root <signals-root> \
  --output <temporary-path-outside-application>
```

5. If the project is too large for a full hash snapshot, record that limitation in `onboarding/STATUS.md` and capture each Git worktree's exact status plus hashes of already-dirty files. Never weaken the guard silently.

If the application root cannot be established safely, create no Project Intelligence, report the ambiguity, and stop. If optional history is unavailable, continue.

## Initialize or refresh

Read [the Project Intelligence contract](references/project-intelligence-contract.md) completely before writing.

Initialize missing files with the bundled script after root verification:

```bash
python3 <signals-root>/.agents/skills/signals-project-onboarding/scripts/initialize_project_intelligence.py \
  --signals-root <signals-root> --project-root <application-root>
```

The script creates only missing directories and files. It never overwrites existing intelligence or overrides. If Project Intelligence already exists, enter **REFRESH** mode:

1. read current generated intelligence and every override;
2. inspect the current application and identify material changes;
3. update only affected generated sections;
4. preserve still-valid wording, ordering, and evidence;
5. remove unsupported generated conclusions or mark them obsolete when historical relevance remains;
6. reapply overrides, then refresh conflicts and status.

Avoid timestamps, equivalent rewrites, arbitrary reordering, and formatting churn. Two runs against an unchanged project should create little or no meaningful diff.

## Execute all onboarding phases

### 1. Initialize

- Establish the roots, instructions, guard snapshot, existing intelligence, and overrides.
- Create the missing structure without deleting existing knowledge.
- Set onboarding to `in_progress` while analysis is incomplete.

### 2. Discover

Recursively inventory the real application. Detect Git worktrees, solutions, projects, modules, packages, libraries, executable hosts, APIs, frontends, mobile or desktop apps, consoles, workers, scheduled jobs, database projects, migrations, persistence, contracts, processes, integrations, authentication, authorization, configuration, containers, deployment, CI/CD, and tests where present.

Do not infer responsibilities from folder names alone. Inspect representative entry points, references/imports, registrations, call paths, configuration schemas, and tests. Map repositories and solution boundaries explicitly when more than one exists.

Update the five `architecture/` documents defined in the contract.

### 3. Understand the domain

Inspect representative entities, domain models, DTOs, contracts, database definitions, migrations, enums, handlers/processes, services, APIs, validators, tests, integrations, and documentation.

Capture important terminology, entities and relationships, workflows, state transitions, validation, permissions, business rules, invariants, exceptions, and integration-specific behavior. Document reasoning knowledge, not a class-by-class catalog. Support material claims with evidence and confidence; never invent a rule because it seems logical.

Update the five `domain/` documents.

### 4. Analyze engineering

Inspect representative code across each materially different module. Determine naming, namespaces, layout, dependency injection, validation, errors, logging, persistence, repositories, mapping, serialization, APIs, process composition, integrations, async behavior, configuration, test naming, fixtures, and mocking.

For a difference from current Signals guidance, record **Existing Project Convention**, **Signals Standard**, and **Project Rule**. Preserve the existing architecture unless a separate explicit migration task says otherwise.

Update the four `engineering/` documents.

### 5. Analyze history

Use locally available user stories, bugs, tasks, pull requests, Git history, ADRs, release notes, requirements, and migration notes. Use external issue or pull-request systems only when already available and in scope. Their absence does not block basic onboarding.

Extract durable decisions, unusual behavior, edge cases, restrictions, recurring problems, migrations, superseded behavior, and legacy compatibility. Do not copy ticket archives. Treat history as evidence rather than truth, and verify important conclusions against current code and tests when possible.

Update `requirements/` and `history/`. Mark historical coverage `COMPLETE`, `PARTIAL`, or `NOT_AVAILABLE` honestly.

### 6. Consolidate

Update `PROJECT.md` as the concise entry point for future agents. Cover purpose, technology, structure, architecture, domain, workflows, persistence, integrations, testing, project conventions, Signals differences, legacy considerations, overrides, conflicts, and onboarding status. Link to detailed files rather than duplicating them.

Update `PROJECT.yaml` with reliable facts only. Leave an unknown description blank instead of inventing one.

### 7. Validate and detect conflicts

Validate that major applications, responsibilities, dependencies, integrations, domain concepts, workflows, rules, representative engineering patterns, and tests have been inspected. Check every important conclusion for evidence and every evidence path for existence.

Expose contradictions between code, tests, documentation, requirements, decisions, history, and overrides in `onboarding/CONFLICTS.md`. Use the contract's precedence to decide operational guidance, but never use precedence to hide a meaningful contradiction.

### 8. Report

Update `onboarding/STATUS.md` and set the overall status to one of `IN_PROGRESS`, `BLOCKED`, `REVIEW_REQUIRED`, or `READY_FOR_CERTIFICATION`. Successful discovery normally ends at `READY_FOR_CERTIFICATION`; never mark the project certified. Keep `onboarding/CERTIFICATION.md` as a human/separate-skill record and do not claim certification.

Set `PROJECT.yaml` to generated and ready for certification only after all required validation passes:

```yaml
onboarding:
  status: "ready_for_certification"

intelligence:
  generated: true
  reviewed: false
  certified: false
```

Use `REVIEW_REQUIRED` for material conflicts or unknowns requiring judgment and `BLOCKED` only when missing access or root ambiguity prevents safe completion.

## Verify the read-only boundary

Run the guard before the final response:

```bash
python3 <signals-root>/.agents/skills/signals-project-onboarding/scripts/application_tree_guard.py \
  verify --snapshot <temporary-snapshot>
```

Also inspect every Git worktree status. Pre-existing changes must remain unchanged; only **.signals/project/** may differ because of onboarding. If the guard reports another change:

1. stop and identify whether onboarding caused it;
2. revert only onboarding-created changes when the exact prior content is known and restoration is safe;
3. never discard a pre-existing user change;
4. rerun verification;
5. report any unresolved violation and do not claim readiness.

Delete the temporary snapshot after successful verification.

## Final response

Return only a concise summary; do not dump the generated intelligence:

```text
Project onboarding completed.

Project: <name>
Status: READY_FOR_CERTIFICATION
Discovered: <applications/projects>, <test projects>, <domain areas>, <integrations>
Project Intelligence: .signals/project/
Human review: None | <count and pointer>
Conflicts: None | <count and pointer>
Historical knowledge: Complete | Partial | Unavailable
Next step: Review onboarding/CONFLICTS.md and run project certification.
```

If incomplete, replace the success wording and next step with the precise blocker or review action. Mention the read-only guard result.
