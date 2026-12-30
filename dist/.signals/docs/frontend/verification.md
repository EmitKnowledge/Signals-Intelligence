# Frontend verification

Choose evidence by the claim being made. Start at the lowest layer that can detect the regression. Move outward when the remaining risk depends on rendering, navigation, a real service or the delivered artifact. Apply the [frontend guardrails](guardrails.md) at every layer.

| Changed boundary | Focused check | What remains unproved |
|---|---|---|
| Mapper or state transition | Supply representative inputs. Capture the serialized request, mapped values, error and next state. Include omitted, false, zero, empty or null where distinct. | A transport stub can bypass interceptors, binding and rendering. |
| Component | Render with the application's relevant providers. Activate controls through their accessible names. Observe pending, validation, success, dismissal and recovery as applicable. | A simulated DOM cannot establish actual layout, focus traversal across the page or native behavior. |
| Running UI | Enter through the affected route in a supported runtime. Exercise navigation, keyboard or touch and responsive behavior. Observe visible state and outgoing requests. Record any interception. | A substituted response establishes how the UI handled that fixture. The live route, session and storage still need separate evidence. |
| Connected operation | Use the actual client configuration and approved test host. Verify dispatch, identity, binding, result and visible outcome. For persisted changes confirm the effect independently through an authorized read. | A local host may differ from the deployed gateway, asset version or worker configuration. |
| Delivered assets | Identify the built revision, base path and serving configuration. Load the relevant route directly, navigate and refresh. Check fetched chunks, styles and cache behavior. | A local preview covers that artifact under its preview server. Only evidence from the named deployment covers its routing and cache policy. |

## Select the right extent

- **Text or presentation.** Check the affected locale, accessible label and wrapping in context. Include narrow widths for long labels. Skip unrelated services and publication unless delivery itself changed.
- **Interactive behavior.** Pair a focused component check with running UI evidence when keyboard order, actual layout, history, focus restoration or native events matter. A screenshot alone cannot establish operability.
- **Client contract.** Check the final wire representation against independent contract evidence. Use controlled faults for difficult branches. Add connected verification when compatibility, authorization or persisted effects are part of the claim. See [API consumption](api-consumption.md).
- **Visual consistency.** Use the [shared baseline and variant inventory](ui-consistency.md). Compare equivalent screens at the same width, density, theme and state. Verify token bindings as well as rendered dimensions, colors and interaction states. For an exception check that an unaffected consumer retains the default.
- **Shared infrastructure.** Select representative consumers of a changed transport, router, theme or component. Explain the selection. Include different entry points or rendering modes only where they exercise distinct behavior.
- **Delivery.** For changes to bundling, server rendering, route fallback, caching or asset paths, verify the production build under the intended path. Separate build success, local serving and deployment observations.

## Assess existing coverage

Trace each claim to the test that actually ran. Check collection filters, skipped cases, conditional returns, pending promises and retries. Confirm the test reached the intended branch with the relevant actor and input. A setup-only test, unconditional assertion, unused stub or snapshot of an unrelated element leaves a gap even when the runner passes.

Ask what would happen if the expected behavior disappeared. For example, a test that mounts an editor, stubs a denial and checks only that the editor exists would still pass if the denial message vanished. Look for the displayed message after the attempted action. For a prohibited change, distinguish a local assertion that no request was sent from evidence that the server rejected a request and left the record unchanged.

## Decide completion

1. Identify applicable acceptance criteria, required builds and mandatory suites from the ticket, target configuration and CI policy. Check the actual revision, artifact, job selection and results. Resolve missing evidence explicitly, including jobs skipped by filters. Avoid inventing extra release requirements for a narrow check.
2. For a changed public contract, match UI and host evidence by compatible revisions, operation, actor, input and expected outcome. A successful privileged request cannot establish guest behavior. Record mismatches and retain valid independent results.
3. Mark the requested scope complete only when all applicable requirements have supporting evidence. Keep it open for any required failure, blocked check, missing assertion, unresolved intermittent failure or skipped job. Identify what is needed to close each gap. A missing check alone does not establish a product failure.

## Interpret evidence

When a result conflicts with another layer, identify the earliest boundary where inputs, environment or outputs differ. A passing mapper beside a failing UI can indicate a missing provider, stale state or a transform after mapping. Inspect that boundary before assigning a cause. Report a reproducible symptom even when attribution remains uncertain.

Record the smallest reproducible example and the first meaningful failure. A failed test setup can block an action without establishing a product defect. If a clean rerun passes, preserve both observations and investigate shared state, ordering, clocks and fixture lifetime. Report what was actually observed for each target.
