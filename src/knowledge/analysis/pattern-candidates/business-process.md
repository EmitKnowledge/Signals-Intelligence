# Pattern: Business process

## Projects inspected

All ten production repositories and Signals-Boilerplate. The applications contain hundreds of `BusinessProcess` implementations across versions 1–3; the framework/Boilerplate reference is Signals 4.x. Reconciled with [`layer-responsibilities.md`](../../docs/architecture/layer-responsibilities.md) and [`naming-and-namespaces.md`](../../docs/architecture/naming-and-namespaces.md).

## Implementation A — thin reusable use-case process (Boilerplate, D, K)

### Files/classes and architecture

Boilerplate [`Users/Details.cs`](<../../../upstream/Signals-Boilerplate/10 Core/03 Processes/App.Core.Processes/Users/Details.cs>) and [`Users/List.cs`](<../../../upstream/Signals-Boilerplate/10 Core/03 Processes/App.Core.Processes/Users/List.cs>) use constructor/input data, `BeginValidation`, imported contracts, and typed results. D/K add production authorization and actor-aware behavior.

Advantages: one use case per class; framework lifecycle is visible; infrastructure remains behind contracts; process is callable from HTTP, background, or composition. Concerns: simple examples can return success with a null entity unless existence is explicitly specified; duplicated security policy needs intent.

## Implementation B — orchestration process (G booking, J applications)

G [`CreateOnlineBooking.cs`](<../../../production/Project-G/05 Core/04 Processes/OnlineBooking/CreateOnlineBooking.cs>) composes patient, appointment, payment, and compensation operations. J [`SubmitApplication.cs`](<../../../production/Project-J/03 Core/03 Processes/Applications/SubmitApplication.cs>) validates foreground state and performs document/mail orchestration in distributed `Work`.

Advantages: business sequence is named and centralized; reusable children retain separate responsibilities. Concerns: fault checks are inconsistent; several workflows cross transaction/integration boundaries without idempotency or an outbox.

## Implementation C — API-shaped or repository-heavy process (F and I)

Some F web processes, such as [`GetAllWorkTypes.cs`](<../../../production/Project-F/30 Client/32 Web and Api/App.Client.Web.Processes/WorkScheduling/GetAllWorkTypes.cs>), import repositories directly. I frequently exposes Core processes via Auto API. These are concise, but transport, use-case, and persistence boundaries can collapse.

## Differences

A is a small unit of business capability; B composes such units into a workflow; C optimizes for minimal layers. Current Signals executes authentication, authorization, validation, and `Handle` synchronously with first-fault short-circuiting, but it does not supply an implicit transaction.

## Signals mechanisms involved

`BusinessProcess` arities, `Auth/Validate/Handle`, `BeginValidation`, `[Import]`, `Continue`, caller/correlation context, typed `MethodResult`, and class security attributes.

## Relationship to Boilerplate

Boilerplate most strongly supports implementation A and uses B for registration/deferred work. The architecture guidance confirms Core Processes as the owner of reusable commands, queries, orchestration, distributed work, and normally recurring work. It deliberately strengthens Boilerplate naming because the unqualified class name participates in authorization/channel/lock identity. Production shows that orchestration remains necessary, but its consistency semantics must be explicit rather than assumed from the process abstraction.

## Candidate preferred approach

Represent a descriptively named, scan-set-unique reusable use case in Core; keep transport mapping out; import inward-facing contracts; validate before side effects; return explicit expected faults; compose child processes with immediate fault propagation; and make transaction, compensation, or idempotency policy visible whenever the use case spans boundaries. Treat existing process/route/channel names as compatibility contracts when migrating generic names.

## Possible legacy approaches

Nested 1.x process containers, repeated generic names such as `List`/`Details` across one runtime identity space, repository access directly from HTTP processes, direct mediator dispatch during a logical flow, empty validation for invariant-bearing commands, and “god” processes that mix mapping, SQL, remote calls, and notifications.

## Confidence

**Confidence: HIGH.**

## Questions requiring human judgement

- Which Core processes are public entry points and therefore require their own security?
- What size/complexity threshold should trigger extraction of child processes?
- Which expected absence cases should be faults rather than null successes?
