# Signals agent knowledge audit

## Executive assessment

The knowledge system is strong for greenfield Signals 4.x work: it correctly emphasizes built-in process families, lifecycle execution through Signals, explicit child-result handling, inward dependencies, thin HTTP adapters, typed faults, deliberate host composition, static-state test isolation, and the real limitations of current Web, cache, messaging, and recurring implementations.

It is not yet sufficient to make Codex produce consistently idiomatic code across the workspace. The largest risks are version handling for the 1.x–3.x production applications, an undefined security boundary, contradictory instructions about direct lifecycle-method tests, an inaccurate mental model of assembly discovery, and reliability requirements that have no canonical executable pattern. These gaps can yield uncompilable code, security inconsistencies, duplicate DI exports, or improvised outbox/lease implementations.

No `CRITICAL` finding was identified. Five findings are `HIGH`, seven are `MEDIUM`, and three are `LOW`.

| Severity | Count |
|---|---:|
| CRITICAL | 0 |
| HIGH | 5 |
| MEDIUM | 7 |
| LOW | 3 |

## Scope and method

The first pass was read-only. It covered:

- `AGENTS.md`, all documents under `agent/`, all architecture and Signals topic documents, all skills, all pattern cards, the approved classification, canonical/legacy examples, and the supporting analyses.
- The checked-in Signals 4.x source for process lifecycle, Web routing/binding, results, DI discovery, authorization, distributed execution, recurring execution, caching, configuration, and provider behavior.
- The current Signals Boilerplate and the Signals package cohorts used by Production Projects A–K.
- Navigation integrity. All local Markdown link targets checked during the audit resolve.

No existing knowledge-base file was changed during that pass. This report is the first content written.

## Findings

### HIGH-01 — The version gate is unresolved and cannot be followed for most production work

**Categories:** CONTRADICTION, STALE PATTERNS, INCORRECT SOURCE PRECEDENCE, NAVIGATION FAILURES

**Location:** `AGENTS.md:3, 29-32, 38, 75`; `agent/source-precedence.md:7-9, 17-23`; `analysis/human-review-required.md:27-33`; `approved-pattern-classification.md:565-574`; Production Projects' `.csproj` package references.

**Problem:** The root instructions govern both new and changed code and require the exact Signals version to be verified, but the only checked-in framework source and framework-facing topic set describe 4.x. Every inspected production application uses Signals 1.x, 2.x, or 3.x. The missing compatibility policy is explicitly left as a human decision in `analysis/human-review-required.md`, which is not part of the normal AGENTS/decision-tree path. The absolute prohibition on copying `LEGACY` shapes into new work also conflicts with the approved-classification instruction to use package-compatible 1.x APIs for new functionality inside a 1.x application when an upgrade is not in scope.

The precedence wording is also internally unsafe: human/repository guidance is numerically above verified runtime behavior, while the conflict rules later say runtime behavior wins. Product intent can govern desired behavior, but it cannot make an unsupported framework API execute.

**Why it matters:** A Codex agent changing any current production project can either apply 4.x-only rules to an older binary, refuse the only compilable version-compatible API as `LEGACY`, or silently infer old internals from current source. Web verbs/binding, attributes, DI lifetimes, error pipelines, message acknowledgement, and cache behavior are specifically version-sensitive.

**Recommended correction:** Make version selection the first explicit branch in `AGENTS.md` and `decision-tree.md`. Add an approved version-compatibility matrix for 1.x, 2.x, 3.x, and 4.x, with public API names, verified runtime differences, available evidence, and required compatibility tests. State clearly that package-compatible legacy syntax is permitted inside a legacy-version module when upgrade is out of scope, while it must not be propagated to 4.x modules. Separate immutable runtime precedence from normative product/architecture precedence, and link the unresolved version decision directly from the root navigation until it is approved.

### HIGH-02 — “Independently dispatchable” Core security has no operational definition

**Categories:** AMBIGUITY, UNDER-INSTRUCTION, ANTI-PATTERN COVERAGE

**Location:** `agent/decision-tree.md:117`; `docs/signals/authorization.md:17`; `patterns/duplicate-boundary-security.md:5-9`; `skills/signals-authorization/SKILL.md:21-42`; `agent/definition-of-done.md:10-18`.

**Problem:** The system conditionally requires coarse security on a Core process that is “independently dispatchable” and permits an edge-only exception for an “explicitly internal” process. Signals discovery makes scanned concrete processes mediator-resolvable, but the knowledge base defines neither independent dispatchability nor a mechanism that makes a process internal. It does not say whether a reusable child, a process reachable by `Mediator.Dispatch(Type)`, a process in a shared Core assembly, or any process in a host scan set is independently dispatchable.

**Why it matters:** Two reasonable agents can make opposite security choices from the same graph. One can omit Core protection and permit direct-host bypass; another can duplicate authentication/role attributes on every child and unintentionally change composition, Worker, or service-account behavior. This is a security boundary, not a naming preference.

**Recommended correction:** Define a concrete caller/trust classification: public entry process, trusted-host entry process, reusable secured child, and private implementation detail. Require a caller inventory for every Core process in scope and state the default when classification is uncertain. Define what evidence permits the internal-only exception (for example, no top-level host dispatch path, documented caller set, architecture test, and an explicit trust-policy record). Include a security matrix showing which checks run at API, Core `Auth`, repository scope, distributed `Work`, and recurring execution.

### HIGH-03 — The root ban on direct lifecycle calls contradicts the testing guidance

**Categories:** CONTRADICTION, AMBIGUITY, MISSING TEST REQUIREMENTS

**Location:** `AGENTS.md:68`; `agent/anti-patterns.md:10-13`; `docs/architecture/testing-architecture.md:50-67, 120-142`; `docs/signals/testing.md:30-38`; `skills/signals-testing/SKILL.md:38-43`.

**Problem:** `AGENTS.md` says never call `Auth`, `Validate`, `Handle`, `Map`, `Work`, or `Sync` directly. The testing documentation explicitly permits narrow direct lifecycle tests and requires `Work` and `Sync` behavior to be tested separately. This is especially consequential for `Work`: the framework's background execution interface and executor are internal, so an application-level unit test commonly has to call public `Work` directly unless it goes through a real channel/bootstrap integration.

**Why it matters:** An agent cannot obey both rules. It may skip useful isolated tests, claim that `Work`/`Sync` cannot be tested, or overbuild every unit test as a provider integration. Conversely, reading only the testing page could lead it to treat direct calls as complete pipeline proof.

**Recommended correction:** Scope the root prohibition to production orchestration: application code must not invoke lifecycle methods directly. Explicitly allow direct lifecycle calls in narrow unit tests, while stating that they do not prove attributes, handlers, context attachment, serialization, acknowledgement, scheduling, or pipeline order. Define the minimum paired integration test for each direct `Auth`/`Validate`/`Handle`, `Map`/`Work`, and `ShouldExecute`/`Sync` test.

### HIGH-04 — “Exact marker assembly” guidance hides the transitive `[Export]` discovery closure

**Categories:** CONTRADICTION, UNDER-INSTRUCTION, NAVIGATION FAILURES

**Location:** `docs/architecture/application-startup.md:49-82`; `patterns/executable-composition-root.md:5-9`; `docs/signals/dependency-injection.md:28-37`; `agent/decision-tree.md:123-126`; framework `Signals.Aspects.DI/SystemBootstrapper.cs:65-106` and `Signals.Core/Processing/Execution/ProcessRepository.cs:18-30`.

**Problem:** Architecture guidance repeatedly describes the marker list as the exact process/export graph. Actual discovery has two different closures: `ProcessRepository` discovers processes only from supplied assemblies, while `SystemBootstrapper.AutoRegister` searches supplied assemblies and their directly referenced assemblies for `[Export]` types. A supplied host assembly can therefore pull exports from adapter projects even when those adapter markers were intentionally omitted. The DI topic mentions referenced-assembly scanning, but it does not reconcile that behavior with the “exact scan list” rules or the canonical marker example.

**Why it matters:** Excluding an unused provider from the marker array does not necessarily exclude its export. A host that references two implementations can still register both and fail bootstrap, or register an unintended adapter. An agent following the canonical example will have the wrong model of startup composition and its architecture tests may validate only the roots rather than the resolved export closure.

**Recommended correction:** Document separate process-discovery, aspect-discovery, and export-discovery sets. Define the effective transitive closure for each. Require host project-reference hygiene in addition to marker lists, and make startup tests enumerate the actual registered export candidates reached through referenced assemblies. Update “exact scan graph” wording to mean a verified effective graph, not merely an explicit root array.

### HIGH-05 — Required outbox/lease behavior has no canonical implementation contract

**Categories:** UNDER-INSTRUCTION, AMBIGUITY, UNSUPPORTED RULES

**Location:** `agent/decision-tree.md:39-65`; `skills/signals-distributed-process/SKILL.md:20-61`; `skills/signals-recurring-process/SKILL.md:20-61`; `patterns/compensation-without-durable-protocol.md`; `patterns/identifier-only-distributed-work.md`; `patterns/durable-recurring-poller-without-lease.md`; `analysis/human-review-required.md:1-25`.

**Problem:** The system correctly rejects Signals' built-in distributed/no-overlap mechanisms as sufficient for critical guarantees, but it then requires durable intent/outbox/ledger, deduplication, progress, reconciliation, or atomic leases without defining an approved implementation. The only directly relevant cards are classified `ACCEPTABLE` because they lack those controls. No canonical card defines transaction ownership, intent state transitions, dispatcher/claimer behavior, lease fencing/expiry, retry and poison states, idempotency keys, acknowledgement mapping, or recovery queries. The supporting analysis explicitly says the reliability tiers and workflow semantics still require human approval.

**Why it matters:** These are distributed-systems correctness mechanisms with several materially different designs. Codex will have to invent one, potentially creating a non-atomic “outbox,” an unsafe check-then-claim lease, duplicate external mutations, or state that cannot reconcile ambiguous outcomes. The result may satisfy the words of the checklist while remaining unreliable.

**Recommended correction:** Until the decisions are approved, require the agent to stop at a design decision rather than implement a guessed reliability protocol. Then add separate canonical patterns for: transactional outbox plus dispatcher, idempotent inbox/deduplication, durable step ledger/reconciliation, and atomic recurring claim/lease with fencing. Each should include ownership, schema/state machine, transaction boundaries, provider interaction, recovery semantics, code skeletons, and mandatory fault/concurrency tests. Tie each feature to an approved reliability tier.

### MEDIUM-01 — Specification-test bootstrap guidance disagrees with the source

**Categories:** CONTRADICTION, MISSING TEST REQUIREMENTS

**Location:** `docs/signals/testing.md:7-13, 30-33`; `docs/architecture/testing-architecture.md:39-48`; `skills/signals-testing/SKILL.md:38-40`; `skills/signals-validation/SKILL.md:53`; framework `BaseSpecification.cs:9-55`.

**Problem:** The architecture and skills correctly state that every `BaseSpecification` construction needs a minimally initialized `SystemBootstrapper`, including import-free specifications. The lower-level Signals testing page says to bootstrap first “when” imported properties are involved, which implies that pure `BaseSpecification` subclasses can be constructed without it. In source, both base constructors unconditionally call `SystemBootstrapper.Bootstrap(this)`.

**Why it matters:** A developer following the supposedly framework-authoritative topic can get a null-container failure in a simple specification unit test. The discrepancy also reverses the intended precedence: the detailed runtime page is less accurate than the architecture/skill summary.

**Recommended correction:** Make `docs/signals/testing.md` state unconditionally that all `BaseSpecification` subclasses require minimal bootstrap. Reserve “container-free” for predicates extracted to plain Domain functions/value objects. Add a small canonical fixture example and a failure test demonstrating construction before bootstrap.

### MEDIUM-02 — Completion requires tests in prose but not auditable execution evidence

**Categories:** MISSING TEST REQUIREMENTS, AMBIGUITY

**Location:** `AGENTS.md:44, 48-50`; `agent/definition-of-done.md:3, 31-43`; `docs/architecture/testing-architecture.md:217-228`; all skill `REQUIRED TESTS` and `COMPLETION CRITERIA` sections.

**Problem:** The knowledge base has good test categories, but no executable validation manifest or mandatory handoff format. “Applicable” items may be recorded as not applicable without an evidence standard; “relevant builds” and “required broader suites” are undefined per repository; and no rule distinguishes passed, failed, not run, unavailable, or intentionally skipped verification. There are no canonical commands for the framework, Boilerplate, or production cohorts.

**Why it matters:** An agent can truthfully claim prose-level completion after running only a focused unit test, or mark provider/startup/architecture coverage not applicable without showing why. Conversely, it can attempt an inappropriate full solution build and stop at a known unrelated restore issue.

**Recommended correction:** Add a versioned validation matrix or manifest that maps changed boundaries and repositories to exact build/test commands and environment prerequisites. Require the final handoff to list command, target, exit status, and skipped/blocked reason. “Not applicable” should include a short boundary-based justification. Define a safe fallback sequence when a broad suite is blocked: run the buildable project/focused suite, record the external blocker, and never report the blocked suite as passed.

### MEDIUM-03 — Built-in file import/export process families are absent from normal navigation

**Categories:** UNDER-INSTRUCTION, NAVIGATION FAILURES, ANTI-PATTERN COVERAGE

**Location:** `docs/signals/overview.md:15-23`; `agent/decision-tree.md`; `AGENTS.md:52-62`; `patterns/staged-file-processing.md`; `analysis/signals-framework-inventory.md:64`; framework `Processes/Import`, `Processes/Export`, and `Signals.Core.Extensions.Import/Export`.

**Problem:** The source contains `BaseFileImportProcess`, `BaseFileExportProcess`, file contexts, import/export contracts, and CSV/Excel/PDF extensions; production contains substantial `CsvFileExportProcess` and `ExcelFileExportProcess` use. The framework overview omits these from its process-family selection list, the decision tree has no file branch, there is no framework topic or skill for them, and the only card is an `ACCEPTABLE` application-level staged-file pattern.

**Why it matters:** Codex can reinvent parsing/export plumbing, place file handling in the wrong layer, or miss extension-specific configuration, mapping, result, licensing, memory, and testing constraints. It cannot discover the idiomatic built-in construct from `AGENTS.md` or the decision tree.

**Recommended correction:** Add import/export to the process-family overview and decision tree. Create a source-grounded file-process topic and either a dedicated skill or an explicit branch in API/data-access skills. Document when to use the built-in base/extension types versus a custom staged parser, required scan/configuration behavior, boundary placement, streaming/memory limits, `FileResult`, and version-specific package availability.

### MEDIUM-04 — The synchronous lifecycle has no approved bridge to modern asynchronous I/O

**Categories:** UNDER-INSTRUCTION, ANTI-PATTERN COVERAGE

**Location:** `docs/signals/overview.md:7, 58-64`; `docs/signals/process-composition.md:44`; `docs/signals/api-processes.md:50`; `docs/signals/messaging.md:31-44`; `agent/anti-patterns.md`.

**Problem:** The docs correctly state that process methods and subscriber callbacks are synchronous, but they do not define how application adapters should consume APIs that expose only `Task`-based I/O. There is no rule for `.Result`, `.Wait()`, `GetAwaiter().GetResult()`, `async void`, unobserved tasks, cancellation, timeout propagation, or thread-pool blocking. The anti-pattern catalogue does not cover these likely generic .NET substitutions.

**Why it matters:** A general .NET agent is likely to introduce an unobserved task, an invalid async override, or sync-over-async blocking with poor shutdown and failure behavior. This is particularly dangerous because Signals itself already discards the distributed publish task, so “fire and forget” can look framework-consistent.

**Recommended correction:** Add an approved sync/async boundary policy. At minimum prohibit `async void`, unobserved tasks, and ad hoc `.Result`/`.Wait()` in processes; require explicit timeout/cancellation semantics at adapters; and state the reviewed mechanism for async-only SDKs. If no safe application-level bridge is approved, require a host/framework change or an explicit exception decision rather than letting Codex invent one. Add tests for timeout, exception observation, and shutdown.

### MEDIUM-05 — Agent-facing cards link directly to documents that declare themselves provisional

**Categories:** INCORRECT SOURCE PRECEDENCE, UNSUPPORTED RULES, NAVIGATION FAILURES

**Location:** `patterns/operational-observability.md:11`; `patterns/staged-file-processing.md:11`; `patterns/tracked-notification-relay.md:11`; `analysis/pattern-candidates/README.md:45-49`; the linked candidate documents.

**Problem:** Approved pattern cards direct the agent to `analysis/pattern-candidates/*`, whose README says nothing there is canonical or finally classified and that candidate preferred approaches remain provisional. Those documents contain production-derived recommendations and unresolved human questions. The navigation therefore crosses from approved guidance back into a lower-authority evidence pool without an “evidence only” boundary.

**Why it matters:** A developer following an approved card can unknowingly elevate a provisional production synthesis into a mandatory rule, defeating the source-precedence policy and making future corrections difficult to localize.

**Recommended correction:** Move approved implementation detail into canonical `docs/` or the approved pattern card. If candidate links remain, label them explicitly as non-normative evidence and direct the agent back to the approved classification for decisions. Do not place a candidate document in “documentation to consult” for implementation.

### MEDIUM-06 — The root and decision-tree navigation do not cover several supported concern types

**Categories:** NAVIGATION FAILURES, UNDER-INSTRUCTION

**Location:** `AGENTS.md:52-62`; `agent/decision-tree.md:18-80, 121-144`; `patterns/index.md`; `skills/`.

**Problem:** The root navigation covers construct/layer choice, generic feature work, examples, anti-patterns, and completion. The decision tree covers HTTP, synchronous Core work, distributed work, recurring work, and storage/external access. Neither gives a direct route for direct messaging, framework storage, logging/auditing/benchmarking, localization, error-strategy configuration, caching-only work, file import/export, or host/configuration-only changes. Some topics exist under `docs/signals`, some only in analysis, and some have no specialist skill.

**Why it matters:** The instruction to “load only the relevant” document assumes the agent can discover it. For uncovered concerns, Codex must guess a topic, load the whole tree, or fall back to generic .NET patterns such as `ILogger<T>`, `IMemoryCache`, arbitrary background services, or raw file storage without first considering Signals aspects.

**Recommended correction:** Expand the AGENTS navigation table and decision tree with concern-based branches independent of trigger type. Add a compact framework-capability index mapping each supported aspect/process extension to its source-grounded topic, pattern, skill, host responsibility, and tests. Where no approved guidance exists, route to an explicit “source review/human decision required” outcome.

### MEDIUM-07 — “Current 4.x” claims have no revision or freshness boundary

**Categories:** STALE PATTERNS, UNSUPPORTED RULES

**Location:** all `docs/signals/*.md` headers and “current source” claims; `docs/signals/overview.md:58-64`; `agent/source-precedence.md:17-23`; `analysis/pattern-candidates/README.md:9`.

**Problem:** Runtime guidance links to mutable source paths and calls itself current 4.x, but records no reviewed commit, tree hash, package build, or per-topic last-verified revision. The most consequential rules encode implementation defects—GET/POST-only execution, route/binder caches, unobserved publish, returned-`Work` acknowledgement, cache expiry bugs, and MsSql locking gaps—that may change without a major-version change.

**Why it matters:** A later checkout or 4.x patch can fix one of these behaviors while the knowledge base continues to prohibit or require code based on the old implementation. Path-valid link checking cannot detect semantic staleness.

**Recommended correction:** Add a machine-readable provenance manifest with the reviewed Signals commit/tree, package versions, target frameworks, and topic-to-source/test anchors. Put a short applicability header in each runtime topic. Add a freshness check that fails when referenced source files change without re-review, and distinguish stable public contract from observed defect/workaround.

### LOW-01 — High-value rules are duplicated across too many normative layers

**Categories:** DUPLICATION, OVER-INSTRUCTION

**Location:** `AGENTS.md:64-75`; `agent/anti-patterns.md`; `agent/decision-tree.md`; `docs/architecture/*`; `docs/signals/*`; `patterns/*`; `skills/*/SKILL.md`.

**Problem:** Child-fault handling, GET/POST-only execution, trusted actor derivation, one export per contract, bootstrap-once, static-state isolation, and output-DLL scanning are repeated across root instructions, catalogues, topic docs, patterns, and skills. For example, child-result language appears in at least eleven agent-facing files and the Web verb limitation is repeated through the root, decision tree, anti-patterns, architecture, topic, pattern, skill, and testing pages.

**Why it matters:** Repetition increases prompt weight and creates multiple maintenance points. The lifecycle-test and specification-bootstrap discrepancies demonstrate that drift is already occurring. A model may treat wording differences as meaningful exceptions.

**Recommended correction:** Assign one normative owner per rule: runtime fact in `docs/signals`, architecture decision in `docs/architecture`, concise gate/link in `AGENTS.md`, and task procedure in a skill. Make patterns short references to obligations rather than restating them. Keep only genuinely universal, high-risk prohibitions in `AGENTS.md`.

### LOW-02 — A repository restore defect is embedded in the durable framework testing manual

**Categories:** OVER-INSTRUCTION, STALE PATTERNS

**Location:** `docs/signals/testing.md:48`; `analysis/signals-framework-inventory.md:185`.

**Problem:** The framework testing topic states that full-solution restore is currently blocked by an `11 ErrorHandling` versus `11 Error handling` path mismatch. This is a checkout-specific observation, not a Signals testing contract, and it has no verification date or automatic removal condition.

**Why it matters:** After the project path is fixed—or on a platform/configuration where it is not the active blocker—an agent may skip a valid full build because the durable manual says it is known to fail.

**Recommended correction:** Move transient repository health information to a generated/current validation-status file or audit note. Keep `docs/signals/testing.md` limited to durable framework behavior and link to the current status when choosing commands.

### LOW-03 — SpinLock scope is described inconsistently

**Categories:** CONTRADICTION, UNSUPPORTED RULES

**Location:** `analysis/signals-framework-inventory.md:26, 187`; `docs/signals/processes.md:5, 40, 48`; `docs/architecture/naming-and-namespaces.md:57`; framework `BaseProcess.cs:64-77`.

**Problem:** The inventory calls `SpinLock` “per-process-type,” while the topic calls it “per-process-name” and later says it does not coordinate other application processes. In source, the dictionary is static on the closed generic `BaseProcess<TResponse>` and keyed by mutable `Name`. Different process classes with the same response type and name can share a lock; the same logical process using a different result type or name does not.

**Why it matters:** The current simplification can mislead collision tests and in-process coordination assumptions, although the system correctly warns that the lock is not cross-host or durable.

**Recommended correction:** State the exact scope once: one dictionary per closed `BaseProcess<TResponse>` in the CLR, keyed by `Name`. Prohibit reliance on it for cross-process coordination unless response type/name identity is deliberately verified, and retain the stronger prohibition for cross-host correctness.

## Category coverage and strengths

| Audit category | Assessment |
|---|---|
| Contradictions | Material conflicts found in version handling, direct lifecycle testing, specification bootstrap, and scan-graph terminology. |
| Unsupported rules | Most 4.x runtime rules are well grounded. The main unsupported area is the jump from detecting reliability gaps to mandating an unspecified implementation, plus provisional candidate links. |
| Ambiguity | Security direct-callability and reliability protocol selection are the most material. |
| Over-instruction | `AGENTS.md` is reasonably compact, but its prohibition block repeats lower-level rules and one transient build defect sits in a durable manual. |
| Under-instruction | Version compatibility, outbox/inbox/lease implementations, file processes, and sync/async boundaries are incomplete. |
| Stale patterns | No obviously obsolete 4.x API pattern was found for the checked-in source, but unversioned “current source” defect workarounds and the restore note are high-risk staleness points. |
| Incorrect source precedence | Production evidence is usually correctly subordinated. The exceptions are version-policy conflict and approved cards linking back to provisional candidate material. |
| Duplication | Extensive; it has already produced observable drift. |
| Navigation failures | All checked local links resolve, but semantic navigation is incomplete for older versions, unresolved human decisions, file processes, direct messaging/storage, and several aspects. |
| Missing test requirements | Layer coverage is strong; execution evidence, per-repository commands, N/A criteria, and direct-versus-pipeline test rules need correction. |
| Anti-pattern coverage | Strong for alternative mediators, controllers, validation/result/repository frameworks, layer collapse, security, SQL, caching, messaging, recurring work, startup, and static tests. Weak for async/sync bridging and uncovered Signals aspects/extensions. |

Particularly strong and worth preserving:

- Source-first treatment of 4.x runtime edge behavior.
- Explicit warnings about fault results, `Fail(child)` propagation, composition non-atomicity, unobserved distributed publish, acknowledged faulted `Work`, provider-scoped no-overlap, and unsafe output caching.
- Clear Web/Core/contracts/adapters/host ownership and inward dependency direction.
- Good distinction between `CANONICAL`, `ACCEPTABLE`, and `LEGACY`, subject to the version-policy correction above.
- Layered test coverage and recognition of Signals process-wide static state.

## Recommended correction order

1. Resolve and publish the Signals 1.x–4.x compatibility policy and make it the first navigation gate.
2. Define Core process trust/direct-callability and fix the lifecycle-method testing contradiction.
3. Correct bootstrap discovery semantics and add resolved-graph tests.
4. Approve canonical reliability-tier, outbox/inbox, and recurring lease patterns before allowing Codex to implement them autonomously.
5. Add auditable validation commands/evidence requirements.
6. Close file-process, async-boundary, and aspect navigation gaps.
7. Add source provenance/freshness automation, then deduplicate the normative rules.

Until the first four corrections are made, the knowledge system should be treated as reliable guidance for scoped greenfield 4.x features, but not as a fully autonomous authority for legacy-version changes, security-sensitive Core reuse, or critical distributed/recurring workflows.
