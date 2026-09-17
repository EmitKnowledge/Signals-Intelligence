# Pattern: Caching

## Projects inspected

All production repositories, with concrete patterns in A, F, H, I, and J plus current Signals caching documentation.

## Implementation A — explicit application cache-aside and refresh (Project A)

### Files/classes and architecture

A [`Instruments/ListInstruments.cs`](<../../../production/Project-A/05 Core/03 Processes/Instruments/ListInstruments.cs>) caches stable public instrument data but bypasses the shared entry for user-specific variants. [`Caching/RefreshCachedEntries.cs`](<../../../production/Project-A/05 Core/03 Processes/Caching/RefreshCachedEntries.cs>) uses a lock, invalidates, and warms known entries; an API adapter and scheduled self-call trigger it. The remote instrument repository also caches integration responses.

Advantages: keys/invalidation are domain-visible; personalized data is treated differently; refresh can warm expensive data. Concerns: some child results are unchecked; lock scope/ownership is unclear across nodes; the same data can be cached at multiple layers.

## Implementation B — whole-lookup caching then local filtering (Project J)

J [`Lookups/ListCities.cs`](<../../../production/Project-J/03 Core/03 Processes/Lookups/ListCities.cs>) caches a stable whole lookup and filters the cached collection for each request. This avoids key explosion and is well suited to small reference data, but stale-data policy and collection size must remain bounded.

## Implementation C — framework output caching (Project F)

F [`GetAllWorkTypes.cs`](<../../../production/Project-F/30 Client/32 Web and Api/App.Client.Web.Processes/WorkScheduling/GetAllWorkTypes.cs>) uses an eight-hour public output-cache attribute. It is concise, but current output-cache keys omit request body, user, HTTP method, and query-key names, making it unsafe for personalized or ambiguous requests.

## Differences

A/J choose explicit semantic keys and invalidation; C delegates key construction to the framework. H/I integrations also cache remote configuration/reference data, where failure and stale fallback policies differ from HTTP response caching.

## Signals mechanisms involved

`ICache`, configured cache providers, locking, output-cache attributes, process composition, recurring refresh, and current Redis/provider implementation caveats.

## Relationship to Boilerplate

Boilerplate registers cache infrastructure but does not establish a richer invalidation convention. Current documentation explicitly cautions against broad output caching and highlights key/provider limitations.

## Candidate preferred approach

Prefer explicit cache-aside for small, stable, non-personalized domain/reference data; name/version keys; define TTL, invalidation, stale-on-failure, and multi-node lock behavior; cache the canonical set when cheap local filtering is safe; and propagate refresh faults. Use framework output caching only after verifying complete key isolation for that endpoint.

## Possible legacy approaches

Output caching personalized/POST responses, keys that omit identity or query structure, overlapping uncoordinated cache layers, process-local locking presented as cluster-wide, and refresh jobs that report success after failed children.

## Confidence

**Confidence: MEDIUM.** Framework caveats are explicit, but freshness and invalidation requirements are domain-specific.

## Questions requiring human judgement

- Which data may be stale, and for how long?
- Are cache locks required across service instances?
- Which output-cached endpoints have been checked against the current key algorithm?
