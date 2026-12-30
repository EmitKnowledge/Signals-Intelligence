# Nuxt 2 and Vue 2

Check the resolved versions and active entry first. Apply the Vue sections to Vue 2 code. Apply Nuxt rules only to a Nuxt 2 host. An independently built widget in the same repository may have a different lifecycle.

## Vue 2 updates and ownership

- Trace observed data declarations and the actual write. For an observed object receiving a new key or an array updated by index or length, check whether the change notifies dependents. Look for the project's reactive setter, a splice or replacement of the observed value. Confirm the affected view reads that value before reporting stale UI.
- Check what happens when a component instance survives a route parameter change. Does the new identity invalidate the previous draft and request? With cached views, distinguish activation and deactivation from destruction.
- Follow props and emitted events through wrappers. Verify the actual model prop and event, forwarded listeners, slots and keys before assuming a newer framework's conventions.
- Inspect Options API hooks, built-in Vue 2.7 composition functions or the installed compatibility plugin as applicable. Match subscriptions to cleanup and trace any staged DOM update before judging focus placement.
- If Vuex is used, trace the actual namespaced action, mutation and getter. Check state initialization, reset and component-local drafts. An asynchronous action can finish after the active record or account changes.

## Nuxt 2 entry and rendering

1. Determine the active router, route overrides, middleware, layouts and rendering configuration. Verify registration and effective order for the relevant request. A page filename alone may not define its route.
2. Compare initial document load, client navigation and direct refresh. Follow the installed data hooks and store population. Check whether client initialization repeats a request or overwrites server-provided data.
3. For server-rendered paths check request-local state, serialized data and first-render consistency. Trace any browser API access through import evaluation, plugin registration and client-only lifecycle hooks. A client-only plugin does not establish that the entire application renders only on the client.
4. Trace the configured client, injected dependencies, translation helpers and error mapping on both execution paths. Check each independently published entry affected by a shared module.

When runtime evidence is unavailable, identify the specific route and transition that would distinguish competing explanations.
