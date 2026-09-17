# Pattern: Naming and process identity

## Projects inspected

All production repositories and Signals-Boilerplate were searched for process, namespace, DTO, repository, distributed, recurring, and startup names. Deep comparisons: generic `List`/`Details`/`Add`/`Edit` in Boilerplate/D/K, descriptive G/F/B workflows, and legacy namespace/misspelling variants. Reconciled with [`naming-and-namespaces.md`](../../docs/architecture/naming-and-namespaces.md).

## Implementation A — short generic process names scoped only by namespace (Boilerplate, D, K)

### Files/classes and architecture

Boilerplate Core [`Users/List.cs`](<../../../upstream/Signals-Boilerplate/10 Core/03 Processes/App.Core.Processes/Users/List.cs>) and API [`Users/List.cs`](<../../../upstream/Signals-Boilerplate/30 Hosts/01 Web/App.Web/Endpoints/Users/List.cs>) use `List`; D uses `Add`/`Edit` for alerts; K repeats `List`, `Details`, `Add`, and `Edit` across features.

Advantages: compact call sites and familiar CRUD grouping; namespace-derived API routes are predictable. Concerns: current Signals uses the unqualified type name for authorization features and default process names used by channels/locks, so unrelated generic names can collide; logs/stacks are ambiguous; renaming an existing API changes its convention route and renaming distributed work can change channel identity.

## Implementation B — action-plus-subject business names (Projects G, F, B)

G [`FinalizeAppointmentCreation.cs`](<../../../production/Project-G/05 Core/04 Processes/Appointments/FinalizeAppointmentCreation.cs>), F [`ProcessServaraScheduleEvents.cs`](<../../../production/Project-F/30 Client/31 Background/App.Client.Background.Processes/Integrations/WorkScheduling/ProcessServaraScheduleEvents.cs>), and B [`RunRestartInProgressConfigurations.cs`](<../../../production/Project-B/06 Clients/02 Background Service/Processes/RunRestartInProgressConfigurations.cs>) use globally descriptive action-subject names.

Advantages: operational traces and authorization features are legible; default channel/lock identity is much less likely to collide; the use case is clear outside its namespace. Concerns: long names can expose provider terminology or schedule details; existing public/message names cannot be casually modernized.

## Implementation C — legacy physical and spelling conventions

Older projects place concrete repositories/integrations under a solution folder called `Domain`, use `Processes` rather than `Endpoints` for Web adapters, or retain misspellings such as K's `Notificatioins`. These may still have correct compile-time dependency direction, but physical naming obscures ownership and misspelled public/configuration/message identifiers may already be compatibility contracts.

## Differences

A relies on namespace uniqueness that Signals runtime identity does not always preserve. B makes runtime identity explicit in the class name. C shows why physical layout and true dependency violations must be evaluated separately: a folder rename alone does not improve architecture, while an SDK referenced by Core does.

## Signals mechanisms involved

Convention routes from endpoint full names, authorization feature identity, process execution stacks/logs, default distributed channel names, recurring/in-process lock names, localization/specification keys, assembly scan sets, and serialized message compatibility.

## Relationship to Boilerplate

The architecture guidance intentionally strengthens Boilerplate: new code should prefer `SearchPatients`, `GetPatientDetails`, or `ProcessDueAlerts` over `List`, `Details`, or `Sync`. Existing Boilerplate-style names remain evidence of compatibility-sensitive production convention, not names to mass-change.

## Candidate preferred approach

Use action-plus-subject class names that are unique across each relevant host/Worker scan graph; keep feature terms consistent across Web, Core, contracts, repositories, integrations, and tests; reserve `Dto` for boundaries; name remote adapters `Client`/`Gateway`/`Integration` unless they truly offer repository semantics; and treat route, channel, configuration, localization, and message names as versioned compatibility contracts. Correct new misspellings, but migrate existing identifiers deliberately.

## Possible legacy approaches

Bare `List`/`Details`/`Add`/`Edit`/`Sync` for unrelated processes, numeric folders in namespaces, generic `Helpers` ownership, external HTTP adapters called repositories by default, provider names leaking into neutral Core contracts, and mass namespace/class renames without route/channel migration.

## Confidence

**Confidence: HIGH.** Current Signals runtime identity behavior and the architecture naming policy are explicit; production contains both compared variants.

## Questions requiring human judgement

- Which generic process names currently collide within deployed scan sets or authorization policies?
- Which endpoint routes and distributed channel names are externally persisted or client-visible?
- Where should compatibility aliases/versioned endpoints be used instead of renaming in place?
