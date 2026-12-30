# Scenario procedures

Use only the procedures that exercise the changed behavior. Prefer existing fixtures with known ownership and a reversible lifecycle. Keep test data unique per run and restore routes, clocks, storage and mock handlers between cases.

## Overlapping reads

1. Hold request A open. Change the selection to start B. Match the requests by their actual parameters.
2. Resolve B first. Check the selected value, visible result, error region and busy indicator.
3. Complete A once successfully and in a separate run with an error. Wait for completion handling before asserting B still owns the screen. Also finish A while B remains pending and check that B retains its busy state.
4. If cancellation prevents delivery, observe cancellation and use a controlled adapter to exercise an already queued completion. Label that branch simulated.

Wait for specific observable transitions with a finite timeout. Capture the last state, relevant request count and unmatched requests on timeout. Avoid relying on global network silence when polling is expected.

## Submission and recovery

- Hold the first response. Attempt a second activation through another supported input path. Count outgoing mutations. Check pending feedback and whether editing remains possible.
- Reject with field validation or conflict. Verify the draft, error association, focus and permitted recovery. A session rejection should follow shared session handling. Check that recovery cannot silently repeat a mutation.
- Simulate loss of the response after acceptance using an isolated handler. Record attempts separately from accepted effects. Check that the user sees uncertainty and can reconcile before repeating. A simulated acceptance proves only the fixture's behavior.
- For authorized connected verification, use a disposable record and an approved read path to confirm the final state. A queued acknowledgment requires separate completion evidence if completion is claimed. If isolation or cleanup is uncertain, stop the affected write.

## Interaction and layout

Start at the actual entry point. On desktop, reach the control with the keyboard, check its accessible name, activate it and verify focus after errors, close and back navigation. For overlays check focus containment where modal and return to a usable trigger. Include escape or cancellation when supported.

On a narrow mobile viewport, use representative long content and the relevant input mode. Check clipping, horizontal overflow, scroll reachability, obscured actions and validation feedback. Repeat at a relevant desktop width or either side of a changed breakpoint. Record dimensions, zoom and input method. Distinguish viewport emulation from physical device evidence. Check an actual device when the claim depends on its keyboard or platform behavior and access is available.

## Rendering and lifecycle

Select the affected entry paths from the application. Compare observations against its documented refresh, cache and state ownership rules.

| Path | Procedure and expected observation |
|---|---|
| Server rendering and hydration | Capture initial markup and server data loading, then let the client take over. Compare selected values, content and focus before and after. Record hydration warnings and count reads on both sides. Separate intentional revalidation from accidental duplicate loads. Check that one activation produces one action. |
| Embedded widget | Mount, use, dispose and remount in the same host. Resolve a pending read from the old instance. Check that it cannot update the replacement. Count handlers or observable callbacks after one action. Where supported, mount a second instance and confirm state stays isolated. |
| Navigation and state | Change a filter or draft, navigate away, then return through history. Compare with a direct URL and a full refresh. Verify which values, scroll position and focus should persist or reset. Switch record identity and check that previous data cannot appear under the new selection. |

## Published application

Confirm artifact identity before comparing environments. Load a nested URL in a fresh session, refresh it, then navigate to a lazily loaded screen. Inspect asset URLs, content types and runtime errors. An HTML fallback returned for a script can have a successful status. If caching changed, compare clean and previously loaded sessions without clearing shared caches. Capture the affected revision and serving path. Do not deploy as part of inspection.

## Report results

Give the revision or artifact, target, relevant runtime, fixture or actor class, command or manual steps, expected and observed result, and any substituted dependency. Share common setup once. Give each independent claim a status.

| Status | Meaning |
|---|---|
| Passed | The check executed and the expected observation occurred at the stated boundary. |
| Failed | The check ran and contradicted the expectation. Describe the observed failure and distinguish test defects from product defects. |
| Blocked | A required prerequisite prevented a meaningful check. Name it and the next safe action. |
| Not run | The check was skipped or outside the selected scope. State why if relevant to the decision. |

If a suite passed but omitted the required assertion, record the suite result and mark the missing behavioral check **Not run**. Use **Blocked** when an identified prerequisite prevented the check. For a completion decision, summarize required gaps and retain unrelated passing results.

Example for a save flow in a local test build with intercepted requests and no approved host available:

| Claim | Result | Observation |
|---|---|---|
| Success feedback | Passed | One simulated success closed the editor and updated the list. |
| Conflict recovery | Failed | A simulated conflict cleared the draft instead of preserving it. |
| Persisted effect | Blocked | No isolated host was configured. Verify with a disposable record and independent readback. |

Keep the failure visible even when other checks pass. State the limits of each result. Omit unrelated layers.
