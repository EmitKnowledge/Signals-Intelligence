# Pattern: Create entity

## Projects inspected

Broad inspection: A, B, C, D, F, G, H, I, J, K, plus Signals-Boilerplate. Deep traces: B user creation, C assembly creation, D alert creation, G online booking, and Boilerplate registration.

## Implementation A — explicit boundary plus distributed Core creation (Project B)

### Files/classes and architecture

- [`WebApi/Processes/Users/CreateUser.cs`](<../../../production/Project-B/06 Clients/01 Web/WebApi/Processes/Users/CreateUser.cs>) — authenticated/admin POST adapter, maps host `UserDto`, composes Core, maps/logs faults.
- [`Core/Processes/Users/CreateUser.cs`](<../../../production/Project-B/05 Core/03 Processes/Users/CreateUser.cs>) — `DistributedProcess<CreateUserDto,User,MethodResult<int>>`; validates, inserts the user/access/token, maps identifiers, reloads state, sends welcome mail.
- [`ValidEmailSpecification.cs`](<../../../production/Project-B/05 Core/03 Processes/Users/Specifications/ValidEmailSpecification.cs>) and [`IsUniqueEmailSpecification.cs`](<../../../production/Project-B/05 Core/03 Processes/Users/Specifications/IsUniqueEmailSpecification.cs>).
- [`IUserRepository.cs`](<../../../production/Project-B/05 Core/02 Repositories/Users/IUserRepository.cs>) and exported [`UserRepository.cs`](<../../../production/Project-B/04 Infrastructure/01 DatabaseRepositories/Users/UserRepository.cs>).

Flow: POST DTO → API mapping → distributed foreground `Auth/Validate/Handle` → email/uniqueness specifications → user insert → transactional access replacement → reset-token insert → identifier message → reload → SMTP.

Advantages: clear transport/Core split; generated security data stays server-owned; identifier-only background payload; reusable specifications; repository contract is inward-facing. Concerns: the three foreground persistence calls are not one transaction; Core lacks the API's security attributes; enqueue success and mail idempotency are not established; API validation is empty.

## Implementation B — compact explicit command with scheduled-state separation (Project D)

### Files/classes and architecture

- [`Endpoints/Alerts/Add.cs`](<../../../production/Project-D/30 Client/32 Web and Api/App.Client.Web/Endpoints/Alerts/Add.cs>) — authenticated/SystemAdmin POST, validates subtype, stamps current `UserId`, maps to entity.
- [`Processes/Alerts/Add.cs`](<../../../production/Project-D/20 Domain/24 Processes/App.Domain.Processes/Alerts/Add.cs>) — computes `NextRun` and inserts through `IAlertRepository`.
- [`Background/Alerts/ProcessAlerts.cs`](<../../../production/Project-D/30 Client/31 Background/App.Client.Background.Service/Alerts/ProcessAlerts.cs>) — later consumes due alerts.

Advantages: trusted actor data is derived at the HTTP edge; creation establishes durable scheduling state while execution is a separate concern; the business command is small. Concerns: API and Core validation/security are uneven; the recurring consumer ignores child results; repository behavior is not atomic with future scheduling.

## Implementation C — specification-heavy simple insert (Project C)

### Files/classes and architecture

- Web [`Processes/Assemblies/AddAssembly.cs`](<../../../production/Project-C/30 Client/32 Web and Api/App.Client.Web/Processes/Assemblies/AddAssembly.cs>) → Core [`Assemblies/AddAssembly.cs`](<../../../production/Project-C/20 Domain/24 Processes/App.Domain.Processes/Assemblies/AddAssembly.cs>) → `IAssemblyRepository` → exported [`AssemblyRepository.cs`](<../../../production/Project-C/20 Domain/23 Repository/App.Domain.DataRepository/Assemblies/AssemblyRepository.cs>).

Advantages: rich reference validation; business creation is reusable; conventional contract/exported repository. Concerns: 1.x attributes/nested process containers are older API shapes; `SubSubSpecificActivityId` is mapped from the wrong source property; `Count + 1` numbering is race-prone; some SQL search construction in the same repository is unsafe.

## Differences

B couples creation to deferred notification; D creates state intended for a recurring consumer; C is a synchronous single-aggregate insert. G's booking creation is a fourth, much larger variant: [`CreateOnlineBooking.cs`](<../../../production/Project-G/05 Core/04 Processes/OnlineBooking/CreateOnlineBooking.cs>) creates patient/appointment/payment state and compensates the appointment if payment-order creation fails. A's watchlist creation persists remotely through an integration repository and does not inspect the RestSharp response.

## Signals mechanisms involved

Explicit `ApiProcess`, `BusinessProcess`/`DistributedProcess`, `IDtoData` sanitization, `SignalsAuthenticate`/`SignalsAuthorize`, `BeginValidation`, repository `[Import]/[Export]`, `Continue`, typed results, distributed `Map/Work`, and recurring processes. See [business processes](../../docs/signals/business-processes.md), [API processes](../../docs/signals/api-processes.md), and [distributed processes](../../docs/signals/distributed-processes.md).

## Relationship to Boilerplate

Boilerplate [`Endpoints/Users/Register.cs`](<../../../upstream/Signals-Boilerplate/30 Hosts/01 Web/App.Web/Endpoints/Users/Register.cs>) and Core [`Users/Register.cs`](<../../../upstream/Signals-Boilerplate/10 Core/03 Processes/App.Core.Processes/Users/Register.cs>) most closely match B structurally: explicit adapter, duplicated security, Core validation, repository insert, distributed mapping. Boilerplate's `Work` is a placeholder, so B is stronger production evidence for the complete deferred path.

## Candidate preferred approach

Provisional synthesis: explicit POST API for validation/mapping/actor derivation; a reusable secured Core command; pure pre-side-effect specifications; server-owned identifiers/security fields; one aggregate-level repository transaction where local writes must succeed together; immediate fault propagation; identifier-only deferred messages; and an idempotent/revalidated `Work` phase. This is a composite of Boilerplate boundaries, B's complete delivery path, D's durable scheduled state, and G's visible compensation—not a claim that any one feature is canonical.

## Possible legacy approaches

Signals 1.x `[ApiProcess]`/nested process containers; edge-only security without an explicit trust model; `Count + 1` identifiers; success after an unchecked remote response; creation by direct repository access in an API; and multi-write creation with no transaction, outbox, or compensation. These require context/version review before classification.

## Confidence

**Confidence: HIGH.** The recurring feature shape and candidate boundaries are well supported; transaction/outbox requirements remain product-specific.

## Questions requiring human judgement

- Which created aggregates require atomic local writes, and which tolerate partial setup?
- Must Core create processes be safe for direct dispatch, or is edge-only security intentional?
- What are the required enqueue and exactly-once/idempotency guarantees for welcome/confirmation work?
- Are remotely persisted “entities” expected to use the same creation contract as local aggregates?
