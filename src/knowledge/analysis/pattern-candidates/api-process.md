# Pattern: API process

## Projects inspected

All production repositories. Deep comparison: D/K explicit endpoints, J/G Proxy APIs, I/J Auto APIs, and Signals-Boilerplate explicit endpoints. Reconciled with [`feature-placement.md`](../../docs/architecture/feature-placement.md) and [`naming-and-namespaces.md`](../../docs/architecture/naming-and-namespaces.md).

## Implementation A — explicit transport adapter (Boilerplate, D, K, B)

### Files/classes and architecture

Boilerplate [`Endpoints/Users/List.cs`](<../../../upstream/Signals-Boilerplate/30 Hosts/01 Web/App.Web/Endpoints/Users/List.cs>) owns HTTP method, authentication/authorization, request sanitization, Core composition, fault mapping, and output DTO mapping. D [`Alerts/Add.cs`](<../../../production/Project-D/30 Client/32 Web and Api/App.Client.Web/Endpoints/Alerts/Add.cs>) also derives trusted `UserId`; K uses the same explicit endpoint convention widely.

Advantages: transport and domain contracts can evolve independently; caller-derived values cannot be spoofed; the boundary is a natural place for HTTP-specific validation. Concerns: repetitive mapping/security; duplicated validation can drift; explicit adapters must preserve child faults correctly.

## Implementation B — Proxy API (J and G)

J [`Applications/ListApplications.cs`](<../../../production/Project-J/04 Clients/01 Web/Processes/Applications/ListApplications.cs>) proxies to Core while mapping query, result, and total count. G [`Services/ListServices.cs`](<../../../production/Project-G/06 Clients/01 Web/Processes/Services/ListServices.cs>) adds security but omits an explicit `[SignalsApi]`, relying on permissive method discovery.

Advantages: concise typed forwarding with response mapping. Concerns: implicit/ANY HTTP exposure is incompatible with the documented current dispatcher, which only executes GET/POST; Proxy is unnecessary if no mapping/boundary policy exists.

## Implementation C — Auto API (I and J)

I [`Products/SearchProducts.cs`](<../../../production/Project-I/04 Clients/01 Web/Processes/Products/SearchProducts.cs>) transparently exposes Core search; J uses Auto wrappers for several updates/lookups. Advantages: very low boilerplate. Concerns: Core input/output become public contracts; boundary authorization and actor mapping are easy to omit; direct dispatch creates a new correlation rather than continuing the current flow.

## Differences

Explicit APIs are adapters, Proxy APIs are mapped forwarding, and Auto APIs are transparent exposure. Production uses all three, sometimes inconsistently. Current docs require `[SignalsParameterBinding]` on the process class and support GET/POST execution only.

## Signals mechanisms involved

`ApiProcess`, `ApiProxyProcess`, `ApiAutoProcess`, `[SignalsApi]`, `[SignalsParameterBinding]`, `IDtoData`, `Context`, caller identity, filters, and API result mapping.

## Relationship to Boilerplate

Boilerplate overwhelmingly favors explicit APIs where mapping/security matters. The architecture guidance confirms Web `Endpoints/<Feature>` as the owner of public DTOs, binding/sanitation, actor extraction, security, and result mapping. It also makes endpoint namespace/class names route compatibility contracts and intentionally prefers descriptive names over Boilerplate's generic examples.

## Candidate preferred approach

Place APIs in Web and use an explicit, descriptively named process when deriving identity, validating transport concerns, changing DTO shape, mapping faults, or stabilizing a public contract. Use Proxy only for deliberate typed mapping. Use Auto only for genuinely transparent, already-secured Core operations whose contracts are intended to be public. Declare GET or POST explicitly, place binding attributes on the class, and preserve/version existing convention routes when names change.

## Possible legacy approaches

Methodless/ANY APIs, PUT/DELETE assumptions under the current dispatcher, binding attributes on properties, HTTP concerns in Core, and Auto exposure used merely to save mapping code.

## Confidence

**Confidence: HIGH.** Current framework behavior is explicit; older Signals 1–3 hosts still require version-aware interpretation.

## Questions requiring human judgement

- Which current clients depend on routes using implicit or non-GET/POST methods?
- Which Auto endpoints are intentionally public Core contracts?
- Is duplicated edge/Core authorization defense-in-depth or accidental repetition?
