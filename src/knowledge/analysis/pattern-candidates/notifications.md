# Pattern: Notifications

## Projects inspected

All repositories; complete evidence in B, D, F, G, J, and K. Representative comparisons: F tracked email, G channel notification orchestration, K durable in-app notification plus mail, and J submission email.

## Implementation A — reusable send process with durable relay tracking (Project F)

### Files/classes and architecture

F [`Notifications/SendEmail.cs`](<../../../production/Project-F/20 Domain/24 Processes/App.Domain.Processes/Notifications/SendEmail.cs>) localizes/templates, uses a database lock, sends SMTP, and records per-recipient outcomes through [`NotificationRelayRepository.cs`](<../../../production/Project-F/20 Domain/23 Repository/App.Domain.DataRepository/Notifications/NotificationRelayRepository.cs>). The repository can query prior success/error/reference state.

Advantages: reusable presentation pipeline; durable recipient-level diagnostics support de-duplication/recovery; message construction stays out of feature processes. Concerns: SMTP exceptions can become a successful process result containing relay errors; global security-protocol mutation; unlock behavior does not clearly distinguish failed acquisition.

## Implementation B — event-specific multi-channel process (Project G)

G [`SendAppointmentNotificationsToPatient.cs`](<../../../production/Project-G/05 Core/04 Processes/Appointments/SendAppointmentNotificationsToPatient.cs>) reloads the appointment, sends SMS/email through services, and persists activity log entries. [`FinalizeAppointmentCreation.cs`](<../../../production/Project-G/05 Core/04 Processes/Appointments/FinalizeAppointmentCreation.cs>) invokes notification among several best-effort finalization steps.

Advantages: business event and recipient state are rehydrated; channels are explicit; activity is persisted. Concerns: catch/log/continue can conceal required delivery failures; replay may duplicate messages; activity logging is not an outbox.

## Implementation C — persist in-app state then fan out email (Project K)

K [`Notificatioins/CreateNotification.cs`](<../../../production/Project-K/20 Domain/24 Processes/App.Domain.Processes/Notificatioins/CreateNotification.cs>) persists localized in-app text. [`Mail/SendEmail.cs`](<../../../production/Project-K/20 Domain/24 Processes/App.Domain.Processes/Mail/SendEmail.cs>) validates and sends mail. Sponsorship confirmation creates durable notification then loops administrators, but ignores individual email results.

## Differences

F tracks transport delivery attempts durably; G tracks business activity; K first creates application notification state. J submission sends generated documents before marking the application submitted, so a crash can resend. B's create-user message is distributed but lacks an explicit send ledger.

## Signals mechanisms involved

Business/distributed processes, templates/localization, SMTP/SMS services, repository locks, typed faults, identifiers in deferred work, and logging/critical handling.

## Relationship to Boilerplate

Boilerplate sketches deferred welcome work but not a durable notification lifecycle. F's relay is the most complete production mechanism; G/K contribute event-specific state and multiple channels.

## Candidate preferred approach

Persist notification intent with a stable business/idempotency key; render through a reusable channel service; send asynchronously after committed business state; record per-recipient/channel attempts and outcomes; distinguish required from best-effort delivery; propagate or persist failures rather than silently returning success; and support safe replay.

## Possible legacy approaches

Synchronous mail inside the main transaction path, unchecked send results, marking business completion only after mail, SMTP exceptions converted to ordinary success, and no deduplication ledger.

## Confidence

**Confidence: MEDIUM.** The combined mechanism is well evidenced, but required versus best-effort delivery is product-specific.

## Questions requiring human judgement

- Which notifications are contractual versus best-effort?
- What uniqueness key defines a duplicate across recipients/channels?
- Does the relay table represent intent, attempt, or confirmed provider delivery?
