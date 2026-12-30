# Frontend API consumption

Start with a user intent and trace one operation through the installed client. Reuse the [shared API handoff](workflow.md#shared-api-handoff) for design, implementation and review. The boundaries below describe ownership. A small application may combine several in one module.

## Ownership

| Boundary | Owns | Evidence |
|---|---|---|
| View or feature state | Trigger, selection, pending edits, current request, feedback and recovery | Event handlers, hooks, store actions, component tests |
| Operation adapter | Contract-specific parameters, response mapping and expected domain faults | Handwritten function or generated operation and its wrapper |
| Shared transport | Base URL, credentials policy, headers, common interceptors, cancellation and response decoding | Client registration, custom transport, runtime configuration |
| Public server endpoint | Binding, authoritative access, validation, processing and public outcome | Active route, DTO, server mapping and integration tests |

Follow the actual return value at each boundary. A client might return a raw response, decoded body, unwrapped result or a typed fault. Record where each transformation occurs. A generated type describes an expected shape. It cannot establish the payload returned by a particular server deployment.

## Request mapping

- Resolve the route relative to the active transport. Check prefixes, proxy rewrites, encoded path segments and query serialization. Compare the final wire request with the server binder, including body versus query and content type.
- Map only the fields required for the action. Preserve the difference between omitted, null, false, zero and empty values. For example, removing an optional filter and explicitly clearing a saved value may require different representations.
- Keep identifiers, decimal precision, date-only values, instants and time zones in their contractual form. Format for display only after mapping. Use existing types or runtime checks appropriate to the project language.
- For paged filters, identify index origin, sort, cursor, selection and total semantics. Reset or preserve the page according to the interaction. Apply list filters to export only if the agreed export scope uses them.

## Identity and request lifetime

Keep credentials within the configured origin and session boundary. Where the same operation runs on the server and client, verify that request-specific identity and caches cannot cross users. Preserve the approved credential and antiforgery mechanisms. A selected tenant can be an input when the public contract allows it. The server determines access.

Distinguish replacing a search from fetching independent records. Key reads by the relevant view, actor and selection. Invalidate affected data after confirmed changes and on identity transitions. Follow [state management](state-management.md) for pending operations, optimistic edits and cleanup.

## Response and recovery

1. Determine whether the request was superseded, cancelled, rejected before transmission or sent without a confirmed outcome. Cancelling local work does not establish server rollback.
2. Inspect the effective HTTP outcome and response format. A session redirect can deliver HTML to a JSON client. A download can return a structured fault. Do not decode an empty body as JSON by default.
3. Apply the verified endpoint's result rules. Signals hosts can map different fault categories to different HTTP statuses. Other handlers can return native data, files or a result object. Check fault indicators before reading a payload when the contract provides them.
4. Translate known failures into the existing localized UI model. Preserve actionable validation and conflict information. Separate user-visible feedback from diagnostic details.
5. Verify repeat semantics before retrying. A stable operation key is useful only if the server defines its scope, lifetime and replay behavior. Without such a contract, reconcile an uncertain write through a supported status check or show that the result is unknown.
