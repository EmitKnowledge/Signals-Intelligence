# Data-intensive interfaces

Start with the decision users make from the data. Identify record identity, permissions, available actions and whether sorting, filtering, counts and page boundaries belong to the client or service.

## Results and filters

- Put identifying values and primary actions first. Preserve column relationships, accessible headers, units, date context and sort direction. Reuse the standard table, toolbar, row density and pagination controls.
- Define search submission, active filters, clear/reset behavior, ordering and which changes return to the first page. Distinguish loading, refreshing previous data, no records, no matches, denied access and failure. Ignore obsolete responses and label any retained results.
- Keep essential comparisons possible at narrow widths. Choose column priority, a labeled detail view or contained horizontal scrolling by task. Keep focus, actions and selection reachable. Avoid dropping a distinguishing field in a stacked layout.
- After refresh or removal, keep the current page when valid. Define the next valid page and focus destination when the last row disappears.

## Selection and bulk actions

| Decision | Specify before presenting the action |
|---|---|
| Selection scope | Distinguish selecting eligible rows on this page from selecting all matching records. Name the scope, selected count, exclusions, mixed state and clear action. Avoid promising a total if it is unknown. |
| Changes during selection | Track stable identities. Decide what survives sorting, paging, refresh or a filter change. Make resets visible. Define whether later matches join the selection and how newly ineligible records are handled. |
| Confirmation | Show the actual affected set or scope, count when known and consequence. The service rechecks eligibility. Disable duplicate activation while pending and preserve selection on pre-submit dismissal. |
| Completion | Separate confirmed successes, skips, definite failures and unknown outcomes. Reconcile counts and show actionable reasons without exposing restricted data. Preserve recoverable choices and avoid resubmitting confirmed or uncertain items. |

Example: for twelve selected records, nine archived, two skipped and one rejected, show all three counts. Keep the rejected item identifiable and offer correction where supported. Announce the summary even if successful rows disappear. If only a batch acknowledgment exists, show pending status until completion can be established.

Check keyboard selection, changed filters during a pending read, a row losing eligibility before submission and partial completion on the last page. Leave cross-page semantics open when the contract or product decision is missing.
