# Frontend anti-patterns

Use these as hypotheses. Follow the actual consumer and look for an existing safeguard before recommending a correction.

| Suspected pattern | Evidence that makes it actionable | Smallest direction |
|---|---|---|
| Shared control knows one feature | A second caller starts an unrelated request or fails without a feature store | Pass the required value or action through the existing component contract. |
| Business rule duplicated in a view | A supported actor is blocked by stale local policy despite an authoritative allowed result | Reuse the existing capability source and preserve server enforcement. |
| Multiple mutable copies | A saved update or route change leaves another visible value stale | Derive the projection or define the draft synchronization point. |
| Watcher feedback | One edit triggers repeated normalization, requests or emissions without reaching a stable value | Make updates conditional or assign the side effect to one owner. |
| Partial request protection | Stale success is ignored but stale failure or cleanup changes current state | Apply the same identity check to all completion paths. |
| Unscoped optimistic rollback | A rejected change erases a later confirmed edit | Reconcile the affected revision and retain independent updates. |
| Persistent listener | Reopening a view makes one action trigger an increasing number of handlers | Dispose on the matching lifecycle transition. |
| Broad visual override | A feature style hides a control or focus indication on a different screen | Narrow the selector or use the design system's existing variant. |
| Unbounded work | A normal supported action now transfers or recomputes substantially more data | Restore the relevant bound or remove duplicate work after tracing its source. |

For component contracts see [component architecture](component-architecture.md). For ownership and timing see [state management](state-management.md). For impact thresholds see [performance evidence](performance.md).
