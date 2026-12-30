# State management and lifecycle

For a changed value, identify its owner, identity key, readers, writers, invalidation event and lifetime. Trace initial entry, update, rejection, navigation away and re-entry where applicable.

## Select the source of truth

- Keep transient interaction state with the control or feature that owns it. Use existing shared state when independent consumers require the same live value.
- Derive projections from their inputs when possible. If a copy exists, identify its purpose and synchronization policy. An unsaved draft, a cached response and a saved record can legitimately disagree.
- Check whether route, user, tenant, filters and locale affect the value. Inspect cache keys, reset paths and persistence on logout, account switch, history navigation and remount.
- For a watcher that writes to its own inputs, trace the stopping condition and compare the actual values after normalization. A redundant assignment does not by itself prove a loop.

## Follow asynchronous transitions

| Transition | Required reasoning |
|---|---|
| A starts, B supersedes A | Establish that replacement is intended. For independent requests, track separate identities. For replacement, only the current operation owns results, errors and completion flags. |
| A is cancelled or finishes after disposal | Check callbacks as well as transport cancellation. Confirm the disposed instance cannot update a newly mounted screen. |
| Save is pending and the draft changes | Determine which revision the response acknowledges. Do not discard edits made after submission. |
| An optimistic edit fails after a newer edit | Roll back only the rejected operation or reconcile against authoritative state. Restoring an entire stale snapshot can overwrite a later success. |
| A mutation times out | Distinguish unknown completion from rejection. Inspect repeat semantics and reconciliation before retrying. |

For timers, listeners, subscriptions and observers, locate creation and disposal on the same owner. Check cached or hidden views separately from destroyed instances. Exercise repeated entry and exit and count effects from one event.
