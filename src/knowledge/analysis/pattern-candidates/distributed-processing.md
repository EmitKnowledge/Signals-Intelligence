# Pattern: Distributed processing

## Projects inspected

B, C, D, F, G, H, J, and K contain distributed processes; A/I do not show a distributed implementation. Deep traces: B user creation, H reset password, J submission, G appointment finalization, and K sponsorship confirmation. Reconciled with [`canonical-solution-structure.md`](../../docs/architecture/canonical-solution-structure.md), [`application-startup.md`](../../docs/architecture/application-startup.md), and [`testing-architecture.md`](../../docs/architecture/testing-architecture.md).

## Implementation A — validate/mutate, map identifier, rehydrate in Work (B and H)

### Files/classes and architecture

B [`Users/CreateUser.cs`](<../../../production/Project-B/05 Core/03 Processes/Users/CreateUser.cs>) completes foreground writes, maps identifiers, reloads user/token in `Work`, and sends welcome mail. H [`Users/RequestPasswordReset.cs`](<../../../production/Project-H/20 Domain/23 Processes/App.Domain.Processes/Users/RequestPasswordReset.cs>) validates/inserts a token, maps its identifier, rehydrates token/user, and sends localized mail with retry.

Advantages: queue messages are small and non-sensitive; work uses current durable state; foreground validation faults before publish. Concerns: B's local writes are not one transaction; H does not mark the token notification processed and reveals email existence; neither trace proves enqueue atomicity with database commit.

## Implementation B — document-generation workflow with completion marker (Project J)

J [`Applications/SubmitApplication.cs`](<../../../production/Project-J/03 Core/03 Processes/Applications/SubmitApplication.cs>) validates application/participant state, maps the application ID, rehydrates barcodes and documents, generates/chunks attachments, mails authorities/participants, then updates submitted status.

Advantages: heavy document work leaves the request path; message is identifier-only; status provides some durable progress. Concerns: a crash before the final marker duplicates mail; oversize attachment handling is ambiguous; background authorization assumptions are unresolved.

## Implementation C — best-effort finalization (Project G)

G [`Appointments/FinalizeAppointmentCreation.cs`](<../../../production/Project-G/05 Core/04 Processes/Appointments/FinalizeAppointmentCreation.cs>) rehydrates by identifier and attempts invoice, notifications, logs, cleanup, and sync, catching many failures so other effects continue.

Advantages: one failed optional integration does not block all follow-ups. Concerns: acknowledged success can contain incomplete required effects; there is no overall idempotency/step ledger; retry semantics become uncertain.

## Differences

A is a simple deferred side effect; B is a multi-step durable business transition; C is a best-effort saga-like fan-out. Current framework source adds two decisive caveats: foreground publish tasks are not awaited, and background adapters commonly acknowledge a faulted result unless `Work` throws.

## Signals mechanisms involved

`DistributedProcess`, foreground `Auth/Validate/Handle`, `Map`, `Work`, configured channels, serialization, correlation, result/fault handling, and host workers. Attribute security does not rerun in `Work`.

## Relationship to Boilerplate

Boilerplate shows the same foreground/map/work shape but leaves `Work` skeletal. The architecture guidance confirms that the shared process/message lives in Core, both publishing Web and consuming Worker scan that assembly, and both use compatible serialization. Production confirms identifier-only rehydration as the strongest convention while also showing that idempotency and acknowledgement must be application-owned.

## Candidate preferred approach

Keep the reusable `DistributedProcess` and versioned transient contract in Core; deploy/scan it in both Web and Worker with compatible serializers; commit durable business state first; map an identifier plus operation/version key; rehydrate and revalidate in `Work`; record idempotency and per-step progress before non-transactional effects; define retryable versus terminal failures; throw or explicitly negative-ack when the channel must retry; test real acknowledgement/duplicate/dead-letter behavior; and add an outbox/reconciliation path when database-to-publish loss is unacceptable.

## Possible legacy approaches

Rich/stale queue payloads, process/message definitions owned only by one host, incompatible Web/Worker serializers, assuming returned faults trigger retry, fire-and-forget publish treated as guaranteed delivery, edge authorization assumed in background, mail before a durable idempotency marker, and catch/log/`Ok` for required work.

## Confidence

**Confidence: MEDIUM.** Framework behavior and identifier rehydration are explicit, while deployed delivery guarantees require operational verification.

## Questions requiring human judgement

- Which distributed effects require at-least-once retry versus best-effort acknowledgement?
- Is an outbox/reconciler required for business-critical events?
- What state proves each `Work` step completed and makes replay safe?
