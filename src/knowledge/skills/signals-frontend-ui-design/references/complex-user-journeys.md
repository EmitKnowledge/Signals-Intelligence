# Multi-step journeys and draft recovery

Map the current step, required inputs, allowed transition, persisted state, local draft and return point. Identify which decisions change downstream validity. Keep progress accurate when steps are conditional.

## Transition decisions

| Event | Design questions |
|---|---|
| Enter or resume | Which user and record own the draft? What is restored, expired or unavailable? Where does focus start? |
| Next or direct step link | Which prerequisites must pass? Show the first actionable error and preserve valid inputs. Explain unavailable steps without exposing restricted details. |
| Back or earlier answer changes | Which later answers remain valid, require revalidation or must be cleared? Explain consequential loss before it occurs. Recompute reachable steps and progress. |
| Cancel, close, sidebar switch, history, refresh or external exit | Compare each available exit. State what is retained or discarded, how the user can stay, and the destination and focus after leaving. Flag unresolved loss policy. Avoid promising reliable interception of every exit. |
| Save or finish | Distinguish draft saved, submission acknowledged and operation completed. Protect against repeat activation, reconcile timeouts and retain recoverable input on rejection. |
| Interruption or identity change | Account for session expiry, permission changes, concurrent updates and late responses. Never restore another person's draft or reveal protected content. Confirm storage policy before proposing persistence. |

## Example walkthrough

A request has a delivery choice, address step and review. Switching from delivery to collection removes the address step. Update progress, move focus to the next valid heading and omit the inactive address from the review and submission. Whether to retain the address for switching back is a product and data-handling decision. Show the consequence before discarding an entered address.

Walk the forward path, change the earlier choice, return through history and attempt a stale resume. Confirm that inaccessible steps cannot be reopened, previous errors do not attach to a different choice, and only currently valid input is submitted. Include a recovery path when the confirmed service contract supports one.
