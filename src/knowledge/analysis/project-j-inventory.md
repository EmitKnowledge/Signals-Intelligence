# Project J inventory

## Baseline

**FACT.** Project J has 14 projects, all targeting `net5.0`. Processes use `Signals.Core 2.0.1`, Web/Background use their 2.0.1 hosting packages, and aspects are mainly 2.0.0–2.0.2.

**FACT.** Approximate direct-type counts are 46 explicit API, 55 Auto API, 1 Proxy API, 101 business, and 6 distributed processes. No recurring process was found.

## Structure and architecture

**FACT.** The solution separates Common; Infrastructure database repositories, an effectively empty integration-repository project, and Infrastructure configuration; Core entities, contracts, processes, configuration, Razor templates, and resources; and Clients configuration, Web, Worker, and Migrations.

**OBSERVATION.** This resembles Project I’s top-level Infrastructure architecture but is primarily a database/document/email application rather than an adapter-heavy integration service. Configuration is split between Core, Infrastructure, and Clients.

## Application patterns

**API/auth.** Explicit and Auto API wrappers are both common. Authenticated endpoints generally apply `[SignalsAuthenticate]`; role authorization is present on many operations, but some rely on Core participation specifications. The submit endpoint contains an explicit `TODO` for `[SignalsAuthorize]`.

**Processes/validation.** Application, participant, organization, user, questionnaire, and form features are process-oriented. Specifications encode participation, active-organization, changeability, signature, invitation, and membership rules. Complex document projection also uses static processor classes in addition to Signals processes.

**Repositories/transactions.** Core contracts and exported Dapper repositories are separated. Base operations open independent connections. No explicit SQL transaction helper/use was found, so multi-table process graphs depend on operation-level writes and fault propagation.

**Configuration/caching/messaging.** Web/Worker load environment/domain/infrastructure/client/web/service files and use Autofac, NLog, file localization, in-memory cache, Service Bus, and Polly. Lookups and generated/static PDF image processes manually cache data. Worker configures FluentScheduler even though no recurring process exists; its substantive role is distributed-message handling.

**External integrations.** SMTP and Razor rendering are primary external-effect mechanisms; PDF/barcode/file generation is substantial. The named integration-repository project has no C# implementation files.

**Tests.** No test project exists.

## Feature trace: submit an application

1. **API.** `04 Clients/01 Web/Processes/Applications/SubmitApplication.cs` is an authenticated POST Auto API around the Core process. A comment notes missing/undecided authorization.
2. **Foreground validation.** `03 Core/03 Processes/Applications/SubmitApplication.cs` is a distributed process. It composes `GetApplicationDetails`, retains the application on the process instance, and validates signatures, active organization, and that the current user is the main sponsor.
3. **Message mapping.** Foreground `Handle` returns success and `Map` sends only `ApplicationId`.
4. **Background reconstruction.** `Work` reloads application details with barcode generation, then composes `GetApplicationPdfsAndDocuments`.
5. **Delivery.** It chunks attachments to a 10 MB limit, sends one or more messages to configured IRCC recipients, then sends confirmation email to participants determined by organization/participation type.
6. **Persistence.** Only after all sends does `IApplicationRepository.UpdateSubmittedStatus` mark the application submitted with the current instant.

**OBSERVATION.** This cleanly keeps current-user authorization in the foreground and sends identifier-only distributed data. The background phase can reload the complete submission package without requiring a user principal.

**OBSERVATION.** Email is sent before the durable submitted flag. Repeat delivery or a crash after an email but before status update can duplicate some or all messages. Conversely, a converted fault may be acknowledged by the framework channel. The process has no explicit delivery ledger/idempotency token.

**FACT.** Attachments larger than 10 MB are silently skipped by `ChunkAttachments`. `CalculateNumberOfChunks` uses the total size including such skipped files, so notification text/chunk counts can disagree with actual chunks. Reference: `Applications/SubmitApplication.cs`.

## Deviations and judgement points

- **FACT:** Auto API and static document processor classes are prominent beyond Boilerplate.
- **FACT:** The Worker has no recurring processes and the integration implementation project is empty.
- **FACT:** Manual caching focuses on stable lookups/assets.
- **FACT:** No tests cover legally/operationally significant submission and email behavior.
- **OBSERVATION:** Foreground participant validation is a strong boundary, but the endpoint’s authorization TODO and background delivery semantics need explicit review.
- **RECOMMENDATION:** Human reviewers should define submission idempotency, oversize-attachment behavior, and whether participation specifications intentionally replace Signals role authorization.
