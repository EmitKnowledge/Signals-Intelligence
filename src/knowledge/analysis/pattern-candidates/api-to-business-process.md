# Pattern: API process to business process

## Projects inspected

All ten production repositories and Boilerplate. Deep traces: Boilerplate user list/details, B create user, D alert add/edit, G booking, J application list, and K sponsor deactivation.

## Implementation A — map, Continue, inspect, map (Boilerplate/B/D/K)

### Files/classes and architecture

Boilerplate [`Endpoints/Users/Details.cs`](<../../../upstream/Signals-Boilerplate/30 Hosts/01 Web/App.Web/Endpoints/Users/Details.cs>) maps the sanitized host input, invokes Core through `Continue`, checks the child result, and maps a public DTO. B [`CreateUser.cs`](<../../../production/Project-B/06 Clients/01 Web/WebApi/Processes/Users/CreateUser.cs>) and D [`Alerts/Add.cs`](<../../../production/Project-D/30 Client/32 Web and Api/App.Client.Web/Endpoints/Alerts/Add.cs>) follow the same shape.

Advantages: correlation/caller/stack are preserved; boundary and domain DTOs stay separate; expected faults remain typed. Concerns: hand-written adapters sometimes call `Fail(child)` without preserving the system-fault classification or repeat rules inconsistently.

## Implementation B — Proxy mapping (Project J)

J [`Applications/ListApplications.cs`](<../../../production/Project-J/04 Clients/01 Web/Processes/Applications/ListApplications.cs>) uses a Proxy process to map request and response around Core [`ListApplications.cs`](<../../../production/Project-J/03 Core/03 Processes/Applications/ListApplications.cs>). It is compact and preserves a distinct web DTO, but does not remove the need to inspect/marshal faults and metadata such as total count.

## Implementation C — Auto forwarding (Projects I/J)

I [`Products/SearchProducts.cs`](<../../../production/Project-I/04 Clients/01 Web/Processes/Products/SearchProducts.cs>) forwards directly to the Core type. This is useful for transparent exposure; however, current Signals direct mediator dispatch starts a new correlation, and there is no boundary at which to inject caller-derived data or reshape output.

## Differences

A explicitly crosses an architectural boundary. B encodes a mapped forwarding boundary. C deliberately has no mapping boundary. Several production adapters call Core correctly but read `.Result` before checking `IsFaulted`, or discard child results; those are behaviorally distinct even when the class diagram looks identical.

## Signals mechanisms involved

API DTO `IDtoData`, `Continue/ContinueWith`, typed faults, correlation/caller propagation, Proxy mapping, Auto dispatch, `ListResult.TotalCount`, and `WebMediator` HTTP execution.

## Relationship to Boilerplate

Boilerplate demonstrates A and explicitly duplicates security for direct Core safety. That is the most reviewable default; B and C should be conscious reductions.

## Candidate preferred approach

Sanitize input, derive trusted actor values, map to a Core-owned request, use `Continue`, stop immediately on `IsFaulted`, preserve meaningful fault metadata, then map only successful output. Never read a child payload or continue side effects before the fault check.

## Possible legacy approaches

Direct `Mediator.Send` inside an existing flow, result-payload reads before fault checks, ignored child results, public entity return types, and edge-only authorization with undocumented assumptions.

## Confidence

**Confidence: HIGH.**

## Questions requiring human judgement

- Should shared adapter helpers preserve `IsSystemFault` and other metadata beyond `Fail(child)`?
- Which Core operations must remain directly dispatchable?
- Are existing public entity response shapes compatibility constraints?
