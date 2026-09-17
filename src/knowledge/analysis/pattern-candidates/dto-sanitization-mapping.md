# Pattern: DTO sanitization and mapping

## Projects inspected

All production repositories and Signals-Boilerplate. Deep comparisons: Boilerplate/D/K `ApiQueryOptions`, B/D explicit create/update adapters, J Proxy/Auto APIs, G public booking, and K file input.

## Implementation A — host input implements `IDtoData` and maps to Core (Boilerplate/D/K/B)

### Files/classes and architecture

Boilerplate [`ApiQueryOptions.cs`](<../../../upstream/Signals-Boilerplate/30 Hosts/01 Web/App.Web/Endpoints/Base/Dtos/ApiQueryOptions.cs>) sanitizes nested filters/orders into Core [`QueryOptions.cs`](<../../../upstream/Signals-Boilerplate/10 Core/01 Domain/App.Core.Domain/Common/QueryOptions.cs>). D alert create stamps the authenticated user after mapping; B create user generates security data inside Core.

Advantages: public contracts do not expose entities/repository types; nested values are sanitized; identity and server-owned fields cannot be spoofed; versioning is possible. Concerns: hand mapping is repetitive and can omit/mis-map fields; duplicated DTO families drift.

## Implementation B — Proxy request/response mapping (Project J)

J [`Applications/ListApplications.cs`](<../../../production/Project-J/04 Clients/01 Web/Processes/Applications/ListApplications.cs>) maps API query data to Core and maps entities/computed fields/total count into response DTOs. This keeps a concise adapter but still requires explicit fault and metadata handling.

## Implementation C — direct Auto exposure (Projects I/J)

I [`Products/SearchProducts.cs`](<../../../production/Project-I/04 Clients/01 Web/Processes/Products/SearchProducts.cs>) exposes the Core request/result directly. It is appropriate when the Core contract is intentionally public and contains no server-owned fields, but tightly couples transport to business evolution.

## Differences

Explicit mapping provides the strongest boundary; Proxy is a concise mapped boundary; Auto has no boundary. Production mapping defects—C assembly's `SubSubSpecificActivityId` source and K export/header column mismatches—show that explicit mapping also needs targeted tests.

## Signals mechanisms involved

`IDtoData`, API parameter sanitization, explicit/Proxy/Auto APIs, mapping extensions, `ListResult.TotalCount`, caller context, and file DTOs.

## Relationship to Boilerplate

Boilerplate strongly favors host DTO → sanitized Core DTO → domain result → host DTO for non-trivial endpoints. That is aligned with current API documentation.

## Candidate preferred approach

Keep public and Core DTOs distinct where identity, compatibility, or representation matters; sanitize every nested input; whitelist mapped fields; derive actor/server-owned values after sanitization; explicitly map faults and result metadata; use Auto only when coupling is intentional; and add mapping-contract tests for similarly named/positioned fields.

## Possible legacy approaches

Returning persistence entities publicly, trusting client actor IDs, shallow sanitization of nested query data, Auto used for complex commands, reflection mapping without an allow-list, and untested positional spreadsheet mappings.

## Confidence

**Confidence: HIGH.**

## Questions requiring human judgement

- Which existing API/entity shapes are frozen for client compatibility?
- Is a generated mapping approach acceptable if it remains allow-listed and tested?
- Which public inputs currently contain server-owned identity or status fields?
