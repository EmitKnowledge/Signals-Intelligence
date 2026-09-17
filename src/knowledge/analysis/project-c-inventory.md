# Project C inventory

## Baseline

**FACT.** Project C has 12 projects. Library projects target `netstandard2.0`; Web, Worker, migrations, access-data migration, and tests target `netcoreapp2.2`. Core uses `Signals.Core 1.0.13`, Web uses `Signals.Core.Web 1.0.25`, and aspects are 1.0.2–1.0.6.

**FACT.** Approximate direct-type counts are 57 API, 80 business, and 2 distributed processes; no recurring process was found. API/security attributes use the 1.x names `[ApiProcess]`, `[SignalsAuthenticateProcess]`, and `[SignalsAuthorizeProcess]`.

**INFERENCE.** The versions and API names identify an apparent earlier framework generation. This is not a definitive legacy classification.

## Structure and architecture

**FACT.** The solution is organized as Common; Domain Configuration, Entities, repository contracts/implementations, Processes, Resources; then Background, Web, two migration executables, and Integration Tests.

**OBSERVATION.** Compared with Boilerplate, Infrastructure implementations remain inside the `20 Domain/23 Repository` area rather than a separate outward layer. API processes are in the Web client; DTOs used by Core processes commonly live with Core process feature folders.

## Application patterns

**API and composition.** Explicit API wrappers dominate. They usually apply authentication/role attributes, perform light API validation, and `Continue` into nested Core types such as `AssemblyProcesses.AddAssembly`. Partial feature-container classes are common.

**Validation.** Core processes use generic and repository-backed specifications. Several validation chains switch from default stop-first to `ExecuteAllStrategy`, sometimes after initial null checks. DTOs implement `IDtoData` and sanitize via Ganss.XSS.

**Repositories/transactions.** `[Export]` Dapper/SQLinq repositories are paired with Domain contracts. Complex project/cost/tender operations use `TransactionScope` inside repository methods; generic operations open their own connections. Process-wide transaction composition is not evident.

**Configuration/caching/messaging.** Hosts use Autofac, file configuration, NLog, file localization, in-memory cache, Polly, and MsSql messaging; Web/test also configure database security. Manual application-cache use was not found in the sampled source. Background appears aimed primarily at the two distributed user processes.

**External integrations.** No separate integration-project layer exists. External behavior is embedded in processes/repositories and host configuration rather than decomposed into the many adapters seen in Projects B/F/G.

**Tests.** The integration-test project contains a Signals bootstrap plus substantial xUnit cases for CostItems and TenderItems (eight active `[Fact]` methods found). These exercise database-oriented process behavior and are much more than a placeholder, although the environment is configuration/live-data dependent.

## Feature trace: add assembly

1. **API.** `30 Client/32 Web and Api/App.Client.Web/Processes/Assemblies/AddAssembly.cs` exposes authenticated, SystemAdministrator-authorized POST behavior with the 1.x attributes.
2. **DTO.** `20 Domain/24 Processes/.../Assemblies/Dtos/Request/AddAssemblyRequestDto.cs` owns input and sanitization.
3. **Composition.** The API process delegates to nested `AssemblyProcesses.AddAssembly` and propagates a fault.
4. **Validation.** `20 Domain/24 Processes/.../Assemblies/AddAssembly.cs` checks non-null/name, then switches to execute-all for division, work-category, specific, sub-specific, and sub-sub-specific reference specifications.
5. **Persistence.** `Handle` loads assemblies, computes a same-name count, capitalizes the input, constructs the entity, and inserts through `IAssemblyRepository`/`AssemblyRepository`.

**OBSERVATION.** This is a complete HTTP → API → business process → specifications → repository → SQL flow.

**FACT.** The final assignment sets `assembly.SubSubSpecificActivityId` from `addAssemblyRequestDto.SubSpecificActivityId`, although validation used `SubSubSpecificActivityId`. This is a concrete feature defect candidate at `Assemblies/AddAssembly.cs`.

**OBSERVATION.** Number allocation uses `Count + 1` after reading all same-name records, with no visible uniqueness/locking at the process boundary; concurrent calls could select the same number.

## Deviations and judgement points

- **FACT:** Targets and Signals APIs predate the 4.x Boilerplate by several major versions.
- **FACT:** Repository implementations sit inside the Domain area and process types are often nested in partial feature containers.
- **FACT:** Repository-local transactions and meaningful Cost/Tender integration tests are present.
- **OBSERVATION:** The AddAssembly flow shows strong specification decomposition but also a mapping defect and possible allocation race.
- **OBSERVATION:** DTO ownership is Core/process-oriented rather than primarily host-oriented.
- **RECOMMENDATION:** Preserve these as evidence of an earlier architectural generation; do not infer that either its naming or Boilerplate’s naming is correct without maintainers’ intent and migration constraints.
