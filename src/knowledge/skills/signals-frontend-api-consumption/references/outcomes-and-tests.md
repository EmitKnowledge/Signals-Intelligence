# Outcome and verification matrix

Select rows that apply to the operation. Inspect how the installed transport resolves or rejects each response before choosing a branch. The status examples below depend on the public contract.

| Situation | Expected handling | Observable proof |
|---|---|---|
| Successful data, empty result or no content | Distinguish an empty collection, a missing record and a documented bodyless success. Keep totals and continuation tokens. | Check rows, empty state, pagination and whether the decoder runs for an empty body. |
| Application fault in an HTTP success | Inspect the documented result discriminator before using the payload. Keep the operation failed. | No success notification, destructive navigation or optimistic commit. |
| Invalid or incompatible response | Reject missing required fields or unexpected content using existing boundary checks. | A malformed result cannot silently replace valid data with an empty state. |
| Field or business validation | Map stable field identifiers and known codes. Preserve input and provide accessible general feedback for unmapped errors. | Exercise nested errors, focus, retry after correction and localized fallback. |
| Session expiry or access denial | Use the shared session policy. Distinguish authentication recovery from denied access according to the contract. | Verify concurrent failures do not start a redirect loop, replay a write or expose old account data. |
| Stale revision or conflict | Keep the draft. Provide the approved reload, reconciliation or merge path. | Simulate another writer. Check that subsequent submission uses the new revision only after reconciliation. |
| Superseded or disposed read | Cancel where supported and ignore late data, errors and cleanup from obsolete requests. | Start A then B. Fail A while B is loading, then repeat with A finishing after B. Verify B owns data, error and busy state. |
| Repeated submit | Guard the mutation owner before dispatch. Account for native form, keyboard and pointer activation. | Assert one logical submission and count actual requests, including interceptor retries. |
| Timeout, disconnect or aborted write | Treat completion as unknown unless the server proves rejection. Use the approved lookup or idempotency protocol. | Simulate a committed write with a lost response. Check that recovery cannot create a second effect. |
| Transient failure or throttling | Apply an established bounded policy only for operations known to be repeatable. Honor documented retry delays and cancellation. | Verify attempt limit, stop on navigation and final feedback. Check transport and feature retries together. |
| Accepted background work | Display the confirmed stage. Follow the contract's status mechanism if available. | Acknowledgment alone cannot trigger a completed-state message. |
| File transfer | Match multipart fields or binary response handling. Check status and media type before saving data. Release temporary resources. | Exercise a valid file, a structured error returned to the download client and interrupted transfer. |

## Proof by boundary

- **Mapper** — Compare expected wire values for missing fields, nulls, false, zero, dates, repeated query keys and unknown enum values where relevant.
- **Client** — Capture the final request after interceptors without secrets. Confirm route, method, payload location, permitted credentials and response mapping.
- **UI** — Drive the normal interaction. Assert rendered state, retained input, retry eligibility and side effects using controlled response order.
- **Host** — Verify actual binding, identity, denial, processing, error mapping and observable effects. A client mock cannot establish these facts.

When a layer cannot be exercised, state the missing evidence and the specific check that would close the gap. Never claim end-to-end verification from an isolated test.
