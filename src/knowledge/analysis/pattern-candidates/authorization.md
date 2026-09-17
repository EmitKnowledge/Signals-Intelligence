# Pattern: Authorization

## Projects inspected

All ten production repositories plus Signals-Boilerplate. Representative traces: Boilerplate/D/K duplicated edge/Core security, B edge-heavy security, J participation rules, G public anti-spam booking, F token-or-role access, and I's unannotated endpoints.

## Implementation A — declarative authentication and roles at API and Core (Boilerplate, D, K)

### Files/classes and architecture

Boilerplate [`Endpoints/Users/Details.cs`](<../../../upstream/Signals-Boilerplate/30 Hosts/01 Web/App.Web/Endpoints/Users/Details.cs>) and Core [`Users/Details.cs`](<../../../upstream/Signals-Boilerplate/10 Core/03 Processes/App.Core.Processes/Users/Details.cs>) both carry authentication/authorization. K [`DeactivateSponsor.cs`](<../../../production/Project-K/30 Client/32 Web and Api/App.Client.Web/Endpoints/Sponsors/DeactivateSponsor.cs>) and its Core counterpart [`Processes/Sponsors/DeactivateSponsor.cs`](<../../../production/Project-K/20 Domain/24 Processes/App.Domain.Processes/Sponsors/DeactivateSponsor.cs>) do likewise.

Advantages: Core remains safe when invoked outside HTTP; roles are declarative and framework-auditable. Concerns: duplicated declarations can drift; roles on `[SignalsAuthorize]` are OR, not AND; a role-less attribute currently denies rather than delegating to the provider.

## Implementation B — edge security plus business participation/ownership rules (B, J, G)

B secures most web adapters but some Core commands such as [`CreateUser.cs`](<../../../production/Project-B/05 Core/03 Processes/Users/CreateUser.cs>) have no class security. J combines endpoint roles with participant/organization specifications in processes such as [`ListApplications.cs`](<../../../production/Project-J/03 Core/03 Processes/Applications/ListApplications.cs>). G [`CreateOnlineBooking.cs`](<../../../production/Project-G/06 Clients/01 Web/Processes/Public/OnlineBooking/CreateOnlineBooking.cs>) is intentionally public and applies an anti-spam guard.

Advantages: separates coarse route admission from row/aggregate policy; supports public use cases. Concerns: edge-only trust is unsafe if Core is dispatched elsewhere; some J TODOs leave intended authorization unresolved; guards are not substitutes for ownership rules.

## Implementation C — custom token-or-role logic (Project F)

F [`BookQuickAppointment.cs`](<../../../production/Project-F/30 Client/32 Web and Api/App.Client.Web.Processes/QuickBooking/BookQuickAppointment.cs>) admits either a custom token or authorized roles. It supports partner links, but mixes authentication modes in request handling and has a null-user/empty-token dereference path.

## Differences

Declarative attributes handle coarse identity/role policy. Specifications and actor-derived filters enforce resource access. Custom tokens require their own validation, expiry, replay, and audit policy. Project I has no recurring Signals auth/authz annotations, which may mean upstream protection but is not self-evident in source.

## Signals mechanisms involved

`[SignalsAuthenticate]`, `[SignalsAuthorize(roles)]`, `CallerContext`, authorization providers, specifications, guards, and the foreground pipeline order. Background `Work` does not execute class attribute checks.

## Relationship to Boilerplate

Boilerplate duplicates security at both public endpoint and reusable Core entry point, then derives company/user scope in Core. That is the safest default when processes can be dispatched from multiple hosts.

## Candidate preferred approach

Declare coarse authentication/role policy on every independently callable entry point; derive actor identity server-side; enforce ownership/participation in Core; keep public/token routes explicit; and revalidate authorization-relevant state in background work. Document edge-only trust if a Core type is deliberately internal.

## Possible legacy approaches

Role-less `[SignalsAuthorize]`, edge-only security by accident, client-supplied user/company identifiers, HTTP guards as business authorization, background reliance on foreground identity, and implicit infrastructure/gateway protection not recorded in code.

## Confidence

**Confidence: MEDIUM.** Framework semantics are explicit, but some project intent depends on deployment-level protection absent from source.

## Questions requiring human judgement

- Which Core processes are independently callable in production?
- Is project I protected entirely by infrastructure, and where is that contract documented?
- Should token routes use a formal credential provider rather than custom branching?
