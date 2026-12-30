# Definition of done

A Signals change is done only when every applicable item below is satisfied or explicitly recorded as not applicable.

## Architecture and reuse

- Search-before-create was performed and the traced existing feature graph is understood.
- The chosen process family and layer match [decision-tree.md](decision-tree.md).
- Existing use-case processes were reused/composed where appropriate; new abstractions have a clear owner and purpose.
- Every new or changed concrete process has its own matching `.cs` file; no Domain class or record is defined in a process file or nested in a process class.
- Project references point inward and no host, provider, SQL, or public DTO type leaks into Core.
- Process names are descriptive and unique in relevant scan sets; compatibility identifiers were preserved or versioned deliberately.

## Behavior and safety

- Public/server-owned fields are allow-listed and actor/tenant identity comes from a trusted source.
- Every in-scope Core process has a caller/trust classification; any internal-only exception has a complete caller inventory, trust-policy record, and architecture guard.
- Transport, business, Domain, storage, and provider validation are each at the boundary that can enforce them.
- The complete process-precondition inventory is implemented as ordered rule specifications, including resource existence, caller access/ownership, current state, relationships/conflicts/limits, and complex business rules; no required rule exists only as an inline `Handle` check.
- Every expected failure is a typed Signals result with stable public semantics where applicable.
- Every required child result is checked before payload access; fail-fast, compensation, and best-effort behavior are explicit.
- Local transaction/constraint boundaries cover the complete local invariant.
- Every application database operation uses Dapper; each SQL declaration is local to the repository method that executes it and is not stored in a field, shared constant, query holder/catalog, or separate file.
- Remote/message/scheduled work records a reliability-gate outcome: explicit accepted best effort, an identified approved protocol with its required tests, or a blocking unresolved decision. No protocol is inferred from generic checklist terms.
- Sensitive data is excluded or redacted from public projections, faults, messages, and logs.

## Host and compatibility

- Each affected executable loads/validates configuration before one bootstrap, selects only needed aspects, and verifies that its explicit roots plus direct-reference closure contain every required process/export and no unintended implementation.
- Distributed publishers/workers share compatible process/message/serializer configuration.
- Worker scheduler/channel/provider resources stop gracefully.
- Routes, methods, DTOs, process/channel names, message shapes, configuration keys, and localization keys have compatibility coverage.

## Verification

- Pure Domain/rule tests cover invariants and edge cases.
- Mediator process tests cover lifecycle, authorization, faults, mapping, composition, and repeat behavior as applicable.
- Specification and mediated process tests cover every precondition independently, dependency ordering/short-circuiting, non-disclosure semantics, and absence of `Handle` side effects after failure.
- Repository/provider/Web/Worker integration tests cover every changed real boundary.
- Architecture/startup tests cover placement, project references, imports/exports, scan sets, naming, and serializer compatibility as applicable.
- Signals static-state suites are non-parallel or process-isolated; test data/resources are isolated and cleaned up.
- Focused tests, relevant builds, and required broader suites pass; no placeholder, commented, or unconditional-success test is counted as coverage.

## Frontend changes

- Trace each affected user action to the changed code and check the [applicable frontend scenarios](../docs/frontend/guardrails.md#verification).
- For a changed public contract, pair frontend evidence with server checks against the same inputs and outcomes. Record blocked checks and the behavior that remains unverified.

## Handoff

- The change summary states the selected construct/pattern, affected layers, and tests run.
- Compatibility changes, migrations, operational rollout needs, and unresolved human decisions are explicit.
- No `ACCEPTABLE` or `LEGACY` shape was introduced as new-work precedent.
