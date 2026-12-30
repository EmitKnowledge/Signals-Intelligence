# Frontend performance evidence

Start from a user action and the work it causes. Compare the same route, build mode, data size, device conditions and cache state when measurements are available.

| Risk | Useful evidence | Countercheck |
|---|---|---|
| Repeated fetching | Request initiators and counts per navigation, edit or page | Separate intentional pagination, prefetch, retries and transport deduplication. |
| Rendering or computation | Affected component count, invalidation frequency, input size and repeated work | Check memoization, stable inputs, batching and visible list bounds. |
| Excessive data transfer | Request limits, payload size and rows actually rendered | Verify server caps and whether aggregation or export requires the full result. |
| Initial bundle growth | Before and after entry chunks, import graph and route loading | An installed dependency may be tree-shaken, externalized or already shared. |
| Retained work | Listener, timer or retained instance counts after repeated navigation | Check deliberate cache lifetime and teardown on final disposal. |

## Threshold for a finding

Report the affected interaction, the introduced work, its frequency and a supported consequence. A trace showing one extra request per row on a known 100-row page can establish amplification without a timing run. State what is proven and avoid invented latency estimates. A nested loop on a bounded list of three options rarely justifies a performance finding.

Use an existing budget or a comparable baseline. If meaningful impact depends on unknown traffic, list size or build output, describe the measurement needed. During read-only review use existing evidence or a permitted non-mutating probe. Do not install a profiler or run a build that alters the workspace.
