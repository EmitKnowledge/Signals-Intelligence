---
name: signals-frontend-ui-design
description: Design frontend screens and interactions or assess UI consistency across an application. Use for layouts, spacing, color variables, component variants, accessible controls, responsive tables, dashboards, dialogs, forms and multi-step journeys. Ground proposals in the existing design system and separate approved decisions from open questions.
---

# Signals frontend UI design

## Purpose

Describe how a person completes a task, what they see at each relevant step and how they recover. Deliver a scoped interaction design that a developer and reviewer can evaluate against the same criteria.

## Gather inputs

- Identify the user, goal, entry point, affected object, expected consequence and next destination. Preserve supplied requirements, identifiers, approved copy and constraints. Reuse earlier decisions.
- Identify the requested output and fidelity. A focused interaction proposal can start from a described action. For an existing screen, inspect the actual implementation or supplied evidence before claiming a component or behavior exists.
- Distinguish observed behavior, approved requirements, proposed choices and unresolved decisions. Where product policy is unclear, continue independent design work and explain which branch depends on a decision.

## Consult documentation

Start with the [frontend workflow](../../../.signals/docs/frontend/workflow.md), [guardrails](../../../.signals/docs/frontend/guardrails.md) and [UI design guidance](../../../.signals/docs/frontend/ui-design.md). Use [component architecture](../../../.signals/docs/frontend/component-architecture.md) to separate shared defaults from feature responsibilities. Consult [state management](../../../.signals/docs/frontend/state-management.md) for drafts, navigation and overlapping operations.

## Search

1. Follow the route, trigger or supplied screenshot to the owning view, surrounding layout and existing interaction. Trace success, dismissal, validation and failure through the state owner. Identify where focus and selection return.
2. Search the component library, approved usage examples, theme tokens, locale resources, responsive rules and interaction tests. Inspect actual variants, slots, events and keyboard behavior. Cite paths and symbols for material claims. Record what a screenshot cannot establish.
3. Compare the nearest equivalent flow. Check whether differences reflect a requirement, a limitation or a legacy exception. If a shared default would change, identify other consumers before proposing it. Without project access, describe required capabilities and mark component and theme choices provisional.

## Select the scope

| Request | Deliverable and stopping point |
|---|---|
| Design one control, dialog or state | Describe it in the existing host. Include surrounding behavior only where the action changes it. |
| Design a screen or journey | Map entry, choices, transitions, recovery and exit. Include a layout sketch when it clarifies hierarchy or responsive changes. |
| Resolve uncertain business behavior | Use [requirement clarification](../signals-requirement-analysis-and-clarification/SKILL.md) for material policy questions. Keep unresolved actions conditional. |
| Contribute to a technical solution design | Pass UI decisions to [frontend solution design](../signals-frontend-solution-design/SKILL.md). For a formal or combined design follow [solution design](../signals-solution-design/SKILL.md) for the parent inputs and output. Preserve the existing requirement IDs in one deliverable. |

## Choose the relevant guidance

Apply [application-wide UI consistency](../../../.signals/docs/frontend/ui-consistency.md) to affected layouts and controls. Reuse the same components, dimensions, spacing, color variables and state styles for equivalent roles unless explicitly directed otherwise. For an audit, map supported sizes, colors and states by component family and identify deviations across screens. Record exceptions with their exact scope.

| Changed surface | Read when relevant |
|---|---|
| Page structure, reporting or dashboard | [Layout and visual hierarchy](references/layout-and-visual-hierarchy.md) |
| Table, sorting, filters, pagination or bulk action | [Data-intensive interfaces](references/data-intensive-interfaces.md) |
| Conditional steps, drafts, interrupted work or resume | [Complex user journeys](references/complex-user-journeys.md) |
| Dialog, inline editor, form or navigation | [Interaction patterns](references/interactions.md) |

## Design

1. State the user goal and the smallest interaction that meets it. Arrange information by the decision it supports. Identify the action, consequence, safe exit and relevant component variant.
2. For each reachable state specify its trigger, visible content, available actions, focus, feedback and next state. Identify every exit that could discard input or change selection scope. Make unresolved loss or retention policy explicit.
3. Specify keyboard and pointer paths, narrow and wide layouts, zoom, long translations and assistive feedback where relevant. Check the host's theme, content and accessibility constraints against the proposed behavior.
4. Resolve conflicting evidence through the applicable project rules. Explain any proposed deviation and affected consumers. Surface product choices that change permissions, consequences, data loss or repeat behavior before treating the design as ready.

## Avoid

- Do not introduce a page, design system, dependency or backend operation solely to illustrate an interaction.
- Do not infer approval from a similar screen, enforce authorization through visibility alone or promise cancellation, undo or retry without evidence.
- Keep design work read-only. Leave application code, tests, configuration and project notes unchanged. Produce a separate design artifact only within the requested scope.

## Verify completion

Walk through the proposed paths against the [design handoff](references/design-handoff.md). Trace each requirement to its interaction, state, responsible component and observable check. Check that every relevant transition has an outcome or a named open decision. Use [frontend verification](../signals-frontend-verification/SKILL.md) to describe observable checks. Label them as proposed unless execution evidence is available. Report which decisions can proceed and which depend on clarification.
