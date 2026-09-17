# Project B inventory

## Baseline

**FACT.** Project B has 15 projects. Most target `net5.0`; TeamsBot targets `net6.0`, and ProxyWebApi targets `net8.0`. The primary process/entity/test projects use `Signals.Core 2.0.9`, Web uses `Signals.Core.Web 2.0.6`, and Worker uses `Signals.Core.Background 2.0.3`; aspects are 2.0.1–2.0.3.

**FACT.** Approximate direct-type counts are 203 API, 1 Auto API, 2 Proxy API, 430 business, 13 distributed, and 36 no-overlap recurring processes. This is the largest process surface inspected.

## Structure and architecture

**FACT.** The main solution uses Common, Resources, Configuration, Infrastructure (database/integration repositories), Core (entities, repository contracts, processes, helpers), and Clients. Clients include the principal WebApi, a ProxyWebApi, TeamsBot, Worker, Migrations, and a process integration-test project.

**OBSERVATION.** This extends the same layered family as Project A with multiple independently hosted ingress surfaces. Web also contains MVC controllers/views alongside Signals processes, so Signals endpoints are not the sole presentation model.

## Application patterns

**API and authorization.** Explicit `ApiProcess` dominates. The main Web API uses `[SignalsAuthenticate]` and `[SignalsAuthorize]` extensively; controller actions sometimes act as UI entry points while front-end calls reach Signals endpoints. API DTOs are host-owned and sanitize input.

**Processes and validation.** Feature folders in Core contain large graphs of business/distributed processes, DTOs, and specifications. Composition uses `Continue` for orchestration. Many recurring jobs model scheduled integration/data-pipeline stages.

**Repositories and transactions.** Core owns interfaces; `[Export]` Dapper implementations are in database/integration Infrastructure. `BaseUsingExtensionRepository` provides SQL transactions, and many complex repository methods use it. Transactions are repository-method scoped; process flows spanning several repositories do not automatically share one transaction.

**Configuration/caching.** Hosts load environment/domain/infrastructure/client/web/service JSON configuration. Web and Worker use Autofac, NLog, file localization, in-memory cache, and choose MsSql messaging in development versus Service Bus elsewhere. Cache is configured globally, but manual cache use is not a dominant pattern in the sampled features.

**External integrations.** Infrastructure adapters include Azure, BreatheHR, CorApi, Email on Acid, EmailPerformance, Google BigQuery, Marketo, Motion, Salesforce, and Xero. The solution also contains substantial campaign/data-hygiene/email-deliverability scheduling functionality.

**Background/recurring.** Distributed processes defer email and integration work. Thirty-six no-overlap jobs operate integration pulls, transformations, cleanup, and alerting through the Worker.

**Tests.** The test project contains a Signals bootstrap fixture, focused unit tests for `CampaignBuildTokenNormalizer`, a capturing SMTP client, and a real-SQL integration test for email-alert throttling. The latter creates/cleans test rows and asserts send/suppress state across repeated mediator calls. This is materially stronger than an empty bootstrap project, though broad process coverage remains small relative to the application.

## Feature trace: create user and send welcome email

1. **API.** `06 Clients/01 Web/WebApi/Processes/Users/CreateUser.cs` is an authenticated, administrator-authorized POST endpoint. It accepts a host DTO, composes the Core process, logs a fault, and returns the new id.
2. **Core process.** `05 Core/03 Processes/Users/CreateUser.cs` is `DistributedProcess<CreateUserDto,User,MethodResult<int>>`.
3. **Validation.** Specifications validate email shape and email uniqueness; the uniqueness specification obtains its repository through property injection.
4. **Persistence.** Foreground `Handle` creates salt/token/default password and invokes user insertion, user-access update, and password-reset-token insertion through repositories.
5. **Deferred mapping.** `Map` retains user/token identifiers rather than the full mutable object graph.
6. **Background work.** `Work` reloads the token/user, renders a Razor welcome message, and sends it by SMTP.

**OBSERVATION.** This is a clear API → distributed business process → specifications → multiple repository operations → message → rehydration → email trace.

**OBSERVATION.** The three foreground persistence calls are not wrapped in one process-level transaction. Some individual repository methods are transactional, but partial user setup is possible if a later call faults.

**OBSERVATION.** Rehydrating by identifiers is stronger than serializing the whole user entity because background work sees persisted state and the message stays small. It does not by itself make SMTP delivery idempotent.

## Notable deviations and judgement points

- **FACT:** Multiple web/bot hosts and MVC controllers go beyond Boilerplate’s single Web host.
- **FACT:** Signals versions and target frameworks differ by host, including non-Signals net6/net8 companion hosts.
- **FACT:** Repository-local transaction support is used heavily, unlike the minimal Boilerplate repository.
- **FACT:** A small but meaningful unit/integration test set exists.
- **OBSERVATION:** The solution’s very high process/job count reflects a mature integration platform but also increases duplicated orchestration and configuration risk.
- **INFERENCE:** Identifier-only distributed payloads and real-SQL throttle testing are especially strong implementations among the inspected projects; this does not establish them as universal policy.
- **RECOMMENDATION:** Human review should focus on transaction boundaries across repositories, distributed email idempotency, and which of the multiple ingress patterns should inform future examples.
