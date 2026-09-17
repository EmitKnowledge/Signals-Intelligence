# Architecture reconciliation

## Scope

This records the 2026-09-04 review of every pattern candidate against all newly supplied files under [`docs/architecture`](../../docs/architecture/): canonical solution structure, layer responsibilities, dependency rules, feature placement, application startup, testing architecture, and naming/namespaces.

The architecture documents define a target for new Signals 4.x applications. The production traces remain evidence of real behavior and compatibility constraints. This audit updates candidate direction; it does not make a final canonical classification of each production implementation or authorize mass migrations.

## Outcome

No traced feature flow or source-level defect finding was reversed. Nineteen candidates were confirmed without a material directional change, nine were refined, and two new cross-cutting candidates were added.

| Candidate | Reconciliation | Effect on findings |
|---|---|---|
| Create entity | Confirmed | Explicit Web adapter → Core command → Core contract → repository is the target flow; local atomic creation and identifier/version-key deferred work are reinforced. |
| Update entity | Confirmed | Narrow Core command, server-derived actor, current-state load, allowed fields, atomic local update, and explicit remote compensation remain preferred. |
| Get entity | Confirmed | Core-owned scoping, public projection, and explicit absence semantics remain preferred. |
| Delete/deactivate entity | Confirmed | Named lifecycle transitions and atomic dependent updates remain preferred; current GET/POST dispatcher constraint still applies. |
| Search/list | Confirmed and strengthened | Architecture's patient-search example independently specifies actor-derived mandatory scope, allow-listed SQL, identical row/count predicates, deterministic unique tie-break order, page cap, and public summary projection. |
| Filtering | Confirmed | User filters and mandatory authorization predicates remain separate; every identifier is code-selected and every value parameterized. |
| Pagination | Confirmed | Database-owned offset paging is the current target; exact count semantics and stable tie-break ordering must be documented/tested. No cursor convention was introduced. |
| Business process | Refined | Reusable, distributed, and normally recurring business work belongs in Core. Descriptive process naming is now included because runtime identity is not fully namespace-qualified. |
| API process | Refined | Web owns API processes/public DTOs. Explicit API remains default; Auto/Proxy remain intentional narrow variants. Namespace/class naming is a route contract. |
| API → business process | Confirmed | Sanitize/map/derive actor → `Continue` → check fault → map result is stated directly by the architecture guidance. |
| Process composition | Confirmed | Required child faults must be inspected before payload/side effects; composition preserves context but not a database transaction. |
| Validation | Confirmed and strengthened | Transport shape belongs in Web, business rules in Core, pure invariants in Domain, race-sensitive rules in database constraints, and provider response validation in adapters. |
| Authorization | Confirmed | Public coarse security plus Core ownership/participation policy remains the target; background `Work` still requires state revalidation. |
| Repository access | Refined | Ports live in Core Contracts, SQL adapters in Infrastructure Repositories, provider adapters in Integration projects. Remote adapters should not be called repositories by default. |
| Transactions | Confirmed | Repository-local transactions are an intentional reliability extension; Signals supplies no unit of work and cross-system effects are never included implicitly. |
| Configuration | Refined | Core Processes may reference dependency-light typed Configuration directly. Use a Core contract only for dynamic/substitutable/provider-shaped policy. Hosts still own sources and precedence. |
| Caching | Confirmed | Hosts select cache only when used; cache isolation/provider behavior require boundary tests. Existing output-cache key caveats remain unchanged. |
| External API integration | Refined | Provider-neutral ports belong in Core Contracts and wire mechanics in `App.Integrations.<Provider>`; retries for mutations still require an application idempotency decision. |
| Notifications | Confirmed | Notification intent/business decision remains Core-owned; provider transport/templates/resources remain appropriate ports/adapters/resources. Durable attempt/idempotency findings remain unchanged. |
| Distributed processing | Refined | Process/message belong in Core; both Web publisher and Worker consumer must scan them and use compatible serializers. Foreground publish and background acknowledgement caveats remain unchanged. |
| Recurring processing | Refined | Recurring work normally belongs in Core; Worker owns lifetime/scheduling. Multi-instance exclusion needs a persistent atomic provider or application lease, plus shutdown and two-instance tests. |
| File processing | Confirmed | Web owns upload/public file behavior, Core owns validation/orchestration, and adapters own storage/provider mechanics. The discovered mapping/header concerns remain source-level findings. |
| Testing | Refined | A Signals `BaseSpecification` needs minimal bootstrap; most static state has no public reset. Add startup/architecture suites and isolate incompatible graphs by collection or process. |
| Results/error handling | Confirmed | Typed expected faults, centralized unexpected error handling, child-fault checks, and explicit partial outcomes remain preferred. |
| Dependency injection/bootstrap | Refined | Prefer marker-type scan lists, exactly one export per contract, property imports, startup graph validation, serializer parity, and process isolation for incompatible tests. |
| Consistency/compensation/idempotency | Confirmed | Architecture explicitly calls for an outbox/ledger/reconciliation when create-plus-deferred intent is critical; identifier-only messages remain insufficient alone. |
| DTO sanitization/mapping | Confirmed and nuanced | Separate representations remain preferred as contracts diverge. Boilerplate's small `ApiQueryOptions : QueryOptions` inheritance is allowed, but explicit mapping is safer for evolving public/Core contracts. |
| Observability | Confirmed | Hosts select audit/benchmark/log aspects deliberately; durable business-operation state remains distinct from technical logs, and pre-pipeline gaps remain. |
| Application startup and host lifecycle | Added | The supplied guidance exposes startup order, aspect selection, scan graph, serializer parity, graceful shutdown, and minimal Migrator bootstrap as a separate recurring pattern. |
| Naming and process identity | Added | Descriptive action-subject names, scan-set uniqueness, and route/channel/lock compatibility are Signals-specific correctness patterns not previously documented separately. |

## Architecture documents used

- [`canonical-solution-structure.md`](../../docs/architecture/canonical-solution-structure.md)
- [`layer-responsibilities.md`](../../docs/architecture/layer-responsibilities.md)
- [`dependency-rules.md`](../../docs/architecture/dependency-rules.md)
- [`feature-placement.md`](../../docs/architecture/feature-placement.md)
- [`application-startup.md`](../../docs/architecture/application-startup.md)
- [`testing-architecture.md`](../../docs/architecture/testing-architecture.md)
- [`naming-and-namespaces.md`](../../docs/architecture/naming-and-namespaces.md)

## Remaining human decisions

The architecture guidance settles target placement and dependency direction. It does not settle domain-specific retention, transaction boundaries, delivery guarantees, stale-cache tolerance, external system-of-record ordering, or compatibility migration timing. The questions at the end of each pattern document remain intentionally open.
