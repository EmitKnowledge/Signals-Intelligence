# Pattern: Update entity

## Projects inspected

Broad inspection: A, B, C, D, F, G, H, I, J, K, plus Boilerplate. Deep traces: D alert edit, G patient update, J personal/organization update, and B user update.

## Implementation A — explicit adapter, reload, derived-state reset (Project D)

### Files/classes and architecture

- [`Endpoints/Alerts/Edit.cs`](<../../../production/Project-D/30 Client/32 Web and Api/App.Client.Web/Endpoints/Alerts/Edit.cs>) validates id/subtype, derives `UserId`, maps to `Alert`, and composes Core.
- [`Processes/Alerts/Edit.cs`](<../../../production/Project-D/20 Domain/24 Processes/App.Domain.Processes/Alerts/Edit.cs>) repeats validation, reloads the existing alert, recalculates `NextRun` if frequency changes, clears prior run state, and calls `UpdateAlert`.
- The repository contract/implementation under `20 Domain/23 Repository` supplies the persistence boundary.

Advantages: mutation-specific rules and derived state are explicit; the actor cannot supply its own owner id; existing state is loaded before deciding changes. Concerns: Core has no class-level security; a missing existing alert can be dereferenced; duplicated validation can drift; concurrency/version checks are absent.

## Implementation B — self-service update derives actor inside Core (Project J)

### Files/classes and architecture

- Auto API [`Web/Processes/Users/UpdatePersonalDetails.cs`](<../../../production/Project-J/04 Clients/01 Web/Processes/Users/UpdatePersonalDetails.cs>).
- Core [`Users/UpdatePersonalDetails.cs`](<../../../production/Project-J/03 Core/03 Processes/Users/UpdatePersonalDetails.cs>) validates, reads the authenticated user, reloads the profile, updates a serialized `PersonalDetails` projection, and separately updates basic user columns.
- Organization variant: Auto API and Core [`UpdateSahOrganization.cs`](<../../../production/Project-J/03 Core/03 Processes/Organizations/UpdateSahOrganization.cs>) with required-field, email, uniqueness, and changeability specifications.

Advantages: client cannot select another user for the self-service flow; explicit whitelisting avoids blindly persisting the DTO; repository-backed update rules are visible. Concerns: two repository writes are not one transaction; Auto API offers no boundary stage for transport-only policy; process-level role attributes are incomplete/TODO in places; validation loads state and can dereference null.

## Implementation C — local/remote synchronization (Project G)

### Files/classes and architecture

- Auto API [`Patients/UpdatePatient.cs`](<../../../production/Project-G/06 Clients/01 Web/Processes/Patients/UpdatePatient.cs>) → Core [`Patients/UpdatePatient.cs`](<../../../production/Project-G/05 Core/04 Processes/Patients/UpdatePatient.cs>) → `IOhdService` and `IPatientRepository`.

The Core process validates, obtains canonical local/external ids, detects whether remote contact fields changed, updates OHD first, then updates the database.

Advantages: remote synchronization is conditional; integration failure is mapped to an expected fault; local ids are canonicalized before write. Concerns: remote-first ordering can leave OHD changed when the local update fails; no compensation/idempotency token is shown; security exists only on the API wrapper; API uses an entity-shaped input rather than a narrow patch contract.

## Differences

D treats update as replacement plus recomputation; J uses narrow fields and current-user ownership; G coordinates a local record and remote system. B's [`Core/Users/UpdateUser.cs`](<../../../production/Project-B/05 Core/03 Processes/Users/UpdateUser.cs>) updates user then access in separate calls with no validation, while `UserRepository.UpdateUserAccess` is internally transactional only for delete-plus-insert of access rows.

## Signals mechanisms involved

Explicit and Auto API processes, request mapping, `Context.Authentication`, class security, specifications, child composition, expected fault results, and repository contracts. Signals itself supplies no optimistic concurrency or unit of work.

## Relationship to Boilerplate

Boilerplate has no full update endpoint. Its layering and repository contract direction support separating API mapping from a Core command, but production supplies the behavior. The current API docs favor an explicit adapter when deriving trusted actor fields.

## Candidate preferred approach

Candidate only: use a narrow, descriptively named update command, derive actor/tenant at the boundary or inside a directly secured Core process, validate existence/ownership before side effects, load the current aggregate once, whitelist mutable fields, recompute server-owned state, and persist one local aggregate atomically. For remote synchronization, state the ordering/idempotency/compensation policy explicitly. Return not-found/conflict/validation faults rather than allowing null dereferences or silent success.

## Possible legacy approaches

Generic entity replacement from a transport DTO; empty validation; edge-only authorization by accident; multiple repository writes assumed atomic; `POST` wrappers whose Core can be directly dispatched without protection; and remote-first writes with no recovery path. Auto APIs are not inherently legacy, but they are a poor fit when identity or field ownership must be mapped at the edge.

## Confidence

**Confidence: HIGH.** The observed variants and boundary recommendation are strong; remote ordering still depends on system-of-record intent.

## Questions requiring human judgement

- Which system is authoritative in dual-write updates?
- Are updates full replacements, field patches, or workflow transitions?
- Is optimistic concurrency required for any aggregate?
- Should actor derivation live at the API edge, Core `Auth`, or both?
