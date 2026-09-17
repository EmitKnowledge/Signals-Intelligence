# Example: externally exposed integration

## Request

Expose appointment booking over REST and create the appointment in Epic.

## Discover first

Identify the target Web host, its route/method and DTO conventions, the existing booking use case, Core contracts, Epic-related code, authentication policy, host scan graph, configuration, and Web/provider test patterns. Confirm whether Epic or Signals is the source of truth and what caller-visible success means.

## Architecture plan

```text
External system: Epic
Direction and trigger: Outbound from a public REST request
Business capability: Book an appointment
Core contract: IEhrAppointments with Signals-owned request/result/reference models
Provider adapter: one dedicated <Application>.Integrations.Epic project
Business Process: BookAppointment
API exposure: BookAppointment ApiProcess -> Continue to Core BookAppointment
Authentication: public caller policy in Web/Core; Epic credentials supplied to adapter by deployment
Failure policy: Core validation/conflict faults; translated Epic unavailable/rejected/ambiguous outcome
Resilience: no blind create retry; use verified Epic idempotency/reconciliation only if approved
Tests: Core, Epic local-stub contract, Web dispatch, startup/export, architecture
```

## Flow

```text
REST request
    -> BookAppointment API Process
    -> BookAppointment Business Process
    -> IEhrAppointments
    <- Epic adapter
    -> Epic
```

The API Process owns binding, sanitation, authentication context, public DTOs, and public response mapping. The Business Process owns booking policy and when Epic is called. The Epic adapter owns FHIR/vendor wire models, auth, endpoint/version behavior, response validation, and mapping.

Do not let the API project reference the Epic adapter merely because the Web executable references it for composition.
