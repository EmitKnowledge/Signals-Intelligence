# Project G inventory

## Baseline

**FACT.** Project G has 29 projects, all targeting `net8.0`, while its application process code remains on Signals `2.0.12`, Web `2.0.9`, Background `2.0.3`, and 2.0.1–2.0.3 aspects.

**FACT.** Approximate direct-type counts are 76 API, 52 Auto API, 14 Proxy API, 187 business, 13 distributed, and 18 no-overlap recurring processes.

**INFERENCE.** This is an apparent hybrid generation: a modern runtime and expanded service architecture with 2.x Signals APIs. That is not itself evidence of incorrectness.

## Structure and architecture

**FACT.** Common, Resources, and Configuration are followed by Infrastructure database repositories, separate infrastructure services (storage, feature, OHD, email, SMS, webhook, base REST), and integration implementations. Core contains Entities, repository contracts, service contracts, Processes, and another set of integration-contract/implementation projects. Clients are Web API, Worker Service, and Migrations.

**OBSERVATION.** Several integration projects appear in both `04 Infrastructure/03 Integrations` and `05 Core/05 Integrations`, sometimes with the same `App.Infrastructure.*` project name. This looks like an in-progress or historical boundary migration and should not be simplified without solution/reference analysis.

## Application patterns

**API/auth/guards.** Explicit, Auto, and Proxy endpoints coexist. Authenticated role-authorized endpoints are common; public online-booking endpoints intentionally omit those attributes. Public creation is protected by a custom `[AntiSpamGuard]`, whose guard implementation is registered in Web bootstrap.

**Processes/validation.** Core is feature-oriented (appointments, approvals, activities, patients, invoices, integrations, reviews, pathway, users). Specifications handle reusable business rules; process methods also contain explicit checks and extensive diagnostic logging. Static per-process `SpinLock` is used for race-sensitive booking.

**Repositories/transactions.** Core owns repository contracts; Infrastructure provides exported Dapper repositories. `BaseRepository` offers both connection-per-operation and `UsingWithTransaction`; aggregate methods such as pathway definition and availability updates use transactions. Cross-repository orchestration remains outside one transaction.

**Configuration/caching.** Hosts load environment, domain, infrastructure, integration, web, and service configurations from files. They use Autofac, NLog, file localization, in-memory cache, Service Bus, Polly, and FluentScheduler in Worker. Manual cache is limited in the sampled flows.

**External integrations.** OHD, Kuralink, Sundhedspartneren, FarPay, Azure storage, Azure OpenAI, SMS, email, and webhooks are explicit service/integration boundaries. The application includes AI-backed journal/review insight features.

**Background/recurring.** Distributed processes handle post-event work such as notification/finalization. Eighteen no-overlap jobs schedule invoice creation, reminders, review messages, integration synchronization, cleanup, and OHD data sync.

**Tests.** No test project was found.

## Feature trace: public online booking and payment finalization

1. **Ingress/guard.** `06 Clients/01 Web/Processes/Public/OnlineBooking/CreateOnlineBooking.cs` is a public POST protected by `[AntiSpamGuard]`. It maps the transport DTO to an `Appointment` and `MakeAppointmentRequest`.
2. **Preload.** It composes `Users.GetBasicUserDetails`; on fault it logs fatal but continues.
3. **Core validation/orchestration.** `05 Core/04 Processes/OnlineBooking/CreateOnlineBooking.cs` validates with `ValidOnlineBookingSpecification`, composes `Patients.GetOrCreatePatient`, then `Appointments.MakeAppointment`.
4. **Appointment persistence.** `Appointments/MakeAppointment.cs` locks `SpinLock`, checks slot availability, resolves/inserts the patient, inserts appointment/services/diagnosis, logs activity/attribution, uploads attachments, and invokes a webhook.
5. **Payment.** Core composes FarPay `CreatePaymentOrder`. If payment-order creation faults, it explicitly composes `RevertAppointments`.
6. **Response.** API returns appointment id and FarPay payment-window URL, then synchronizes integration availability where appropriate.
7. **Later callback.** `Integrations/FarPay/ProcessOrderEvent.cs` composes distributed `Appointments.FinalizeAppointmentCreation`. Its foreground returns success and maps appointment id; background `Work` creates invoices when applicable, sends patient/tenant messages, records logs, creates OHD activity, closes recovery activity, and resynchronizes external slots.

**OBSERVATION.** This is a strong example of separating booking intent/payment initiation from post-payment finalization, with compensation if order creation fails.

**OBSERVATION.** `MakeAppointment` performs multiple repository writes and webhook/file side effects under an in-process lock but not one transaction. The lock prevents concurrency only within one process instance.

**OBSERVATION.** Finalization has many non-idempotent external effects. Framework-level message acknowledgement and application-level idempotency must be considered together; the process itself does not show a durable “already finalized” gate before every effect.

## Deviations and judgement points

- **FACT:** Auto/Proxy wrappers and a custom anti-spam guard are prominent beyond Boilerplate.
- **FACT:** Integration/service boundaries are much more granular, but duplicate project locations/names reveal contradictory organization.
- **FACT:** Runtime and Signals major version are decoupled.
- **FACT:** No tests are present despite complex payment and distributed flows.
- **OBSERVATION:** Compensation, logging, guard use, and identifier-based finalization are strong implementation elements; multi-write atomicity and idempotency remain unresolved.
- **RECOMMENDATION:** Human reviewers should resolve the intended integration boundary and prioritize behavioral tests around booking races, compensation, payment callbacks, and repeat distributed delivery.
