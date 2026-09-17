# Pattern: Recurring processing

## Projects inspected

A, B, D, F, G, H, I, and K contain recurring processes; C/J have no recurring implementation in the inspected source. Deep traces: A cache refresh, B stuck-configuration restart, D alerts, F Servara events, G unpaid booking reversal, and K status/token jobs. Reconciled with [`canonical-solution-structure.md`](../../docs/architecture/canonical-solution-structure.md), [`feature-placement.md`](../../docs/architecture/feature-placement.md), and [`testing-architecture.md`](../../docs/architecture/testing-architecture.md).

## Implementation A — durable queue/table poller with per-item outcome (Project F)

### Files/classes and architecture

F [`ProcessServaraScheduleEvents.cs`](<../../../production/Project-F/30 Client/31 Background/App.Client.Background.Processes/Integrations/WorkScheduling/ProcessServaraScheduleEvents.cs>) runs every ten seconds with no-overlap, obtains a database lock, loads pending events, composes the handler for each item, records `Processed`/`NotProcessed`, logs faults/exceptions, and optionally synchronizes.

Advantages: durable work inventory; per-item outcome and retry visibility; database lock supplements in-process no-overlap; one bad item does not erase the batch. Concerns: lock-release behavior if acquisition fails needs review; poison-item/backoff/lease recovery are not explicit; frequent polling can cause load.

## Implementation B — due-state scanner (Projects D and K)

D [`Alerts/ProcessAlerts.cs`](<../../../production/Project-D/30 Client/31 Background/App.Client.Background.Service/Alerts/ProcessAlerts.cs>) retrieves due alerts and composes their processing. K [`Refugees/ScheduledJobs/ChangeStatus.cs`](<../../../production/Project-K/20 Domain/24 Processes/App.Domain.Processes/Refugees/ScheduledJobs/ChangeStatus.cs>) loads candidates, invalidates holds, and bulk-updates status inside transaction handling.

Advantages: durable domain state is the schedule; missed executions can be recovered by the next scan. Concerns: D ignores child results and lacks no-overlap; K uses a `now + 1h` rule whose timezone intent is unclear; overlapping workers require claim/lease semantics, not only a query.

## Implementation C — wrapper trigger without durable item tracking (A, G, B)

A [`InvokeRefreshCachedEntries.cs`](<../../../production/Project-A/06 Clients/02 Background Service/Processes/InvokeRefreshCachedEntries.cs>) calls its own HTTP endpoint, adds a service token, disables certificate validation, and logs non-success while returning success. G [`RevertUnpaidOnlineBookings.cs`](<../../../production/Project-G/06 Clients/02 Worker Service/ScheduledProcesses/RevertUnpaidOnlineBookings.cs>) composes Core but ignores the result. B [`RunRestartInProgressConfigurations.cs`](<../../../production/Project-B/06 Clients/02 Background Service/Processes/RunRestartInProgressConfigurations.cs>) directly updates six repositories monthly.

## Differences

A durable poller separates scheduling from item state and recovery. Due-state scanning is similarly recoverable if rows are claimed atomically. Thin wrappers are simple but often hide failed children. Current default no-overlap uses static in-process memory, so it does not coordinate multiple instances without a custom provider/database lock.

## Signals mechanisms involved

`RecurringProcess`, schedules/`RunNow`, no-overlap provider, configured hosts, `Continue`, locks, typed results, logs, and repository transactions.

## Relationship to Boilerplate

Boilerplate contains minimal recurring guidance; production F provides the strongest end-to-end operational implementation. The architecture guidance clarifies that recurring business processes normally live in Core while Worker owns scheduling/composition; a host-process assembly is an intentional large-application variant if it still composes Core. Default no-overlap is not cluster-wide.

## Candidate preferred approach

Normally keep the recurring process in Core and the Worker limited to lifecycle/scheduler composition; a host-process variant must still compose Core. Propagate required child faults; represent cursor/work/due state durably; use a persistent/atomic recurring-log provider or application lease for multi-instance no-overlap; atomically claim items; track attempt/status/error/next retry; bound batches; use explicit timezone/clock semantics; test two-instance exclusion and resume behavior; and shut scheduler resources down gracefully. Reserve self-HTTP for a deliberate service boundary.

## Possible legacy approaches

Global TLS bypass, self-HTTP for in-process work, ignored child results, process-local no-overlap assumed cluster-wide, full-table scans, early loop returns (as in K token refresh), and unconditional success after failed work.

## Confidence

**Confidence: MEDIUM.** Scheduler/no-overlap behavior is explicit, while retry and poison-item policy is job-specific.

## Questions requiring human judgement

- How many instances of each worker run concurrently?
- What timezone and daylight-saving semantics does each schedule require?
- Which failed items should retry automatically and when should operators intervene?
