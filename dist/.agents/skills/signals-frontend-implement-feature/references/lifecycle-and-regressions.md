# Lifecycle and regression checks

Select the transitions that can change this feature. Follow the actual runtime, including instances that hide, deactivate or switch identity without being destroyed.

## Establish ownership

Identify the view instance, resource key, request generation and draft revision where relevant. Determine whether each new action supersedes previous work or can complete independently. A cache may accept a response for one key while the active view must ignore it.

- Invalidate superseded work before switching records, closing a reusable dialog or starting a replacement. A record ID alone cannot distinguish two visits to the same record.
- Use existing cancellation or sequencing facilities. Verify ownership before applying success, failure, loading cleanup, notifications or focus changes. Ignore stale callbacks without swallowing errors for current work.
- Pair listeners, timers, subscriptions and observers with their owner. Bind stable handlers once per mount and release on disposal. For an open session, release on each exit including replacement. Use the same callback identity or returned disposer. Preserve other subscribers.
- For server rendering, isolate request-specific state. Check initial markup, client takeover and intentional refresh behavior. Avoid fetching or registering twice during initialization.
- For writes, distinguish ending a local wait from cancelling a server operation. Track which revision was acknowledged. Keep later edits intact and avoid replaying uncertain outcomes.

## Controlled checks

Use deferred results, controllable events and bounded assertions. Observe visible state and counts after callbacks settle. Isolate cases and restore temporary handlers.

| Scenario | Expected observation |
|---|---|
| Start A, close, reopen B, then settle A while B is pending | No A content, stale error, focus move or premature end to B's pending state |
| Resolve B, then resolve or reject A in separate runs | B remains visible with its own result or error. |
| Open A again before the first A completes | The newest visit owns the result even though the record identity matches. |
| Fail the current request and recover | The expected feedback appears and the next allowed action works. |
| Repeat entry and exit, then activate one event | One intended effect. After disposal no effects remain on that owner. Other live instances still respond. |
| Save a draft and edit again before acknowledgment | The earlier result cannot overwrite later edits or incorrectly mark them saved. |
| Change a shared default | Compare an existing default consumer and an explicit variant. Check theme, density, keyboard and layout at affected widths. |

Preserve the first failing observation and compare it with the same check after the fix. Distinguish a simulated owner from an actual rendered interaction.
