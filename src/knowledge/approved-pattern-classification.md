# Approved production pattern classifications

## Status and evidence boundary

These reviewed classifications are the evidence boundary for the production developer knowledge system. `CANONICAL` means the pattern should be preferred for new implementation, `ACCEPTABLE` means it may remain in existing code but a stronger target is identified, and `LEGACY` means it may need to be understood during maintenance but must not be copied as current-version new-work precedent. The [version compatibility gate](docs/architecture/signals-version-compatibility.md) permits the only verified package-compatible legacy-major syntax inside an older-major module when upgrade is out of scope. Agent-facing instructions live in `AGENTS.md`, `agent/`, `patterns/`, and `skills/`; this file retains the detailed classification evidence.

Reliability target language in this evidence—outbox/inbox, deduplication, step ledgers, reconciliation, or atomic leases—does not approve a generic implementation. Apply the [reliability design gate](docs/architecture/reliability-design-gate.md): use explicit accepted best effort or a repository-specific approved protocol, otherwise stop before infrastructure design.

The architecture source is now present. [`canonical-solution-structure.md`](docs/architecture/canonical-solution-structure.md) declares the target for new Signals 4.x applications and gives evidence priority to current Boilerplate structure, current Signals behavior, and then production extensions/failure modes. The classifications below use that authority directly; product/deployment decisions that the architecture intentionally leaves conditional remain in [`human-review-required.md`](analysis/human-review-required.md).

## Architecture reconciliation

- [`canonical-solution-structure.md`](docs/architecture/canonical-solution-structure.md), [`layer-responsibilities.md`](docs/architecture/layer-responsibilities.md), and [`feature-placement.md`](docs/architecture/feature-placement.md) confirm the proposed explicit Web adapter, reusable Core process, inward port, outward adapter, DTO mapping, repository transaction, filtering/paging, and validation classifications.
- [`application-startup.md`](docs/architecture/application-startup.md) confirms per-executable composition roots, deliberate marker-based scanning, minimal Migrator bootstrap, host-specific aspect selection, and graceful Worker shutdown.
- [`testing-architecture.md`](docs/architecture/testing-architecture.md) confirms the layered suite and defines the static-state isolation mechanism, so test isolation no longer requires a separate policy decision.
- [`feature-placement.md`](docs/architecture/feature-placement.md) confirms identifier/version-key messages and rehydrated `Work`, identifies the reliability properties needed for durable intent or multi-instance exclusion, and routes unapproved protocols to the reliability design gate. The incomplete production variants remain `ACCEPTABLE`, not canonical.
- The new authority promotes classification 3 from `ACCEPTABLE` to conditional `CANONICAL` and adds classifications 29–31 for solution/dependency structure, process naming, and application startup/host lifecycle.

## Summary

| # | Pattern | Classification | Confidence |
|---:|---|---|---|
| 1 | Explicit HTTP adapter as the default API boundary | CANONICAL | High |
| 2 | Sanitize/map/`Continue`/fault-check/map across API-to-Core | CANONICAL | High |
| 3 | Duplicate coarse security at API and directly callable Core boundaries | CANONICAL | High |
| 4 | Named reusable Core use-case process | CANONICAL | High |
| 5 | Explicit semantic cache-aside after a demonstrated need | CANONICAL | Medium |
| 6 | Host-owned typed configuration and composition | CANONICAL | Medium |
| 7 | Compensation and outcome markers without a durable workflow protocol | ACCEPTABLE | Medium |
| 8 | Explicit create adapter plus reusable aggregate command | CANONICAL | High |
| 9 | Domain-named deactivate/archive/delete command | CANONICAL | High |
| 10 | Explicit per-executable DI composition root | CANONICAL | High |
| 11 | Identifier-only distributed work with rehydration, without a reliable-delivery envelope | ACCEPTABLE | Medium |
| 12 | Sanitized transport DTO plus allow-listed mapping | CANONICAL | High |
| 13 | Inheritance-based shared external-client base | ACCEPTABLE | High |
| 14 | Staged file import/export as currently implemented | ACCEPTABLE | Medium |
| 15 | Allow-listed, parameterized filtering with separate mandatory scope | CANONICAL | High |
| 16 | Secured and scoped details query through an explicit adapter | CANONICAL | High |
| 17 | Tracked notification relay/fan-out without durable intent semantics | ACCEPTABLE | Medium |
| 18 | Framework lifecycle telemetry plus redacted operational records | CANONICAL | Medium |
| 19 | Normalized repository-owned offset pagination plus count | CANONICAL | High |
| 20 | `Continue` composition with an explicit failure policy | CANONICAL | High |
| 21 | Durable recurring poller with per-item status but no atomic lease convention | ACCEPTABLE | Medium |
| 22 | Inward capability repository/port with exported adapter | CANONICAL | High |
| 23 | Typed expected faults and centralized unexpected-exception handling | CANONICAL | High |
| 24 | Database-owned search/filter/order/page/count | CANONICAL | High |
| 25 | Layered tests with explicit Signals static-state isolation | CANONICAL | High |
| 26 | Repository-scoped explicit local transaction | CANONICAL | High |
| 27 | Narrow update command with reload, allow-list, and atomic persistence | CANONICAL | High |
| 28 | Transport validation plus Core specifications and storage constraints | CANONICAL | High |
| 29 | Canonical layered solution structure with inward dependencies | CANONICAL | High |
| 30 | Descriptive, collision-safe process names with stable compatibility identifiers | CANONICAL | High |
| 31 | Ordered, host-specific startup and graceful lifecycle | CANONICAL | High |

The approved candidate-family and architecture synthesis comprises 25 `CANONICAL` and 6 `ACCEPTABLE` classifications. Fourteen repeated unsafe, obsolete, or misleading production shapes are classified separately as `LEGACY` below.

## Detailed classifications

### 1. Explicit HTTP adapter as the default API boundary

- **Pattern:** Use an explicit `ApiProcess` whenever the endpoint derives identity, applies transport policy, stabilizes a public contract, or maps request/response types.
- **Classification:** **CANONICAL**.
- **Reason:** It makes the public trust boundary reviewable and decouples HTTP contracts from Core contracts. Proxy and Auto are useful reductions, but only when their narrower preconditions are deliberately met.
- **Relevant Signals rule:** [`api-processes.md`](docs/signals/api-processes.md) says explicit APIs are for boundary authorization, identity extraction, mapping, validation, and HTTP access; current execution supports only explicit GET/POST body execution, and the binding attribute belongs on the process class.
- **Relevant Boilerplate evidence:** [`Endpoints/Users/List.cs`](<../upstream/Signals-Boilerplate/30 Hosts/01 Web/App.Web/Endpoints/Users/List.cs>) owns HTTP policy, sanitization, Core composition, fault mapping, and output mapping.
- **Production example:** Project D [`Endpoints/Alerts/Add.cs`](<../production/Project-D/30 Client/32 Web and Api/App.Client.Web/Endpoints/Alerts/Add.cs>) derives the trusted user and maps to Core.
- **Alternative examples:** Project J [`Applications/ListApplications.cs`](<../production/Project-J/04 Clients/01 Web/Processes/Applications/ListApplications.cs>) is a valid Proxy mapping boundary; Project I [`Products/SearchProducts.cs`](<../production/Project-I/04 Clients/01 Web/Processes/Products/SearchProducts.cs>) is a valid Auto boundary only if the Core contract is intentionally public and already secured.
- **Migration considerations:** Preserve public routes and DTOs while introducing an explicit adapter; do not mechanically replace compatible Proxy/Auto endpoints. Add route/binding integration tests before changing method metadata.
- **Confidence level:** **HIGH**.

### 2. API-to-Core mapping through `Continue`

- **Pattern:** Sanitize input, derive trusted fields, map to a Core request, call the child with `Continue`, check `IsFaulted`, then map the successful result.
- **Classification:** **CANONICAL**.
- **Reason:** This preserves correlation/caller/stack metadata and prevents faulted payload access while keeping transport and business contracts independent.
- **Relevant Signals rule:** [`process-composition.md`](docs/signals/process-composition.md) reserves `Continue`/`ContinueWith` for correlation-preserving child execution and requires child faults to be checked before payload use; [`results-and-errors.md`](docs/signals/results-and-errors.md) defines explicit result propagation.
- **Relevant Boilerplate evidence:** [`Endpoints/Users/Details.cs`](<../upstream/Signals-Boilerplate/30 Hosts/01 Web/App.Web/Endpoints/Users/Details.cs>) maps the host DTO, continues to Core, checks the result, and maps the response.
- **Production example:** Project B [`WebApi/Processes/Users/CreateUser.cs`](<../production/Project-B/06 Clients/01 Web/WebApi/Processes/Users/CreateUser.cs>) follows the explicit adapter-to-Core flow.
- **Alternative examples:** Project J Proxy mapping is concise when mapping is the whole boundary; Project I Auto forwarding intentionally removes the mapping boundary and starts a separate mediator correlation.
- **Migration considerations:** Replace in-flow `Context.Mediator.Dispatch` only where one logical correlation is intended. Audit every child result before moving payload reads or side effects.
- **Confidence level:** **HIGH**.

### 3. Coarse security at API and classified Core boundaries

- **Pattern:** Put authentication/role policy on the public endpoint; classify each Core process as a public entry, trusted-host entry, reusable secured child, or private implementation detail; enforce the required caller-independent Core policy and ownership/participation with trusted actor data.
- **Classification:** **CANONICAL**.
- **Reason:** The architecture assigns public authentication/role policy to Web and treats a Core process with a top-level/direct/reusable caller or incomplete inventory as directly callable. Resource ownership/participation remains a Core decision; edge-only security requires the complete documented internal-only exception.
- **Relevant Signals rule:** [`authorization.md`](docs/signals/authorization.md) defines the caller/trust classifications and internal-only evidence, states that roles are ORed, and requires background work to re-check durable authorization invariants. [`feature-placement.md`](docs/architecture/feature-placement.md) applies that rule to the canonical Web/Core feature flow.
- **Relevant Boilerplate evidence:** Web [`Endpoints/Users/Details.cs`](<../upstream/Signals-Boilerplate/30 Hosts/01 Web/App.Web/Endpoints/Users/Details.cs>) and Core [`Users/Details.cs`](<../upstream/Signals-Boilerplate/10 Core/03 Processes/App.Core.Processes/Users/Details.cs>) repeat coarse security and scope by caller.
- **Production example:** Project K repeats security in [`DeactivateSponsor.cs`](<../production/Project-K/20 Domain/24 Processes/App.Domain.Processes/Sponsors/DeactivateSponsor.cs>) and its API adapter.
- **Alternative examples:** Project J combines route roles with participation rules; Project F uses token-or-role branching; Projects B and I contain edge-only or externally implied trust boundaries.
- **Migration considerations:** Inventory direct and non-HTTP callers before changing existing attributes. For new features, secure the public adapter and every Core process classified as directly callable, add ownership checks in Core, and satisfy every internal-only exception condition rather than relying on convention.
- **Confidence level:** **HIGH**.

### 4. Named reusable Core use-case process

- **Pattern:** Represent a command, query, or orchestration as a focused Core `BusinessProcess` with `Auth`/`Validate`/`Handle`, inward-facing imports, typed results, and explicit child composition.
- **Classification:** **CANONICAL**.
- **Reason:** It is the stable common denominator across every project and is the boundary the framework lifecycle is designed to execute.
- **Relevant Signals rule:** [`business-processes.md`](docs/signals/business-processes.md) requires reusable synchronous work to use the business lifecycle, validate before side effects, and immediately propagate required child faults.
- **Relevant Boilerplate evidence:** [`Users/Details.cs`](<../upstream/Signals-Boilerplate/10 Core/03 Processes/App.Core.Processes/Users/Details.cs>) and [`Users/List.cs`](<../upstream/Signals-Boilerplate/10 Core/03 Processes/App.Core.Processes/Users/List.cs>) are focused Core use cases using imported contracts and typed results.
- **Production example:** Project G [`CreateOnlineBooking.cs`](<../production/Project-G/05 Core/04 Processes/OnlineBooking/CreateOnlineBooking.cs>) is a named orchestration of reusable children.
- **Alternative examples:** Project F's direct-repository Web lookup is tolerable for an existing trivial read but collapses the reusable Core boundary; large processes that mix SQL, HTTP, mapping, and notifications are not a new-work model.
- **Migration considerations:** Extract a Core process when an API-owned operation gains reuse, security, business rules, or orchestration. Avoid fragmenting private pure helper steps into processes solely for DI.
- **Confidence level:** **HIGH**.

### 5. Explicit semantic cache-aside after a demonstrated need

- **Pattern:** Cache small, stable, non-personalized data behind application-owned semantic keys, explicit TTL/invalidation/staleness rules, and verified provider behavior.
- **Classification:** **CANONICAL**.
- **Reason:** When caching is justified, explicit cache-aside makes identity and invalidation visible, unlike the framework output-cache key, which omits security-relevant dimensions. New work should remain uncached until measurement or availability requirements justify the added consistency boundary.
- **Relevant Signals rule:** [`caching.md`](docs/signals/caching.md) prohibits output caching of authorization-sensitive, personalized, body-dependent, or side-effecting results and requires provider-level expiry/invalidation tests.
- **Relevant Boilerplate evidence:** [`Signals.Startup.cs`](<../upstream/Signals-Boilerplate/30 Hosts/01 Web/App.Web/Signals.Startup.cs>) registers cache infrastructure but establishes no domain invalidation convention, so registration alone is not a pattern endorsement.
- **Production example:** Project A [`Instruments/ListInstruments.cs`](<../production/Project-A/05 Core/03 Processes/Instruments/ListInstruments.cs>) uses stable application keys and bypasses shared entries for user-specific variants; [`RefreshCachedEntries.cs`](<../production/Project-A/05 Core/03 Processes/Caching/RefreshCachedEntries.cs>) invalidates and warms entries.
- **Alternative examples:** Project J caches a bounded whole lookup and filters locally; Project F's attribute output caching is only acceptable after complete key-isolation verification.
- **Migration considerations:** Inventory cache consumers and writers before renaming/versioning keys. Add provider behavior tests before moving between in-memory and Redis implementations; remove personalized output caching before refactoring internals.
- **Confidence level:** **MEDIUM**.

### 6. Host-owned typed configuration and composition

- **Pattern:** Register dependency-light typed configuration centrally and bind it once per executable host; let Core read stable application policy from that assembly while using a narrow Core port for dynamic, substitutable, or provider-shaped settings.
- **Classification:** **CANONICAL**.
- **Reason:** The host is the only layer with enough deployment context to select sources, providers, and precedence, while the architecture explicitly permits Core Processes to reference the dependency-light typed Configuration assembly for stable policy. A port is the stronger boundary only when behavior must vary independently or would otherwise expose provider mechanics.
- **Relevant Signals rule:** [`configuration.md`](docs/signals/configuration.md) requires all framework configuration before bootstrap, a deliberate assembly list, explicit provider selection, and treatment of configuration as static process-wide state rather than request state. [`dependency-rules.md`](docs/architecture/dependency-rules.md) permits Core Processes to reference Configuration under those ownership constraints.
- **Relevant Boilerplate evidence:** Web [`Signals.Startup.cs`](<../upstream/Signals-Boilerplate/30 Hosts/01 Web/App.Web/Signals.Startup.cs>) centralizes provider and assembly choices; `App.Configuration` owns typed application configuration.
- **Production example:** Project F maintains separate Web and worker composition roots with file and SQL-backed configuration families.
- **Alternative examples:** Project B selects channel infrastructure by environment; Project H mixes file and SQL configuration but also contains integration-local hardcoded values.
- **Migration considerations:** Define source precedence before centralizing values and preserve host-specific differences deliberately. Do not wrap every stable setting in a new interface mechanically; introduce a port when policy is runtime-replaceable, substitute-specific, or provider-shaped. Avoid full Signals bootstrap in migrations or utilities that need only configuration.
- **Confidence level:** **MEDIUM**.

### 7. Compensation and outcome markers without a durable workflow protocol

- **Pattern:** Use immediate compensation, per-item status, or a final completion marker to manage cross-system partial failure, but without a shared outbox/saga/idempotency convention.
- **Classification:** **ACCEPTABLE**.
- **Reason:** These mechanisms make partial failure more visible than naive sequential calls and can be maintained, but new critical workflows require an approved contract for durable intent, stable operation keys, repeat behavior, per-step state, and ambiguous-outcome reconciliation.
- **Relevant Signals rule:** [`overview.md`](docs/signals/overview.md) explicitly says Signals is not a transaction manager, saga, or outbox; the reliability design gate prevents the application protocol from being invented.
- **Relevant Boilerplate evidence:** Boilerplate registration demonstrates local persistence and distributed mapping but has placeholder `Work` and no complete cross-boundary consistency protocol.
- **Production example:** Project G [`CreateOnlineBooking.cs`](<../production/Project-G/05 Core/04 Processes/OnlineBooking/CreateOnlineBooking.cs>) explicitly reverts appointments if payment-order creation fails.
- **Alternative examples:** Project F records event/recipient outcomes; Project J [`SubmitApplication.cs`](<../production/Project-J/03 Core/03 Processes/Applications/SubmitApplication.cs>) writes the submitted marker only after document/email effects, leaving a crash-replay window.
- **Migration considerations:** Apply the reliability design gate before enabling retry or adding operation/step/outbox/reconciliation state. Introduce only the approved protocol around selected irreversible effects; never treat the existing process graph as atomic.
- **Confidence level:** **MEDIUM**.

### 8. Explicit create adapter plus reusable aggregate command

- **Pattern:** Use a POST API adapter for sanitization/mapping/actor derivation and a reusable Core create command for invariants, server-owned fields, atomic aggregate persistence, typed faults, and any explicit deferred-work contract.
- **Classification:** **CANONICAL**.
- **Reason:** This is the strongest repeated feature skeleton and cleanly separates transport, business, persistence, and deferred concerns.
- **Relevant Signals rule:** [`api-processes.md`](docs/signals/api-processes.md), [`business-processes.md`](docs/signals/business-processes.md), and [`distributed-processes.md`](docs/signals/distributed-processes.md) require boundary sanitization, pre-side-effect validation, explicit faults, and idempotent/revalidated background work.
- **Relevant Boilerplate evidence:** Web [`Users/Register.cs`](<../upstream/Signals-Boilerplate/30 Hosts/01 Web/App.Web/Endpoints/Users/Register.cs>) maps into Core [`Users/Register.cs`](<../upstream/Signals-Boilerplate/10 Core/03 Processes/App.Core.Processes/Users/Register.cs>) and persists through `IUserRepository`.
- **Production example:** Project B [`Core/Processes/Users/CreateUser.cs`](<../production/Project-B/05 Core/03 Processes/Users/CreateUser.cs>) provides the fullest create/persist/map/rehydrate/notify trace.
- **Alternative examples:** Project D alert creation is a compact synchronous create with durable scheduling state; Project C uses a specification-heavy insert; Project G adds payment compensation.
- **Migration considerations:** Preserve existing identifiers and API contracts, then move server-owned fields and invariants inward. Group local invariant-bearing writes into one repository transaction before adding reliable deferred delivery.
- **Confidence level:** **HIGH**.

### 9. Domain-named deactivate/archive/delete command

- **Pattern:** Model removal as an explicit lifecycle command, prefer reversible deactivation/archive where retention matters, and reserve hard delete for a declared legal/domain lifecycle with transactional dependent handling.
- **Classification:** **CANONICAL**.
- **Reason:** The business transition determines validation, audit, credential/cache invalidation, repeat behavior, and dependent integrity; a generic delete obscures those obligations.
- **Relevant Signals rule:** Current [`api-processes.md`](docs/signals/api-processes.md) means mutation commands must use POST in the existing dispatcher; Signals supplies neither transaction nor idempotency automatically.
- **Relevant Boilerplate evidence:** Boilerplate has generic repository delete operations but no complete delete endpoint; it therefore supports the repository seam, not a generic lifecycle policy.
- **Production example:** Project K [`DeactivateSponsor.cs`](<../production/Project-K/20 Domain/24 Processes/App.Domain.Processes/Sponsors/DeactivateSponsor.cs>) preserves the sponsor and explicitly disables access/rotates credentials.
- **Alternative examples:** Project G archive/unarchive is reversible and audited; Project C hard-deletes then renumbers; Project J performs a validated hard delete.
- **Migration considerations:** Do not turn existing hard deletes into soft deletes without retention/query/uniqueness analysis. For hard delete plus dependent repair, move all local changes into one transaction and define idempotent absent-record behavior.
- **Confidence level:** **HIGH**.

### 10. Explicit per-executable DI composition root

- **Pattern:** Give each executable one deliberate assembly/provider composition root, prefer explicit marker roots plus project-reference hygiene, verify the effective root-plus-direct-reference process/aspect/export graph, use settable property imports on mediated objects, validate exactly one export per contract, and isolate incompatible static graphs in tests.
- **Classification:** **CANONICAL**.
- **Reason:** It is the framework-supported dependency mechanism, keeps implementation selection at the executable boundary, prevents accidental discovery/duplicate exports, and acknowledges that Signals container/configuration state has no general public reset.
- **Relevant Signals rule:** [`dependency-injection.md`](docs/signals/dependency-injection.md) requires deliberate scanning, one export per contract, property—not field—imports, transient process treatment, and awareness that configured providers/static container state are shared. [`dependency-rules.md`](docs/architecture/dependency-rules.md) keeps concrete adapter references localized to host composition.
- **Relevant Boilerplate evidence:** Web [`Signals.Startup.cs`](<../upstream/Signals-Boilerplate/30 Hosts/01 Web/App.Web/Signals.Startup.cs>) is the clearest current host-owned composition root, though the architecture prefers marker types over its controlled name/prefix discovery.
- **Production example:** Project B [`Startup.Signals.cs`](<../production/Project-B/06 Clients/01 Web/WebApi/Startup.Signals.cs>) selects host/environment providers; Project F has separate Web and worker roots.
- **Alternative examples:** Controlled exact-name/prefix scanning is acceptable when extension-by-prefix is intentional and a startup test proves the graph. Broad production-like test bootstrap is maintainable only when serialized and controlled; field imports and service-locator access are legacy.
- **Migration considerations:** Narrow roots or project references only with startup/architecture tests because hidden processes or exports may depend on the effective one-hop discovery graph. Establish non-parallel collections or separate processes before running incompatible bootstrap graphs concurrently.
- **Confidence level:** **HIGH**.

### 11. Identifier-only distributed work without a reliable-delivery envelope

- **Pattern:** Keep the reusable distributed process and versioned transient contract in Core, deploy/scan it in both publisher and Worker with compatible serializers, complete foreground validation/state changes, then map an identifier/operation key and rehydrate in `Work`—but without a standard outbox, deduplication ledger, or acknowledgement adapter.
- **Classification:** **ACCEPTABLE**.
- **Reason:** Identifier rehydration is the strongest production payload convention and should be retained, but by itself it does not meet critical-work guarantees. Observed enqueue, retry/terminal handling, repeat behavior, step progress, and reconciliation require an approved protocol selected through the reliability design gate.
- **Relevant Signals rule:** [`distributed-processes.md`](docs/signals/distributed-processes.md) says publish is a separate unobserved failure domain, background security/validation is not rerun, and returned `Work` faults are not inspected; [`messaging.md`](docs/signals/messaging.md) says channels are not exactly-once or an outbox. [`feature-placement.md`](docs/architecture/feature-placement.md) requires shared Core ownership, publisher/consumer compatibility, operation identity, revalidation, and a reliability-gate decision.
- **Relevant Boilerplate evidence:** Core [`Users/Register.cs`](<../upstream/Signals-Boilerplate/10 Core/03 Processes/App.Core.Processes/Users/Register.cs>) demonstrates foreground/map/work shape, but its `Work` is only a placeholder and proves no delivery guarantee.
- **Production example:** Project H [`RequestPasswordReset.cs`](<../production/Project-H/20 Domain/23 Processes/App.Domain.Processes/Users/RequestPasswordReset.cs>) maps a token identifier, rehydrates token/user state, and sends localized mail.
- **Alternative examples:** Project B uses the same create-user shape; Project J submission has a final marker and replay window; Project G finalization is explicitly best-effort but lacks a complete step ledger.
- **Migration considerations:** Keep process/channel/message shape compatible while adding version/operation keys. Verify Web/Worker discovery and serializer parity, then apply the reliability design gate before transport retry, deduplication/step state, or outbox/reconciliation changes. Test the acknowledgement/duplicate/dead-letter behavior required by the approved outcome.
- **Confidence level:** **MEDIUM**.

### 12. Sanitized transport DTO plus allow-listed mapping

- **Pattern:** Own public DTOs at the transport boundary when identity, compatibility, or representation matters; sanitize nested input, allow-list mapped fields, derive server-owned values, and map faults/result metadata explicitly.
- **Classification:** **CANONICAL**.
- **Reason:** It prevents client control of domain-owned state and lets public and Core contracts evolve independently; mapping tests address the main cost of explicit duplication.
- **Relevant Signals rule:** [`api-processes.md`](docs/signals/api-processes.md) sanitizes `IDtoData` before lifecycle execution and recommends explicit adapters whenever actor or domain-owned fields must be controlled.
- **Relevant Boilerplate evidence:** [`ApiQueryOptions.cs`](<../upstream/Signals-Boilerplate/30 Hosts/01 Web/App.Web/Endpoints/Base/Dtos/ApiQueryOptions.cs>) sanitizes nested transport filters/orders and maps to Core [`QueryOptions.cs`](<../upstream/Signals-Boilerplate/10 Core/01 Domain/App.Core.Domain/Common/QueryOptions.cs>).
- **Production example:** Project D alert creation maps a host DTO and stamps the authenticated user before Core dispatch.
- **Alternative examples:** Project J Proxy mapping is a concise mapped boundary; Project I Auto exposure is acceptable only when coupling is intentional and no server-owned fields exist.
- **Migration considerations:** Preserve serialized names and response shapes during separation. Add focused contract tests before replacing reflection/implicit mapping or correcting similarly named fields.
- **Confidence level:** **HIGH**.

### 13. Inheritance-based shared external-client base

- **Pattern:** Centralize transport setup, retry/rate limiting, authentication, and integration logs in a shared base client inherited by provider-specific adapters.
- **Classification:** **ACCEPTABLE**.
- **Reason:** It provides consistent production behavior and may be maintained, but a better canonical target for new integrations is a narrow provider/domain port composed with shared transport, resilience, and redacted-telemetry policies. That avoids coupling unrelated providers through a growing base class.
- **Relevant Signals rule:** [`overview.md`](docs/signals/overview.md) leaves external transactions/idempotency to the application; [`results-and-errors.md`](docs/signals/results-and-errors.md) permits retries only for idempotent work and requires unexpected failures to retain useful detail.
- **Relevant Boilerplate evidence:** Boilerplate's `IExampleIntegration` and exported implementation demonstrate the port/adapter seam but do not provide a production resilience client.
- **Production example:** Project F [`Integrations/BaseClient.cs`](<../production/Project-F/20 Domain/25 Integrations/App.Domain.Integrations/BaseClient.cs>) centralizes throttling, strategy handling, and third-party logs.
- **Alternative examples:** Project I's provider-specific shipping repository has less abstraction and validates response status; Project G splits client/service layers but contains a global TLS-validation bypass.
- **Migration considerations:** Do not rewrite stable integrations solely to remove inheritance. Extract cross-cutting policy as composable handlers when adding a provider or when base-class changes create unrelated risk; classify reads and mutations separately before applying retry.
- **Confidence level:** **HIGH**.

### 14. Staged file import/export as currently implemented

- **Pattern:** Separate upload handling, parsing, row validation/domain mapping, bulk persistence, and declarative export, but with incomplete shared controls for file identity, versioning, atomicity, scale, and retention.
- **Classification:** **ACCEPTABLE**.
- **Reason:** The staged shape is maintainable and substantially better than monolithic import code. The stronger canonical target for new work adds content/size controls, a versioned intermediate row model, exact row diagnostics, an explicit atomic/partial policy, checksum/source outcomes, and streaming/staging limits.
- **Relevant Signals rule:** [`api-processes.md`](docs/signals/api-processes.md) owns HTTP/file state and sanitization at the edge; [`results-and-errors.md`](docs/signals/results-and-errors.md) supports `FileResult` and precise typed faults. Signals does not provide import atomicity or malware/content validation.
- **Relevant Boilerplate evidence:** Boilerplate has no production file workflow; its absence means the generic framework import abstraction is not established as an application standard.
- **Production example:** Project K [`AddProfiles.cs`](<../production/Project-K/30 Client/32 Web and Api/App.Client.Web/Endpoints/Refugees/AddProfiles.cs>) composes a parser/row validator and bulk repository flow.
- **Alternative examples:** Project B [`ExtractTokensFromFile.cs`](<../production/Project-B/05 Core/03 Processes/CampaignBuilderTool/ExtractTokensFromFile.cs>) gives stronger format diagnostics; B/K declarative CSV/Excel exports reduce formatting code.
- **Migration considerations:** Freeze/version existing headers before correcting column mappings, decide whether partial acceptance is a compatibility contract, and add upload-size/content/licensing controls before increasing volume.
- **Confidence level:** **MEDIUM**.

### 15. Allow-listed, parameterized filtering with separate mandatory scope

- **Pattern:** Keep user filters distinct from server-derived visibility constraints, validate supported field/operator/value combinations, map identifiers to fixed expressions, parameterize values, and reuse one predicate for data and count.
- **Classification:** **CANONICAL**.
- **Reason:** It preserves flexible querying without allowing clients to inject storage vocabulary or weaken tenancy/ownership policy.
- **Relevant Signals rule:** Signals sanitizes API DTO strings but does not define filter semantics; [`api-processes.md`](docs/signals/api-processes.md) explicitly says sanitization is not validation, so allow-listing and parameterization remain application responsibilities.
- **Relevant Boilerplate evidence:** [`ApiQueryOptions.cs`](<../upstream/Signals-Boilerplate/30 Hosts/01 Web/App.Web/Endpoints/Base/Dtos/ApiQueryOptions.cs>) maps to Core query options, and [`UserRepository.cs`](<../upstream/Signals-Boilerplate/20 Infrastructure/01 Repositories/App.Infrastructure.Repositories/Users/UserRepository.cs>) maps known names while binding values.
- **Production example:** Project J [`ListApplications.cs`](<../production/Project-J/03 Core/03 Processes/Applications/ListApplications.cs>) adds caller-derived constraints before repository access.
- **Alternative examples:** Project C's `AssemblyRepository` builds search/order fragments from input and has inconsistent count semantics; it is migration evidence, not a new-work option.
- **Migration considerations:** Preserve accepted public field names through a translation map. Decide reject-versus-ignore behavior for unknown filters before tightening validation, because clients may depend on silent ignoring.
- **Confidence level:** **HIGH**.

### 16. Secured and scoped details query through an explicit adapter

- **Pattern:** Use an explicit GET adapter when mapping matters, a directly secured Core query, validated identifier/visibility, repository-enforced tenant scope, secret-free projection, and explicit absence semantics.
- **Classification:** **CANONICAL**.
- **Reason:** It applies authorization at the reusable data-access boundary and prevents unrestricted entity loads or secret-bearing persistence models from escaping through HTTP.
- **Relevant Signals rule:** [`authorization.md`](docs/signals/authorization.md) requires resource-aware decisions in Core and security based on the explicit caller/trust classification; [`results-and-errors.md`](docs/signals/results-and-errors.md) requires not-found/business absence to be an explicit result rather than null success.
- **Relevant Boilerplate evidence:** Web/Core [`Users/Details.cs`](<../upstream/Signals-Boilerplate/10 Core/03 Processes/App.Core.Processes/Users/Details.cs>) scopes by role/company, and [`UserRepository.cs`](<../upstream/Signals-Boilerplate/20 Infrastructure/01 Repositories/App.Infrastructure.Repositories/Users/UserRepository.cs>) omits password/salt in normal reads.
- **Production example:** Project D [`GetAlertDetails.cs`](<../production/Project-D/30 Client/32 Web and Api/App.Client.Web/Endpoints/Alerts/GetAlertDetails.cs>) demonstrates the explicit adapter/DTO boundary, though its Core null/security behavior needs strengthening.
- **Alternative examples:** Project I Auto API over an external lookup is acceptable for an intentionally public/trusted pass-through; edge-only protection is maintainable only when the Core process satisfies the documented internal-only exception.
- **Migration considerations:** Choose 403-versus-404 policy before changing visible absence behavior. Add scoped repository methods/projections before removing Web-side filtering or entity serialization.
- **Confidence level:** **HIGH**.

### 17. Tracked notification relay/fan-out without durable intent semantics

- **Pattern:** Send through reusable channel processes and record recipient/channel outcomes, but without a consistently defined intent record, uniqueness key, required-versus-best-effort contract, or provider-delivery meaning.
- **Classification:** **ACCEPTABLE**.
- **Reason:** Durable attempt records are valuable and should be maintained, but reliable new notification work requires an approved contract for intent state, stable identity, delivery semantics, replay, and partial-failure reporting.
- **Relevant Signals rule:** [`distributed-processes.md`](docs/signals/distributed-processes.md) does not guarantee enqueue/background success; [`results-and-errors.md`](docs/signals/results-and-errors.md) requires required child failures to propagate and background acknowledgement policy to be explicit.
- **Relevant Boilerplate evidence:** Core [`Users/Register.cs`](<../upstream/Signals-Boilerplate/10 Core/03 Processes/App.Core.Processes/Users/Register.cs>) sketches deferred welcome work but has no durable notification lifecycle.
- **Production example:** Project F [`Notifications/SendEmail.cs`](<../production/Project-F/20 Domain/24 Processes/App.Domain.Processes/Notifications/SendEmail.cs>) and [`NotificationRelayRepository.cs`](<../production/Project-F/20 Domain/23 Repository/App.Domain.DataRepository/Notifications/NotificationRelayRepository.cs>) record recipient-level results.
- **Alternative examples:** Project G rehydrates event state and writes activity entries; Project K persists an in-app notification before email fan-out; Project J sends documents before its final completion marker.
- **Migration considerations:** Define what current relay rows mean before treating them as deduplication or confirmed delivery. Apply the reliability design gate before adding intent/operation state or replay, and separate required from best-effort recipients before changing parent success semantics.
- **Confidence level:** **MEDIUM**.

### 18. Framework lifecycle telemetry plus redacted operational records

- **Pattern:** Use Signals lifecycle logs for process execution, structured/redacted integration telemetry with correlation and operation IDs, and durable business outcome records where recovery depends on them.
- **Classification:** **CANONICAL**.
- **Reason:** Framework, integration, and business records answer different operational questions; joining them with stable identifiers gives observability without misusing logs as workflow state.
- **Relevant Signals rule:** [`results-and-errors.md`](docs/signals/results-and-errors.md) explains that authentication/authorization/guard rejection occurs before normal logging/auditing and `[Critical]` only sees thrown exceptions; [`execution-context.md`](docs/signals/execution-context.md) exposes correlation/runtime context.
- **Relevant Boilerplate evidence:** Web [`Signals.Startup.cs`](<../upstream/Signals-Boilerplate/30 Hosts/01 Web/App.Web/Signals.Startup.cs>) configures baseline logging; it does not establish a domain operation ledger.
- **Production example:** Project F combines host logging/audit/benchmark providers, integration records, and notification outcome records.
- **Alternative examples:** Project G per-step logging is acceptable for best-effort work when partial status is explicit; Project A's log-then-success recurring wrapper conceals required failure.
- **Migration considerations:** Establish redaction/retention before centralizing payload logs. Add gateway/security telemetry for pre-pipeline rejects and avoid duplicate logging at every parent/child layer.
- **Confidence level:** **MEDIUM**.

### 19. Normalized repository-owned offset pagination plus count

- **Pattern:** Normalize one-based page input, cap size, require deterministic order plus a unique tie-breaker, page in the repository, and calculate count from the identical predicate.
- **Classification:** **CANONICAL**.
- **Reason:** It is the dominant safe production/Boilerplate contract. Cursor pagination is a separate, versioned choice for deep or rapidly changing feeds rather than a drop-in replacement.
- **Relevant Signals rule:** Signals supplies `ListResult<T>.TotalCount` but no pagination semantics; application code must validate input and maintain result consistency.
- **Relevant Boilerplate evidence:** [`QueryOptions.cs`](<../upstream/Signals-Boilerplate/10 Core/01 Domain/App.Core.Domain/Common/QueryOptions.cs>) normalizes options and [`UserRepository.cs`](<../upstream/Signals-Boilerplate/20 Infrastructure/01 Repositories/App.Infrastructure.Repositories/Users/UserRepository.cs>) applies order and `OFFSET/FETCH` with a separate count.
- **Production example:** Projects D and K reproduce the same database-owned offset/count flow.
- **Alternative examples:** Project C uses `QueryMultiple` but inconsistent predicates; Project J pages after computed enrichment, which is acceptable only for bounded sets with explicit total semantics.
- **Migration considerations:** Preserve one-based semantics and response totals unless versioning the API. Add a stable tie-breaker before optimizing queries; introduce cursors as a new contract, not a silent behavior change.
- **Confidence level:** **HIGH**.

### 20. `Continue` composition with an explicit failure policy

- **Pattern:** Compose reusable children with `Continue`, inspect every result before payload access, and declare the workflow fail-fast, compensating, or best-effort; persist per-step outcomes when success can be partial.
- **Classification:** **CANONICAL**.
- **Reason:** Signals preserves logical execution metadata but supplies no atomicity or implicit partial-failure policy, so the application must make both invocation and outcome semantics explicit.
- **Relevant Signals rule:** [`process-composition.md`](docs/signals/process-composition.md) defines correlation preservation, full child-pipeline re-entry, explicit fault propagation, and the absence of shared transactions.
- **Relevant Boilerplate evidence:** Boilerplate endpoints and registration use `Continue` and result checks for required children.
- **Production example:** Project G [`CreateOnlineBooking.cs`](<../production/Project-G/05 Core/04 Processes/OnlineBooking/CreateOnlineBooking.cs>) visibly sequences named children and compensation.
- **Alternative examples:** Project G finalization is a legitimate best-effort fan-out if outcomes are explicit; Project A cache refresh and Project D alert processing contain ambiguous ignored child results.
- **Migration considerations:** Do not blindly make all ignored faults fail-fast; first classify each child as required or optional and account for already-performed side effects. Add outcome state before enabling replay.
- **Confidence level:** **HIGH**.

### 21. Durable recurring poller with per-item status but no atomic lease convention

- **Pattern:** Keep recurring business work normally in Core and Worker scheduling/lifecycle at the host boundary; read durable due/pending items and record per-item status, while relying on ad hoc locks or no-overlap rather than one shared atomic claim/lease/backoff convention.
- **Classification:** **ACCEPTABLE**.
- **Reason:** Durable inventory and per-item outcomes allow recovery and are suitable to maintain. New multi-instance jobs require an approved contract for atomic claim/lease behavior, bounded batches, attempt/error/next-retry state, poison handling, and explicit timezone/clock semantics.
- **Relevant Signals rule:** [`recurring-processes.md`](docs/signals/recurring-processes.md) says default no-overlap is provider-scoped/in-process, recurring child results need an explicit policy, and durable checkpoints are application-owned. [`feature-placement.md`](docs/architecture/feature-placement.md) assigns business work to Core, scheduling/lifetime to Worker, and routes multi-instance exclusion to the reliability design gate.
- **Relevant Boilerplate evidence:** Boilerplate has a minimal recurring process but no complete durable multi-instance poller or lease protocol.
- **Production example:** Project F [`ProcessServaraScheduleEvents.cs`](<../production/Project-F/30 Client/31 Background/App.Client.Background.Processes/Integrations/WorkScheduling/ProcessServaraScheduleEvents.cs>) uses durable pending events, per-item outcomes, no-overlap, and a database lock.
- **Alternative examples:** Project D due-alert scanning is recoverable but ignores child results; Project A's self-HTTP trigger and TLS bypass are not a future implementation option.
- **Migration considerations:** Determine Worker replica count before replacing locks. Preserve schedule/process identity while moving business work into Core, apply the reliability design gate, then implement only the approved claim/fencing/retry/batch/poison contract and its two-instance/recovery tests. Close scheduler resources gracefully.
- **Confidence level:** **MEDIUM**.

### 22. Inward capability repository/port with exported adapter

- **Pattern:** Define capability-oriented interfaces inward of infrastructure, inject them into Core processes, keep SQL/HTTP/provider DTOs in adapters, and expose aggregate-level atomic methods for multi-statement invariants.
- **Classification:** **CANONICAL**.
- **Reason:** This dependency direction is universal across the workspace and is the clearest boundary for testing, failure translation, and local atomicity.
- **Relevant Signals rule:** [`dependency-injection.md`](docs/signals/dependency-injection.md) defines `[Export]` implementation discovery and property `[Import]`; [`execution-context.md`](docs/signals/execution-context.md) says application repositories/clients should be explicit imports rather than context/service-locator lookups.
- **Relevant Boilerplate evidence:** [`IUserRepository.cs`](<../upstream/Signals-Boilerplate/10 Core/02 Contracts/App.Core.Contracts/IUserRepository.cs>) is implemented by exported [`UserRepository.cs`](<../upstream/Signals-Boilerplate/20 Infrastructure/01 Repositories/App.Infrastructure.Repositories/Users/UserRepository.cs>).
- **Production example:** Project B follows the same Core contract/exported Dapper implementation shape and includes compound transactional repository operations.
- **Alternative examples:** Project I applies the port pattern to remote Shipmondo calls; Project F directly imports a repository in a Web process for a simple cached lookup.
- **Migration considerations:** Split broad repositories by capability when changing them, not as a mass rename. If remote adapters retain `Repository` naming, document weaker failure/idempotency guarantees in their contracts.
- **Confidence level:** **HIGH**.

### 23. Typed expected faults and centralized unexpected-exception handling

- **Pattern:** Return coded/typed faults for expected validation and business outcomes, let unexpected infrastructure defects reach centralized handling or translate them once with original detail, and explicitly model partial results.
- **Classification:** **CANONICAL**.
- **Reason:** It aligns process, HTTP, logging, and worker behavior and prevents success-shaped failure or loss of diagnostic/retry metadata.
- **Relevant Signals rule:** [`results-and-errors.md`](docs/signals/results-and-errors.md) defines result types, HTTP mappings, exception conversion, child propagation, and the caveat that `Fail(child)` does not copy `IsSystemFault`.
- **Relevant Boilerplate evidence:** Boilerplate API adapters consistently inspect Core results before mapping successful payloads.
- **Production example:** Project K [`Mail/SendEmail.cs`](<../production/Project-K/20 Domain/24 Processes/App.Domain.Processes/Mail/SendEmail.cs>) validates and returns a fault for send failure while reserving `[Critical]` for thrown unexpected errors.
- **Alternative examples:** Project B customer delete returns an uninformative parameterless failure; Project F/G contain success-shaped or best-effort failures that need explicit partial semantics.
- **Migration considerations:** Preserve public error codes/messages while enriching internal metadata. Audit catch blocks before removing them, because worker acknowledgement can change when a returned fault becomes a thrown exception.
- **Confidence level:** **HIGH**.

### 24. Database-owned search/filter/order/page/count

- **Pattern:** Use an explicit boundary DTO, normalize/cap options, derive security scope server-side, and let the repository execute parameterized search/filter/order/page/count with a typed list and total.
- **Classification:** **CANONICAL**.
- **Reason:** It keeps expensive set operations near storage, preserves consistent predicates, and prevents public query objects from becoming raw SQL vocabulary.
- **Relevant Signals rule:** [`api-processes.md`](docs/signals/api-processes.md) supplies sanitization but not query validation; [`business-processes.md`](docs/signals/business-processes.md) supports a reusable Core query and typed `ListResult`.
- **Relevant Boilerplate evidence:** Web/Core/Repository `Users/List` implements the complete sanitized adapter → Core query → repository page/count flow.
- **Production example:** Projects D and K reproduce the pattern; Project K adds actor-aware exclusion in Core.
- **Alternative examples:** Project J enriches and filters computed fields in process memory, which is acceptable only as an explicit bounded exception; Project I's top-N integration lookup is search, not full pagination.
- **Migration considerations:** Push filters down incrementally and batch enrichment before changing totals/order. Define whether total is before or after computed business filtering and version the contract if that meaning changes.
- **Confidence level:** **HIGH**.

### 25. Layered tests with explicit Signals static-state isolation

- **Pattern:** Combine container-free Domain rule/mapper tests, minimally bootstrapped specification tests, mediator lifecycle tests, isolated repository tests, `WebMediator` contract tests, local-stub adapter tests, Worker/startup/architecture tests, and opt-in live provider smoke tests while collection- or process-isolating bootstrap state.
- **Classification:** **CANONICAL**.
- **Reason:** No single test layer covers Signals pipeline, HTTP binding, provider behavior, and application invariants; static global state makes isolation part of correctness.
- **Relevant Signals rule:** [`testing.md`](docs/signals/testing.md) requires mediator/WebMediator execution for pipeline/boundary behavior and warns that container, configuration, caches, routes, binders, locks, and logs are process-wide. [`testing-architecture.md`](docs/architecture/testing-architecture.md) adds that every `BaseSpecification` construction needs a minimal bootstrap, defines non-parallel collection/separate-process isolation, and requires boundary/startup/architecture suites.
- **Relevant Boilerplate evidence:** [`BaseProcesses.Test.cs`](<../upstream/Signals-Boilerplate/40 Tests/App.Tests.Integration/BaseProcesses.Test.cs>) demonstrates host-like bootstrap but contains no active behavioral tests, so it is setup evidence only.
- **Production example:** Project B [`SendAggregatedEmailThrottleIntegrationTests.cs`](<../production/Project-B/06 Clients/04 Tests/App.Core.Processes.IntegrationTests/EmailLogConfigs/SendAggregatedEmailThrottleIntegrationTests.cs>) creates isolated SQL state, captures SMTP, exercises repeat behavior, asserts outcomes, and cleans up.
- **Alternative examples:** Project F live-provider tests are valid opt-in smoke tests; Project H commented/unconditional-success tests do not provide behavioral evidence.
- **Migration considerations:** Bootstrap once per compatible non-parallel collection and use separate processes for incompatible Web/Worker/provider graphs. Extract truly container-free predicates into Domain code, replace sleeps with controllable clocks/bounded polling, and keep destructive/live tests out of default CI unless isolated.
- **Confidence level:** **HIGH**.

### 26. Repository-scoped explicit local transaction

- **Pattern:** Put one aggregate's local atomic invariant behind one repository method using one explicit connection/transaction passed to every statement, with rollback/rethrow and database-enforced concurrency constraints.
- **Classification:** **CANONICAL**.
- **Reason:** It is the clearest verified local atomicity mechanism and avoids implying that process composition, queues, email, or remote calls share a transaction.
- **Relevant Signals rule:** [`overview.md`](docs/signals/overview.md) and [`process-composition.md`](docs/signals/process-composition.md) explicitly state that Signals supplies no transaction/unit of work and children do not share one automatically.
- **Relevant Boilerplate evidence:** Boilerplate defines repository boundaries but no general unit of work; each base operation opens its own connection, so multi-call atomicity cannot be inferred.
- **Production example:** Project B [`BaseUsingExtensionRepository.cs`](<../production/Project-B/04 Infrastructure/01 DatabaseRepositories/Base/BaseUsingExtensionRepository.cs>) scopes a callback transaction and passes it into compound user-access operations.
- **Alternative examples:** Project D uses a focused manual transaction; `TransactionScope` in C/K is acceptable only with deployed-provider tests; Project F commits invoice parent state before items and is not atomic.
- **Migration considerations:** Identify actual invariants before merging calls. Move all related statements under one method/transaction, add constraints, keep remote effects outside, and apply the reliability design gate before outbox/compensation design rather than extending transaction duration.
- **Confidence level:** **HIGH**.

### 27. Narrow update command with reload, allow-list, and atomic persistence

- **Pattern:** Derive actor/tenant, validate existence/ownership, load current state once, allow-list mutable fields, recompute server-owned state, and atomically persist one aggregate; make remote ordering/idempotency/compensation explicit.
- **Classification:** **CANONICAL**.
- **Reason:** It prevents generic entity replacement, lost server-owned state, null dereferences, and hidden partial writes while supporting domain-specific update semantics.
- **Relevant Signals rule:** [`business-processes.md`](docs/signals/business-processes.md) requires pre-side-effect authorization/validation and explicit faults; Signals provides no optimistic concurrency or unit of work.
- **Relevant Boilerplate evidence:** Boilerplate has no complete update endpoint, but its explicit API/Core/repository layering supports the boundary and dependency direction.
- **Production example:** Project D Web/Core [`Alerts/Edit.cs`](<../production/Project-D/20 Domain/24 Processes/App.Domain.Processes/Alerts/Edit.cs>) reloads existing state and recomputes scheduling fields.
- **Alternative examples:** Project J self-service update derives the actor in Core and allow-lists fields but uses two independent writes; Project G local/remote patient update has a conditional remote-first flow without a visible recovery protocol.
- **Migration considerations:** Define replacement-versus-patch semantics and system of record before reshaping DTOs. Add not-found/concurrency faults and local transaction scope before changing remote/local ordering.
- **Confidence level:** **HIGH**.

### 28. Transport validation plus Core specifications and storage constraints

- **Pattern:** Validate transport shape at the API, express reusable business predicates as null-safe Core specifications, reserve guards for context-only admission, and enforce concurrency-sensitive invariants in storage.
- **Classification:** **CANONICAL**.
- **Reason:** It places each rule where the necessary data and race guarantees exist and prevents guards, sanitization, or check-then-write reads from being mistaken for stronger validation.
- **Relevant Signals rule:** [`validation.md`](docs/signals/validation.md) defines specifications versus guards, warns about dependent expression evaluation and execute-all, and notes that guards lack typed request input and bypass normal logging/auditing.
- **Relevant Boilerplate evidence:** Boilerplate uses API input checks and Core user specifications before persistence.
- **Production example:** Project B [`ValidEmailSpecification.cs`](<../production/Project-B/05 Core/03 Processes/Users/Specifications/ValidEmailSpecification.cs>) and [`IsUniqueEmailSpecification.cs`](<../production/Project-B/05 Core/03 Processes/Users/Specifications/IsUniqueEmailSpecification.cs>) are named reusable create-user rules.
- **Alternative examples:** Project K's imperative spreadsheet validator is appropriate for location-rich row diagnostics; Project G's anti-spam guard is appropriate only as a context-level admission control.
- **Migration considerations:** Add root/null rules before dependent rules, then add database constraints for uniqueness/concurrency. Preserve public error codes/messages while reorganizing validators.
- **Confidence level:** **HIGH**.

### 29. Canonical layered solution structure with inward dependencies

- **Pattern:** Organize new Signals 4.x applications into dependency-light Common/Configuration/Resources foundations, Core Domain/Contracts/Processes, outward Repository/Provider Integration adapters, executable Web/Worker/Migrator composition roots, and boundary-aligned tests.
- **Classification:** **CANONICAL**.
- **Reason:** The supplied architecture now explicitly establishes this as the target structure. The significant rule is ownership and inward dependency direction, not blindly creating every numeric folder or moving correctly separated legacy projects.
- **Relevant Signals rule:** [`overview.md`](docs/signals/overview.md) leaves application architecture to the application while requiring built-in process boundaries and explicit bootstrap scanning. [`canonical-solution-structure.md`](docs/architecture/canonical-solution-structure.md) and [`dependency-rules.md`](docs/architecture/dependency-rules.md) supply the authoritative application rule.
- **Relevant Boilerplate evidence:** The Boilerplate separates `App.Core.Domain`, `App.Core.Contracts`, `App.Core.Processes`, `App.Infrastructure.Repositories`, provider integrations, Web/Worker/Migrator hosts, configuration/resources, and tests with predominantly inward dependencies.
- **Production example:** Project B uses top-level Core, Infrastructure, and Client host projects with Core-owned repository contracts and outward Dapper implementations; Project F's separate host process assemblies are an approved large-application variant.
- **Alternative examples:** Domain-grouped solutions in C/D/F/H/K may remain valid when project references still preserve ownership; separate workers and host-process assemblies are intentional variants. Empty layers or a purely cosmetic mass move are not required.
- **Migration considerations:** Add new dependencies in the canonical direction and introduce Core ports around legacy code incrementally. Preserve public routes, configuration keys, distributed names/messages, and deployment behavior; use architecture tests before moving project boundaries.
- **Confidence level:** **HIGH**.

### 30. Descriptive, collision-safe process names with stable compatibility identifiers

- **Pattern:** Name new processes with an action plus subject—such as `SearchPatients`, `GetPatientDetails`, or `ProcessDueAlerts`—and treat endpoint namespaces/routes, distributed names/channels, specification localization keys, and configuration keys as stable contracts.
- **Classification:** **CANONICAL**.
- **Reason:** Current Signals uses the unqualified process class name for authorization features and defaults process/channel/lock names from it. Descriptive names reduce collisions and improve logs while explicit compatibility handling prevents unsafe renames.
- **Relevant Signals rule:** [`processes.md`](docs/signals/processes.md) warns that default names are runtime class names rather than fully qualified names and can collide across namespaces. [`naming-and-namespaces.md`](docs/architecture/naming-and-namespaces.md) deliberately strengthens Boilerplate naming for new work.
- **Relevant Boilerplate evidence:** Boilerplate demonstrates stable product/layer/feature namespaces and matching Web/Core feature names, but its bare `List`/`Details` and misspellings are explicitly identified by the architecture as examples not to copy.
- **Production example:** Project G `FinalizeAppointmentCreation`, Project H `RequestPasswordReset`, and Project K `DeactivateSponsor` use descriptive business-operation names that remain legible across composition and background execution.
- **Alternative examples:** Existing generic names may be retained for route/channel compatibility; an API and Core process may share the same descriptive action-subject name because namespaces distinguish their types.
- **Migration considerations:** Do not casually rename an existing API process, distributed process, or localized specification. Version routes/messages or coordinate publishers, workers, queued data, permission features, resources, and monitoring before changing compatibility identifiers.
- **Confidence level:** **HIGH**.

### 31. Ordered, host-specific startup and graceful lifecycle

- **Pattern:** Make every executable one composition root: load and validate configuration with documented precedence, select only required aspects, configure compatible serialization, declare roots and verify the effective one-hop process/aspect/export graph, bootstrap once, start intake afterward, and stop/drain/close Worker resources on cancellation.
- **Classification:** **CANONICAL**.
- **Reason:** Startup order, scan membership, serializer parity, and provider lifetime determine whether processes can resolve, messages can round-trip, schedules/subscriptions register once, and shutdown loses or duplicates work. They are correctness behavior rather than hosting boilerplate.
- **Relevant Signals rule:** [`configuration.md`](docs/signals/configuration.md) and [`dependency-injection.md`](docs/signals/dependency-injection.md) define required pre-bootstrap configuration and static container state; [`distributed-processes.md`](docs/signals/distributed-processes.md) requires publisher/Worker compatibility. [`application-startup.md`](docs/architecture/application-startup.md) defines the canonical sequence, aspect selection, minimal Migrator surface, startup verification, and graceful shutdown.
- **Relevant Boilerplate evidence:** Web [`Signals.Startup.cs`](<../upstream/Signals-Boilerplate/30 Hosts/01 Web/App.Web/Signals.Startup.cs>) and Worker [`BackgroundServiceService.cs`](<../upstream/Signals-Boilerplate/30 Hosts/02 Worker/App.Worker/BackgroundServiceService.cs>) establish separate composition roots and startup order; the empty Worker `StopAsync`/`Dispose` is scaffolding, not the production shutdown target.
- **Production example:** Project F's separate Web and Worker `Signals.Startup.cs` files deliberately select configuration, logging, auditing, benchmarking, cache, channel, scheduler, serialization, assemblies, culture, and error callbacks for each executable.
- **Alternative examples:** Project H's specialized Workers are valid separate deployments but over-select Web configuration and scan broadly; Project B's environment-selected MsSql/Service Bus channel is acceptable with behavior/serializer parity tests. ASP.NET `Startup` and modern builders are equivalent when ownership stays explicit.
- **Migration considerations:** Add startup tests before narrowing scan graphs or aspects; preserve subscription/schedule ownership and distributed serialization during refactoring. Introduce bounded shutdown based on provider APIs and operational drain requirements, and keep Migrator bootstrap minimal.
- **Confidence level:** **HIGH**.

## Consolidated legacy classifications

The following repeated implementation shapes occur in the production evidence or older Signals cohorts. They are grouped where the same underlying defect crosses several candidate topics.

### L1. Unsupported or ambiguous current API dispatch metadata

- **Pattern:** Methodless/`ANY` endpoints, method-dependent shared routes, current-source PUT/PATCH/DELETE process bodies, or `SignalsParameterBinding` placed on a DTO/property rather than the API process class.
- **Classification:** **LEGACY**.
- **Reason:** Current 4.x dispatch executes process bodies only for GET/POST; route and binder caches make ambiguous method selection order-dependent; misplaced binding metadata is ignored.
- **Relevant Signals rule:** [`api-processes.md`](docs/signals/api-processes.md) requires explicit GET/POST and process-class binding metadata and documents the route/binder cache constraints.
- **Relevant Boilerplate evidence:** Boilerplate endpoints explicitly declare GET or POST and keep binding/HTTP behavior in endpoint classes.
- **Production example:** Project G has Proxy-style endpoints without explicit `[SignalsApi]`; older projects contain assumptions that wider HTTP verb metadata implies execution.
- **Alternative examples:** Explicit GET queries and POST commands are canonical now; a future framework fix plus compatibility tests could support wider verbs, but that is not current application behavior.
- **Migration considerations:** Preserve existing routes, add a WebMediator integration test proving the body executes, then move mutation endpoints to POST or upgrade/fix the framework under a versioned API contract.
- **Confidence level:** **HIGH**.

### L2. Fault-oblivious composition and success-shaped required failure

- **Pattern:** Ignore a child result, read its payload before `IsFaulted`, call `Fail(child)` without returning, catch/log and return `Ok`, or report overall success when a required step failed.
- **Classification:** **LEGACY**.
- **Reason:** Returned faults are normal Signals control flow, so exception-only handling silently continues after failure and can acknowledge incomplete background work.
- **Relevant Signals rule:** [`process-composition.md`](docs/signals/process-composition.md) and [`results-and-errors.md`](docs/signals/results-and-errors.md) require immediate result inspection/propagation and explicit partial-success policy.
- **Relevant Boilerplate evidence:** Boilerplate API adapters check child results before mapping successful payloads.
- **Production example:** Project D [`ProcessAlerts.cs`](<../production/Project-D/30 Client/31 Background/App.Client.Background.Service/Alerts/ProcessAlerts.cs>) ignores child results; Project A's recurring cache wrapper logs HTTP failure but returns success.
- **Alternative examples:** Fail-fast `Continue` is canonical for required steps; a best-effort fan-out is acceptable only when optionality and per-step outcomes are explicit.
- **Migration considerations:** Classify required versus optional effects before changing behavior, because propagating a previously ignored fault can alter API success, worker acknowledgement, retries, and duplicate side effects.
- **Confidence level:** **HIGH**.

### L3. Implicit or client-controlled security boundary

- **Pattern:** Edge-only security by accident, client-supplied user/company/tenant identifiers, resource ownership represented as a client filter, background reliance on an HTTP principal, or undocumented gateway protection.
- **Classification:** **LEGACY**.
- **Reason:** The trust boundary cannot be verified from the process graph, and non-HTTP/direct/background execution can bypass or lose the assumed identity.
- **Relevant Signals rule:** [`authorization.md`](docs/signals/authorization.md) defines caller/trust classification, requires trusted actor derivation and resource-aware Core decisions, and requires durable authorization re-checks in background work.
- **Relevant Boilerplate evidence:** Boilerplate derives caller scope and repeats security on Web and reusable Core user processes.
- **Production example:** Project D Core alert details is unsecured despite an authenticated Web wrapper; Project I has no recurring Signals authorization annotations visible in source.
- **Alternative examples:** Core processes satisfying every documented internal-only exception condition are acceptable; public/token routes are acceptable when credential validation, expiry, replay, and audit are explicit.
- **Migration considerations:** Inventory dispatch callers and deployment protection before adding attributes. Stop accepting actor fields first, add caller-derived scope, then secure directly callable Core/background paths with compatibility tests.
- **Confidence level:** **MEDIUM**, because deployment controls are outside the inspected source.

### L4. Layer collapse and public persistence contracts

- **Pattern:** Web/API code directly owns SQL or provider calls, Core mixes HTTP state with business work, persistence entities are public response/request DTOs, or a large process combines mapping, SQL, remote calls, and notification delivery.
- **Classification:** **LEGACY**.
- **Reason:** It couples transport, business, storage, and provider evolution and makes security, testing, atomicity, and retry semantics hard to review.
- **Relevant Signals rule:** [`business-processes.md`](docs/signals/business-processes.md) keeps transport parsing out of reusable business work; [`execution-context.md`](docs/signals/execution-context.md) prefers explicit application imports over using context as a service bag.
- **Relevant Boilerplate evidence:** Boilerplate separates Web endpoints/DTOs, Core processes/contracts, and exported Infrastructure implementations.
- **Production example:** Project F [`GetAllWorkTypes.cs`](<../production/Project-F/30 Client/32 Web and Api/App.Client.Web.Processes/WorkScheduling/GetAllWorkTypes.cs>) imports a repository directly into a Web process; some integration-heavy processes mix several concerns.
- **Alternative examples:** A trivial stable read-only adapter may remain acceptable; the canonical target is a focused Core use case over inward capability ports and explicit DTO mapping.
- **Migration considerations:** Extract seams when behavior changes rather than performing a wholesale layer rewrite. Preserve public DTO shape and introduce projections/ports before moving implementation code.
- **Confidence level:** **HIGH**.

### L5. Unsafe framework output caching or cache-as-coordination

- **Pattern:** Output-cache personalized/body-dependent/POST responses, omit actor/query dimensions from keys, use cache or process-local locks as durable state/distributed exclusion, or report refresh success after failed children.
- **Classification:** **LEGACY**.
- **Reason:** Current output-cache identity is incomplete and cache providers have source-level expiry edge cases; caches and in-process locks do not provide durable or cross-host guarantees.
- **Relevant Signals rule:** [`caching.md`](docs/signals/caching.md) prohibits sensitive/body-dependent output caching, documents incomplete keys/provider behavior, and says cache is not a lock or idempotency ledger.
- **Relevant Boilerplate evidence:** Boilerplate registers an in-memory cache but provides no authorization-sensitive output-caching exemplar or cluster lock.
- **Production example:** Project F has an eight-hour public output-cache attribute on a Web repository lookup; Project A's refresh uses a lock whose cross-node scope is unclear.
- **Alternative examples:** Explicit semantic cache-aside for stable shared reference data is canonical when justified; process output caching is only acceptable after complete endpoint/provider isolation tests.
- **Migration considerations:** Remove or bypass unsafe cache hits before changing keys, because old entries can cross identities. Version keys, add invalidation ownership, and replace coordination with database/distributed primitives.
- **Confidence level:** **HIGH**.

### L6. Interpolated query vocabulary and inconsistent set semantics

- **Pattern:** Put raw SQL fragments in DTOs, interpolate search/order/offset values, page or sort unbounded data in memory by default, apply different predicates to data/count, or page without deterministic ordering.
- **Classification:** **LEGACY**.
- **Reason:** The shape permits injection or semantic drift and makes paging/count results unstable or unexpectedly expensive.
- **Relevant Signals rule:** Signals sanitization is not query validation and supplies no filter/pagination safety; application repositories must allow-list identifiers, parameterize values, and define list semantics.
- **Relevant Boilerplate evidence:** Boilerplate maps public fields to fixed repository expressions, binds values, pages in SQL, and returns total count.
- **Production example:** Project C [`AssemblyRepository.cs`](<../production/Project-C/20 Domain/23 Repository/App.Domain.DataRepository/Assemblies/AssemblyRepository.cs>) constructs parts of search/order SQL from input; some counts omit active search.
- **Alternative examples:** Project J's computed-field in-memory filtering is acceptable only as a bounded, explicit exception with batch enrichment and defined totals.
- **Migration considerations:** Introduce a compatibility translation map for existing public sort/filter names, parameterize values, align predicates, then add stable tie-break ordering before changing page behavior.
- **Confidence level:** **HIGH**.

### L7. Apparent local transaction that does not include all invariant-bearing writes

- **Pattern:** Commit a parent before child rows, fail to pass the transaction to every command, assume several repository calls in one process are atomic, or use a static semaphore as the only concurrency guarantee.
- **Classification:** **LEGACY**.
- **Reason:** Lexical transaction code or process sequencing does not create aggregate atomicity or cross-host concurrency protection.
- **Relevant Signals rule:** [`overview.md`](docs/signals/overview.md) states Signals is not a unit of work/transaction manager, and [`process-composition.md`](docs/signals/process-composition.md) says child processes share no implicit transaction.
- **Relevant Boilerplate evidence:** Boilerplate repositories open per-operation connections and establish no multi-repository unit of work.
- **Production example:** Project F [`InvoiceRepository.cs`](<../production/Project-F/20 Domain/23 Repository/App.Domain.DataRepository/Invoices/InvoiceRepository.cs>) commits the invoice parent before item writes.
- **Alternative examples:** Project B/G explicit repository-scoped transactions and Project D's focused manual transaction are canonical local patterns; `TransactionScope` is acceptable only when provider enlistment is verified.
- **Migration considerations:** State the aggregate invariant, move every related local statement behind one method/connection/transaction, add database constraints, leave remote effects outside, and apply the reliability design gate before outbox/compensation design.
- **Confidence level:** **HIGH**.

### L8. Cross-boundary side effects without durable intent or replay safety

- **Pattern:** Treat foreground distributed success as enqueue proof, send irreversible effects before durable intent, mark completion only after sending, call non-idempotent mutations under generic retry, or compensate without recording/checking the compensating result.
- **Classification:** **LEGACY**.
- **Reason:** Database, channel, email, and external API boundaries fail independently; this shape creates lost-event, duplicate-effect, and ambiguous-recovery windows and must not be used for new critical functionality.
- **Relevant Signals rule:** [`distributed-processes.md`](docs/signals/distributed-processes.md) and [`messaging.md`](docs/signals/messaging.md) explicitly deny atomic publish/exactly-once guarantees and route required application idempotency/reconciliation to the reliability design gate.
- **Relevant Boilerplate evidence:** Boilerplate distributed registration is skeletal and does not demonstrate a durable delivery protocol.
- **Production example:** Project J [`SubmitApplication.cs`](<../production/Project-J/03 Core/03 Processes/Applications/SubmitApplication.cs>) sends documents/mail before writing the final submitted marker; Project B create-user persistence and publish are separate failure domains.
- **Alternative examples:** Immediate compensation and per-item outcomes are acceptable existing improvements; durable intent/outbox, operation keys, step state, repeat handling, and reconciliation are required properties only after a reliability-gate decision approves their protocol.
- **Migration considerations:** Apply the reliability design gate before enabling retries or adding operation/intent state. Reconcile historical ambiguity and use provider idempotency keys only under the approved replay/recovery contract.
- **Confidence level:** **MEDIUM**, because deployed provider/worker acknowledgement behavior still needs integration verification.

### L9. Unchecked or insecure external transport

- **Pattern:** Ignore HTTP/provider response status, globally bypass TLS validation, hardcode credentials/endpoints, apply one retry policy to reads and writes, or store raw secret/PII-bearing payloads as logs.
- **Classification:** **LEGACY**.
- **Reason:** It can convert failed mutations into success, weaken transport security process-wide, duplicate non-idempotent effects, and create sensitive-data exposure.
- **Relevant Signals rule:** [`results-and-errors.md`](docs/signals/results-and-errors.md) restricts retries to idempotent work and requires safe fault handling; configuration and logging providers do not make remote calls transactional or sanitize payloads automatically.
- **Relevant Boilerplate evidence:** Boilerplate exposes an integration contract/adapter seam and centralized host configuration; it contains no TLS bypass or endorsement of unchecked responses.
- **Production example:** Project G [`BaseRestSharpService.cs`](<../production/Project-G/04 Infrastructure/02 Services/Base/App.Infrastructure.Services.Base/BaseRestSharpService.cs>) disables TLS validation globally; Project A contains remote writes whose response is not inspected.
- **Alternative examples:** Project F's shared client policies are acceptable existing infrastructure; the canonical new-work target is narrow ports with composable per-operation timeout policy and redacted telemetry. Mutation retry/idempotency requires a reliability-gate decision.
- **Migration considerations:** Remove TLS bypass only after fixing certificates/environment trust. Add response/failure translation, then apply the reliability design gate before mutation retry/reconciliation or changed success semantics.
- **Confidence level:** **HIGH**.

### L10. Brittle, unbounded, or weakly diagnosed file processing

- **Pattern:** Trust extension alone, couple logic to unversioned exact headers/column numbers, silently default enums, load unbounded files into memory, collapse all row failures to one generic fault, or hand-code exports without verified schema mapping.
- **Classification:** **LEGACY**.
- **Reason:** It produces silent data corruption, poor operator recovery, compatibility fragility, and resource/security exposure.
- **Relevant Signals rule:** API context and `FileResult` provide transport/result primitives only; Signals does not validate content, enforce upload limits, version schemas, or transact bulk imports.
- **Relevant Boilerplate evidence:** Boilerplate has no file workflow that would justify weaker controls.
- **Production example:** Project K refugee import has exact-header and positional column coupling, including suspicious 25/26 and export destination mappings.
- **Alternative examples:** Project B's focused multi-format parser provides precise extension/header/cell faults; staged versioned parsing and declarative verified exports are the stronger target.
- **Migration considerations:** Freeze current templates as explicit schema versions, add preview/row diagnostics, and correct mappings only with compatibility tests and a declared atomic-versus-partial policy.
- **Confidence level:** **MEDIUM**, because some suspicious mappings may be intentional compatibility behavior.

### L11. Global/bootstrap-heavy or non-behavioral testing

- **Pattern:** Scan every output DLL, share reconfigured static providers across parallel tests, use production-like credentials/fixed external IDs in default runs, depend on sleeps, call lifecycle methods directly for pipeline behavior, or keep commented/`Assert.True(true)` placeholders.
- **Classification:** **LEGACY**.
- **Reason:** It makes tests order-dependent, unsafe, slow, or falsely green and bypasses the behavior the suite claims to verify.
- **Relevant Signals rule:** [`testing.md`](docs/signals/testing.md) requires mediated/host execution for pipeline and HTTP behavior and explicit isolation for static container/configuration/cache/route state.
- **Relevant Boilerplate evidence:** Boilerplate's integration fixture is setup-only and contains no active assertions, so it must not be copied as a complete testing pattern.
- **Production example:** Project H's integration tests contain commented bodies and unconditional success; several fixtures broadly scan application binaries into one static container.
- **Alternative examples:** Project B deterministic tests and isolated-SQL/captured-SMTP integration tests are strong examples; Project F live tests are acceptable only as opt-in controlled smoke tests.
- **Migration considerations:** Keep existing smoke tests but remove them from default CI until isolated. Introduce narrow scan fixtures/non-parallel collections, then replace placeholders and sleeps with behavioral assertions and controllable clocks.
- **Confidence level:** **HIGH**.

### L12. Signals 1.x consumer API shapes in new implementation

- **Pattern:** Add new `[ApiProcess]`/`[SignalsAuthenticateProcess]`/`[SignalsAuthorizeProcess]` attributes, nested partial process containers, or other Project C-era framework shapes to current work.
- **Classification:** **LEGACY**.
- **Reason:** They are historical packaged-API forms rather than the checked-in 4.x application surface; their continued presence is a maintenance/version fact, not evidence for new implementation.
- **Relevant Signals rule:** [`overview.md`](docs/signals/overview.md) identifies current built-in process types and warns not to project 4.x internals blindly onto Signals 1–3 applications.
- **Relevant Boilerplate evidence:** Boilerplate uses current explicit `ApiProcess`, current security attributes, feature folders, and host bootstrap conventions.
- **Production example:** Project C is the sole Signals 1.x cohort and uses the older attributes and partial feature process containers.
- **Alternative examples:** Its specification decomposition and repository transactions remain independently reusable ideas; only the obsolete framework/API shape is legacy.
- **Migration considerations:** Maintain the old shape inside a Signals 1.x module unless a framework upgrade is in scope. For new functionality in that same application, follow the package-compatible API while avoiding propagation into current-version modules; test behavior before version migration.
- **Confidence level:** **HIGH**.

### L13. Collision-prone or misleading names in new implementation

- **Pattern:** Introduce bare process names such as `List`, `Details`, `Add`, `Edit`, or `Sync`; call an HTTP provider adapter a repository without repository semantics; or copy misspelled Boilerplate/legacy identifiers into new contracts.
- **Classification:** **LEGACY**.
- **Reason:** Generic process names can collide in authorization features, distributed channels, and process-name locks, while misleading adapter names conceal latency/failure/transaction semantics. Historical misspellings are compatibility artifacts, not conventions.
- **Relevant Signals rule:** [`processes.md`](docs/signals/processes.md) documents unqualified default process names and collision risk; [`naming-and-namespaces.md`](docs/architecture/naming-and-namespaces.md) requires action-subject process names and capability/provider-appropriate adapter names.
- **Relevant Boilerplate evidence:** Boilerplate uses stable layer/feature namespaces but also contains generic process names and misspellings that the architecture explicitly marks as examples to strengthen rather than copy.
- **Production example:** Projects contain repeated `List`, `Details`, `Add`, and `Sync` process types across namespaces and use `IntegrationRepository` for some remote HTTP adapters.
- **Alternative examples:** Descriptive names such as Project G `FinalizeAppointmentCreation`, Project H `RequestPasswordReset`, and Project K `DeactivateSponsor` are canonical; legacy generic/public names may remain for compatibility.
- **Migration considerations:** Correct new names immediately, but rename existing endpoints, distributed processes, specifications, configuration keys, or provider contracts only through versioned routes/messages or coordinated compatibility migration.
- **Confidence level:** **HIGH**.

### L14. Worker lifecycle used as a duplicate business or network layer

- **Pattern:** Put business work in the Worker lifetime service, copy the full Web provider stack into Worker, call the application's own HTTP endpoint for in-process work, bootstrap more than once, or exit without closing scheduler/channel resources.
- **Classification:** **LEGACY**.
- **Reason:** It duplicates Core behavior, adds unnecessary routing/authentication/TLS/availability failure modes, hides subscription ownership, and leaves in-flight/provider shutdown behavior undefined.
- **Relevant Signals rule:** [`application-startup.md`](docs/architecture/application-startup.md) makes Worker a narrow composition/lifetime host, keeps `Work`/`Sync` behavior in Core or an intentional host-process adapter, and requires graceful provider shutdown.
- **Relevant Boilerplate evidence:** Boilerplate separates the Worker host from Core process logic, but its empty `StopAsync` is explicitly scaffolding rather than a production lifecycle example.
- **Production example:** Project A [`InvokeRefreshCachedEntries.cs`](<../production/Project-A/06 Clients/02 Background Service/Processes/InvokeRefreshCachedEntries.cs>) calls its own Web endpoint and changes certificate validation; some utility/migration hosts bootstrap broader application infrastructure than their task needs.
- **Alternative examples:** A dedicated network boundary is valid when the target is genuinely another service; canonical in-process scheduled/deferred work composes Core through Signals and gives each executable its own minimal composition root.
- **Migration considerations:** First move business logic behind a Core process/contract while preserving schedule and observable behavior, then replace self-HTTP with `Continue`; add bounded shutdown and remove unused Web aspects only after startup/subscription tests prove parity.
- **Confidence level:** **HIGH**.
