# Testing architecture

## Canonical testing strategy

Use layered tests. No single test style proves pure business rules, the Signals execution pipeline, SQL/provider behavior, and the HTTP boundary.

The Boilerplate's `App.Tests.Integration` shows how to assemble a host-like Signals test bootstrap, but it contains no test methods. Treat it as scaffolding, not the canonical coverage target.

## Test project structure

```text
40 Tests/
  App.Core.Domain.Tests/
  App.Core.Processes.Tests/
  App.Infrastructure.Repositories.IntegrationTests/
  App.Integrations.<Provider>.ContractTests/
  App.Web.IntegrationTests/
  App.Worker.IntegrationTests/             # when scheduling/messaging is material
  App.Architecture.Tests/
```

A small solution may combine Domain and Process tests or combine boundary integration tests. Keep slow/live/destructive suites separately selectable even when they share a project.

## Test layers

### Domain unit tests

Test entities, value objects, normalizers, calculators, and pure policy functions without Signals bootstrap.

Prove:

- Invariants and state transitions.
- Boundary and equivalence cases.
- Determinism around time by injecting/passing a clock or instant.
- Serialization only when the Domain type is itself a compatibility contract.

These tests must not need a database, HTTP server, message channel, static configuration, or DI container.

### Specification tests

Call pure specification behavior directly, but do so after the collection's minimal Signals bootstrap: every `BaseSpecification` constructor invokes the static `SystemBootstrapper` even when the specification has no imports. To keep a predicate completely container-free, extract it into a Domain function/value object and let the thin specification delegate to it.

For a repository-backed specification, either:

- bootstrap a controlled Signals graph and replace/provide the imported dependency; or
- extract the pure predicate from the dependency lookup and test both pieces at their proper boundary.

Test the complete process-precondition inventory: root/shape, missing referenced resource, inaccessible resource, invalid current state, relationships/conflicts/limits, and every complex business rule. Prove dependency order and short-circuiting so access/state rules do not run against a missing entity and `Handle` causes no side effect after any failure. Test stop-first versus execute-all behavior where selected, authorization/non-disclosure semantics, and precise error/localization keys. Avoid secret-bearing specification inputs because Signals fault diagnostics may serialize them.

### Core process tests

Use `Mediator.For<TProcess>()` to obtain a fresh injected process and replace injectable properties with fakes, then execute with `.With(...)`. Use `Mediator.Dispatch` for a representative fully bootstrapped graph.

Test:

- Class authentication/authorization/guards when present.
- `Auth -> Validate -> Handle` short-circuit behavior.
- Every required input/business specification, including existence, access/ownership, current-state, and complex-rule failures in dependency order.
- Business validation before side effects.
- Trusted actor/tenant policy.
- Repository/integration contract calls and allowed mappings.
- Required child-fault propagation before payload access.
- Declared best-effort/compensation behavior.
- Typed faults and absence/conflict semantics.
- Result payload and metadata such as `TotalCount`.
- Idempotent repeat behavior for mutation/background flows.

Calling `Auth`, `Validate`, or `Handle` directly is only a narrow unit test of that method. It does not prove the Signals pipeline and must not be the only test for lifecycle/security behavior.

Direct calls to public lifecycle stages are permitted only in tests and require paired execution proof when the stage participates in changed behavior:

| Direct unit target | Minimum paired proof |
|---|---|
| `Auth` / `Validate` / `Handle` | A mediated `.With(...)`/dispatch test proving stage order, short-circuiting, injected context, attributes/handlers that matter, and no later side effect after a fault. |
| `Map` | A mediated distributed foreground test with a recording/real channel proving mapping occurs only after successful foreground execution and produces the expected serialized payload/identity. |
| `Work` | A background-host/provider integration test proving message deserialization, background context, returned-fault/exception acknowledgement behavior, duplicate/retry policy, and shutdown for the deployed provider. |
| `ShouldExecute` / `Sync` | A recurring wrapper/Worker integration test proving the gate, foreground handlers, logging/no-overlap provider behavior, schedule registration, and shutdown as applicable. |

The paired test may be one focused integration test covering several direct unit cases. If the required host/provider path cannot be exercised, report that boundary as unverified; do not call the direct test pipeline coverage.

### Repository integration tests

Run the real repository implementation against an isolated database/schema/container appropriate to CI.

Test:

- SQL mapping and type handlers.
- Parameterization and filter/order allow-lists.
- Mandatory tenant/ownership predicates.
- Stable order, paging, and count consistency.
- Not-found/conflict semantics.
- Database constraints.
- Commit and rollback of each repository-scoped transaction.
- Concurrency-sensitive invariants with concurrent calls where practical.

Each test owns its data. Use unique ids/tenants or a disposable schema/database, and clean up in `finally`/fixture teardown. Never depend on production-named configuration or shared mutable rows.

### Integration adapter contract tests

Test an external adapter against a local stub/fake HTTP server by default. Verify:

- Core request to provider-wire mapping.
- Authentication/header and endpoint construction without exposing secrets.
- Success and all relevant provider error/status shapes.
- Timeout/cancellation and retry classification.
- Redacted telemetry.
- Pagination/throttling behavior.
- Idempotency keys for mutations.

Keep opt-in live-provider smoke tests separate and clearly tagged. They prove provider compatibility, not every business branch. They require dedicated credentials/data and must not run in ordinary PR CI unless the environment is isolated.

### Web integration tests

Use `WebMediator.Dispatch(IHttpContextWrapper)` or a test-host path that reaches the actual Signals Web dispatcher. Build a real request context and inspect response status, headers, and body.

Test:

- Convention route and declared GET/POST method.
- Query/body/form/header binding as used.
- `IDtoData` sanitation, including nested strings.
- Authentication/authorization and trusted actor derivation.
- Rejection of client-owned server fields.
- Mapping and public response projection.
- Typed-fault to HTTP status/body mapping.
- File/native response behavior when used.
- Output-cache isolation when used.

Current Signals executes endpoint bodies only for GET and POST. Every mutation endpoint needs a test proving the body ran; do not assume a declared PUT/PATCH/DELETE works.

Route and binder caches are static and can be order-dependent. Do not create different method-specific process classes on the same route, and isolate test cases that alter route graphs.

### Distributed process tests

Cover three different things:

1. **Foreground process:** business authorization, validation, persistence, returned result, and transient mapping/cancellation decision.
2. **Background work:** rehydration, stale-state revalidation, idempotency/deduplication, child-fault policy, and partial progress.
3. **Provider integration:** real publish/subscribe, serializer compatibility, acknowledgement, duplicate delivery, retry/dead-letter behavior, and shutdown.

Do not conclude that messaging is reliable from an in-memory mock. In current Signals, foreground success does not prove the publish task succeeded, and the background bootstrap does not inspect a returned fault from `Work`. Critical delivery requires the fault/provider tests named by an approved contract selected through the [reliability design gate](reliability-design-gate.md); absent that decision, do not invent or claim outbox/ledger/reconciliation coverage.

### Recurring process and Worker tests

Test schedule profile separately from work behavior:

- `RunNow` safety and intended timezone.
- `ShouldExecute` branches.
- `Sync` success/fault and child-result policy.
- Checkpoint/cursor progression and resume after partial work.
- Bounded batches and poison-item behavior.
- No-overlap scope under the configured provider.
- The approved atomic claim/lease protocol across two Worker instances when required.
- Host startup registers each schedule/subscription once.
- Host shutdown closes providers and handles in-flight work.

The default no-overlap provider is process-local and lost on restart. A single-process test cannot establish multi-replica exclusion.

### Architecture tests

Automate the rules most likely to regress:

- Project-reference direction from [`dependency-rules.md`](dependency-rules.md).
- No ASP.NET/Dapper/provider SDK references from Core Domain/Contracts.
- No concrete repository/integration imports in Core Processes.
- Repository database calls use Dapper, and embedded SQL declarations are local to the repository methods that execute them.
- `ApiProcess` types only in Web/host-process assemblies.
- Every concrete process is the sole process declaration in a matching `.cs` file; process files and process class bodies declare no Domain entities, value objects, or domain records.
- Process class names are descriptive; unrelated operations do not reuse ambiguous generic names. Distributed/default channel names are unique in each Worker scan set.
- `[Import]` attributes occur on settable properties, never fields.
- Exactly one scanned `[Export]` implementation per contract.
- Public DTOs do not inherit persistence/provider wire models.
- Worker and Web tests enumerate the effective root-plus-direct-reference process/aspect/export candidates, contain required registrations, and exclude test/unused implementations.
- Distributed message types can round-trip under the shared serializer settings.

## Static-state isolation

Signals keeps substantial process-wide state:

- `SystemBootstrapper` container.
- `BaseConfiguration<T>.Instance` and providers.
- `JsonConvert.DefaultSettings`.
- Reflection, route, and binder caches.
- Per-process-name locks.
- Default recurring logs.
- Configured cache/channel/provider instances.

There is no public reset API for most of it. Therefore:

- Put all tests sharing one bootstrap in a non-parallel xUnit collection.
- Do not run two differently bootstrapped fixtures concurrently in one test process.
- Prefer a separate test process for Web, Worker, or provider graphs with different exports/configuration.
- Bootstrap once per compatible test collection, not in every test-class constructor.
- Never scan every test output DLL.
- Use unique cache keys, channel names, database identifiers, and filesystem directories per test run.
- Restore any application-owned global settings that have a safe reset; isolate the process when Signals-owned state cannot be reset.

Parallelize pure Domain tests freely. Parallelize integration tests only across fully isolated resources and bootstrap processes.

## Canonical test bootstrap

A shared fixture should make these choices explicit:

1. Load test-only environment/application/domain configuration.
2. Validate that no production database/queue/provider endpoint is selected.
3. Create one DI registration service.
4. Register local fakes or real test adapters, but never both a fake and production `[Export]` for the same contract in one scan graph.
5. Configure minimal logging/localization/cache/error handling required by the tested boundary.
6. Configure a deterministic serializer matching production when message/API compatibility is under test.
7. Pass explicit process, adapter, and test-support assemblies.
8. Bootstrap once and resolve representative processes to fail fast on missing imports.

Prefer replacing a process's imported property through `Mediator.For<TProcess>()` for a focused unit test. Use a full exported fake assembly only when testing discovery/composition itself.

## Patient search coverage example

For the feature described in [`feature-placement.md`](feature-placement.md):

| Test | Boundary | Key assertions |
|---|---|---|
| `SearchPatients_WhenPageInvalid_Normalizes` | Core process | Page defaults/cap applied before repository call |
| `SearchPatients_AlwaysScopesOrganization` | Core process | Client cannot weaken actor-derived organization scope |
| `SearchPatients_WhenRepositoryFaults_ReturnsFault` | Core process | No payload access/success mapping after fault |
| `Search_UsesSamePredicateForRowsAndCount` | Repository | Filters/scope/count agree |
| `Search_HasStablePagingOrder` | Repository | Unique tie-breaker prevents duplicate/missing rows |
| `Search_TreatsInputAsParameter` | Repository | SQL-like input is data, not syntax |
| `Get_SearchPatients_BindsAndSanitizes` | Web | Route, query binding, nested sanitation, Core mapping |
| `Get_SearchPatients_IgnoresSpoofedOrganization` | Web | Principal-derived value wins |
| `Get_SearchPatients_ReturnsOnlySummaryFields` | Web | No internal/clinical fields leak; total preserved |
| Architecture scan test | Architecture | Endpoint/Core/repository types are in correct assemblies |

## CI suites

Use explicit suites with increasing cost:

```text
PR required:       Domain + specifications + Core processes + architecture + local-stub Web/adapters
PR/merge required: isolated repository integration + host startup
Deployment gate:  migrations + message/scheduler/provider integration in staging
Scheduled/manual: live third-party smoke, destructive recovery, load/concurrency tests
```

Report skipped live tests clearly. A commented test body or unconditional assertion is not coverage.

## What not to do

- Do not reuse production configuration for tests.
- Do not call process lifecycle methods directly and claim pipeline coverage.
- Do not ship production orchestration that calls lifecycle stages directly; the test-only exception above does not apply to application code.
- Do not mock Dapper/HTTP/message internals so deeply that mapping/provider behavior is never exercised.
- Do not use sleeps for scheduling/eventual consistency when a controllable clock, provider probe, or bounded polling assertion is possible.
- Do not ignore error type/message/payload and assert only `IsFaulted`.
- Do not leave created database rows, files, messages, or external records behind.
- Do not run static Signals bootstrap fixtures in parallel.
- Do not keep a test project on a different Signals major version unless it is explicit compatibility testing.

## Intentional differences and legacy deviations

- **Intentional:** local-fake adapter tests plus opt-in live provider smoke tests. They prove different boundaries.
- **Intentional:** real SQL repository integration tests with isolated data. Production evidence shows these catch behavior that mocks miss.
- **Intentional:** separate-process Web and Worker test suites. Static Signals state justifies the cost.
- **Legacy deviation:** one broad integration fixture scanning every DLL and using live deployment configuration.
- **Legacy deviation:** empty test projects, commented test bodies, or unconditional-success assertions.
- **Legacy deviation:** a stale test package cohort that does not execute the production framework version.
- **Insufficient alone:** a single happy-path mediator test, a mocked channel test, or a live provider test with no deterministic assertions.

## Evidence

- [`Testing Signals code`](../framework/testing.md)
- [`Signals dependency injection`](../framework/dependency-injection.md)
- [`Signals configuration`](../framework/configuration.md)
- [`Boilerplate test fixture`](<https://github.com/EmitKnowledge/Signals-Boilerplate/blob/f578caa3c3c85563ca95857aa1c5a53c9f1beae1/40%20Tests/App.Tests.Integration/BaseProcesses.Test.cs>)
- [`Source provenance`](../../metadata/SOURCES.md)
