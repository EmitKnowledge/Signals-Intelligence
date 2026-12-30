# Signals development instructions

This application uses EMIT Signals. These instructions govern new and changed application code. Keep prompt context small: load only the documents required by the current task.

## Development principles

- Model application use cases with the existing Signals process families and lifecycle.
- Keep transport in Web, business policy in Core, ports in Core Contracts, and SQL/provider mechanics in outward adapters.
- Depend inward. Hosts select implementations and aspects; Core never references concrete adapters or hosts.
- Treat expected failures as typed Signals results. Check every required child result before reading its payload or starting dependent work.
- Treat transactions, delivery, idempotency, leases, retries, and compensation as explicit application concerns; Signals does not supply them implicitly.
- Preserve public routes, process/channel names, message shapes, configuration keys, and localization keys unless the change includes a compatibility migration.
- Use descriptive action-subject process names. Do not copy generic or misspelled legacy identifiers into new contracts.

## Search before create

Before adding a process, DTO, specification, port, adapter, configuration type, result, or helper, search the current project for the same domain, entity, operation, process, analogous process, repository behavior, validation, authorization, and tests.

1. Search the target feature and adjacent features across Web, Core, Contracts, Infrastructure/Integrations, hosts, and tests.
2. Search for the capability and business operation, not only the proposed type name.
3. Trace existing callers, `Continue` chains, `[Import]`/`[Export]` bindings, host scan sets, routes, message names, and tests.
4. Reuse or compose an existing process when it already owns the required use case. Extend it only when doing so preserves its contract and cohesion.
5. Create a new abstraction only when no existing Signals/application construct owns the concern. Record the reason in the change or review notes.

Use `rg`/`rg --files` first. Never infer absence from one folder or one naming convention.
Use the full [search-before-create procedure](.signals/docs/agent/search-before-create.md) when the feature graph is unclear.

## Source precedence

- Explicit product decisions and applicable project instructions govern the current change.
- For runtime behavior, pass the [version compatibility gate](.signals/docs/architecture/signals-version-compatibility.md). Use `.signals/docs/framework` only for verified 4.x targets.
- Apply the packaged precedence in [source precedence](.signals/docs/agent/source-precedence.md): current represented framework behavior, framework documentation, Boilerplate architecture, approved canonical patterns, current-project conventions, acceptable history, then legacy patterns.
- Existing project code is important reuse and compatibility context, but frequency does not make a pattern canonical.

Resolve nuances and conflicts with [.signals/docs/agent/source-precedence.md](.signals/docs/agent/source-precedence.md).

## Required workflow

For a frontend diff, use [frontend code review](.agents/skills/signals-frontend-code-review/SKILL.md). For a full-stack review, combine it with [Signals code review](.agents/skills/signals-code-review/SKILL.md) and report shared contract defects once. Review alone leaves files and project notes unchanged.

For frontend changes, start with the [frontend workflow](.signals/docs/frontend/workflow.md) and apply the [frontend guardrails](.signals/docs/frontend/guardrails.md). Trace the affected screen before choosing stack guidance. For a shared API change, use one contract and acceptance checklist across the frontend and backend. Skip frontend discovery for backend-only tasks that leave the UI and its contracts unchanged.

For a scoped investigation or refresh, use [backend onboarding](.agents/skills/signals-backend-onboarding/SKILL.md) or [frontend onboarding](.agents/skills/signals-frontend-onboarding/SKILL.md) directly. Keep discovery temporary unless the task includes onboarding or refreshing project knowledge. Apply the implementation steps below only to authorized changes.

For a brand-new application, use [`signals-bootstrap-project`](.agents/skills/signals-bootstrap-project/SKILL.md) to materialize the pinned official Boilerplate before applying the workflow below.

For whole-project onboarding or refresh, use [`signals-project-onboarding`](.agents/skills/signals-project-onboarding/SKILL.md). It selects the applicable backend and frontend workflows, combines their evidence and owns the project-wide guard and status. All onboarding treats application code as read-only evidence and leaves implementation and certification outside the task.

1. Establish the exact Signals package cohort and apply the [version compatibility gate](.signals/docs/architecture/signals-version-compatibility.md); then identify the entry point, affected hosts, trust boundary, compatibility surface, and business invariant.
2. Follow [.signals/docs/agent/decision-tree.md](.signals/docs/agent/decision-tree.md).
3. Consult sources according to [.signals/docs/agent/source-precedence.md](.signals/docs/agent/source-precedence.md).
4. Load only the relevant architecture document, pattern card from [.signals/docs/patterns/index.md](.signals/docs/patterns/index.md), skill, and canonical example.
5. Trace the current end-to-end implementation before editing.
6. Implement the smallest coherent change at every required boundary.
7. Run the layered tests and checks required by [.signals/docs/agent/definition-of-done.md](.signals/docs/agent/definition-of-done.md).

The detailed procedure is in [.signals/docs/agent/implementation-workflow.md](.signals/docs/agent/implementation-workflow.md).

## Definition of done

A change is incomplete until ownership/dependencies, security/validation, fault and consistency semantics, host discovery/lifecycle, compatibility, and every changed test boundary are verified. Apply [.signals/docs/agent/definition-of-done.md](.signals/docs/agent/definition-of-done.md); do not count placeholders or mocked-away provider behavior as proof.

## Knowledge navigation

| Need | Read next |
|---|---|
| Analyze and clarify a requirement before solution design | [`signals-requirement-analysis-and-clarification`](.agents/skills/signals-requirement-analysis-and-clarification/SKILL.md) |
| Select APIs for the target Signals version | [version compatibility gate](.signals/docs/architecture/signals-version-compatibility.md) |
| Understand framework behavior | [`.signals/docs/framework/`](.signals/docs/framework/overview.md) |
| Choose a construct or layer | [decision tree](.signals/docs/agent/decision-tree.md) |
| Search before creating code | [search-before-create](.signals/docs/agent/search-before-create.md) |
| Resolve conflicting evidence | [source precedence](.signals/docs/agent/source-precedence.md) |
| Place projects/types/dependencies | [canonical structure](.signals/docs/architecture/canonical-solution-structure.md), [layer responsibilities](.signals/docs/architecture/layer-responsibilities.md), [dependency rules](.signals/docs/architecture/dependency-rules.md) |
| Onboard or refresh knowledge for an existing application | [`signals-project-onboarding`](.agents/skills/signals-project-onboarding/SKILL.md) |
| Trace backend ownership or refresh backend notes only | [`signals-backend-onboarding`](.agents/skills/signals-backend-onboarding/SKILL.md) |
| Trace frontend ownership or refresh frontend notes only | [`signals-frontend-onboarding`](.agents/skills/signals-frontend-onboarding/SKILL.md) |
| Review a frontend change or the UI portion of a full-stack diff | [`signals-frontend-code-review`](.agents/skills/signals-frontend-code-review/SKILL.md) |
| Bootstrap a new application | [`signals-bootstrap-project`](.agents/skills/signals-bootstrap-project/SKILL.md) |
| Implement a feature | [feature placement](.signals/docs/architecture/feature-placement.md), [pattern index](.signals/docs/patterns/index.md), [`signals-implement-feature`](.agents/skills/signals-implement-feature/SKILL.md) |
| Design a feature from clarified requirements without implementing it | [`signals-solution-design`](.agents/skills/signals-solution-design/SKILL.md) |
| Integrate an external system, API, provider, SDK, database, broker, device, webhook, or callback | [`signals-external-integration`](.agents/skills/signals-external-integration/SKILL.md) |
| Find a trusted exemplar | [canonical examples](.signals/docs/references/canonical-examples.md) |
| Recognize unsafe historical code | [anti-patterns](.signals/docs/agent/anti-patterns.md), [legacy patterns](.signals/docs/references/legacy-patterns.md) |
| Verify completion | [definition of done](.signals/docs/agent/definition-of-done.md) |

## Critical prohibitions

- Do not introduce another mediator, application pipeline, validation framework, result-wrapper family, repository framework, or architectural layer for a concern Signals or the approved architecture already owns.
- Do not make controllers, middleware, Worker lifetime services, repositories, provider clients, or DTO mappers replace a Core use-case process.
- Do not call `Auth`, `Validate`, `Handle`, `Map`, `Work`, `ShouldExecute`, or `Sync` directly in production orchestration. A narrow unit test may call a public stage only when paired with the required mediated/host integration proof.
- Do not use direct mediator dispatch inside one logical flow when continuation semantics are required.
- Do not access repositories or provider SDKs from the wrong layer, expose persistence/provider models publicly, or accept client-owned actor/tenant values as authoritative.
- Do not ignore a child result, dereference a faulted payload, catch/log a required failure and return success, or assume composition creates a transaction.
- Do not add methodless/`ANY` endpoints or mutation bodies using PUT/PATCH/DELETE under current Signals 4.x behavior. Use explicit GET for reads and POST for mutations.
- Do not assume distributed foreground success proves enqueue/background success, returned `Work` faults cause redelivery, or default no-overlap coordinates replicas.
- Do not scan every output DLL, bootstrap more than once, run incompatible Signals graphs concurrently in one test process, or omit graceful Worker shutdown.
- Do not copy an `ACCEPTABLE` or `LEGACY` production shape into current-version new work. Package-compatible legacy syntax may be used inside an older-major module when upgrade is out of scope and exact-version compatibility is proved; do not propagate it to 4.x modules. See [.signals/docs/patterns/index.md](.signals/docs/patterns/index.md).
