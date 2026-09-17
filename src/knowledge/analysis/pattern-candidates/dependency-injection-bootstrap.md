# Pattern: Dependency injection and bootstrap

## Projects inspected

All production hosts/tests and Signals-Boilerplate. Deep examples: Boilerplate startup, B/F web and worker startup, exported repositories/services, and B/D/F/K test fixtures. Reconciled with [`dependency-rules.md`](../../docs/architecture/dependency-rules.md) and [`application-startup.md`](../../docs/architecture/application-startup.md).

## Implementation A — host-owned Signals composition root (Boilerplate, B, F)

### Files/classes and architecture

Boilerplate [`Signals.Startup.cs`](<../../../upstream/Signals-Boilerplate/30 Hosts/01 Web/App.Web/Signals.Startup.cs>) registers assemblies/providers at the host. F has separate web and worker composition roots; B [`WebApi/Startup.Signals.cs`](<../../../production/Project-B/06 Clients/01 Web/WebApi/Startup.Signals.cs>) selects environment-specific providers. Implementations carry `[Export]` and processes receive contract properties through `[Import]`.

Advantages: infrastructure selection stays at the executable boundary; Core remains implementation-agnostic; each host can choose only required providers. Concerns: assembly scanning can register more than intended; static state/order makes multiple hosts/tests in one process difficult; import properties can be accidentally uninitialized outside the mediator.

## Implementation B — broad test bootstrap then override (Project B and peers)

B [`BaseProcesses.Test.cs`](<../../../production/Project-B/06 Clients/04 Tests/App.Core.Processes.IntegrationTests/BaseProcesses.Test.cs>) scans application DLLs and replaces some integrations such as SMTP. D/F/K use similar base fixtures.

Advantages: tests exercise near-production composition and can substitute side effects. Concerns: broad scans are slow/fragile; provider state leaks across tests; parallelism and registration order can change outcomes.

## Implementation C — composition outside a dedicated host boundary

Some migration/test utilities bootstrap large portions of Signals, and some code reaches configuration/service infrastructure directly. This is expedient but expands startup side effects and can make tooling require unrelated secrets/providers.

## Differences

The dominant production mechanism is not constructor DI: it is static bootstrap plus property imports. Therefore familiar container assumptions do not apply—fields are not injected, configured objects are effectively shared, and test isolation must be engineered.

## Signals mechanisms involved

`SystemBootstrapper`, assembly scanning, `[Export]` contracts/implementations, property `[Import]`, provider configuration, mediator creation, and static registries.

## Relationship to Boilerplate

Boilerplate is the best current template for host-owned registration. The architecture guidance confirms one composition root per executable, exactly one scanned export per contract, and explicit marker-type assembly lists as the preferred refinement. Controlled exact-name/prefix scanning remains an intentional option when a startup test proves the graph. Production tests reveal the operational weaknesses of copying full application scanning into every fixture.

## Candidate preferred approach

Keep one explicit composition root per executable; prefer marker-type assembly lists; scan every required process/export and no unused/test implementation; enforce exactly one export per contract; export infrastructure behind inward contracts; use settable property imports only through mediated processes; configure compatible serializers for distributed hosts; validate the graph at startup; and run incompatible test bootstraps in non-parallel collections or separate processes because Signals has no general public reset.

## Possible legacy approaches

Field imports, service-locator access in business code, implicit scan-everything, order-dependent duplicate exports, full production bootstrap in migrations, Worker copies of the Web graph, and shared static providers across parallel tests.

## Confidence

**Confidence: HIGH.** Current framework semantics are direct; migration sequencing remains host-specific.

## Questions requiring human judgement

- Which test suites require separate processes because their Signals graphs are incompatible?
- Which hosts intentionally share provider objects in-process?
- Can assembly registrations be narrowed without breaking plugin-style discovery?
