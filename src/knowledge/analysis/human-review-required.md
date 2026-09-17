# Human review required

## 1. Set the distributed-delivery reliability tiers

Until this decision is approved, enforce the canonical [reliability design gate](../docs/architecture/reliability-design-gate.md); do not implement a guessed reliability protocol.

- **Decision required:** Define which business effects may use the current best-effort distributed-process behavior and which require observed enqueue, retry/negative acknowledgement, idempotency, durable step state, an outbox, or reconciliation.
- **Options:** (a) one mandatory reliable envelope for all distributed work; (b) named tiers such as best-effort, retryable/idempotent, and business-critical/outbox-backed; (c) feature-local decisions without a shared tier model.
- **Proposed default:** Use (b), forbid financial/legal/contractual effects from the best-effort tier, and require a version/operation key plus replay test for every retryable or critical `Work` implementation.
- **Classification impact:** Determines when identifier-only `Map`/rehydration is merely `ACCEPTABLE` and what additional controls make a distributed workflow `CANONICAL`.
- **Why architecture does not settle it:** [`feature-placement.md`](../docs/architecture/feature-placement.md) requires idempotent rehydrated work and an outbox/ledger when intent must be durable, but the business criticality and delivery tier of each effect still require experienced product/Signals judgement.

## 2. Confirm recurring-worker deployment and recovery requirements

Until this decision is approved, enforce the canonical [reliability design gate](../docs/architecture/reliability-design-gate.md); do not implement a guessed claim/lease protocol.

- **Decision required:** For each recurring workload, confirm whether production can run multiple Worker replicas and what lease duration, retry/backoff, poison-item, timezone, and operator-recovery rules apply.
- **Options:** (a) durable atomic claim/lease for multi-instance jobs; (b) a formally enforced single-replica deployment for selected jobs; (c) a shared persistent/atomic `IRecurringTaskLogProvider` where that provider can prove the required exclusion and recovery semantics.
- **Proposed default:** Use (a), with bounded batches and per-item attempt/error/next-retry state; permit (b) only as a monitored deployment invariant.
- **Classification impact:** Determines when F-style durable pollers become `CANONICAL` and whether a particular process-local/no-overlap implementation remains `ACCEPTABLE` or becomes `LEGACY` for its deployment.
- **Why architecture does not settle it:** [`feature-placement.md`](../docs/architecture/feature-placement.md) requires a lease or persistent atomic provider for several Workers, but repository source does not establish replica counts, schedules, poison policy, or business recovery windows.

## 3. Define required, best-effort, and partial-success semantics per workflow

- **Decision required:** Identify which child effects are required for overall success, which are optional, and how partial success must be returned, persisted, alerted, retried, compensated, or reconciled.
- **Options:** (a) fail-fast unless a typed/persisted partial-result contract explicitly marks optional work; (b) permit catch/log/continue under a documented feature policy; (c) adopt shared orchestration/result types for workflow step outcomes.
- **Proposed default:** Use (a), add (c) for recurring or distributed multi-step workflow families, and prohibit an overall `Ok` that hides a failed required effect.
- **Classification impact:** Decides when G/F-style best-effort fan-out, compensation, and notification results are `ACCEPTABLE` versus `LEGACY`, and what makes composition `CANONICAL`.
- **Why architecture does not settle it:** [`layer-responsibilities.md`](../docs/architecture/layer-responsibilities.md) assigns the policy to Core and requires it to be explicit, but only an experienced domain/Signals reviewer can decide which real effects are required, reversible, contractual, or safely best-effort.

## 4. Signals-version migration policy for existing applications — resolved

- **Approved decision:** Preserve installed package-compatible APIs inside Signals 1.x/2.x/3.x modules when upgrade is out of scope, while using the canonical 4.x structure and APIs for 4.x modules. Do not mechanically rewrite legacy-major syntax during unrelated maintenance or propagate it into current-version modules.
- **Control:** Apply the [Signals version compatibility gate](../docs/architecture/signals-version-compatibility.md), which records cohort evidence and mandatory exact-version boundary tests. A feature-specific upgrade can still be selected explicitly, but it is not inferred from the size of the change.
- **Classification impact:** `LEGACY` describes the target for current-version new work; it does not ban the only verified package-compatible surface inside an older-major module.
- **Residual uncertainty:** Runtime internals for 1.x-3.x remain unproved by the checked-in 4.x source and require installed-package evidence or focused compatibility tests.

## 5. Approve host discovery and rolling-lifecycle exceptions

- **Decision required:** Identify any executable whose scan graph intentionally supports extension-by-name/prefix rather than explicit marker assemblies, define its duplicate/export compatibility rules, and set Worker drain plus Web/Worker serializer compatibility requirements for rolling deployment.
- **Options:** (a) explicit marker roots plus project-reference hygiene for every host; (b) controlled exact-name/prefix roots for a declared extension host with effective-graph startup/architecture tests; (c) retain broad output-directory scanning and rely on deployment packaging.
- **Proposed default:** Use (a) and test the current root-plus-direct-reference process/aspect/export closure; permit (b) only for a documented extension contract that tests the resolved set and rolling serializer compatibility. Require bounded graceful drain/close for Workers according to provider and operational guarantees.
- **Classification impact:** Determines whether a host-specific discovery variant remains `ACCEPTABLE` under classifications 10 and 31 or falls under the broad-scan/Worker-lifecycle `LEGACY` classifications.
- **Why architecture does not settle it:** [`application-startup.md`](../docs/architecture/application-startup.md) defines the current one-hop discovery closure and prefers markers plus reference hygiene, but still permits controlled prefix roots. Production source does not establish which graphs are intentionally extensible, which rolling versions interoperate, or which Workers require immediate versus bounded shutdown.
