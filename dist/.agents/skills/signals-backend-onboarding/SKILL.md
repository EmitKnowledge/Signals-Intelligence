---
name: signals-backend-onboarding
description: Discover existing backend hosts, Signals processes, persistence, integrations and background execution. Use for backend-only onboarding, refreshing server knowledge or tracing who handles an operation. Inspect without saving for questions. Leave whole-project consolidation to signals-project-onboarding.
---

# Onboard an existing backend

## Purpose

Help a developer trace an operation from its entry point to its effects, failure behavior and verification evidence. Document the actual application, including older versions and non-Signals services. Leave implementation, redesign and certification outside onboarding.

## Gather inputs

1. Identify the requested application, host, operation or deployment from the conversation. Use repository evidence to establish missing technical facts.
2. Select the mode before writing.

| Request | Mode and deliverable |
|---|---|
| Explain a route, job, process or dependency | **Inspect**. Return cited findings in chat. No files or snapshots. |
| Onboard or refresh only the backend | **Document**. Update only backend notes after checking roots and capturing the guard snapshot. An explicit no-write request takes precedence. |
| Selected during [project onboarding](../signals-project-onboarding/SKILL.md) | **Project**. Use the supplied inventory and return evidence, proposed notes, conflicts and coverage in memory. The parent handles all writes, guard checks and status. Do not restart the parent. |

3. For persistence, verify the application root from worktrees, solutions, host registrations and deployment boundaries. Locate the installed Signals root inside it by confirming AGENTS.md, the installed skill and the .signals directory together. If roots are ambiguous, limit work to inspection.

## Consult documentation

Read applicable instructions, human overrides, existing backend notes and relevant shared decisions. Use [source precedence](../../../.signals/docs/agent/source-precedence.md), the [version compatibility gate](../../../.signals/docs/architecture/signals-version-compatibility.md) and the [backend intelligence contract](references/backend-intelligence-contract.md). Record unknown versions without guessing APIs. Apply Signals-specific guidance only to verified Signals code.

## Search

Apply [working-tree evidence and refresh](../signals-project-onboarding/references/evidence-freshness.md). Recheck affected client contracts, message consumers and storage assumptions even when a previous overview exists.

- Search with `rg --files` and `rg -n` for executable projects, entry points, project references, registration, deployment manifests, route maps, message subscriptions, scheduler setup and tests. Check active configuration and build inputs. Exclude generated copies, example hosts and unused packages unless they are active.
- Search by business action, route, message identity and entity. Match each entry to callers, process discovery, implementations and tests. Distinguish shared libraries from the hosts that load them.
- For API-only hosts, inspect server behavior without creating frontend notes. For workers, start with the trigger or subscription. An external API reference alone establishes a dependency, not a local implementation.

## Trace each backend

1. Map each active host to its runtime versions, startup, configuration sources, dependency bindings and lifecycle. For Signals, verify scan sets, imports, exports and process identities per executable.
2. Follow each requested operation and a representative flow for each materially different execution model. Identify the trusted actor, tenant, authorization, validation, domain invariant, state transition and result. Trace child continuations and the first required failure. Identify which later effects are skipped.
3. Connect contracts to repositories and adapters. Record storage ownership, transaction boundaries, constraints, concurrency, external effects and failure mapping. Distinguish configured policy from actual behavior.
4. For background work, follow producer, serialized identity, channel, consumer, rehydration and acknowledgment. For recurring work, trace schedule, timezone, progress, overlap and shutdown. Cite evidence for retries, deduplication and recovery. Foreground success does not prove completion.
5. Locate test fixtures and CI commands. Distinguish stage tests, mediated flows, host contracts and real provider checks. Record absent proof. If no backend implementation is found, report the search scope without creating empty notes.

## Initialize or refresh

Only in standalone **Document** mode, run the shared [application tree guard](../signals-project-onboarding/scripts/application_tree_guard.py) from the installed Signals root before writing. Supply absolute roots and a fresh private snapshot path outside the application.

```bash
python -B .agents/skills/signals-project-onboarding/scripts/application_tree_guard.py snapshot --scope backend --project-root "<application-root>" --signals-root "<signals-root>" --output "<external-snapshot>"
```

Confirm the recorded scope is **backend**. If capture fails, stop writes and report partial findings. Create or refresh **.signals/project/backend/OVERVIEW.md** and necessary host notes there. Follow the contract's refresh rules. Never run the full initializer or fall back to a broader guard.

## Avoid

- Do not edit application code, configuration, shared notes, frontend notes, overrides or certification. Avoid redirected paths and files of unclear ownership.
- Do not restore, build, run tests, start hosts, execute jobs, query live systems or apply migrations. Inspect source and existing evidence only.
- Exclude secrets, personal data, connection values and sensitive payloads. Describe configuration keys and mechanisms. Avoid inferring business rules from names or treating a legacy convention as a migration request.

## Verify completion

Check that another developer can follow each requested trigger to its owner, effects, failures and relevant tests. In standalone Document mode inspect all changed notes including untracked files and verify the original snapshot even if generation was interrupted.

```bash
python -B .agents/skills/signals-project-onboarding/scripts/application_tree_guard.py verify --snapshot "<external-snapshot>"
```

The guard detects file changes after execution outside the allowed subtree, excluding version-control directories. On failure stop writes and report paths without reverting concurrent changes. Remove only your temporary snapshot after successful verification.

## Handoff

Return the mode, hosts and operations covered, cited findings, gaps, notes affected, guard result where applicable and any decisions needed. Use the [contract outcomes](references/backend-intelligence-contract.md#outcomes). Report cross-layer conflicts without editing another owner's records.
