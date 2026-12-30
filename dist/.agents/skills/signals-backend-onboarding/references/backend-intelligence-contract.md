# Backend intelligence contract

## Evidence

For each material conclusion cite a repository-relative path and symbol or line. Include the workspace and host where bindings vary. Distinguish source verified behavior, runtime observations from existing evidence, inference and unresolved facts. Name the missing proof for uncertain conclusions.

For example, a publisher and worker may both reference a message class. Check the publisher configuration, channel identity, serialization and worker registration before connecting them. If the deployment mapping is unavailable, report that gap. A handler test alone cannot establish delivery guarantees.

## Note layout

Use OVERVIEW.md as the entry point in the backend notes directory. Start with coverage and limits. Index active hosts by executable, entry point, runtime, responsibility and deployment. Split detailed traces into stable relative host notes only when the overview becomes difficult to navigate. Do not duplicate shared project history.

| Topic | Applicable evidence |
|---|---|
| Startup and dependencies | Runtime and package versions, registrations, scan roots, bindings, configuration sources, startup and shutdown |
| Operation | Trigger → contract → identity and access → validation → use case → adapter → state change or response |
| Failure | First rejection, propagated fault, skipped effects, retry or reconciliation owner |
| Storage and integration | Data owner, schema or migration source, transaction and concurrency limits, external system boundary |
| Background execution | Producer and consumer, acknowledgment, repeat behavior, schedule, durable progress and recovery |
| Verification | Test location, command and working directory from CI, boundary exercised, gaps and unresolved assumptions |
| Conflicts | Human decision, observed implementation, affected callers and the decision or evidence needed |

## Refresh

Compare existing notes to active registrations, contracts and call chains. Preserve human annotations, valid evidence, unrelated hosts and stable ordering. Update changed facts only. Flag superseded or uncertain ownership for review. Avoid timestamps and machine-specific paths. Repeated runs on unchanged evidence should have no diff.

For a shared API, report the server contract and any observed client mismatch. Link existing frontend evidence only when verified. Do not refresh the frontend or shared index during backend-only work.

## Outcomes

- **Complete** when the requested scope is mapped, evidence is traceable and applicable write checks pass. List pending runtime checks.
- **Review required** for material conflicts, uncertain ownership or missing evidence affecting a conclusion.
- **Blocked** when access or a failed guard prevents safe completion. Provide any usable partial findings.

These outcomes apply to the backend task alone. The project workflow owns overall readiness and conflict consolidation.
