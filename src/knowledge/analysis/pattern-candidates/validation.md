# Pattern: Validation

## Projects inspected

All production repositories and Boilerplate. Representative evidence: B create-user specifications, C assembly rules, J organization/application specifications, K Excel validation, G anti-spam guard, and F quick booking.

## Implementation A — small reusable specifications before effects (B, C, J, Boilerplate)

### Files/classes and architecture

B [`ValidEmailSpecification.cs`](<../../../production/Project-B/05 Core/03 Processes/Users/Specifications/ValidEmailSpecification.cs>) and [`IsUniqueEmailSpecification.cs`](<../../../production/Project-B/05 Core/03 Processes/Users/Specifications/IsUniqueEmailSpecification.cs>) are composed by Core create-user validation. J's organization update specification combines required, uniqueness, and change rules. C uses extensive reference-existence specifications before insert.

Advantages: rules are named/testable and run before `Handle`; faults can be localized; repository-backed invariants sit in Core. Concerns: rule graphs can hide evaluation order/cost; check-then-write uniqueness is still race-prone without a database constraint.

## Implementation B — imperative/domain parsing validation (Project K and B files)

K [`ValidateExcelDataAndCreateRefugeeObject.cs`](<../../../production/Project-K/20 Domain/24 Processes/App.Domain.Processes/Refugees/Import/ValidateExcelDataAndCreateRefugeeObject.cs>) validates spreadsheet rows while constructing entities. B [`ExtractTokensFromFile.cs`](<../../../production/Project-B/05 Core/03 Processes/CampaignBuilderTool/ExtractTokensFromFile.cs>) performs extension/header/cell parsing with precise faults.

Advantages: suitable for stateful row/column diagnostics and format-dependent rules. Concerns: validation and mapping become coupled; K collapses some errors and has brittle column/header coupling; large imperative validators are difficult to unit test in parts.

## Implementation C — guard validation at the host (Project G)

G [`AntiSpamGuard.cs`](<../../../production/Project-G/06 Clients/01 Web/Guards/AntiSpamGuard.cs>) reads HTTP body and synchronously checks honeypot/reCAPTCHA before the public booking process. This protects the boundary, but guards cannot receive the typed request and run before normal error logging/audit; malformed/missing payload paths currently permit execution.

## Differences

Specifications express business validity; parsers validate external formats while translating; guards reject context-only requests before process execution. They are complementary, not interchangeable. F quick booking also demonstrates a framework hazard: dependent argument expressions can dereference nested input even under stop-first validation.

## Signals mechanisms involved

`BeginValidation`, specification/rule engine, stop-first versus execute-all, localized faults, `IProcessGuard`, and database constraints beyond Signals.

## Relationship to Boilerplate

Boilerplate favors Core specifications and simple API input checks. Current documentation warns that stop-first does not make unsafe dependent-argument expressions safe, and that guards receive context/static args rather than the request.

## Candidate preferred approach

Validate transport shape at the API; express reusable business rules as Core specifications; keep dependent arguments null-safe; reserve guards for context-level admission; enforce concurrency-sensitive invariants in storage; and use a dedicated parser/result model when row-level diagnostics matter.

## Possible legacy approaches

Empty validation on commands with invariants, dereferencing nullable nested values in rule arguments, execute-all with unsafe dependencies, guards used as typed request validators, and uniqueness based only on a pre-insert read.

## Confidence

**Confidence: HIGH.**

## Questions requiring human judgement

- Which validation messages are public API compatibility surface?
- Should imports be all-or-nothing or return per-row diagnostics?
- Which uniqueness rules already have database constraints?
