# Signals version compatibility gate

## Approved policy

Determine the complete Signals package cohort used by the target executable before selecting an API, provider behavior, or test strategy.

- When a framework upgrade is in scope, implement against the approved destination version and include migration and compatibility coverage.
- When an upgrade is not in scope, use the installed package-compatible surface inside that legacy-major module. Package-compatible legacy syntax may be retained or used there when it is the only verified compatible API; do not propagate it into 4.x modules.
- Treat [`.signals/docs/framework`](../framework/overview.md) as reviewed 4.x guidance only. Never use a 4.x implementation detail as proof of 1.x-3.x behavior.
- Preserve routes, process/channel names, serialized contracts, configuration keys, and observable fault behavior unless the change includes an approved compatibility migration.

Product and architecture decisions select the desired behavior and upgrade scope. The exact installed runtime determines which APIs and behaviors can implement that decision.

## Evidence matrix

| Target cohort | Available approved evidence | Implementation rule | Required compatibility proof for changed behavior |
|---|---|---|---|
| 1.x | Target `.csproj` package references, compiling application call sites, focused application tests, and historical documentation. Older `[ApiProcess]`, `[SignalsAuthenticateProcess]`, and `[SignalsAuthorizeProcess]` forms may occur. No 1.x framework source is represented by this package. | Preserve or add only APIs verified against the target package. Do not rewrite to 4.x syntax unless an upgrade is part of the change. | Compile the target projects and execute the affected entry point. When relevant, prove Web method/body binding, security attributes, lifecycle short-circuiting, DI discovery, and serialized contracts. |
| 2.x | Target package references, compiling application call sites, focused application tests, and historical documentation. Current-style attributes and explicit/Auto/Proxy, business, distributed, recurring, and no-overlap process families may occur across differing 2.0.x patches. No 2.x framework source is represented by this package. | Use the target application's established 2.x surface after verifying exact package versions across affected hosts. Do not infer 4.x Web, DI, cache, or messaging behavior. | Compile every affected host/shared project and run focused pipeline plus boundary/provider tests for each touched behavior. |
| 3.x | Target package references, compiling application call sites, focused application tests, and historical documentation. Current-style API/security attributes and business/distributed/recurring process families may occur across differing 3.x patches. No 3.x framework source is represented by this package. | Use the target application's established 3.x surface after verifying exact package versions across affected hosts. Treat 4.x edge constraints as hypotheses until tested. | Compile every affected host/shared project and run focused pipeline plus boundary/provider tests for each touched behavior. Reject a test graph on another major unless it is an explicit compatibility test. |
| 4.x | Checked-in Signals source, focused framework tests, current Boilerplate package cohort, and [`.signals/docs/framework`](../framework/overview.md). | Use current public APIs and the canonical 4.x architecture, subject to the exact package patch used by the target executable. | Run focused application tests and the relevant Web/provider/startup tests for source-observed edge behavior. |
| Unknown, mixed, or incompatible host cohorts | Package graph not yet established, or publisher/consumer/test hosts resolve materially different majors. | Stop API selection. Inventory direct and transitive package versions and decide upgrade or compatibility scope before editing behavior. | Add a build/test target for every affected cohort and a cross-host serializer/contract test where messages cross versions. |

The 1.x-3.x rows deliberately do not claim runtime differences that the available evidence cannot prove. For those cohorts, inspect installed package metadata/source when available; otherwise use compilation plus executable boundary tests as the authority.

## Version gate procedure

1. Identify every affected executable and test project.
2. Inspect direct and centrally managed Signals package references, then resolved/transitive package versions when restore assets are available.
3. Record the major and relevant patch for Web, Core, Background, DI, security, caching, communication-channel, and scheduler packages used by the change.
4. Decide whether the work preserves that cohort or includes a coordinated upgrade.
5. Select APIs only from exact-version source/package metadata or compiling target call sites.
6. Add the boundary tests named in the matrix for every behavior whose implementation is version-sensitive.

If exact-version evidence is unavailable and the change depends on framework internals rather than an already compiling public call shape, stop and request a version/upgrade decision. Do not settle the question by copying another application's major-version syntax.

## Handoff evidence

Record the target package cohort, whether an upgrade was in scope, the exact-version evidence used, commands/tests run, and any behavior that remains unverified. Label a compatibility suite as passed only when it executed against the same Signals cohort as the production target.

## Packaged references

- [Current 4.x framework overview](../framework/overview.md)
- [Source provenance](../../metadata/SOURCES.md)
- [Legacy pattern guide](../references/legacy-patterns.md)
