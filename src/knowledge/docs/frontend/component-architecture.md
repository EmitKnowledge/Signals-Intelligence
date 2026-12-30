# Component architecture

Follow an interaction from its rendered control to the owner of the decision and back. Names and folder depth alone do not establish responsibility.

## Identify owners

| Responsibility | Evidence to inspect |
|---|---|
| Presentation | Inputs, rendered states, accessible names, slots, local interaction and emitted intent |
| Feature coordination | Selection, navigation, pending edits, requests, failure recovery and state transitions |
| Shared UI | Documented defaults, composition points, focus behavior, theme, localization and existing consumers |
| Application services | Transport, session, persistence and integration boundaries selected by the host |
| Authoritative policy | Server access, domain validation and state changes. Client validation provides immediate feedback. |

A small component can own several responsibilities. Split when independently changing behaviors interfere, a reusable boundary has real consumers, or tests require unrelated infrastructure to exercise one interaction. A long file alone is weak evidence.

## Check a changed contract

1. Compare old and new inputs, defaults, null handling, event name, payload, timing, identity and cancellation. Include implicit behavior such as attribute forwarding, focus return and form submission.
2. Search for direct callers, wrappers, registration aliases and dynamically selected components. Inspect both a caller that passes the changed option and one relying on the default.
3. Trace who owns edits. A parent-owned saved record and a child-owned draft need an explicit initialization, commit and discard path. Check cancellation before proposing shared mutable state.
4. Follow dependency direction. If a shared control imports a feature store, trace whether importing the control now requires that feature to be initialized. For a cycle, establish a concrete initialization, build or reuse failure.

Preserve local feature code when similar screens have different contracts. Extract a shared capability only after identifying which behavior, test and evolution path the consumers actually share.
