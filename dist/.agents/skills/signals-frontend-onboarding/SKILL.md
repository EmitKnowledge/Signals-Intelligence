---
name: signals-frontend-onboarding
description: Map an existing application's frontend routes, rendering, state, build and API ownership. Use when onboarding or refreshing frontend knowledge, investigating which host serves a URL, or identifying independently deployed frontend modules. Keep inspection temporary unless frontend onboarding or a persistent refresh is requested. Excludes scaffolding, migration execution and application fixes.
---

# Onboard an existing frontend

## Purpose

Enable another developer to start at a URL or user action, find the responsible code and identify how to verify it. Describe the installed system, including legacy behavior. Do not redesign it or certify project knowledge.

## Gather inputs

1. Determine the requested scope from the conversation. Use a supplied URL, user action, role or deployment as a starting point. Discover missing technical facts from the repository.
2. Choose the mode before running any command that writes files.

| Request | Mode and deliverable |
|---|---|
| Explain a route, investigate ownership or support a review | **Inspect**. Return cited findings in chat. No snapshot, generated notes or application edits. |
| Onboard the frontend or persist a frontend refresh | **Document**. Guard the application and update only the requested frontend notes. An explicit no-write instruction takes precedence. |
| Selected during full [project onboarding](../signals-project-onboarding/SKILL.md) | **Project**. Use the supplied roots and scope. Return evidence, proposed notes, conflicts and coverage to the parent in memory. The parent owns all writes, guard checks and final status. Do not restart onboarding. |

3. Locate the application root from worktrees, hosts, manifests and deployment boundaries. For documentation, verify the installed Signals root inside it by locating AGENTS.md, the installed skill and the .signals directory together. If roots are ambiguous, continue safe inspection and block persistence.

## Consult documentation

Read applicable repository instructions, human overrides and any existing notes for the selected surface. Apply [source precedence](../../../.signals/docs/agent/source-precedence.md), the [frontend workflow](../../../.signals/docs/frontend/workflow.md) and [frontend guardrails](../../../.signals/docs/frontend/guardrails.md). Use the [frontend intelligence contract](references/frontend-intelligence-contract.md) for evidence and refresh rules.

## Search

Apply [working-tree evidence and refresh](../signals-project-onboarding/references/evidence-freshness.md). Recheck affected service contracts, generated clients and host routes even when a previous overview exists.

- Use `rg --files` and `rg -n` to locate host routes, reverse proxy rules, workspace manifests, lockfiles, templates, entry modules, routers, client factories, tests and publish configuration. Include relevant hidden configuration deliberately. Avoid dependency caches and secrets.
- Search both the public URL and its business action. Follow redirects, aliases, base paths, feature switches and lazy imports. Compare registered and published entries to examples, prototypes and generated bundles.
- Group entries by who builds, serves and controls them. A host and embedded widget may have different owners. A shared package may have several consumers. Verify versions per workspace before using framework-specific guidance.

## Trace each surface

1. Trace one representative action per in-scope surface and every specifically requested route. Connect direct entry and in-app navigation to layout, component, state owner and data source. Cite paths and symbols or lines for each material conclusion.
2. Distinguish initial server rendering, client takeover, later navigation and independent document loads. Record who initializes requests, disposes subscriptions and handles stale responses. For embedded surfaces identify the host contract and independent build.
3. Follow user input through validation, serialization, session handling and response mapping. Identify the authoritative server operation when available. Mark unavailable server evidence explicitly. For local-only interactions identify the local data source.
4. Locate shared components, styling and theme ownership, accessible interaction patterns, translations and fallback. Identify reusable examples and the repository's own test and publish commands from scripts and CI.
5. Resolve conflicting ownership through route order, build inputs and available runtime evidence. Preserve human decisions and record disagreements. If no active frontend entry point is found, report searched locations and uncertainty without creating empty notes.

## Initialize or refresh

Only in standalone **Document** mode, run the shared [application tree guard](../signals-project-onboarding/scripts/application_tree_guard.py) from the installed Signals root before writing. Skip this entire section in Inspect and Project modes. Substitute verified absolute paths and a fresh private snapshot path outside the application.

```bash
python -B .agents/skills/signals-project-onboarding/scripts/application_tree_guard.py snapshot --scope frontend --project-root "<application-root>" --signals-root "<signals-root>" --output "<external-snapshot>"
```

Confirm the snapshot's scope is **frontend**. If the snapshot fails or the guard lacks this mode, stop writes and return the evidence gathered. Never substitute a project-wide snapshot for this check.

Create or refresh **.signals/project/frontend/OVERVIEW.md** and necessary surface notes under that directory per the contract. Compare existing evidence before editing. Preserve unrelated sections and human content. Leave identical notes unchanged. Do not invoke the full project initializer for frontend-only work.

## Avoid

- Do not run install, restore, build, generator, test or publish commands during onboarding. Record the relevant commands and any unverified runtime assumptions.
- Do not persist credentials, private data, real account identifiers or URLs containing sensitive values. Use route templates and repository-relative evidence.
- Do not follow redirected output paths or overwrite a file of unclear ownership. Leave application code, configuration, other project notes, overrides and certification records untouched.
- Do not use a package name alone to infer the active stack or prescribe a starter layout to an existing project.

## Verify completion

Trace a requested URL back from the findings to its source and verification command. Check that independent surfaces, contradictory evidence and unobserved behavior are visible. For a documentation run, inspect the note diff and verify the same snapshot even when generation was interrupted.

```bash
python -B .agents/skills/signals-project-onboarding/scripts/application_tree_guard.py verify --snapshot "<external-snapshot>"
```

The guard compares files after the fact. It excludes version-control directories and the allowed subtree. Check the changed files inside that subtree separately. On failure, stop further writes, report affected paths and leave concurrent changes intact.

## Handoff

Return the mode, surfaces and route owners, evidence pointers, notes changed or unchanged, guard result and open decisions. Distinguish static findings from runtime observations. Use the [contract outcomes](references/frontend-intelligence-contract.md#outcomes). A successful map gives no permission to implement or migrate.
