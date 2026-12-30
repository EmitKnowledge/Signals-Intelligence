---
name: signals-frontend-solution-design
description: Prepare or revise an evidence-backed frontend technical design from clarified requirements before implementation. Use for frontend architecture, component and state ownership, API integration decisions, compatibility, executable tasks and verification plans. Contribute the frontend portion of a full Signals solution design under the same requirement IDs. Keep the application unchanged.
---

# Signals frontend solution design

## Purpose

Turn agreed behavior into a technical plan for the affected frontend. Show what exists, what must change, who owns each decision and how to prove the result. Preserve the difference between an agreed requirement, an observed implementation and a proposed change.

## Gather inputs

1. Reuse the request, conversation, ticket, approved UI decisions and any Clarified Requirement from [requirement clarification](../signals-requirement-analysis-and-clarification/SKILL.md). Preserve supplied wording, identifiers, constraints and exclusions. A readiness label alone cannot supply missing behavior.
2. Choose the deliverable below. Check existing material before requesting an input. Ask only for missing information that affects the decision. Resolve technical facts from the repository.
3. If an unresolved business rule changes eligibility, access, data loss or the effect of an action, identify the affected requirement and the smallest decision needed. Leave that branch open. Route substantive requirement discovery to clarification. Never convert an assumption into a requirement.

## Select the scope

| Request | Owner and stopping point |
|---|---|
| Appearance, layout or interaction proposal | Use [UI design](../signals-frontend-ui-design/SKILL.md). Avoid adding implementation tasks to a UI-only request. |
| Focused frontend technical plan | Use the agreed criteria and relevant source. Return the [focused handoff](references/design-handoff.md) for the requested boundaries. Identify server dependencies without designing unrequested server changes. |
| Formal Signals Solution Design or combined frontend and backend plan | [Signals solution design](../signals-solution-design/SKILL.md) owns the required ticket details, numbered business requirements, evidence rules and document. Apply its input gate before analysis. Contribute once to the [existing template](../signals-solution-design/references/solution-design-template.md). Map supplied IDs alongside BR numbers. |
| Revise a design | Preserve unaffected decisions and identifiers. Recheck source and trace changed requirements through the flow, consumers, tasks, tests and risks. Flag superseded decisions. |

Without relevant application source, explain the evidence gap and stop before proposing an implementation-ready design. If only the server is missing, continue independent frontend analysis and identify which claims about the contract remain unverified.

## Consult documentation

Apply [source precedence](../../../.signals/docs/agent/source-precedence.md), [search before creation](../../../.signals/docs/agent/search-before-create.md), the [frontend workflow](../../../.signals/docs/frontend/workflow.md) and [guardrails](../../../.signals/docs/frontend/guardrails.md). Apply the [Signals version gate](../../../.signals/docs/architecture/signals-version-compatibility.md) to affected Signals runtime claims. Read specialist guidance only for the boundaries involved. Stay in design mode.

## Search

1. Locate the owning application, instruction files, active build, runtime versions, route or mount point and relevant tests. Verify existing project notes and human overrides against current source. Report discrepancies.
2. Trace the real action from actor and view through events, state, transport and the available operation to the visible result. Follow a failure or interruption as well. Inspect other consumers of shared defaults, generated clients, cache entries and navigation state.
3. Search by user terminology, route, resource identity, component imports, emitted events and operation names. Compare the closest working flow and its tests before proposing a new abstraction. Use the [boundary decisions](references/boundary-decisions.md) to select the smallest coherent change.
4. Cite repository-relative paths and lines beside material claims, or named symbols when lines are unavailable. Distinguish conflicting sources. Qualify absence by search scope. An unavailable handler does not establish that a new endpoint is required.

## Design

1. For each criterion, contrast the observed behavior with the agreed outcome. Classify affected artifacts using the parent design classifications. Identify the smallest responsible owner and justify reuse or change.
2. Specify the target interaction, state identity and lifetime, operation and failure behavior. Reuse [component architecture](../../../.signals/docs/frontend/component-architecture.md), [state management](../../../.signals/docs/frontend/state-management.md) and [UI consistency](../../../.signals/docs/frontend/ui-consistency.md). Keep approved UI choices intact. Label proposed variants and exceptions.
3. For an affected API, follow [frontend API consumption](../signals-frontend-api-consumption/SKILL.md). Agree one request, result and failure mapping across both sides. Identify compatibility, permissions, side effects, release order and unresolved dependencies. Keep server policy authoritative.
4. Trace the target flow through completion or recovery. Derive ordered tasks, prerequisites and observable checks. Explain which work can proceed and what must wait. Integrate the result using the [design handoff](references/design-handoff.md).

## Avoid

- Do not edit application code, tests, configuration or project notes. Avoid generators, installs, builds, live requests and migrations. Return the design in the requested medium.
- Do not infer eligibility from a visible control, invent contract fields or promise safe retries without supporting evidence.
- Do not duplicate the parent design, silently renumber requirements, prescribe a framework migration for a local change or mark hypothetical checks as passed.

## Verify completion

Use [frontend verification](../signals-frontend-verification/SKILL.md) and the [definition of done](../../../.signals/docs/agent/definition-of-done.md) to plan adequate proof. Check every requirement in both directions against evidence, decisions, tasks and tests. Keep unsupported branches visibly blocked. A ready design must allow another developer to implement and verify it without guessing at material policy or ownership.
