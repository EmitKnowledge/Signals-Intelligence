# Signals construct and placement decision tree

Run the version gate and then the search gate. This tree chooses among existing Signals constructs; it does not authorize creating one before searching.

## 0. Signals version gate

Inventory the exact Signals package cohort for every affected executable and test project, then apply [the version compatibility matrix](../docs/architecture/signals-version-compatibility.md).

- **Verified 4.x target:** use the 4.x runtime topics and current canonical structure.
- **Verified 1.x-3.x target, upgrade out of scope:** use only package-compatible APIs proved by exact-version evidence and boundary tests. A legacy-major syntax may remain or be added inside that module; do not export it as current-version precedent.
- **Unknown, mixed, or incompatible host cohorts:** stop construct/API selection until the package graph and upgrade/compatibility decision are explicit.

## 1. Search and reuse gate

1. Search by feature, business verb, result/error code, route, repository capability, and provider operation.
2. Trace all entry points and callers of plausible existing processes.
3. Decide:
   - **Existing process already owns the use case:** reuse it.
   - **Existing process owns a required independent sub-operation:** compose it with `Continue`/`ContinueWith`.
   - **Existing type is only a DTO/repository/provider operation:** do not mistake it for a use-case boundary; find or add the Core process that owns the decision.
   - **Step is private, pure, and needs no independent lifecycle/security/reuse:** keep it as a method or Domain behavior.
   - **No existing process owns a distinct reusable command/query/orchestration:** a new process may be warranted; continue below.

Do not extend an existing process when that would change its public/result contract, mix unrelated invariants, or make optional work required for existing callers. Introduce a distinct process or versioned contract instead.

## 2. What triggers the work?

### HTTP request

Use a Web-layer API construct, then delegate feature behavior to Core.

- Boundary derives actor/tenant, applies transport policy/security, validates transport shape, owns a stable public DTO, maps faults/results, or reads HTTP state → explicit `ApiProcess` (default).
- Mapping is essentially the entire boundary and fault/metadata mapping remains correct → `ProxyApiProcess` may be used deliberately.
- Core input/result is intentionally public, already safe under direct dispatch, and needs no actor derivation, policy, transformation, or typed response documentation beyond Auto's limitations → `AutoApiProcess` may be used deliberately.
- Static liveness or host-only diagnostic with no business behavior → a host-native endpoint may remain in Web.

For current Signals 4.x, declare GET for reads and POST for commands. Do not rely on `ANY`, shared method-dependent routes, or PUT/PATCH/DELETE process bodies.

Continue to a Core process for feature behavior. An API process is an adapter, not the reusable implementation.

### Synchronous non-HTTP or reusable work

Use a descriptively named Core `BusinessProcess` when the operation is a command, query, calculation, or orchestration that benefits from the Signals lifecycle or may be called from more than one entry point.

Use Domain behavior instead when the work is pure state/invariant logic with no orchestration, IO, process context, or independent Signals lifecycle.

### Foreground work followed by deferred work

Ask whether the caller may correctly receive success before the deferred effect succeeds.

- **No:** keep the required effect in the foreground or redesign the public contract; do not use a distributed process to conceal required completion.
- **Yes:** consider a Core `DistributedProcess` only if `Work` can be reconstructed from a small versioned identifier/operation-key message and made idempotent.

Then ask whether database-to-publish loss or duplicate/ambiguous effects are acceptable.

- **No:** apply the [reliability design gate](../docs/architecture/reliability-design-gate.md). Reuse a specifically approved repository protocol or stop at a design decision; do not invent an outbox, inbox, ledger, or reconciler from this checklist.
- **Yes, explicitly best-effort:** document that policy and still record/observe failures appropriate to the requirement.

Both publisher and Worker must scan the shared Core process/message assembly and use compatible serialization. Background `Work` must rehydrate and re-check durable invariants; it cannot rely on an HTTP principal or foreground attributes.

### Time-based work

Use a recurring process when time is the trigger for synchronization, cleanup, polling, reconciliation, or reminders.

- Put recurring business work normally in Core.
- Let Worker own scheduler/lifetime/bootstrap only.
- Use a host-process adapter variant only when schedule behavior is truly host-specific; it still composes Core.
- Do not use recurring work for a one-off action that must follow a particular commit; apply the reliability design gate for an approved durable-intent/queue design.

If overlap matters:

- one Worker process only and provider-scoped exclusion is sufficient → `NoOverlapRecurringProcess` may be enough after provider testing;
- multiple instances or restart-safe exclusion → apply the [reliability design gate](../docs/architecture/reliability-design-gate.md). Use only an approved atomic claim/lease or persistent atomic provider contract; otherwise stop at the design decision. The default no-overlap mechanism is not cluster-wide.

## 3. Which layer owns each piece?

| Question | Owner |
|---|---|
| Public route/method/binding, `IDtoData` sanitation, HTTP state, actor extraction, public DTO/projection | Web API process |
| Reusable command/query/orchestration, ownership/participation policy, expected outcome | Core Processes |
| Pure entity/value behavior and stable domain state | Core Domain |
| Storage/external capability required by Core | Core Contracts |
| SQL, Dapper maps/calls, database projection, local transaction | Infrastructure Repository |
| Provider HTTP/SDK/wire DTOs, response validation, throttling, technical retry/telemetry | Provider Integration |
| Typed configuration shape | Configuration |
| Configuration source/precedence, aspect selection, implementations, scan graph, serializer, lifecycle | Each executable Host |
| Schema evolution | Migrator |
| Boundary verification | Matching test project |

If one feature touches several concerns, add one feature slice across the owning layers. Do not collapse the concerns into Web, one “service,” or one large process.

Before implementing a process body, inventory its complete precondition set and express it through rule specifications: root/shape, referenced-resource existence, caller access/ownership, current state, relationships/conflicts/limits, and every complex business rule. Order dependent specifications as root/shape → existence → access/ownership → state → remaining constraints. Use a scoped existence/access rule when disclosure is forbidden, and preserve authorization fault semantics. `Handle` must not become the first or only place a required precondition is checked.

## 4. Should an existing process be reused or composed?

Reuse the same process as the entry operation when its contract, authorization, validation, side effects, and success meaning match the caller.

Compose a child process when it represents an independently reusable/secured/validated operation and the parent needs the full child pipeline. Use `Continue`/`ContinueWith`, then immediately:

1. inspect `IsFaulted`;
2. return/translate the fault for required work;
3. only then read the payload or start dependent effects.

Do not compose merely to split a long method. Do not use `Context.Mediator.Dispatch` when one correlation/stack is intended. Do not assume composed processes share transactions or prevent cycles.

Classify every child:

- **Required/fail-fast:** parent faults immediately.
- **Required/compensating:** persist enough state, run/check compensation, and surface ambiguous recovery.
- **Optional/best-effort:** record an explicit per-step outcome and define parent success semantics.

## 5. How should API exposure be structured?

Use this flow for non-trivial endpoints:

```text
bind + sanitize public DTO
-> validate transport shape
-> derive trusted actor/tenant/server fields
-> map allow-listed Core request
-> Continue to Core
-> check fault
-> map successful Core projection/result metadata
-> return public response
```

Public coarse authentication/roles belong on the endpoint. Classify every in-scope Core process using the caller/trust matrix in [authorization](../docs/signals/authorization.md). Treat any process with a top-level host path, direct mediator caller, reusable caller set, or incomplete caller inventory as directly callable and apply its required Core security. Use the internal-only exception only with the documented caller inventory and architecture test. Resource ownership/participation belongs in Core and must use trusted actor data; repository queries should enforce mandatory scope.

Use explicit absence/conflict semantics. Do not expose persistence entities/provider DTOs merely to avoid mapping. Treat endpoint namespace/class name as a route contract.

## 6. How should storage and external access be structured?

- Define the capability in Core Contracts using Core/provider-neutral types.
- Import it into Core through a settable `[Import]` property.
- Implement it outward and mark exactly one scanned implementation with `[Export]`.
- Verify that each host's explicit roots plus direct-reference closure include that export and no competing implementation; marker omission alone is not exclusion.
- Put a complete local aggregate invariant behind one repository method, one connection/transaction, and database constraints/atomic predicates.
- Execute application database operations through Dapper. Declare each SQL string inside the repository method that uses it; do not store SQL in fields, shared constants, query holders/catalogs, or separate files.
- Keep user filters separate from server-derived scope; allow-list identifiers, parameterize values, and use the same predicate for rows/count.
- Name remote adapters `Client`, `Gateway`, or `Integration` unless they truly provide repository semantics.
- Validate every provider response. Retry mutations only with an explicit idempotency/reconciliation design.
- When that mutation design is not already approved for the repository, apply the reliability design gate and stop before implementing retry infrastructure.

## 7. Final selection check

Before implementation, be able to state:

- why this construct is the narrowest built-in Signals choice;
- why each type belongs to its layer;
- which existing processes are reused and why any new process is necessary;
- how API security/mapping and direct Core safety work;
- which ordered rule specifications cover every required existence, access, state, and business precondition before `Handle`;
- what each child failure means;
- where local atomicity ends;
- how delayed/scheduled work handles duplicate, loss, overlap, partial completion, and shutdown;
- which approved reliability decision authorizes any outbox/inbox/ledger/lease protocol, or why the feature is explicitly best effort;
- which compatibility contracts and test boundaries are affected.

Then open the matching entry in [patterns/index.md](../patterns/index.md) and the smallest relevant skill.
