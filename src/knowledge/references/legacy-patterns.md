# Legacy patterns: understand, do not copy

These shapes recur in older applications. They are packaged so Codex can recognize and maintain them safely, not as templates for new work. Before changing one, inventory callers, routes, messages, persisted state, deployed versions, and operational assumptions.

## Fault-oblivious recurring composition

- **Pattern:** A recurring loop ignores child results or returns success after logging a required failure.
- **Why it exists:** Older jobs often grew from best-effort maintenance tasks without an explicit per-item failure policy.
- **How Codex may encounter it:** Unused result variables, unconditional `Ok()`, early `return` inside a loop, or catch/log/continue around required work.
- **Why it should not normally be copied:** It creates false success, lost work, and unsafe replay assumptions.
- **Preferred replacement:** Classify each child as required or best effort, inspect every result, persist only an approved retry/progress model, and test partial batches.
- **When maintaining it is appropriate:** Preserve behavior during a scoped fix when changing retry or partial-success semantics requires a separate product/operations decision.

## Self-HTTP scheduled work

- **Pattern:** A Worker calls its own application's Web endpoint to run reusable business work.
- **Why it exists:** Scheduling was added outside the original Web implementation and HTTP was the visible reuse point.
- **How Codex may encounter it:** Local base URLs, service credentials, certificate workarounds, or recurring jobs wrapping an HTTP client.
- **Why it should not normally be copied:** It duplicates host concerns and adds avoidable network, authentication, and TLS failure modes.
- **Preferred replacement:** Put the use case in Core and invoke it in-process through Signals from both Web and Worker.
- **When maintaining it is appropriate:** Keep the call temporarily when remote deployment is intentional or compatibility cannot be migrated within the task; do not weaken TLS.

## Web or Worker direct repository access

- **Pattern:** A host process queries or mutates storage directly for feature behavior.
- **Why it exists:** A small endpoint or job was implemented before reuse, policy, or testing needs became visible.
- **How Codex may encounter it:** Repository imports in Web/Worker namespaces or SQL/provider code in endpoint/lifetime classes.
- **Why it should not normally be copied:** It collapses transport, use-case, trust, and persistence boundaries.
- **Preferred replacement:** Preserve the route/job contract, introduce a focused Core process and inward port, and delegate from the host.
- **When maintaining it is appropriate:** A narrow characterization or compatibility fix may remain local when architectural extraction would materially broaden scope.

## Unsafe query vocabulary and count drift

- **Pattern:** Request-controlled filter/order fragments are interpolated, or row and count queries use different effective predicates.
- **Why it exists:** Generic search helpers favored flexibility over an explicit public query contract.
- **How Codex may encounter it:** String-built `WHERE`/`ORDER BY`, public field names passed to SQL, missing tie-breakers, or a separate count implementation.
- **Why it should not normally be copied:** It risks injection, unstable paging, and misleading totals.
- **Preferred replacement:** Code-select identifiers, parameterize values, enforce mandatory scope, share predicates, cap pages, and add a unique order.
- **When maintaining it is appropriate:** Preserve an existing query vocabulary while adding an allow-list compatibility map and regression tests incrementally.

## Partial aggregate write

- **Pattern:** Parent state commits before children or other invariant-bearing local statements.
- **Why it exists:** Repository methods were added one at a time and transaction-looking wrappers do not actually share one connection/transaction.
- **How Codex may encounter it:** Multiple repository calls from a process, nested `Using` calls, or a transaction around only the final statement.
- **Why it should not normally be copied:** Failure leaves a partially valid aggregate.
- **Preferred replacement:** Put the complete local invariant behind one repository operation with one explicit transaction and storage constraints.
- **When maintaining it is appropriate:** Avoid changing transaction boundaries in an unrelated fix; first characterize rollback, locking, and caller assumptions.

## Send-before-durable-intent workflow

- **Pattern:** A non-idempotent external effect occurs before durable operation/step state can support recovery.
- **Why it exists:** Happy-path orchestration predated crash/retry requirements.
- **How Codex may encounter it:** Provider send followed by a final marker, log rows treated as a ledger, or retries around the whole process.
- **Why it should not normally be copied:** Crashes create ambiguous duplicates or loss.
- **Preferred replacement:** Apply the reliability design gate and use only an explicitly approved best-effort policy or repository-specific durable protocol.
- **When maintaining it is appropriate:** Preserve current semantics while documenting failure windows or adding characterization tests if protocol design is not authorized.

## Global TLS validation bypass

- **Pattern:** Process-wide certificate validation is disabled to make an integration connect.
- **Why it exists:** Deployment trust/certificate configuration was bypassed during an incident or early integration.
- **How Codex may encounter it:** Global callbacks or handlers that accept every certificate.
- **Why it should not normally be copied:** It removes server identity verification for unrelated traffic.
- **Preferred replacement:** Repair environment trust, use scoped secure client configuration, validate status/failure contracts, and remove the bypass.
- **When maintaining it is appropriate:** Never add or broaden the bypass; removal may need coordinated certificate deployment outside a narrow code task.

## Brittle positional file mapping

- **Pattern:** Import logic assumes fixed unnamed columns and mutates data before the whole file is understood.
- **Why it exists:** A single operational template became an implicit contract.
- **How Codex may encounter it:** Numeric column access, weak row diagnostics, immediate writes, or no template version.
- **Why it should not normally be copied:** Small template changes silently corrupt mappings or create partial imports.
- **Preferred replacement:** Version the schema, validate headers/types, produce row/column diagnostics and preview, then apply an explicit atomic/partial policy.
- **When maintaining it is appropriate:** Preserve the accepted historical template while adding detection and diagnostics before changing mappings.

## Placeholder integration coverage

- **Pattern:** Commented tests, unconditional assertions, or setup-only fixtures are treated as passing integration coverage.
- **Why it exists:** External environments were unavailable or tests became unstable and were hollowed out.
- **How Codex may encounter it:** Tests with no behavioral assertion, disabled bodies, or success that never reaches a boundary.
- **Why it should not normally be copied:** It creates false confidence and allows provider/SQL/host regressions.
- **Preferred replacement:** Add deterministic behavior assertions with isolated resources; keep live provider smoke tests explicit and opt-in.
- **When maintaining it is appropriate:** Keep historical placeholders only as clearly skipped work items, never as proof of completion.

## Legacy-major Signals syntax

- **Pattern:** Older process containers or attributes are used by a 1.x-3.x application.
- **Why it exists:** The module targets a framework major with a different public surface.
- **How Codex may encounter it:** Older API/auth attributes, container forms, or package cohorts that differ between hosts/tests.
- **Why it should not normally be copied:** The syntax may be unsupported or semantically different in current 4.x work.
- **Preferred replacement:** Apply the version compatibility gate and use the exact target package surface; upgrade only when explicitly in scope.
- **When maintaining it is appropriate:** Package-compatible syntax is appropriate inside that older-major module when an upgrade is out of scope and tests prove the touched boundary.

## Generic process identity

- **Pattern:** Types such as `List`, `Details`, `Add`, `Edit`, or `Sync` depend on namespace context for meaning.
- **Why it exists:** Early conventions optimized for short route/type names.
- **How Codex may encounter it:** Repeated generic names, collisions in scan sets, or identifiers coupled to routes/messages/permissions.
- **Why it should not normally be copied:** It obscures intent and increases discovery and compatibility collision risk.
- **Preferred replacement:** Use descriptive action-subject names for new work and keep external identities explicitly stable.
- **When maintaining it is appropriate:** Retain an existing name when it is a compatibility contract; migrate through an alias/versioned boundary.

## Worker as duplicate host/business layer

- **Pattern:** A Worker copies the Web provider graph, owns business rules, and has empty shutdown behavior.
- **Why it exists:** Worker bootstrapping was cloned from the Web host to get scheduled/distributed execution running quickly.
- **How Codex may encounter it:** Broad DLL scans, Web-only aspects in Worker, duplicate logic, and no intake/drain/close sequence.
- **Why it should not normally be copied:** It increases startup drift, accidental discovery, and unsafe termination.
- **Preferred replacement:** Select host-required aspects, compose Core, use explicit roots/reference hygiene, and implement bounded graceful shutdown.
- **When maintaining it is appropriate:** Preserve the deployed graph during a scoped behavior fix, but do not add more duplicate policy or claim graceful guarantees without tests.

Use the [anti-pattern catalogue](../agent/anti-patterns.md) for review checks and [canonical examples](canonical-examples.md) for replacement shapes.
