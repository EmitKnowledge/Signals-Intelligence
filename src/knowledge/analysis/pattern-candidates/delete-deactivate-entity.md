# Pattern: Delete or deactivate entity

## Projects inspected

Broad inspection: A, B, C, D, F, G, H, I, J, K, plus Boilerplate. Deep traces: K sponsor deactivation, G activity archiving, J organization deletion, C assembly deletion, and B customer deletion.

## Implementation A — business deactivation (Project K)

### Files/classes and architecture

- [`Endpoints/Sponsors/DeactivateSponsor.cs`](<../../../production/Project-K/30 Client/32 Web and Api/App.Client.Web/Endpoints/Sponsors/DeactivateSponsor.cs>) — authenticated/SystemAdmin POST; validates DTO and candidacy.
- [`Processes/Sponsors/DeactivateSponsor.cs`](<../../../production/Project-K/20 Domain/24 Processes/App.Domain.Processes/Sponsors/DeactivateSponsor.cs>) — repeats security/specification, loads sponsor, disables its user, and rotates credentials through repository methods.
- `IUserRepository`/`ISponsorRepository` and exported Dapper repositories perform the updates.

Advantages: deactivation preserves the domain record; direct Core dispatch is protected; candidacy is checked; credential invalidation is an explicit part of the transition. Concerns: status and password updates are separate calls; concurrent changes are not checked; the generated password/salt usage needs security review; no audit domain event is visible.

## Implementation B — reversible archive flag with audit composition (Project G)

### Files/classes and architecture

- Auto API [`Activities/UpdateArchiveStatus.cs`](<../../../production/Project-G/06 Clients/01 Web/Processes/Activities/UpdateArchiveStatus.cs>) → Core [`Activities/UpdateArchiveStatus.cs`](<../../../production/Project-G/05 Core/04 Processes/Activities/UpdateArchiveStatus.cs>) → repository flag update → composed audit-log creation.

Advantages: reversible state transition; API supports archive and unarchive; user-visible audit intent is explicit. Concerns: process validation is empty; the existing activity can be null; repository update and audit entry are not atomic; child audit failure is ignored; security is edge-only.

## Implementation C — hard delete with dependent renumbering (Project C)

### Files/classes and architecture

- 1.x Web [`Assemblies/DeleteAssembly.cs`](<../../../production/Project-C/30 Client/32 Web and Api/App.Client.Web/Processes/Assemblies/DeleteAssembly.cs>) → Core [`Assemblies/DeleteAssembly.cs`](<../../../production/Project-C/20 Domain/24 Processes/App.Domain.Processes/Assemblies/DeleteAssembly.cs>) → [`AssemblyRepository.cs`](<../../../production/Project-C/20 Domain/23 Repository/App.Domain.DataRepository/Assemblies/AssemblyRepository.cs>).

The Core process loads, hard-deletes, reloads siblings, renumbers them, and bulk-upserts.

Advantages: makes post-delete ordering repair explicit. Concerns: null/not-found is unchecked; delete plus renumber is not one transaction; concurrent requests can corrupt numbering; only DTO-null validation exists.

## Implementation D — validated hard delete and exception swallowing

J's [`DeleteSahOrganization.cs`](<../../../production/Project-J/03 Core/03 Processes/Organizations/DeleteSahOrganization.cs>) validates a deletion rule and then deletes by id; its Auto API owns role security. B's [`Customers/Delete.cs`](<../../../production/Project-B/05 Core/03 Processes/Customers/Delete.cs>) catches every exception and returns an uninformative fault.

## Differences

K models an irreversible access transition without deleting data; G models reversible archival; J/C perform physical deletion; C also repairs an ordered collection. The required integrity/audit/retention behavior, not the verb in the endpoint name, determines the correct model.

## Signals mechanisms involved

POST API endpoints (important because current Signals does not execute DELETE bodies), class security, business specifications, repository updates/deletes, `Continue`, typed faults, logging/audit composition, and potentially transactions.

## Relationship to Boilerplate

Boilerplate exposes generic repository `Delete` operations but no complete delete endpoint. Current API documentation explicitly warns that current-source DELETE does not execute the process body; production correctly uses POST for these commands.

## Candidate preferred approach

Candidate only: prefer an explicit state-transition command (`Deactivate`, `Archive`, `Cancel`) when retention/recovery/audit matters; validate existence, ownership, current state, and dependents; duplicate Core security if direct dispatch is allowed; atomically update the affected local aggregate; invalidate credentials/cache; record durable audit/reason data; and make repeated calls idempotent. Use hard delete only for explicit lifecycle/legal requirements, with FK and dependent-operation behavior in one repository transaction.

## Possible legacy approaches

HTTP DELETE handlers under current Signals; catch-all `return Fail()` with lost context; delete followed by independent renumbering; generic repository delete of a client-supplied entity; silent success for absent records; and hard deletion used merely to hide an entity.

## Confidence

**Confidence: HIGH.** The implementation differences and POST constraint are clear; soft versus hard deletion remains domain-specific.

## Questions requiring human judgement

- Which entities require legal erasure versus reversible deactivation?
- What audit reason/actor data must survive deletion?
- Should repeated deactivate/delete calls succeed idempotently or fault?
- Which dependent updates must be in the same SQL transaction?
