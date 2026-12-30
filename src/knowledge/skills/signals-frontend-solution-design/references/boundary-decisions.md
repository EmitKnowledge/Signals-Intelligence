# Frontend boundary decisions

Inspect only boundaries touched by the requested behavior. Identify the owner that can enforce each invariant and the consumers that rely on it.

## Select the change owner

| Evidence | Design decision | Regression to account for |
|---|---|---|
| A single view formats existing data | Reuse the established presentation and locale owner. Keep transport and domain values unchanged. | Different locale, long text, missing value or a reused formatter |
| A component emits intent and several features consume it | Keep feature policy in the feature. Check props, defaults, slots and emitted payloads before extending a shared component. | Consumers relying on omitted inputs, focus behavior or event order |
| Several routes share a cached record | Identify cache keys, authoritative revision, draft owner, subscribers and invalidation point. | An update for one record or tenant appears under another |
| Navigation or rendering changes | Locate route guards, server rendering, client takeover, host adapter, registration and disposal as applicable. | Refresh, direct entry, back navigation, stale completion or duplicate subscription |
| Request or response differs | Trace serialization, generated source, transforms and actual server binding. Identify the first divergence. | Other consumers, mixed deployed versions, structured errors or empty results |
| Delivery changes | Trace entry bundle, base path, gateway, asset version and cache owner. | Older client with newer server, lazy chunk failure or rollback |

## Trace the state transition

For each material transition record the starting identity and revision, trigger, pending owner, accepted completion, invalidation and next visible state. Define the effect of supersession on data, errors, busy indicators and focus. Keep the draft separate from confirmed state. Specify how cancellation of a local wait differs from cancelling a business operation.

For example, switching from record A to B while A loads may leave a request active. Identify which owner can verify the current selection before applying either success or failure. Include reopening A with a newer request. An identity check alone may still accept the earlier A response. Plan a controlled out-of-order check for this case.

## Resolve the public boundary

- **Existing operation fits.** Cite the client and operation. Show which input changes, where access is checked, how the result reaches consumers and what stays compatible.
- **Evidence disagrees.** Cite the conflicting client, schema, proxy or handler. State what can be resolved locally and what needs host evidence. Do not treat a generated method name as a public route.
- **An agreed contract must change.** Identify the shared owner, affected callers, deployment sequence and fallback. In a combined design put public behavior in the API section and reference it from the frontend. Preserve old consumers or describe the agreed migration.
- **Eligibility or effect is unresolved.** Separate the product decision from technical discovery. A cancellation request may mean withdrawing a pending request or reversing an accepted transaction. Identify the permitted actors and states that remain undecided. Do not prescribe a permission, route, optimistic update or automatic retry until supported.

For mutations distinguish local rejection, denial, conflict, known failure, queued acknowledgment and uncertain completion where applicable. Specify what the user can still see or edit, whether reconciliation is available and what proves the effect occurred once.
