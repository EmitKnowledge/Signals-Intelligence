# Example: distributed multi-provider integration

## Request

Coordinate appointment creation, payment, and an SMS confirmation for a complete booking workflow.

## Discover first

Trace existing booking, appointment, payment, and messaging processes and ports. Identify Web and Worker deployments, Signals version, channel provider, foreground completion contract, existing durable intent/deduplication/step state, provider idempotency, compensation rules, and acknowledgement/retry behavior.

## Architecture plan

```text
External systems: EHR, payment provider, SMS provider
Direction and trigger: Outbound multi-provider workflow after an API request
Core contracts: IEhrAppointments, IPaymentGateway, IMessagingProvider
Provider adapters: three dedicated provider projects, one per external system
Child Business Processes: CreateAppointment, TakePayment, SendConfirmation
Orchestration: CompleteBooking Distributed Process only if deferred completion is valid
API exposure: CompleteBooking ApiProcess -> Core CompleteBooking
Reliability: explicit best effort, existing approved protocol, or decision required
Tests: each child/process, each provider adapter, distributed foreground/work, real channel behavior, Web, startup, architecture
```

## Flow

```text
API Process
    -> CompleteBooking Distributed Process
       -> CreateAppointment Business Process -> IEhrAppointments -> EHR adapter
       -> TakePayment Business Process -> IPaymentGateway -> payment adapter
       -> SendConfirmation Business Process -> IMessagingProvider -> SMS adapter
```

Use the Distributed Process only when the caller may correctly receive foreground success before the deferred workflow completes and `Work` can rehydrate from a small stable message. Otherwise use a synchronous Business Process orchestrator even though several systems participate.

Keep sequence, required-versus-best-effort classification, partial outcomes, compensation, and recovery in Core. No provider adapter references another. Do not add mutation retry, an outbox/inbox, workflow ledger, reconciler, or deduplication schema unless the reliability gate selects an explicit best-effort policy or an existing approved protocol.
