# Signals anti-pattern catalogue

These are prohibited for new work. An existing occurrence is a migration constraint, not precedent. Preserve behavior while moving incrementally toward the required replacement.

## Framework and process substitution

| Anti-pattern | Why it fails | Required direction |
|---|---|---|
| Introduce another mediator, command bus, or application pipeline | Duplicates Signals dispatch/lifecycle and creates unclear security, logging, fault, and DI semantics | Use the built-in process families, host dispatch, and `Continue`/`ContinueWith` |
| Controllers/minimal endpoints replace `ApiProcess` for feature APIs | Bypasses Signals routing, sanitation, lifecycle, result mapping, and conventions | Keep Web as an explicit Signals API adapter; host-native endpoints are limited to host-only diagnostics |
| Add another validation framework for Signals use cases | Splits rule ownership/error semantics and bypasses approved specification/lifecycle behavior | Use Web shape checks, Core specifications, Domain invariants, guards only for context gates, and database constraints |
| Validate only nulls/formats while checking required existence, access/ownership, current state, conflicts, or complex business rules inline in `Handle` | The process rule contract becomes incomplete, inconsistent, and easy to bypass or execute after side effects begin | Inventory every precondition and implement an ordered specification chain before `Handle`; preserve authorization and non-disclosure semantics |
| Add custom success/error/result wrappers | Breaks Signals short-circuiting, fault handlers, and HTTP mapping | Use `VoidResult`, `MethodResult<T>`, `ListResult<T>`, `FileResult`, and approved error types |
| Invent a consumer process family, call lifecycle methods directly in production, or use a direct stage test as pipeline proof | Important `BaseProcess` extension points are internal; direct calls bypass handlers and metadata | Use built-in process families and execute production flows through mediator/host/continuation; pair any narrow direct-stage unit test with the required pipeline/host test |
| Put multiple concrete processes in one `.cs` file or define Domain classes/records in or under a process | Hides process discovery and ownership boundaries and couples Domain types to orchestration structure | Give each process a matching source file and move Domain types to separate files in the Domain project |
| Create “service,” “manager,” handler, or empty architectural layers for convention | Hides ownership and reverses the approved dependency model | Add only needed projects/types in the canonical owning layers |

## Ownership and dependency violations

| Anti-pattern | Why it fails | Required direction |
|---|---|---|
| Reusable business logic in API processes, controllers, middleware, or Worker lifetime services | Couples policy to one transport/host and impedes reuse/testing | Put commands, queries, orchestration, distributed work, and normally recurring work in Core Processes |
| API or Worker directly accesses repositories/provider clients for feature behavior | Collapses use-case, trust, and persistence/provider boundaries | Compose a Core process over inward ports |
| Core references Web DTOs/HTTP state, concrete repositories, Dapper/SQL, provider SDKs, or Worker code | Reverses dependencies and leaks volatile mechanisms inward | Use Core-owned requests/models and contracts; implement outward |
| Public DTO is a persistence entity or provider wire model | Exposes internal/server-owned fields and couples independent contracts | Use allow-listed Web DTOs and explicit mapping/projection |
| Business decisions in SQL mappers, provider clients, configuration getters, DTO conversions, or templates | Makes policy implicit and boundary-specific | Keep policy in Core/Domain; adapters enforce mechanism/protocol only |
| A generic repository or “helper” becomes the default home for feature logic | Produces grab bags with unclear atomicity and ownership | Use capability-specific ports, feature-owned behavior, and explicit aggregate operations |

## Composition, results, and failure semantics

| Anti-pattern | Why it fails | Required direction |
|---|---|---|
| Ignore a child result or read payload before `IsFaulted` | Signals faults are returned control flow; execution continues without an exception | Check immediately and return/translate required faults before payload/effects |
| Call `Fail(child)` without `return` | Constructs a fault but then continues | `return Fail(child);` and test the branch |
| Catch/log a required failure and return `Ok()` | Creates success-shaped partial failure and can acknowledge incomplete background work | Return a typed fault or model explicit partial/best-effort outcomes |
| Use direct mediator dispatch inside one logical flow | Starts a separate correlation/stack | Use `Continue`/`ContinueWith`; use direct dispatch only for a deliberate new top-level execution |
| Assume process composition shares a transaction, lock, or rollback | Signals provides none | Put local invariants behind one repository transaction; apply the reliability design gate before any cross-boundary protocol |
| Throw for expected validation, denial, absence, or conflict | Converts business outcomes into system failure policy | Return typed/coded faults with stable public semantics |
| Blanket catch-and-wrap or parameterless failure | Loses diagnostic, retry, and system-fault information | Translate once at a stable boundary while retaining safe detail/correlation |

## API and trust-boundary failures

| Anti-pattern | Why it fails | Required direction |
|---|---|---|
| Methodless/`ANY` API, method-shared route, or current PUT/PATCH/DELETE body | Current 4.x body execution/binder/route caches make behavior unsupported or order-dependent | Declare a unique explicit GET read or POST command and prove it through Web integration tests |
| `[SignalsParameterBinding]` on a DTO/property | Current source reads it from the process type | Put it on the API process class |
| Trust client-supplied user/company/tenant/owner/status fields | Allows scope/ownership spoofing | Derive server-owned values from a trusted principal/context and allow-list mapping |
| Protect only the API when a Core process has a top-level/direct/reusable caller or an incomplete caller inventory | Non-HTTP/direct callers can bypass coarse security, and scanned processes are mediator-resolvable | Apply the caller/trust classification; enforce required Core policy or satisfy the documented internal-only exception |
| Call a scanned Core process “internal” based only on namespace, visibility, or its current caller | Signals has no process-level visibility boundary | Prefer a non-process private step, or require the complete caller inventory, trust record, and architecture guard for the internal-only exception |
| Use roles as ownership, client filters as authorization, or guards as typed authorization | These mechanisms do not establish resource access | Perform request-aware ownership/participation decisions in Core with repository-enforced scope |
| Depend on an HTTP principal in distributed `Work` | Background execution does not restore it or rerun foreground security | Rehydrate durable actor/resource state and re-check required invariants |

## Data, transactions, and integrations

| Anti-pattern | Why it fails | Required direction |
|---|---|---|
| Interpolate filters, order, offsets, or SQL fragments from request text | Enables injection and semantic drift | Code-select identifiers, parameterize all values, validate operators |
| Declare SQL in class/static fields, properties, shared constants, query-holder classes/catalogs, or separate files | Separates a query from the repository operation and Dapper call that own and execute it | Declare the SQL as a local value inside the exact repository method that passes it to Dapper |
| Use any ORM or application data-access library other than Dapper, or execute commands directly with `DbCommand`/`IDbCommand` | Dapper is the only permitted application database access path | Use Dapper `Query*`, `Execute*`, and related APIs with explicit parameters and transactions |
| Apply different predicates to rows/count or page without a unique order | Returns unstable or misleading sets | Reuse the effective predicate and add deterministic order/tie-breaker |
| Page/sort an unbounded in-memory set by default | Scales poorly and changes total semantics | Push set operations to the repository; document/test bounded computed-field exceptions |
| Check uniqueness then insert with no constraint/atomic predicate | Races under concurrency | Keep friendly Core validation and add database-enforced correctness |
| Transaction does not contain every invariant-bearing local statement | Creates partial aggregates despite transaction-looking code | Use one explicit connection/transaction behind one repository operation |
| Treat static semaphores/cache/process locks as cross-host coordination | They are process-local or non-durable | Apply the reliability design gate and use only an approved database/distributed atomic primitive or lease contract |
| Ignore external response status, bypass TLS, hardcode secrets, or log raw payloads | Produces false success and security/privacy exposure | Validate responses, use trusted TLS/configuration, and redact telemetry |
| Apply one retry policy to all provider calls | Retries can duplicate non-idempotent mutations | Classify operations; apply the reliability design gate before mutation retry that requires idempotency/reconciliation |

## Distributed, recurring, cache, startup, and tests

| Anti-pattern | Why it fails | Required direction |
|---|---|---|
| Treat distributed foreground success as enqueue/background success | Publish is unobserved in current process path and `Work` faults may be acknowledged | Apply the [reliability design gate](../docs/architecture/reliability-design-gate.md); use explicit best effort or an approved protocol plus provider acknowledgement tests |
| Invent an outbox/inbox, deduplication transaction, workflow ledger, dispatcher, or reconciler from checklist language | Competing designs have different atomicity, acknowledgement, and recovery semantics | Stop at the reliability decision unless a repository-specific protocol is explicitly approved |
| Send rich mutable messages or treat final markers/logs as a complete delivery protocol | Creates stale/ambiguous effects and hides loss/duplicates | Keep a stable identifier contract; use repeat/progress behavior only from the accepted best-effort policy or approved protocol |
| Assume default `NoOverlapRecurringProcess` excludes replicas, or invent check-then-claim/unfenced leases | Default scope is one CLR/provider instance and guessed leases can overlap after races/expiry | Apply the reliability design gate; use explicit single-instance scope or an approved fenced atomic protocol with two-instance tests |
| Worker calls its own HTTP API or owns duplicate business logic | Adds avoidable network/auth/TLS failure modes and drift | Compose shared Core work in-process through Signals |
| Output-cache personalized/body-dependent/POST data or use cache as a ledger/lock | Cache identity/provider behavior is insufficient and can cross security boundaries | Use explicit semantic cache-aside only for justified safe data; use durable coordination state |
| Scan every output DLL, treat marker omission as exclusion despite direct project references, or bootstrap more than once | Causes accidental one-hop process/aspect/export discovery, duplicate registrations, and global-state collisions | Use explicit roots plus project-reference hygiene, verify the effective discovery graph, keep exactly one export per contract, and bootstrap once |
| Copy the Web provider graph into Worker/Migrator | Adds irrelevant dependencies and startup failures | Select only aspects each executable uses; keep Migrator minimal |
| Empty Worker shutdown | Leaves schedulers/channels/in-flight behavior undefined | Stop intake, drain for a bounded period, close provider resources |
| Run incompatible Signals bootstraps in parallel or count placeholders as tests | Static state leaks and false-green suites hide defects | Use non-parallel collections/separate processes and behavioral assertions at real boundaries |

See [legacy patterns](../references/legacy-patterns.md) for recognizable shapes and migration cautions. Use the [canonical pattern index](../patterns/index.md) for replacements.
