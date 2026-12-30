# Frontend review scenarios

Choose scenarios from the changed behavior. For each candidate, look for evidence that would disprove the finding before reporting it.

## State and interactions

| Change | Trace | Check before reporting |
|---|---|---|
| Search, filtering or record switching | Start A, finish B, then complete or fail A. Inspect data, error and busy state after each transition. | A request library may discard stale data while a local error handler or cleanup still updates the current view. Check every write. |
| Form submission | Follow keyboard, pointer and native submit paths while a request is pending. Check a rejected request and an ambiguous timeout. | Verify whether the form handler already suppresses duplicates. A disabled button alone does not cover every entry point. Distinguish duplicate requests from proven duplicate effects. |
| Dialog, drawer or conditional content | Open by keyboard, navigate, reject invalid input, dismiss and reopen. Locate focus after the trigger is removed. | Check the actual shared component and focus fallback. A component library may handle escape and return focus internally. |
| Navigation or session change | Open a deep link, switch account or tenant and revisit the old page through history. | Identify which state survives and whether cached values are keyed or cleared before rendering. |
| Shared component, theme or translation | Inspect a second caller, long labels, accessible names, disabled states and narrow layouts. | Verify actual inherited attributes, computed styles and fallback text. A static screenshot cannot establish keyboard behavior. |

## Contracts and hosting

| Change | Trace | Check before reporting |
|---|---|---|
| Client or API payload | Compare route prefix, method, omitted versus null values, date serialization, status and typed faults from the same operation. | Inspect client transforms, version aliases and gateway evidence. If the server is unavailable, identify the uncertain assumption. |
| List and export | Compare filters, sort, timezone and selected records across both request builders. | Establish whether the requirement is current page, all filtered results or explicit selection. Different pagination alone may be intentional. |
| Rendering and navigation | Compare direct entry, client transitions, server-rendered state and client initialization where present. | Trace actual route fallback and data reuse. A successful navigation within a running app cannot establish refresh behavior. |
| Asset delivery or embedded module | Follow the source entry through the build and publish rules to the host URL. Inspect mount, teardown and repeated initialization. | Require an emitted page only for a pipeline that generates one. Check whether deployment owns the asset mapping. |

## Calibrate the report

**Supported finding example** — P2, stale error replaces current results. In the changed search handler, success checks the active request ID but the rejection path writes to shared error state unconditionally. If A fails after B succeeds, the error branch hides B's valid results. Apply the existing ownership check to the rejection path. Test B succeeding before A fails and assert B remains visible.

**Coverage gap example** — The component test stubs its client. It proves the error message renders for a simulated conflict. The deployed server's conflict mapping is unverified. Without evidence of a mismatch, report the missing integration check separately.

**No finding example** — A dialog uses locally scoped styles and the existing shared focus manager. The change preserves its input contract and keyboard behavior. The absence of another project's global override stylesheet is irrelevant.
