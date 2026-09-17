# Project K inventory

## Baseline

**FACT.** Project K has 11 projects. Libraries target `netstandard2.1`; Web, Worker, Migrations, and Test target `net6.0`. Core uses Signals `2.0.11`, Web `2.0.7`, Background `2.0.3`, and aspects 2.0.1–2.0.3.

**FACT.** Approximate direct-type counts are 55 API, 50 business, 6 distributed, and 2 recurring processes. Authentication and role authorization are widespread; Web also configures Signals database security.

## Structure and architecture

**FACT.** Common is followed by Domain Configuration, Entities, repository contracts/implementations, Processes, and Resources. Clients contain Worker, Web, and Migrations; a Test project contains a bootstrap fixture.

**OBSERVATION.** This is a compact Domain-grouped application with no separate integration project. Email and database persistence are invoked through Domain process/repository abstractions.

## Application patterns

**API/auth.** Explicit API wrappers dominate and commonly duplicate `[SignalsAuthenticate]`/`[SignalsAuthorize]` on the composed Domain process. Roles include Sponsor and SystemAdmin. API processes read current users and convert generic id DTOs to actor-aware requests.

**Processes/validation.** Refugee/sponsor/user workflows use many repository-backed specifications. Distributed processes update foreground state and defer notifications/email. Process/namespace spelling inconsistencies (`Notificatioins`, `Refugess`, `Localizaiton`) are present.

**Repositories/transactions.** Exported Dapper repositories implement Domain contracts. `BaseDbRepository` exposes `UsingTransactionScope`; complex `RefugeeRepository` methods use `TransactionScope`. Transaction scope is repository-local rather than a general process unit of work.

**Configuration/caching/messaging.** Web/Worker use file configuration, Autofac, NLog, file localization, in-memory cache, Polly, and Service Bus. Web/test configure database security. No substantive manual/output cache use was found.

**Background/recurring.** Six distributed processes defer sponsor/refugee/user notifications. `Refugees/ScheduledJobs/ChangeStatus.cs` runs hourly and releases expired holds. Worker `Users/RefreshAccessToken.cs` runs immediately and every five days in the checked-in test-oriented profile, refreshes expired tokens, and emails users.

**Tests.** `40 Test/App.Test.Integration` contains only `BaseProcesses.Test.cs`; it bootstraps Signals but defines no tests.

## Feature trace: request sponsorship confirmation

1. **API.** `30 Client/32 Web and Api/App.Client.Web/Endpoints/Refugees/RequestConfirmSponsorship.cs` is an authenticated Sponsor POST.
2. **Actor mapping.** It reads the current `User` and maps API id plus actor id into `SponsorActionDto`.
3. **Domain security/validation.** `20 Domain/24 Processes/.../Refugees/RequestConfirmSponsorship.cs` repeats Sponsor auth and uses `RequestConfirmSponsorshipSpecification` to inspect refugee, hold, sponsor, deadlines, and linked profiles.
4. **Foreground write.** It finds the sponsor/current hold, sets `IsRequestedConfirmSponsorship`, and updates the hold through `IRefugeeRepository`.
5. **Message.** `Map` emits refugee/user ids.
6. **Background.** `Work` reloads sponsor/user/refugee/group, composes notification creation, selects active SystemAdmins, and composes `SendEmail` for each.

**OBSERVATION.** Identity is derived at the HTTP boundary and revalidated through class authorization on the Domain process. Identifier-only transient data again keeps distributed messages small.

**FACT.** `RequestConfirmSponsorshipSpecification` rejects invalid status/deadline/sponsor ownership only when all three mismatches are simultaneously true because it joins them with `&&`. If the intended rule is that each must hold, this is under-validation. It also dereferences `sponsor.Id` without a null check.

**OBSERVATION.** Background mail results are not inspected. The work method returns success after the loop even if a composed `SendEmail` returns a fault.

**FACT.** `RefreshAccessToken.Sync` returns from inside the first eligible-token iteration, so at most one token is refreshed per scheduled run.

## Deviations and judgement points

- **FACT:** Libraries remain netstandard while hosts are net6; Boilerplate is uniformly net10.
- **FACT:** Database security and duplicated API/Core role attributes are substantial.
- **FACT:** Repository-local `TransactionScope` exists, but distributed notification work has no delivery ledger.
- **FACT:** Tests are scaffolding only.
- **OBSERVATION:** Actor-aware DTO mapping is strong; specification boolean logic, ignored child faults, and one-token recurring behavior are concrete review areas.
- **RECOMMENDATION:** Human review should confirm business-rule conjunctions and decide expected batch/error semantics before these patterns inform future implementations.
