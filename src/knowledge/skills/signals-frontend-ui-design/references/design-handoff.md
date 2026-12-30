# Design handoff

Keep a single interaction concise. For multiple requirements, carry the supplied identifiers through the design. When contributing to technical solution design, integrate these decisions into its existing sections.

## Decisions and evidence

- State the actor, entry point, goal, scope and supported constraints. Cite the current view, shared components and theme sources. Mark evidence from a brief or screenshot and any unverified behavior.
- Separate current behavior, approved requirements, proposed decisions and unresolved policy. Explain which decisions can proceed independently.
- Identify the layout baseline, spacing and color variables, component variants, responsive changes and exceptions. For a consistency audit include the observed difference, shared owner, affected consumers and recommended resolution.
- Account for each action that can discard a draft, change selection scope or repeat an effect. State the safe exit and what remains visible after failure.

## Traceability

For each affected criterion connect the action, state, owner and observable result. A compact example follows. The rows are illustrative proposals.

| Criterion | Action and state | Responsibility | Observable check |
|---|---|---|---|
| BR-1 | Change a filter with selected rows | Results view owns selection. Shared toolbar displays the current count. | If reset is approved, applying a new filter clears selection, announces the change and disables the bulk action. |
| BR-2 | Save a draft and receive a conflict | Editor owns the draft. Shared notice announces the conflict. | After rejection the entered values remain visible. Another save waits for supported recovery. |

Check for any requirement without an outcome, a missing owner or an unacknowledged assumption. Mark blocked branches with the decision needed and the consequence of guessing. Distinguish proposed checks from executed evidence and identify where a running UI or connected service is required.
