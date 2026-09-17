# Pattern: Observability

## Projects inspected

All production repositories and current Signals pipeline documentation/source. Strong examples: F audit/benchmark/integration/notification records, G activity and best-effort logs, B API/process logging, and A recurring HTTP logs.

## Implementation A — framework pipeline plus structured application/integration records (Project F)

### Files/classes and architecture

F host startup [`Signals.Startup.cs`](<../../../production/Project-F/30 Client/32 Web and Api/App.Client.Web/Signals.Startup.cs>) configures logging/audit/benchmark providers. Integration [`BaseClient.cs`](<../../../production/Project-F/20 Domain/25 Integrations/App.Domain.Integrations/BaseClient.cs>) stores third-party request/response/failure data, and [`NotificationRelayRepository.cs`](<../../../production/Project-F/20 Domain/23 Repository/App.Domain.DataRepository/Notifications/NotificationRelayRepository.cs>) stores delivery outcomes.

Advantages: framework-level lifecycle telemetry combines with domain-operational records; durable records support diagnosis/retry. Concerns: duplicated telemetry, sensitive payload exposure, and volume/retention; framework audit/logging does not see early authentication/authorization/guard rejections.

## Implementation B — per-step business activity with best-effort continuation (Project G)

G [`FinalizeAppointmentCreation.cs`](<../../../production/Project-G/05 Core/04 Processes/Appointments/FinalizeAppointmentCreation.cs>) catches and logs individual invoice/notification/sync failures while continuing, and notification work persists activity entries.

Advantages: operators can see partial workflow behavior and optional failures do not suppress later work. Concerns: logs are not a durable workflow state machine; overall success can conceal incomplete required effects; correlation must survive every adapter.

## Implementation C — ad hoc logging around wrappers (A/D/B examples)

A [`InvokeRefreshCachedEntries.cs`](<../../../production/Project-A/06 Clients/02 Background Service/Processes/InvokeRefreshCachedEntries.cs>) logs HTTP failure but returns success. D alert loops ignore child results. B sometimes logs faults in both API and Core. These provide evidence but can create false-positive success or duplicate alerts.

## Differences

Framework telemetry observes pipeline execution; integration logs observe remote exchanges; notification/activity tables represent business-operational state. They answer different questions and should share correlation/business keys without duplicating sensitive payloads.

## Signals mechanisms involved

Error logging, audit, benchmark, error management, critical notification, correlation/caller/process stack, configured log providers, and foreground pipeline order. Auth/authorization/guard failures occur before normal error logging/audit; `[Critical]` responds to thrown exceptions, not ordinary fault results.

## Relationship to Boilerplate

Boilerplate configures baseline providers but not a full domain-operation ledger. F is the strongest richer example; current framework behavior defines the blind spots that host/gateway telemetry must cover.

## Candidate preferred approach

Use framework lifecycle logs for process execution; emit structured, redacted integration telemetry with correlation and operation IDs; persist business delivery/workflow outcomes when recovery depends on them; record early access rejections at the appropriate gateway/security layer; define success/partial/failure consistently; and establish retention/access policy for PII.

## Possible legacy approaches

Logging then returning `Ok` for required failures, duplicate logs at every composition layer, raw third-party payload storage, logs used as the only idempotency ledger, no telemetry for pre-pipeline rejections, and critical alerts assumed for returned faults.

## Confidence

**Confidence: MEDIUM.** Pipeline behavior is explicit, but dashboards, retention, and deployed alerting were outside the inspected source.

## Questions requiring human judgement

- Which process failures must page operators versus only create searchable events?
- What correlation/business IDs are stable across distributed and provider boundaries?
- What PII/secret redaction and retention rules apply to audit/integration logs?
