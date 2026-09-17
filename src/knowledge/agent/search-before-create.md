# Search before create

The packaged knowledge guides architecture; the current application guides reuse. Never infer that a capability is absent from one folder, type name, or naming convention.

## Search scope

For every task, search the current project for:

- the same domain and entity;
- the same business operation and synonyms;
- the same or analogous Signals process;
- callers and `Continue`/`ContinueWith` chains;
- public routes, DTOs, message names, and serialized contracts;
- repository methods, specifications, validation, and storage constraints;
- authentication, roles, actor/tenant derivation, ownership, and participation checks;
- ports, `[Import]` dependencies, `[Export]` adapters, and provider clients;
- host scan roots, project references, configuration keys, and lifecycle code;
- tests, fixtures, fakes, regression cases, and architecture rules.

Use `rg --files` to understand the solution shape, then `rg` for exact names, business verbs, result/error codes, routes, fields, and related concepts. Search adjacent features when the target area has no clear precedent.

## Trace before editing

Trace the complete path that can be affected:

```text
entry trigger
→ Web/Worker adapter
→ Core process and child processes
→ contracts
→ repositories/integrations
→ distributed or recurring continuation
→ executable discovery/bootstrap
→ tests
```

Find every caller before changing a process contract or compatibility identity. Establish the exact Signals package cohort for each affected executable and test project.

## Reuse decision

Prefer, in order:

1. reuse an existing process that already owns the use case;
2. compose an existing focused child operation;
3. extend an existing process when its contract and cohesion remain intact;
4. add a distinct process or abstraction only when no existing owner fits.

Record what was reused. If a new abstraction is necessary, record why the existing processes, contracts, or helpers were not suitable.

## Evidence rule

Current-project frequency is not architecture approval. Check any found shape against the [source precedence](source-precedence.md), [decision tree](decision-tree.md), and [anti-pattern catalogue](anti-patterns.md) before using it as precedent.
