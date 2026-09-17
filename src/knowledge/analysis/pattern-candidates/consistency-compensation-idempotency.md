# Pattern: Consistency, compensation, and idempotency

## Projects inspected

All production repositories. Strong evidence: G booking compensation/finalization, F notification relay and Servara event status, B user creation, J submission, H password reset, and transaction implementations in B/C/D/F/G/K.

## Implementation A — explicit immediate compensation (Project G)

### Files/classes and architecture

G [`CreateOnlineBooking.cs`](<../../../production/Project-G/05 Core/04 Processes/OnlineBooking/CreateOnlineBooking.cs>) creates patient/appointment state, attempts the payment order, and calls `RevertAppointments` if payment creation fails.

Advantages: cross-system partial failure is visible in the use case; the compensating action has a business name. Concerns: compensation can itself fail; no durable saga state proves which steps completed; replay may recreate patient/appointment/payment effects.

## Implementation B — durable item/notification outcome (Project F)

F [`ProcessServaraScheduleEvents.cs`](<../../../production/Project-F/30 Client/31 Background/App.Client.Background.Processes/Integrations/WorkScheduling/ProcessServaraScheduleEvents.cs>) records event status after each attempt. [`NotificationRelayRepository.cs`](<../../../production/Project-F/20 Domain/23 Repository/App.Domain.DataRepository/Notifications/NotificationRelayRepository.cs>) stores per-recipient send/error/reference state.

Advantages: replay and operator diagnosis have durable evidence; per-item failure does not erase the batch. Concerns: status update and remote side effect are not one transaction; a crash in between still produces ambiguity; stable provider idempotency keys are not apparent.

## Implementation C — final marker after effects (Project J)

J [`SubmitApplication.cs`](<../../../production/Project-J/03 Core/03 Processes/Applications/SubmitApplication.cs>) sends generated documents/emails and only then updates submitted status. This prevents marking completion before attempted delivery, but a crash after send and before the marker causes duplicate replay.

## Differences

Database transactions solve local atomicity only. Compensation attempts to undo a known partial effect. Idempotency makes replay safe. Durable step state/reconciliation resolves ambiguous outcomes. Production contains pieces of all four, but no common outbox/saga convention.

## Signals mechanisms involved

Repository transactions, `Continue`, distributed `Map/Work`, recurring retries, identifiers, locks, result/fault semantics, and channel acknowledgement. Identifier-only messages reduce stale data but do not create idempotency.

## Relationship to Boilerplate

Boilerplate demonstrates local repository operations and identifier mapping, but not a complete consistency mechanism across database, channel, email, and external APIs. Production F/G/J are the relevant extensions.

## Candidate preferred approach

Classify each workflow boundary: one local transaction for local invariants; stable operation/event key; state transition or outbox committed with business data; idempotent remote command where supported; durable per-step attempt/completion; explicit compensation for reversible steps; and reconciliation/manual recovery for ambiguous irreversible effects.

## Possible legacy approaches

Assuming process composition is atomic, sending before durable intent, a completion flag written only after irreversible effects, identifier-only messages described as idempotent, in-memory locks as distributed exclusion, and compensation without durable state/result checks.

## Confidence

**Confidence: MEDIUM.** The gap and principles are well evidenced, but no production-wide saga/outbox implementation establishes one concrete convention.

## Questions requiring human judgement

- Which workflows have financial/legal effects that require an outbox or ledger?
- What business keys can safely deduplicate each remote mutation/message?
- Which partial states are reversible, compensatable, or require human reconciliation?
