---
name: signals-project-onboarding
description: Onboard an existing Signals project by discovering its applications, applying the relevant backend and frontend onboarding workflows and consolidating Project Intelligence under .signals/project. Use for whole-project onboarding or refresh across one or more repositories. Route a backend-only or frontend-only request directly to the corresponding specialist.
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

## Select scope before initialization

Apply [working-tree evidence and refresh](references/evidence-freshness.md) before drawing conclusions. Pass each repository's revision and relevant pending changes to the specialists. Keep deployment evidence separate from source state.

- For an explicitly backend-only or frontend-only request, follow [backend onboarding](../signals-backend-onboarding/SKILL.md) or [frontend onboarding](../signals-frontend-onboarding/SKILL.md) directly and stop this workflow. This applies even when the user names the project skill.
- For a no-write request, inspect only. Use the discovery and evidence steps below without snapshots, initialization, saved notes or status changes. Return findings in chat.
- For general project onboarding, complete the shared phases once and apply each relevant specialist during discovery. Read and follow its instructions in this run. The user need not invoke a second skill.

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

5. If a full snapshot is impractical, capture each worktree's baseline status and hashes of dirty files before writing. Separately capture all overrides and the certification record, including untracked files. Verify these against the same baseline after writing. Report this as limited coverage. If protected records cannot be verified, keep inspection read-only and report the blocker.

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

Classify each application independently. Use entry points, host registrations, build and deployment evidence. A package dependency, a sample directory or a reference to a remote API alone cannot establish a local application.

| Active implementation found | Workflow to apply |
|---|---|
| API, service, worker, scheduled job or server-side business logic | [Backend onboarding](../signals-backend-onboarding/SKILL.md) for the relevant hosts and processes |
| Server-rendered UI, client application, independent pages or embedded widgets | [Frontend onboarding](../signals-frontend-onboarding/SKILL.md) for each relevant surface |
| Both, including a single host with business logic and rendered UI | Apply both workflows and reconcile their shared contracts |
| Neither, such as a library-only repository | Continue shared discovery. Explain exclusions and record uncertain ownership for review. |

Use each selected specialist in **project mode**. Pass the verified roots, application list, scope, existing evidence and overrides. Collect its evidence and proposed notes in memory. Do not re-enter the parent or repeat initialization, snapshots, history discovery or final reporting. The parent writes the applicable specialist notes under its guard and checks their diffs. Skip absent specialists without creating empty folders. For missing evidence distinguish unknown from absent. Preserve out-of-scope notes and flag stale ones for review.

Update the five `architecture/` documents defined in the contract using the combined evidence. For full-stack flows, connect the frontend action and serialized request to the server operation, access checks, outcomes and visible response. Record discrepancies rather than inventing missing implementation details. In the project index, identify each repository's inspected revision and which capabilities depend on local changes. Reconcile stale specialist conclusions against both sources.

### 3. Understand the domain

Reuse specialist traces to summarize domain behavior across applications. Inspect additional models, contracts, tests and documentation only where needed to resolve gaps. Distinguish UI constraints from verified server rules and mark unavailable external implementations.

Capture important terminology, entities and relationships, workflows, state transitions, validation, permissions, business rules, invariants, exceptions, and integration-specific behavior. Document reasoning knowledge, not a class-by-class catalog. Support material claims with evidence and confidence; never invent a rule because it seems logical.

Update the five `domain/` documents.

### 4. Analyze engineering

Compare conventions, dependencies, configuration, error handling and verification across the discovered modules. Reuse specialist evidence for stack-specific decisions. Retain examples from materially different modules and document shared rules once.

For a difference from current Signals guidance, record **Existing Project Convention**, **Signals Standard**, and **Project Rule**. Preserve the existing architecture unless a separate explicit migration task says otherwise.

Update the four `engineering/` documents.

### 5. Analyze history

Use locally available user stories, bugs, tasks, pull requests, Git history, ADRs, release notes, requirements, and migration notes. Use external issue or pull-request systems only when already available and in scope. Their absence does not block basic onboarding.

Extract durable decisions, unusual behavior, edge cases, restrictions, recurring problems, migrations, superseded behavior, and legacy compatibility. Do not copy ticket archives. Treat history as evidence rather than truth, and verify important conclusions against current code and tests when possible.

Update `requirements/` and `history/`. Mark historical coverage `COMPLETE`, `PARTIAL`, or `NOT_AVAILABLE` honestly.

### 6. Consolidate

Update `PROJECT.md` as the concise entry point for future agents. Cover purpose, technology, structure, architecture, domain, workflows, persistence, integrations, testing, project conventions, Signals differences, legacy considerations, overrides, conflicts, and onboarding status. Link to detailed files rather than duplicating them.

Link the applicable specialist overviews from `PROJECT.md`. Record selection, exclusions, coverage and pending checks in `onboarding/STATUS.md`. Keep project summaries concise and point to the owning notes for details.

Update `PROJECT.yaml` with reliable facts only. Leave an unknown description blank instead of inventing one.

### 7. Validate and detect conflicts

Validate that major applications, responsibilities, dependencies, integrations, domain concepts, workflows, rules, representative engineering patterns, and tests have been inspected. Check every important conclusion for evidence and every evidence path for existence.

Expose contradictions between code, tests, documentation, requirements, decisions, history, and overrides in `onboarding/CONFLICTS.md`. Use the contract's precedence to decide operational guidance, but never use precedence to hide a meaningful contradiction.

### 8. Report

Update `onboarding/STATUS.md` and set the overall status to one of `IN_PROGRESS`, `BLOCKED`, `REVIEW_REQUIRED`, or `READY_FOR_CERTIFICATION`. Successful discovery normally ends at `READY_FOR_CERTIFICATION`; never mark the project certified. Keep `onboarding/CERTIFICATION.md` as a human/separate-skill record and do not claim certification.

Keep the project in progress until every applicable specialist has returned its evidence and the read-only boundary below has been verified. Only then finalize readiness in both status files. For a ready project use these values in `PROJECT.yaml`:

```yaml
onboarding:
  status: "ready_for_certification"

intelligence:
  generated: true
  reviewed: false
  certified: false
```

Use `REVIEW_REQUIRED` for material conflicts or unknowns requiring judgment and `BLOCKED` when missing access, a required workflow failure or an unsafe boundary prevents completion. Do not claim readiness if an applicable specialist was skipped, blocked or requires review.

## Verify the read-only boundary

Before finalizing readiness, inspect the diff inside the project notes directory, including untracked files. The project guard checks existing overrides and certification as well as application files. It accepts missing protected placeholders created with the initializer's exact content. Inspect all other note changes manually. A legacy snapshot cannot verify protected records by itself. Run the guard against the original snapshot:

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

If the documented large-project fallback was necessary, compare each worktree with its baseline instead and report the limitations. After writing final status, repeat the boundary check before reporting success. Delete the temporary snapshot after successful verification.

## Final response

Return only a concise summary; do not dump the generated intelligence:

```text
Project onboarding completed.

Project: <name>
Status: READY_FOR_CERTIFICATION
Discovered: <applications/projects>, <test projects>, <domain areas>, <integrations>
Onboarding coverage: Backend <result or reason skipped> | Frontend <result or reason skipped>
Project Intelligence: .signals/project/
Human review: None | <count and pointer>
Conflicts: None | <count and pointer>
Historical knowledge: Complete | Partial | Unavailable
Next step: Review onboarding/CONFLICTS.md and run project certification.
```

If incomplete, replace the success wording and next step with the precise blocker or review action. Mention the read-only guard result.
