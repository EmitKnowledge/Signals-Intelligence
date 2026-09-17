# Pattern: Testing

## Projects inspected

All repositories and Signals-Boilerplate. Test projects exist in B, C, D, F, H, and K; A, G, I, and J have no test project in the inspected source. Deep examples: B unit/integration tests, C mocked process tests, F live provider tests, H placeholders, and shared fixtures. Reconciled with [`testing-architecture.md`](../../docs/architecture/testing-architecture.md).

## Implementation A — deterministic pure/component tests (Project B and C)

### Files/classes and architecture

B [`CampaignBuildTokenNormalizerTests.cs`](<../../../production/Project-B/06 Clients/04 Tests/App.Core.Processes.IntegrationTests/CampaignBuilder/CampaignBuildTokenNormalizerTests.cs>) exercises deterministic normalization without external state. C's integration project contains Moq-backed process tests for cost items/tenders. These provide fast rule/process feedback, though they do not prove Signals middleware or HTTP mapping. A pure predicate/domain function can be container-free; a Signals `BaseSpecification` itself still requires a minimal bootstrap because its constructor reaches `SystemBootstrapper`.

## Implementation B — real database plus captured side effect (Project B)

B [`SendAggregatedEmailThrottleIntegrationTests.cs`](<../../../production/Project-B/06 Clients/04 Tests/App.Core.Processes.IntegrationTests/EmailLogConfigs/SendAggregatedEmailThrottleIntegrationTests.cs>) creates isolated SQL objects/data, replaces SMTP with [`CapturingSmtpClient.cs`](<../../../production/Project-B/06 Clients/04 Tests/App.Core.Processes.IntegrationTests/CapturingSmtpClient.cs>), exercises repeat/throttle behavior, asserts delivery, and cleans up.

Advantages: verifies repository SQL, process orchestration, and externally visible mail behavior; repeat execution tests an operational invariant. Concerns: requires live configuration/database; timing uses delays; static bootstrap/global state can make parallel tests interfere.

## Implementation C — live provider smoke tests or placeholders (F and H)

F [`ServaraTests.cs`](<../../../production/Project-F/40 Test/App.Test.Integration/Servara/ServaraTests.cs>) calls a configured external adapter with fixed identifiers and cleanup. H [`IntegrationTests.cs`](<../../../production/Project-H/40 Test/App.Tests.Integration/IntegrationTests.cs>) has commented bodies and unconditional success.

Advantages: live smoke tests detect provider/schema drift. Concerns: non-determinism, destructive/PII risk, credentials, fixed external IDs, cleanup failures, and placeholder tests that create false confidence.

## Differences

Pure domain/predicate tests are fastest; bootstrapped specification and mediator process tests include Signals dependencies/lifecycle; repository/provider integration tests prove adapters; `WebMediator` tests are needed for binding/filter/result behavior. Architecture tests are the repeatable way to enforce project direction, process placement, property imports, unique exports/names, and scan graphs. Most fixtures, including B [`BaseProcesses.Test.cs`](<../../../production/Project-B/06 Clients/04 Tests/App.Core.Processes.IntegrationTests/BaseProcesses.Test.cs>), scan broad application DLL sets into static bootstrap state.

## Signals mechanisms involved

`Mediator.For<T>()`, replacing imported properties, `WebMediator`, static `SystemBootstrapper`, providers/configuration, process results, distributed `Map/Work`, recurring schedules, and global logs/cache/channel state.

## Relationship to Boilerplate

Boilerplate provides bootstrap scaffolding but no behavioral tests. The architecture guidance confirms layered Domain, specification, process, repository, provider-contract, Web, Worker, startup, and architecture suites. It also establishes that most Signals static state has no public reset API, so isolation is by compatible non-parallel collection or separate test process.

## Candidate preferred approach

Use a layered suite: container-free Domain rules/mappers; minimally bootstrapped specification tests; mediator tests for auth-validation-handle, mapping, and fault behavior; isolated real-database repository tests; `WebMediator` tests for route/GET-or-POST execution, binding, sanitation, security, projection, and native files; provider contract tests against local stubs plus opt-in live smoke tests; Worker/message/schedule tests; host-startup tests; and architecture tests. Bootstrap once per compatible non-parallel collection, use separate processes for different graphs, scan explicit assemblies, and test distributed replay/ack plus recurring cross-instance overlap.

## Possible legacy approaches

Commented tests with `Assert.True(true)`, production-like credentials/IDs in default runs, shared databases without isolation, timing sleeps, assembly-wide static bootstraps, tests that call `Handle` directly and bypass the pipeline, and no assertions on fault metadata.

## Confidence

**Confidence: HIGH.** Source-level coverage and gaps are direct; actual CI execution remains outside several repositories.

## Questions requiring human judgement

- Which tests run in CI versus manually against controlled environments?
- Which Web, Worker, and provider graphs must run in separate test processes?
- What minimum replay, authorization, transaction, and HTTP-contract suites are release gates?
