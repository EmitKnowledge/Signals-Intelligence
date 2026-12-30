# Frontend design handoff

## Focused handoff

Keep a small change concise. Reuse the caller's identifiers and headings. When no identifier exists use the supplied criterion wording as the trace key. Never create business requirements to fill a table.

1. **Scope and evidence.** State the action, actor, agreed outcome, exclusions and target application. Cite current behavior, relevant constraints and the nearest reusable implementation.
2. **Proposed change.** Identify the component, state and operation owners. Classify existing artifacts as [REUSE], [CHANGE], [DELETE], [MERGE], [SPLIT] or [RENAME] with supporting evidence. Mark any new artifact [CREATE - proposed] and justify it. Distinguish inference, assumption and open question from fact.
3. **Target flow.** Describe the trigger, entry, decision points, request if any, accepted result, visible outcome and recovery. Explain stale state, navigation, permissions, compatibility and delivery only where affected.
4. **Tasks and proof.** Name each task's owner or artifact, precise change, dependency, criterion and expected outcome. Use concrete test setup, action, expected observation and prohibited side effect. Distinguish simulated proof from connected checks.
5. **Remaining decisions.** For each open branch state the missing fact or decision, its consequence and the smallest way to resolve it. Identify tasks that cannot start. Avoid speculative implementation tasks for blocked policy.

## One combined document

When the parent skill owns the design, retain its full template and quality gates. Integrate the following into the corresponding sections. Do not append a second frontend plan.

| Parent section | Frontend contribution |
|---|---|
| Ticket and requirements | Preserve original text and numbers. Keep acceptance IDs mapped to the parent's BR identifiers. |
| Architecture and affected areas | Place frontend ownership and classified artifacts in Frontend / Bot. Reference shared contract, process and resource decisions where their owners are described. |
| Data flow | Extend the single end-to-end flow from the user trigger to the visible result. Include the relevant failure branch and supporting citations. |
| Validation and testing | Pair client and host checks for the same actor, operation, inputs and outcome. Identify independent UI checks and any required live evidence. |
| Tasks breakdown | Integrate frontend tasks in dependency order with server, generation, compatibility and verification tasks. Assign shared work once. |
| Risks and evidence | Identify rollout constraints, unverified claims and open decisions. Retain inline citations and include key sources in the evidence summary. |

## Check traceability

For each supplied criterion, follow the current evidence to a proposed decision, responsible artifact, executable task and observable test. For an unresolved criterion, show where the trace stops and why. Check the reverse direction for tasks with no requirement or justified supporting dependency.

Example for a confirmed requirement to preserve the current selection during search: cite the actual search owner and its completion path. Propose guarding data, errors and loading state with the active request revision. Assign a task to that owner. Plan a test that issues A then B, resolves B first and rejects A last. Verify B remains visible with no stale error or unexpected loading indicator. Keep the example conditional on the application's actual ownership.
