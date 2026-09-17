# Pattern: Get entity

## Projects inspected

Broad inspection: A, B, C, D, F, G, H, I, J, K, plus Boilerplate. Deep traces: Boilerplate user details, D alert details, J organization details, and I external ticket details.

## Implementation A — role-scoped Core query (Boilerplate)

### Files/classes and architecture

- [`Web/Endpoints/Users/Details.cs`](<../../../upstream/Signals-Boilerplate/30 Hosts/01 Web/App.Web/Endpoints/Users/Details.cs>) validates a host `ByDtoIdDto`, composes Core, checks the fault, and maps to `UserDto`.
- [`Core/Processes/Users/Details.cs`](<../../../upstream/Signals-Boilerplate/10 Core/03 Processes/App.Core.Processes/Users/Details.cs>) repeats authentication/role authorization and scopes the repository predicate by role/company.
- [`IUserRepository.cs`](<../../../upstream/Signals-Boilerplate/10 Core/02 Contracts/App.Core.Contracts/IUserRepository.cs>) and [`UserRepository.cs`](<../../../upstream/Signals-Boilerplate/20 Infrastructure/01 Repositories/App.Infrastructure.Repositories/Users/UserRepository.cs>) hide password/salt in normal `GetById`.

Advantages: direct Core dispatch remains protected; company scoping is part of the reusable query; persistence hides critical fields; transport mapping is separate. Concerns: id validity and not-found are not explicit faults; it assumes a non-null current user; role-based branching lives in `Handle` rather than `Auth`/a query specification.

## Implementation B — simple explicit adapter (Project D)

### Files/classes and architecture

- [`Endpoints/Alerts/GetAlertDetails.cs`](<../../../production/Project-D/30 Client/32 Web and Api/App.Client.Web/Endpoints/Alerts/GetAlertDetails.cs>) — secured GET, calls Core and maps `Alert` to `AlertDto`.
- [`Processes/Alerts/GetAlertDetails.cs`](<../../../production/Project-D/20 Domain/24 Processes/App.Domain.Processes/Alerts/GetAlertDetails.cs>) — repository `GetById` and `MethodResult<Alert>`.

Advantages: concise boundary/DTO separation and explicit GET metadata. Concerns: Core is unsecured and unvalidated; any direct caller can query any id; null is returned as a successful payload.

## Implementation C — Auto API over external lookup (Project I)

### Files/classes and architecture

- [`Web/Processes/Tickets/GetTicketDetails.cs`](<../../../production/Project-I/04 Clients/01 Web/Processes/Tickets/GetTicketDetails.cs>) uses GET, process-level `FromQuery`, and `AutoApiProcess`.
- [`Core/Processes/Tickets/GetTicketDetails.cs`](<../../../production/Project-I/03 Core/03 Processes/Tickets/GetTicketDetails.cs>) calls the RepairShopr `ITicketRepository`.

Advantages: minimal adapter for a true pass-through contract; binding placement agrees with current source behavior. Concerns: no Signals authentication/authorization or validation; Core DTO is also transport DTO; integration errors/not-found semantics depend entirely on the adapter.

## Differences

Boilerplate enforces tenant/role visibility in Core; D protects only the edge; I treats the system as trusted/pass-through. J's organization details Auto API is public in source and maps to a Core DTO result, another edge-minimal variant. Aggregate detail queries in J/F often compose multiple child queries and projections, increasing fault/N+1 concerns.

## Signals mechanisms involved

GET `ApiProcess` or `AutoApiProcess`, query binding, sanitization for `IDtoData`, class authentication/authorization, `Continue`, `MethodResult<T>`, and repository/integration contracts.

## Relationship to Boilerplate

Boilerplate is the most aligned structural candidate because it demonstrates boundary DTOs, Core security, actor-aware scoping, and sensitive-field removal. It is incomplete on not-found semantics and current-user null handling, and architecture naming guidance prefers `GetUserDetails` over the generic class name `Details` for new work.

## Candidate preferred approach

Provisional candidate: a descriptively named explicit GET adapter when response/identity mapping matters; a directly secured Core query; validation of id and resource visibility; a repository method that enforces tenant/owner scope in SQL; projection that excludes secrets; and an explicit not-found/forbidden result. Auto API remains a candidate only for genuinely public/trusted pass-through queries whose Core contract is safe to expose.

## Possible legacy approaches

Successful `MethodResult<T>` containing null; loading unrestricted data then filtering only in Web; returning persistence entities directly; query DTOs with no sanitization; and relying on ambient perimeter security that is absent from source. The older patterns may be intentional internal APIs and need deployment context.

## Confidence

**Confidence: HIGH.** Boundary and scoping behavior are well evidenced; not-found versus forbidden remains a product decision.

## Questions requiring human judgement

- Should invisible resources return 403 or 404?
- Which details endpoints are intentionally public or protected by infrastructure outside Signals?
- May persistence entities ever be API payloads, or must all details use projections?
- Which Core queries are intended for direct dispatch?
