# Pattern: Results and error handling

## Projects inspected

All production repositories and current framework documentation/source. Deep evidence: Boilerplate adapters, B customer deletion, G finalization, F email, K mail, external client bases, and background consumers.

## Implementation A — expected faults as typed results (Boilerplate and common Core commands)

### Files/classes and architecture

Boilerplate APIs compose Core, check `IsFaulted`, and translate to the parent result before mapping success. K [`Mail/SendEmail.cs`](<../../../production/Project-K/20 Domain/24 Processes/App.Domain.Processes/Mail/SendEmail.cs>) validates and returns a fault on caught send exceptions, with `[Critical]` covering thrown unexpected errors.

Advantages: expected business failures are explicit and transport-mappable; success payloads remain typed; callers can stop deterministically. Concerns: `Fail(child)` does not preserve the current `IsSystemFault` flag; broad catch-and-wrap can lose stack/provider detail.

## Implementation B — exception-driven repository/integration failure (G/F/I)

Repositories and integration clients throw for unexpected SQL/transport failures, allowing Signals error handling/logging to run. F's shared BaseClient adds structured third-party failure records. This distinguishes infrastructure failure from business faults when consistently translated at a boundary.

## Implementation C — swallowed or success-shaped failure (B, F, G)

B customer delete catches all and calls parameterless `Fail()`, losing cause. F notification send can catch SMTP failure, record it, and return a successful list. G finalization catches/logs many step failures and continues. Background consumers may acknowledge a faulted returned result because only a thrown exception affects acknowledgement.

## Differences

A makes expected failure part of the contract; B lets unexpected failure reach framework policy; C deliberately or accidentally decouples parent success from a failed effect. `[Critical]` is invoked for thrown exceptions, not ordinary fault results, so the choice affects operations as well as API shape.

## Signals mechanisms involved

`MethodResult`, `VoidResult`, `ListResult`, `FileResult`, `Ok`, `Fail`, `IsFaulted`, `IsSystemFault`, error logging/management, `[Critical]`, and background acknowledgement.

## Relationship to Boilerplate

Boilerplate consistently demonstrates result checks for synchronous composition but does not fully model partial/best-effort outcomes. Current docs/source document the system-fault and acknowledgement caveats.

## Candidate preferred approach

Use explicit, coded faults for expected validation/business outcomes; let unexpected infrastructure defects throw to centralized policy or translate them once with original detail/correlation; inspect every child before payload access; model partial outcomes explicitly; preserve system/retry metadata; and align worker exceptions with channel acknowledgement policy.

## Possible legacy approaches

Parameterless failure after catching an exception, blanket catch/log/`Ok`, null success for missing entities, reading payload from faulted results, relying on `[Critical]` for returned faults, and assuming faulted `Work` automatically retries.

## Confidence

**Confidence: HIGH.**

## Questions requiring human judgement

- Which fault codes/messages are public compatibility contracts?
- Should the framework/application add a helper that preserves all child fault metadata?
- Which best-effort processes need a formal partial-success result?
