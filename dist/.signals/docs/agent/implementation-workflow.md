# Signals implementation workflow

Follow this workflow for feature work, fixes, and refactoring. Stop loading documents once the current decision is supported.

## 1. Frame the change

Record:

- target application and Signals version;
- triggering boundary: HTTP, direct process, message, schedule, migration, or provider;
- affected Web/Worker/Migrator hosts;
- business invariant, actor/tenant source, expected faults, and required versus best-effort effects;
- compatibility surfaces: route/type name, process/channel name, DTO/message schema, configuration/localization keys, database/provider contract;
- required local atomicity, delivery, replay, retry, concurrency, and recovery semantics.

If distributed/recurring/cross-boundary correctness needs a protocol beyond Signals, apply the [reliability design gate](../architecture/reliability-design-gate.md). Stop before infrastructure design when neither explicit best-effort semantics nor a repository-specific approved protocol exists.

## 2. Search before creating

Search the exact feature term, likely synonyms, operation verbs, result/error codes, repository/integration methods, and process types. Then search:

```text
BusinessProcess|ApiProcess|DistributedProcess|RecurringProcess
Continue|ContinueWith|Mediator
Import|Export
SignalsApi|SignalsAuthenticate|SignalsAuthorize
<route>|<configuration key>|<channel/process name>
```

Trace from entry point through Core, contracts, adapters, persistence/provider effects, background work, host bootstrap, and tests. Confirm whether an existing process already owns all or part of the use case.

## 3. Navigate progressively

1. Use [decision-tree.md](decision-tree.md) to select the construct and layer.
2. Read the relevant architecture page—not the whole knowledge base.
3. Open the matching card in [patterns/index.md](../patterns/index.md).
4. Invoke the smallest matching skill; use [`signals-implement-feature`](../../../.agents/skills/signals-implement-feature/SKILL.md) only for cross-layer orchestration.
5. Inspect one matching graph in [canonical-examples.md](../references/canonical-examples.md), including its listed caveats.
6. Use [legacy patterns](../references/legacy-patterns.md) only when maintaining or migrating that shape.

## 4. Design the process graph

- Prefer reuse of an existing use-case process.
- Use a new process when the operation is independently reusable/dispatchable, needs its own lifecycle/security/observability, or represents a distinct business command/query.
- Keep a private pure implementation step as a method or Domain behavior; do not make it a process solely for DI.
- Compose logical children with `Continue`/`ContinueWith` and state the policy for every fault: fail-fast, compensate, or best-effort with explicit outcome recording.
- Put one aggregate's local atomic invariant behind one repository method/transaction. Keep remote and messaging effects outside that transaction; use only the cross-boundary intent/recovery protocol selected by the reliability design gate.

## 5. Implement by owner

- **Web:** route/method, binding, `IDtoData` sanitation, transport validation, public security, trusted actor extraction, DTO mapping, Core continuation, HTTP projection.
- **Core Processes:** request-aware authorization, business validation, command/query/orchestration, typed results, composition/failure policy, distributed/recurring business work.
- **Domain:** pure state and invariant behavior.
- **Core Contracts:** provider-neutral repository/integration capabilities and semantics.
- **Repository adapter:** SQL/mapping, mandatory scope, parameterization, deterministic set operations, constraints, local transactions.
- **Integration adapter:** provider protocol, response validation, safe telemetry, timeouts, operation-specific retry/idempotency behavior.
- **Host:** configuration precedence, aspect/provider selection, explicit scan roots plus verified direct-reference closure, serializer compatibility, startup verification, shutdown.
- **Migrator:** schema evolution only, with the smallest needed bootstrap.

## 6. Verify in layers

Add or update the smallest set of tests that proves every changed boundary. Run focused tests first, then project/build/startup/architecture checks. For SQL, HTTP, messaging, scheduling, caching, or provider behavior, test the real boundary or an appropriate local stub; a process mock alone is insufficient.

Re-read [anti-patterns.md](anti-patterns.md) and [definition-of-done.md](definition-of-done.md) before completion. Report unresolved product/operational decisions separately from implementation defects.
