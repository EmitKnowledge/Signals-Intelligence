# Pattern: Process composition

## Projects inspected

All production repositories; deeper traces include G online booking/finalization, J application listing/submission, B create user, A cache refresh, and D alert scheduling.

## Implementation A — sequential Continue with immediate fault propagation (Boilerplate and stronger commands)

### Files/classes and architecture

Boilerplate adapters and Core registration use `Continue<T>().With(...)` and inspect the returned typed result before using it. G [`CreateOnlineBooking.cs`](<../../../production/Project-G/05 Core/04 Processes/OnlineBooking/CreateOnlineBooking.cs>) composes distinct patient, appointment, payment, and reversal processes, making the business sequence visible.

Advantages: caller identity, correlation, logs, and process stack remain one logical operation; children remain reusable; compensation can be named. Concerns: sequential composition alone is not atomic; compensation faults also require policy; large workflows become hard to reason about without state/idempotency.

## Implementation B — best-effort fan-out (G finalization and notifications)

G [`FinalizeAppointmentCreation.cs`](<../../../production/Project-G/05 Core/04 Processes/Appointments/FinalizeAppointmentCreation.cs>) reloads state and invokes invoice, notification, activity, cleanup, and sync operations, often catching/logging an individual failure and continuing. This improves partial delivery, but success no longer means every effect completed and retries can duplicate effects.

## Implementation C — unchecked composition (A, D, J examples)

A [`RefreshCachedEntries.cs`](<../../../production/Project-A/05 Core/03 Processes/Caching/RefreshCachedEntries.cs>) and D [`ProcessAlerts.cs`](<../../../production/Project-D/30 Client/31 Background/App.Client.Background.Service/Alerts/ProcessAlerts.cs>) contain child calls whose results are ignored. J application listing reads enriched child data without consistently establishing success first.

## Differences

A is fail-fast orchestration; B is deliberately best-effort; C is accidentally ambiguous. Signals composition preserves execution context but supplies neither atomicity nor a default partial-failure policy.

## Signals mechanisms involved

`Continue`, `ContinueWith`, typed `MethodResult`, caller/correlation/stack propagation, direct mediator dispatch, distributed `Work`, and critical exception behavior.

## Relationship to Boilerplate

Boilerplate models fail-fast checks but has limited examples of best-effort or compensated workflows. Production supplies those richer shapes and exposes the need to label their semantics.

## Candidate preferred approach

Use `Continue` within one logical flow and check each result before payload access. State explicitly whether the composition is fail-fast, compensating, or best-effort. For best-effort work, collect/persist per-step outcomes; for multi-boundary work, make replay/idempotency part of the state model.

## Possible legacy approaches

Direct mediator dispatch that breaks correlation, ignored results, exception-only failure detection, compensation without checking its result, and an overall `Ok` that conceals failed required steps.

## Confidence

**Confidence: HIGH.** Context and fault behavior are explicit; individual workflow policy remains a business choice.

## Questions requiring human judgement

- Which composed steps are required for overall success?
- Which failures should stop, compensate, retry, or only alert?
- What persisted workflow state is needed for operator-visible recovery?
