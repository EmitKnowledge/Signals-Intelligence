# Interaction patterns

Select relevant states only. Adapt the examples to the confirmed host behavior. A design walkthrough predicts behavior and does not establish runtime proof.

## Confirmation dialog

Use confirmation when the consequence warrants an interruption. Identify the target unambiguously. Check whether the existing modal handles naming, background interaction, focus containment and restoration. For a hard-to-reverse action propose initial focus on a safe choice. For lengthy content consider focusing the heading first.

Example proposal for archiving an item from its detail view. Assume an existing modal, a confirmed archive action and no guaranteed repeat safety. The exact copy and dismissal policy require agreement.

| Trigger | Visible response and allowed actions | Focus and exit |
|---|---|---|
| Open | Name the item, explain the known consequence and offer “Archive” and “Keep item”. | Move focus inside the modal to the safe choice. Keep Tab and Shift+Tab within the modal. |
| Dismiss before submitting | Cancel, Escape and supported close controls leave the item unchanged. Specify backdrop behavior from host conventions. | Restore focus to the opener. |
| Confirm | Show progress, announce pending status and prevent repeat activation from keyboard and pointer. | Keep focus on a stable element. If dismissal is allowed, show where the pending result remains visible. Closing cannot imply cancellation of the operation. |
| Definite rejection | Keep context and show an actionable error. Offer correction or retry only when supported. | Announce the error and preserve access to a safe exit. |
| Outcome unknown | Explain that completion is unconfirmed. Show a supported status check or recovery path. Avoid blind resubmission. | Keep the state discoverable if the dialog closes. Flag missing reconciliation policy. |
| Confirmed success | Update only the affected item and announce the result. | Restore focus to the opener if still present. Otherwise select a meaningful surviving target in the current view. |

On narrow screens allow the description and actions to wrap or stack in reading order. Keep the target and safe exit reachable with long translations. Avoid adding unrelated navigation after success.

## Form or inline editor

- Establish initial values, required fields, validation timing and whether leaving can discard a draft. Distinguish unavailable options from an empty selection.
- Associate feedback with the affected field. For several errors provide a route from the summary to each control. Preserve valid input and place focus where correction can begin.
- Decide what stays editable during submission. Prevent a late success from replacing newer edits. For conflicts preserve the local draft and distinguish reload, compare and overwrite according to supported policy.

## Navigation or selection

- Define the current destination, selected object and which filters, scroll position and focus survive back navigation. Distinguish a direct link from returning to a previously visited view.
- When data changes, distinguish loading, no matching results, access denial and service failure. Ensure earlier requests cannot replace the latest selection.
- Describe selection and focus when an item disappears. Keep actions reachable after a responsive change and specify how to return from a compact menu.

## Design handoff

Use the [handoff guidance](design-handoff.md) to connect each affected interaction to its owner and acceptance checks.
