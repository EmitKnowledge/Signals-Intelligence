# Project H inventory

## Baseline

**FACT.** Project H has 17 projects, all targeting `net5.0`. Core uses Signals `2.0.5`, Web `2.0.4`, Background `2.0.2`, and aspect packages 2.0.1–2.0.2.

**FACT.** Approximate direct-type counts are 30 API, 38 business, 1 distributed, and 10 no-overlap recurring processes.

## Structure and architecture

**FACT.** Common is followed by a Domain group containing Configurations, Entities, Processes, data migrations, repository contracts/implementations, Resources, and separate Economic, RepairShopr, Shipmondo, SparkPost, and shared integration projects. Clients contain Web, a general Background Service, and a dedicated Freight Label Printer. A test project is present.

**OBSERVATION.** The dedicated printer is a second background/scheduled host with a narrow operational responsibility. Concrete data/integration code remains inside the Domain grouping rather than Boilerplate’s top-level Infrastructure grouping.

## Application patterns

**API/auth.** Explicit API wrappers dominate. Administrative endpoints use authentication/authorization; login/password-reset and webhook-style integration endpoints are deliberately public or integration-facing. API validation is often thin and delegates to Core.

**Processes/validation.** Core processes are grouped by users, products, tickets, invoices, proforma invoices, customers, and freight. Repository-backed specifications are used for user and token invariants. `[Critical]` is present on selected background/integration processes.

**Repositories/transactions.** Dapper repositories implement Domain contracts and open per-operation connections. No application transaction helper or transaction use was found in the primary data repository project; multi-step process operations therefore compose independent calls.

**Configuration/caching.** Environment/integration/domain/web settings use files, while price-matrix configuration uses MsSql configuration. Web/background use Autofac, NLog, file localization, in-memory cache, and select MsSql or Service Bus channel configuration. Economic integration injects `ICache`; cache use is otherwise limited.

**Integrations.** Economic, RepairShopr, Shipmondo, and SparkPost are explicit adapter projects. SMTP is also used directly for account mail.

**Background/recurring.** Ten no-overlap tasks cover asset/product/ticket synchronization, log cleanup, bundled invoices, ticket notifications/status, and freight-label printing. Worker and printer each bootstrap Signals scheduling.

**Tests.** `App.Tests.Integration` contains two MSTest methods, but their intended integration bodies are commented out and each asserts `true`. The setup loads production-named configuration and database-backed price configuration. This is scaffolding, not behavioral coverage.

## Feature trace: request password reset

1. **API.** `30 Client/31 Web/App.Client.Web/Processes/Users/RequestPasswordReset.cs` is a public POST and delegates its DTO to `UsersProcesses.RequestPasswordReset`.
2. **Core distributed process.** `20 Domain/23 Processes/.../Users/RequestPasswordReset.cs` derives from `DistributedProcess<RequestPasswordResetTransientDto,RequestPasswordResetDto,MethodResult<PasswordResetToken>>`.
3. **Validation.** `IsExistingAccountSpecification` checks the submitted email through an injected user repository.
4. **Persistence.** Foreground `Handle` loads the user, generates a configured-length salt token and expiry, and inserts through `IPasswordResetTokenRepository`.
5. **Message.** `Map` sends only the token id.
6. **Background.** `Work` reloads the token, ensures it is unprocessed/unexpired, reloads the user, localizes and Razor-renders the message, then sends it through injected SMTP.

**OBSERVATION.** Identifier-only transient data and background revalidation of expiry/processed state are sound separation properties.

**OBSERVATION.** Returning a specification failure when the email does not exist can disclose account existence through the public API, depending on the localized response handler. Human security intent is required.

**OBSERVATION.** `Work` checks `IsProcessed` but does not mark the token processed after sending; repeated delivery before password completion can resend email. Whether that is acceptable must be determined from message-delivery expectations.

## Deviations and judgement points

- **FACT:** A specialized printer host and mixed file/database application configuration go beyond Boilerplate.
- **FACT:** Tests are present but assertions do not exercise application behavior.
- **FACT:** Integration implementations are separate projects under Domain.
- **OBSERVATION:** Background token rehydration is strong, while public account-existence behavior and resend idempotency need review.
- **RECOMMENDATION:** Do not treat the no-overlap task count as evidence of correctness; confirm multi-instance scheduling and operational ownership for the two background hosts.
