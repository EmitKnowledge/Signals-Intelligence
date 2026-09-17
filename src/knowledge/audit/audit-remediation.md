# Knowledge audit remediation

**Applied:** 2026-09-05  
**Source audit:** [knowledge-audit.md](knowledge-audit.md)  
**Scope:** All approved `CRITICAL` and `HIGH` findings. The audit contains no `CRITICAL` findings and five `HIGH` findings.

## Outcome

| Finding | Status | Remediation outcome |
|---|---|---|
| HIGH-01 | Closed | Added a first-step 1.x-4.x version gate, approved package-compatible legacy-major policy, cohort evidence/test matrix, and separate runtime versus normative precedence. |
| HIGH-02 | Closed | Defined four Core caller/trust classifications, a conservative default, an evidence-based internal-only exception, and a boundary security matrix. |
| HIGH-03 | Closed | Scoped the direct-lifecycle prohibition to production orchestration and defined mandatory paired pipeline/host proof for direct-stage unit tests. |
| HIGH-04 | Closed | Replaced marker-array language with the source-verified root-plus-direct-reference discovery model, distinct filters, project-reference hygiene, and effective-graph tests. |
| HIGH-05 | Closed by guardrail | Added a mandatory reliability decision gate. Agents must use explicit best effort or an approved repository protocol, otherwise stop before inventing outbox/inbox/ledger/reconciler/lease infrastructure. |

No application or framework source code was changed. `AGENTS.md` grew by one net line, from 75 to 76 lines; the added navigation entry was necessary to make the version gate discoverable from the root.

## HIGH-01 — Signals version gate

### What changed

- Added [signals-version-compatibility.md](../docs/architecture/signals-version-compatibility.md) as the normative gate before API selection. It now:
  - approves package-compatible APIs inside 1.x-3.x modules when upgrade is out of scope;
  - prohibits propagating legacy-major syntax into 4.x modules;
  - records observed public surfaces and evidence for 1.x, 2.x, 3.x, and 4.x without claiming unverified older internals;
  - requires exact package-cohort inventory, affected-host compilation, and behavior-specific compatibility tests;
  - stops changes when the host/test cohort is unknown, mixed incompatibly, or depends on unavailable internal behavior.
- Made the version gate step 0 in [decision-tree.md](../agent/decision-tree.md), before search and construct selection.
- Separated immutable runtime truth from product/architecture intent in [source-precedence.md](../agent/source-precedence.md). Exact-version source/package behavior now determines what can execute; product decisions determine desired behavior and upgrade scope.
- Changed [AGENTS.md](../AGENTS.md) only where root discoverability and the former legacy ban required it: one navigation row, an exact-version first workflow step, 4.x-only scope for `docs/signals`, and the legacy-major compatibility exception.
- Marked the proposed version policy resolved in [human-review-required.md](../analysis/human-review-required.md), while retaining the explicit residual uncertainty for unreviewed 1.x-3.x internals.
- Qualified the classification boundary in [approved-pattern-classification.md](../approved-pattern-classification.md), [source-precedence.md](../agent/source-precedence.md), and [signals-implement-feature/SKILL.md](../skills/signals-implement-feature/SKILL.md): `LEGACY` is not current-version precedent, but exact package-compatible legacy-major syntax is permitted through the version gate.

### Why

The previous rules could require 4.x APIs in older applications or prohibit the only compilable older-major syntax. The new gate makes version selection executable without pretending that checked-in 4.x source proves 1.x-3.x runtime behavior.

## HIGH-02 — Core process trust and direct-callability

### What changed

- Added the operational model to [authorization.md](../docs/signals/authorization.md):
  - public entry process;
  - trusted-host entry process;
  - reusable secured child;
  - private implementation detail.
- Defined the conservative default: a top-level host path, direct mediator caller, reusable caller set, or incomplete caller inventory makes the Core process directly callable for security design.
- Defined the internal-only exception as requiring all of: complete caller inventory; no route/Auto/Proxy/message/schedule/CLI/admin/lifetime entry; trust-establishing parents; repository-owned trust record; and an architecture/startup guard plus parent short-circuit test.
- Added a security responsibility matrix for HTTP API, Core `Auth`, repository scope, distributed `Work`, and recurring execution.
- Updated [duplicate-boundary-security.md](../patterns/duplicate-boundary-security.md), [signals-authorization/SKILL.md](../skills/signals-authorization/SKILL.md), the API branch in [decision-tree.md](../agent/decision-tree.md), [anti-patterns.md](../agent/anti-patterns.md), and [definition-of-done.md](../agent/definition-of-done.md) to use the same classifications and exception evidence.
- Aligned security classifications 3, 16, and L3 in [approved-pattern-classification.md](../approved-pattern-classification.md) so the detailed evidence no longer relies on the undefined “independently dispatchable” or “explicitly internal” labels.

### Why

Signals discovery makes processes in the effective host graph mediator-resolvable; namespace, C# visibility, or a single current caller is not a security boundary. The new classification prevents both API-only bypass and indiscriminate duplication of HTTP-user attributes onto Worker/service callers.

## HIGH-03 — Direct lifecycle calls in tests

### What changed

- Narrowed the root prohibition in [AGENTS.md](../AGENTS.md) to production orchestration and explicitly allowed direct public-stage unit tests only with paired mediated/host evidence.
- Added the paired-proof matrix to [testing-architecture.md](../docs/architecture/testing-architecture.md):
  - direct `Auth`/`Validate`/`Handle` requires mediated order, short-circuit, context, and applicable-handler proof;
  - direct `Map` requires mediated foreground publish/serialization proof;
  - direct `Work` requires background-host/provider deserialization, acknowledgement/fault, duplicate/retry, and shutdown proof;
  - direct `ShouldExecute`/`Sync` requires recurring wrapper/Worker gate, handler, logging/no-overlap, registration, and shutdown proof.
- Aligned [testing.md](../docs/signals/testing.md), [processes.md](../docs/signals/processes.md), [layered-testing.md](../patterns/layered-testing.md), [core-business-process.md](../patterns/core-business-process.md), [signals-testing/SKILL.md](../skills/signals-testing/SKILL.md), [signals-business-process/SKILL.md](../skills/signals-business-process/SKILL.md), and [anti-patterns.md](../agent/anti-patterns.md).

### Why

Application-level `Work`/`Sync` logic sometimes needs narrow direct testing because framework background executors are internal. The former absolute ban contradicted that need. The paired-proof rule permits useful unit isolation without misrepresenting it as lifecycle, pipeline, provider, or scheduling coverage.

## HIGH-04 — Effective bootstrap discovery graph

### Source verification

The audit correctly identified that marker-array guidance hid referenced-assembly discovery, but its statement that `ProcessRepository` scans only supplied assemblies was too narrow. Rechecking current 4.x source showed:

- [ReflectionsHelper.cs](<../../upstream/Signals/src/10 Core/Signals.Core.Common/Reflection/ReflectionsHelper.cs>) loads each supplied assembly plus its directly referenced assemblies.
- [ProcessRepository.cs](<../../upstream/Signals/src/10 Core/Signals.Core/Processing/Execution/ProcessRepository.cs>) uses that helper and filters concrete `IBaseProcess<>` types.
- [ApplicationBootstrapConfiguration.cs](<../../upstream/Signals/src/10 Core/Signals.Core/Configuration/Bootstrapping/ApplicationBootstrapConfiguration.cs>) uses the same one-hop set, then filters type full names to the `Signals` prefix for convention-selected aspect implementations.
- [SystemBootstrapper.cs](<../../upstream/Signals/src/05 Aspects/01 Bootstrapping and DI/Signals.Aspects.DI/SystemBootstrapper.cs>) independently inspects roots plus direct references for `[Export]` types without that namespace filter.

The documented model is therefore a one-hop root-plus-direct-reference closure for all three paths, with different filters—not root-only process discovery and not an unlimited recursive traversal.

### What changed

- Rewrote assembly discovery in [application-startup.md](../docs/architecture/application-startup.md) to define the three effective sets, one-hop boundary, consequences of omitted markers, and host project-reference hygiene.
- Required startup tests to enumerate actual process/export candidates from roots and direct references, assert required and forbidden types, and test each host graph separately.
- Aligned runtime facts in [dependency-injection.md](../docs/signals/dependency-injection.md), [processes.md](../docs/signals/processes.md), [overview.md](../docs/signals/overview.md), and [configuration.md](../docs/signals/configuration.md).
- Aligned implementation navigation and completion in [decision-tree.md](../agent/decision-tree.md), [implementation-workflow.md](../agent/implementation-workflow.md), [definition-of-done.md](../agent/definition-of-done.md), and [signals-implement-feature/SKILL.md](../skills/signals-implement-feature/SKILL.md).
- Aligned the canonical startup cards [executable-composition-root.md](../patterns/executable-composition-root.md) and [host-startup-and-lifecycle.md](../patterns/host-startup-and-lifecycle.md), the startup anti-pattern in [anti-patterns.md](../agent/anti-patterns.md), the architecture-test list in [testing-architecture.md](../docs/architecture/testing-architecture.md), and remaining exception language in [human-review-required.md](../analysis/human-review-required.md).
- Updated the detailed classifications in [approved-pattern-classification.md](../approved-pattern-classification.md) so patterns 10 and 31 describe explicit roots plus the verified effective one-hop graph rather than treating the marker list as the graph.

### Why

Omitting an adapter marker does not exclude the adapter when a supplied root directly references it, while references-of-references are not guaranteed. Composition therefore requires both explicit roots and project-reference hygiene, and tests must verify the effective graph rather than the marker array alone.

## HIGH-05 — Reliability protocols without an approved contract

### What changed

- Added [reliability-design-gate.md](../docs/architecture/reliability-design-gate.md) with exactly three allowed outcomes:
  1. explicit best effort with named accepted limitations;
  2. reuse of a repository-specific approved protocol after verifying its full contract;
  3. stop for a design decision before reliability infrastructure is implemented.
- Defined the required distributed decision fields: tier/effect policy, ownership/schema, state machine, transaction boundaries, operation keys, dispatcher concurrency, provider acknowledgement mapping, retry/terminal/dead-letter behavior, reconciliation, recovery/retention/observability, and fault tests.
- Defined the required recurring decision fields: replica/topology scope, atomic acquisition, owner and fencing token, renewal/expiry/release, durable cursor/attempt/poison state, time/shutdown/recovery, and two-instance/crash tests.
- Routed distributed and recurring branches in [decision-tree.md](../agent/decision-tree.md) to the gate and changed missing decisions into explicit stop conditions.
- Updated framework and architecture guidance in [distributed-processes.md](../docs/signals/distributed-processes.md), [recurring-processes.md](../docs/signals/recurring-processes.md), [messaging.md](../docs/signals/messaging.md), [feature-placement.md](../docs/architecture/feature-placement.md), [testing-architecture.md](../docs/architecture/testing-architecture.md), and [application-startup.md](../docs/architecture/application-startup.md) so they no longer authorize an invented protocol.
- Updated the directly relevant `ACCEPTABLE` cards [compensation-without-durable-protocol.md](../patterns/compensation-without-durable-protocol.md), [identifier-only-distributed-work.md](../patterns/identifier-only-distributed-work.md), and [durable-recurring-poller-without-lease.md](../patterns/durable-recurring-poller-without-lease.md) to stop at the gate for critical/restart-safe work.
- Applied the same gate to adjacent cross-boundary cards that otherwise still instructed an implementation: [tracked-notification-relay.md](../patterns/tracked-notification-relay.md), [create-aggregate.md](../patterns/create-aggregate.md), [repository-local-transaction.md](../patterns/repository-local-transaction.md), and [shared-external-client-base.md](../patterns/shared-external-client-base.md).
- Updated [signals-distributed-process/SKILL.md](../skills/signals-distributed-process/SKILL.md), [signals-recurring-process/SKILL.md](../skills/signals-recurring-process/SKILL.md), [signals-implement-feature/SKILL.md](../skills/signals-implement-feature/SKILL.md), and [signals-data-access/SKILL.md](../skills/signals-data-access/SKILL.md) to stop before guessed reliability infrastructure and run protocol-specific tests only after approval.
- Added explicit guessed-outbox/dedup/ledger/reconciler/lease anti-patterns in [anti-patterns.md](../agent/anti-patterns.md), a gate outcome in [definition-of-done.md](../agent/definition-of-done.md), and gate routing in [implementation-workflow.md](../agent/implementation-workflow.md).
- Kept the shared distributed-tier and recurring-topology decisions unresolved in [human-review-required.md](../analysis/human-review-required.md), now with direct links to the enforced gate.
- Added the same non-authorization warning to [approved-pattern-classification.md](../approved-pattern-classification.md) and routed its affected classifications (7, 11, 17, 21, local-transaction migrations, L8, and L9) through the gate, so detailed reliability targets cannot be mistaken for approval of a generic protocol.

### Why

The audit did not contain an approved outbox/inbox/ledger/lease design, and the production examples are classified only `ACCEPTABLE`. Implementing schemas, atomic transitions, fencing, acknowledgement behavior, or recovery from the former checklist would still require invention. The gate closes the unsafe autonomy gap without falsely declaring a generic protocol canonical.

## Validation performed

- Re-ran a finding-level assertion check for all five HIGH findings. It verified the version matrix and gate ordering, all four trust classifications and enforcement matrix, every lifecycle paired-proof row, all three discovery sets and one-hop limit, the root production/test distinction, and both distributed and recurring reliability stop conditions. Result: `all_high_finding_assertions_passed=8`.
- Checked every local Markdown file target in the knowledge base after modification: `1130` local links checked; all target files exist.
- Validated all `10` skill frontmatter blocks against the bundled `quick_validate.py` rules: YAML dictionary, allowed keys, required string `name`/`description`, hyphen-case name and length, and description constraints. All pass.
- The bundled `quick_validate.py` itself was attempted but could not import its undeclared `yaml` dependency (`ModuleNotFoundError`). An equivalent read-only validator using the available Ruby YAML parser ran the same checks successfully; no dependency was installed or repository state changed to work around the environment defect.
- Scanned normative documentation, patterns, decision tree, skills, and anti-patterns for the superseded phrases: ambiguous “independently dispatchable,” root-only/exact-marker discovery, absolute test-time lifecycle bans, and instructions to add an unspecified critical outbox/lease. No residual match remains in the remediated guidance.

## Deliberately not changed

- The seven `MEDIUM` and three `LOW` findings in the source audit are outside this remediation scope and remain open.
- No transactional outbox, inbox/deduplication, durable step ledger, reconciler, or fenced lease pattern was declared `CANONICAL`. Those patterns require the still-unresolved human decisions and repository-specific contracts listed by the reliability gate.
- The source [knowledge-audit.md](knowledge-audit.md) was not rewritten; this report preserves the original audit record and records the source-verified HIGH-04 refinement. [approved-pattern-classification.md](../approved-pattern-classification.md) received only the narrow HIGH-01 compatibility qualifier, HIGH-02 classification alignment, HIGH-04 effective-graph wording, and HIGH-05 reliability-gate warning described above.
