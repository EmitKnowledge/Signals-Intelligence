# Cross-project observations

## Scope and caution

This comparison covers `Signals-Boilerplate` and Production Projects A, B, C, D, F, G, H, I, J, and K. There is no Project E in the workspace.

**FACT.** The checked-in framework source is mostly Signals 4.0.0/`net10.0` (Web 4.0.1). Production applications reference packaged Signals 1.x, 2.x, or 3.x. Their application code proves how those APIs were consumed, but current 4.x source does not prove the internal behavior of every older package.

**RECOMMENDATION.** Before final agent instructions rely on a subtle framework behavior for an older application, compare that package’s source/binary or run a focused compatibility test. This is especially important for web dispatch, background acknowledgement, DI lifetime, and error-pipeline behavior.

## Comparative baseline

Counts below are approximate direct class-pattern counts and are descriptive only. Frequency is not an endorsement.

| Application | Runtime targets | Signals cohort | API mix | Distributed | Recurring/no-overlap | Behavioral tests |
|---|---|---|---|---:|---:|---|
| Boilerplate | net10 | 4.0 | Explicit | 1 | 1 | Fixture only |
| A | net5 | 2.0 | Explicit + Auto + Proxy | 0 | 1 | None |
| B | mostly net5; companion net6/net8 | 2.0 | Mostly explicit | 13 | 36 | Small unit/real-SQL set |
| C | netstandard2.0/netcoreapp2.2 | 1.0 | Explicit, 1.x attributes | 2 | 0 | Cost/Tender integration tests |
| D | net8 | 3.0; test project on 2.0 | Explicit | 1 | 2 | Fixture only |
| F | net8 (vendored exceptions) | 3.0 | Explicit | 22 | 4 | Large live-integration set |
| G | net8 | 2.0 | Explicit + Auto + Proxy | 13 | 18 | None |
| H | net5 | 2.0 | Explicit | 1 | 10 | Trivial/commented tests |
| I | net5 | 2.0 | Auto-led + explicit | 0 | 4 | None |
| J | net5 | 2.0 | Auto + explicit + Proxy | 6 | 0 | None |
| K | netstandard2.1/net6 | 2.0 | Explicit | 6 | 2 | Fixture only |

References: each application’s `.csproj` files and the process classes summarized in its inventory.

## Repeated patterns

### Layering and dependency inversion

**FACT.** Every application separates entities, process logic, repository contracts, repository implementations, and executable hosts to some degree. Core/Domain process projects depend on repository interfaces; concrete repositories are `[Export]` implementations resolved through Signals property injection.

**OBSERVATION.** Two broad physical layouts implement that idea:

- top-level Common/Configuration/Infrastructure/Core/Clients or Hosts (Boilerplate, A, B, G, I, J);
- Common plus a large Domain group containing entities, processes, repositories, resources, and sometimes integrations (C, D, F, H, K).

**INFERENCE.** The layouts may reflect team/project-era preferences more than different runtime requirements. Neither layout can be declared correct from recurrence alone.

### Feature flow

**FACT.** The repeated feature skeleton is:

`HTTP request → API process/DTO sanitization → Continue/Core process → Auth/Validate/Handle → specification(s) → repository/integration → result`.

Examples include Boilerplate registration, A watchlist creation, C assembly creation, D alert creation, G online booking, and I shipping creation.

**OBSERVATION.** API processes usually protect the transport boundary and map identity/DTOs; Core processes own reusable business work. However, API `Validate` often returns `Ok`, and some Core `Auth` methods also return `Ok`. The three-stage shape is ubiquitous, but the location of actual rules varies.

### Specifications and mutation

**FACT.** All cohorts use `BeginValidation` and feature-specific `BaseSpecification` classes. Repository-backed specifications rely on `[Import]` injection. Imperative validation and normalization inside `Validate` also occur, especially in I’s shipping flow.

**OBSERVATION.** Some validation stages mutate input or process state: Boilerplate stamps company id, D stamps user id at the API boundary, and I normalizes shipping date/time. This makes validation more than a pure predicate in practice.

### DTO sanitation and placement

**FACT.** API input DTOs commonly implement `IDtoData` and Ganss.XSS sanitization. Boilerplate primarily places transport DTOs in Web and transient DTOs in Processes. C/F sometimes place request DTOs with Domain processes; I’s Auto APIs reuse Core DTOs directly.

**OBSERVATION.** DTO ownership is an unresolved architectural choice, not a consistent convention.

### Persistence and transactions

**FACT.** Dapper, DapperExtensions, SQLinq, and per-operation SQL connections recur across nearly every project. Boilerplate itself uses this model. B, C, D, F, G, and K have selected repository-local transaction support; A, H, I, and J show no general transaction mechanism in their primary repositories.

**OBSERVATION.** No inspected application exposes a general process-level unit of work across arbitrary repositories. Complex features therefore use one or more of:

- repository-local SQL transactions;
- a static/in-process lock (`SpinLock` or custom lock);
- ordered writes plus returned faults;
- compensating processes;
- eventual/distributed work.

**OBSERVATION.** These mechanisms solve different problems. A process-local lock does not coordinate multiple hosts; a repository transaction does not cover remote APIs; compensation does not ensure perfect reversal.

### Host/bootstrap stack

**FACT.** Autofac, NLog, file localization, in-memory cache, file configuration, FluentScheduler, and either MsSql or Service Bus messaging are the dominant aspect choices. Most hosts explicitly scan application assemblies and use static Signals/configuration bootstrapping. Many use the older ASP.NET Core `Startup` hosting model.

**OBSERVATION.** Database-backed configuration, security, auditing, and benchmarking appear only in subsets: F is the broadest aspect deployment; C/D/F/K use database security; F uses auditing/benchmarking; H/F mix file and database configuration.

### Distributed design

**FACT.** Most distributed processes map identifiers or small transient DTOs, then reload current state in `Work`. B user creation, H password reset, J submission, and K sponsorship confirmation illustrate this.

**OBSERVATION.** Identifier-only messages are a repeatedly strong boundary: they avoid serializing complete domain graphs and allow freshness/expiry checks. They do not provide idempotency, delivery acknowledgement, or transactional outbox semantics.

**FACT.** Background work commonly sends email/SMS, updates external systems, generates documents/invoices, or records notifications. Many work methods inspect some child results but ignore others.

### Recurring design

**FACT.** Recurring processes are concentrated in integration-heavy applications B, G, H, and F. They perform synchronization, cleanup, reminders, invoicing, or token/status maintenance. D separates alert creation from due-alert processing; A calls its own HTTP API from its one scheduled task.

**OBSERVATION.** `NoOverlapRecurringProcess` is frequently selected for integration jobs, but current 4.x default overlap protection is process-local. Older package behavior and production deployment multiplicity must be confirmed before inferring distributed mutual exclusion.

## Architectural differences and contradictory approaches

### Explicit versus Auto/Proxy API adapters

**FACT.** Boilerplate, C, D, F, H, and K favor explicit API classes. I favors Auto wrappers; J and G mix Auto with explicit/Proxy; A uses all three styles.

**OBSERVATION.** Explicit wrappers make boundary authorization, identity mapping, and response mapping visible. Auto wrappers remove repetition when Core DTO/result already match the API. Proxy wrappers formalize transformations. The repositories provide successful and risky examples of each, so frequency cannot select a universal default.

### Authorization placement

**FACT.** Boilerplate and K duplicate security attributes on API and Core/distributed processes. Many other flows protect only the API wrapper. I has no Signals auth attributes; A authenticates but has no Signals authorization attributes. J sometimes uses business participation specifications where a role attribute is absent/TODO.

**OBSERVATION.** These are contradictory trust models: reusable process defense, edge-only defense, application-rule authorization, or external trust boundary. They require product/security intent, not stylistic resolution.

### Repository/integration naming

**FACT.** A/B/I call remote adapters IntegrationRepositories. F/H use separate per-provider integration projects. G separates services and integrations but also has duplicate-looking integration projects under Core and Infrastructure. J’s integration implementation project is empty.

**OBSERVATION.** “Repository” sometimes means database persistence and sometimes remote-system access. A future knowledge system must use namespace/interface evidence, not the word alone, to infer side effects and transaction behavior.

### Failure strategy

**FACT.** G and F contain explicit compensation for failed booking workflows. Other processes return faults after partial multi-repository operations, or log and continue. I’s shipping process can swallow an escaping exception and continue; K ignores individual email results; D’s alert loop ignores child results.

**OBSERVATION.** The codebase contains both fail-fast and best-effort semantics, sometimes within the same feature. There is no single observed convention for whether a child fault aborts, logs, compensates, or is tolerated.

### Testing

**FACT.** B has focused unit and real-SQL tests; C has real Cost/Tender integration tests; F has a large live-integration suite. A/G/I/J have no test project. Boilerplate/D/K have fixtures without tests; H’s tests have commented bodies and unconditional assertions.

**OBSERVATION.** The nominal presence of a test project is not a useful proxy for coverage. The strongest tests explicitly isolate behavior or manage real test data, but they still cover a small portion of total process graphs.

## Apparent architectural generations

These are provisional cohorts, not canonical/legacy classifications.

### Apparent generation 1: Signals 1.x

**FACT.** C alone uses `[ApiProcess]`, `[SignalsAuthenticateProcess]`, `[SignalsAuthorizeProcess]`, netcoreapp2.2 hosts, and netstandard2.0 libraries. It also uses partial feature process containers and Domain-grouped repositories.

**INFERENCE.** These API names and targets are likely historical predecessors of the current abstractions. C’s specification and repository-transaction practices may still be valuable independently of its framework age.

### Apparent generation 2: Signals 2.x

**FACT.** A, B, G, H, I, J, and K use the current-style attribute names but 2.x packages. Their runtimes range from net5 to net8, and their physical architectures vary sharply. Auto/Proxy APIs are especially visible in G/I/J, while B/H/K remain explicit-led.

**OBSERVATION.** A Signals major version does not uniquely identify application architecture or runtime age. G’s net8/Signals2 combination is the clearest counterexample.

### Apparent generation 3: Signals 3.x

**FACT.** D and F target net8 and use 3.x packages. Both use Domain-grouped repositories/integrations; F further separates host process assemblies, enables auditing/benchmarking, and has a much larger integration surface.

**OBSERVATION.** Modern language/runtime use and Service Bus 3.0.2 appear together, but D’s test project still references 2.x Signals, showing incomplete cohort boundaries.

### Apparent generation 4: current source/Boilerplate

**FACT.** Current source and Boilerplate target net10/Signals4, use top-level Core/Infrastructure/Hosts in the reference application, and document guards, current pipelines, and known web limitations. Boilerplate’s executable example remains intentionally small and has no active tests.

**OBSERVATION.** “Newest” identifies the current reference, not proven correctness of every included choice. Current source itself exposes unresolved cache, web-routing, and distributed-delivery behaviors described in the framework/documentation inventories.

## Possible legacy approaches requiring confirmation

- **INFERENCE:** C’s 1.x attributes and netcoreapp2.2 hosting are likely migration candidates, but application constraints are unknown.
- **INFERENCE:** ASP.NET Core `Startup`, scanning every output DLL, and static bootstrap/configuration may be historical patterns; they remain the pattern shown by Boilerplate 4.x, so they cannot be classified as legacy from age alone.
- **INFERENCE:** Partial `*Processes` containers, `*Repository` names for remote APIs, and Domain folders containing infrastructure may reflect earlier conventions, but F uses several of them successfully on Signals3/net8.
- **OBSERVATION:** A’s self-HTTP recurring call with a global TLS validation callback is a possible legacy operational workaround and materially differs from direct mediator scheduling.
- **OBSERVATION:** Placeholder recurring processes, empty test fixtures, commented tests, and ignored child results recur. Their frequency may represent accumulated technical debt rather than intended style.

## Especially strong implementations

These are localized strengths, not blanket endorsements.

- **B — testable throttling:** `CampaignBuildTokenNormalizerTests.cs` isolates a deterministic component; `SendAggregatedEmailThrottleIntegrationTests.cs` creates and cleans real SQL state and verifies repeated-run behavior.
- **C — repository behavior tests:** CostItem/TenderItem tests exercise nontrivial persistence flows; AddAssembly’s specification chain clearly decomposes reference validity even though its final mapping has a defect.
- **D — state plus scheduler separation:** alert creation persists `NextRun`; a separate recurring process consumes due alerts.
- **F — explicit compensation and integration test breadth:** quick booking names its reversal path, and Servara/Economic/Pipedrive suites exercise live adapter behavior. The same feature also shows why large macros need strict fault-path review.
- **G — guarded public boundary and payment compensation:** `AntiSpamGuard`, slot locking, payment-order compensation, and separate post-payment distributed finalization form a coherent end-to-end design.
- **H/J/K — compact distributed messages:** background work reloads durable entities by id rather than carrying domain graphs.
- **A/J — explicit caching:** stable lookup keys and a refresh/invalidation process make cache dependencies visible in application code.
- **Boilerplate — clear contract/implementation direction:** Domain → Contracts → Processes with Infrastructure implementations and host composition is easy to navigate.

## Areas requiring human judgement

1. **Security boundary:** Should reusable Core processes duplicate auth attributes, rely on API edges, or express ownership/participation entirely as specifications?
2. **API wrapper choice:** Which conditions justify explicit, Auto, or Proxy processes? Production demonstrates all three without consensus.
3. **Transaction model:** Which feature invariants require repository transactions, process-level transaction support, compensation, or an outbox/saga?
4. **Distributed guarantees:** What delivery, retry, ordering, and idempotency semantics are expected from each channel/version and each `Work` implementation?
5. **Recurring deployment:** Are workers single-instance, and is process-local no-overlap sufficient?
6. **Failure handling:** When may child faults be logged/ignored, and when must they propagate or trigger compensation?
7. **DTO ownership:** Should transport DTOs live in Web, Core Processes, or a dedicated contracts assembly?
8. **Integration boundaries:** Should remote systems be called repositories, services, clients, or integrations, and how should their failure/transaction semantics be made evident?
9. **Configuration ownership:** Is split Core/Infrastructure/Clients configuration intentional, or should typed configuration be centralized as in Boilerplate?
10. **Testing baseline:** Which representative process, API, distributed, recurring, transaction, and external-adapter behaviors must be covered before a project can serve as a pattern source?
11. **Current framework discrepancies:** What is intended for custom binder placement, role-less authorization, unawaited distributed publish, background acknowledgement, output-cache identity, Redis invalidation, and MsSql concurrency?

## Provisional conclusion

**OBSERVATION.** The stable common denominator is process-based feature decomposition with DI-resolved contracts and convention-based hosts—not any one folder layout, wrapper type, transaction technique, or security placement.

**RECOMMENDATION.** The next phase should turn only human-confirmed intent plus source-tested behavior into Codex instructions. Production frequency should remain supporting evidence, never the deciding rule.
