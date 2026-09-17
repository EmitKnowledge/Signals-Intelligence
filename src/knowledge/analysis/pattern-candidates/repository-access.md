# Pattern: Repository access

## Projects inspected

All production repositories and Signals-Boilerplate. Deep traces: B users, C assemblies, D/K users and settings, G pathways, J applications, I carrier repositories, and A remote instruments. Reconciled with [`layer-responsibilities.md`](../../docs/architecture/layer-responsibilities.md) and [`dependency-rules.md`](../../docs/architecture/dependency-rules.md).

## Implementation A — Core contract plus exported infrastructure repository (Boilerplate, B, D, G, J, K)

### Files/classes and architecture

Boilerplate [`IUserRepository.cs`](<../../../upstream/Signals-Boilerplate/10 Core/02 Contracts/App.Core.Contracts/IUserRepository.cs>) is imported by Core and implemented by exported [`UserRepository.cs`](<../../../upstream/Signals-Boilerplate/20 Infrastructure/01 Repositories/App.Infrastructure.Repositories/Users/UserRepository.cs>). B's [`IUserRepository.cs`](<../../../production/Project-B/05 Core/02 Repositories/Users/IUserRepository.cs>) and [`UserRepository.cs`](<../../../production/Project-B/04 Infrastructure/01 DatabaseRepositories/Users/UserRepository.cs>) show the same shape with transactional compound methods.

Advantages: dependency direction is inward; persistence can be replaced/tested; processes express domain operations rather than SQL. Concerns: very broad repositories become grab bags; contracts sometimes expose persistence-shaped query types; method names do not state atomicity.

## Implementation B — integration repository behind a domain-specific contract (Project I and A)

I defines separate local and provider contracts such as [`Shipmondo/IShippingOrderRepository.cs`](<../../../production/Project-I/03 Core/02 Repositories/Shipmondo/IShippingOrderRepository.cs>) with implementation [`Shipmondo/ShippingOrderRepository.cs`](<../../../production/Project-I/02 Infrastructure/02 IntegrationRepositories/Shipmondo/ShippingOrderRepository.cs>). A uses an instrument repository as a remote/cache facade.

Advantages: Core is insulated from HTTP client details; provider vocabulary is bounded. Concerns: “repository” can obscure remote failure/idempotency semantics; A write calls sometimes ignore provider responses; provider and domain models can leak across the boundary.

## Implementation C — direct repository access from an API process (Project F)

F [`GetAllWorkTypes.cs`](<../../../production/Project-F/30 Client/32 Web and Api/App.Client.Web.Processes/WorkScheduling/GetAllWorkTypes.cs>) imports a repository directly and adds output caching. This is economical for a read-only lookup but bypasses a reusable Core use case and places persistence dependency in the host process layer.

## Differences

A treats repositories as persistence ports; B treats them as external-system ports; C collapses the application boundary for simplicity. Across older repositories, Dapper is dominant; correctness depends on explicit parameter binding, field allow-lists, connection scope, and transaction propagation.

## Signals mechanisms involved

Property `[Import]`, implementation `[Export]`, static bootstrap scanning, process lifecycle, and configuration providers. Import is property-based; fields are not injected.

## Relationship to Boilerplate

Boilerplate strongly supports A. The architecture guidance makes placement explicit: consumed ports live in Core Contracts, Dapper/SQL implementations live in Infrastructure Repositories, and remote provider adapters live in dedicated Integration projects as they grow. B is acceptable when remote semantics are named rather than presented as database-like certainty.

## Candidate preferred approach

Define capability-oriented interfaces inward of infrastructure; inject them into Core processes; use explicit domain/query request types; keep SQL/HTTP/provider DTOs in adapters; expose aggregate-level atomic methods where invariants span statements; and return/throw in a way the process can translate without losing failure detail.

## Possible legacy approaches

Direct database/integration access from web processes, repositories that return unchecked provider success, string-built SQL, mega-repositories, and field injection assumptions.

## Confidence

**Confidence: HIGH.**

## Questions requiring human judgement

- Should remote ports be renamed clients/gateways to expose weaker guarantees?
- Which broad repositories should be split by capability or aggregate?
- Which compound repository methods promise atomicity?
