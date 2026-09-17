# Repository investigation and evidence

Use this procedure before asking clarification questions.

## Contents

- [Investigation sequence](#investigation-sequence)
- [Search coverage](#search-coverage)
- [Evidence standard](#evidence-standard)
- [Capability matrix](#capability-matrix)
- [Current execution flow](#current-execution-flow)
- [Similar implementation analysis](#similar-implementation-analysis)

## Investigation sequence

1. Discover repository structure, languages, frameworks, solutions, projects, and host boundaries.
2. Read repository-specific instructions and architecture documentation.
3. Search exact requirement terminology.
4. Search synonyms, domain concepts, related nouns and verbs, and comparable workflows.
5. Trace relevant symbols in both directions: callers, dependencies, consumers, registrations, and tests.
6. Reconstruct each capability's complete execution path.
7. Search for similar implementations in other domains or modules.
8. Inspect tests for undocumented rules and counterexamples.
9. Check migrations, configuration, feature flags, contracts, host discovery, and documentation.
10. Repeat searches before concluding that an implementation does not exist.

Use `rg` or an equivalent fast repository search first. Prefer targeted reads after locating candidate files; do not dump the entire repository into context.

## Search coverage

Search as applicable for:

- domain entities, models, aggregates, value objects, statuses, and invariants;
- transport DTOs, commands, queries, Signals processes, lifecycle stages, results, and services;
- APIs, controllers, endpoints, schemas, SDKs, routes, and serialized contracts;
- repositories, persistence mappings, migrations, indexes, constraints, and transactions;
- authentication, identities, sessions, tokens, claims, tenants, and organizations;
- authorization policies, roles, permissions, ownership, participation, and resource-level checks;
- validators and input, domain, business-rule, and database validation;
- UI components, bot dialogs, forms, state management, resources, and client validation;
- integrations, mappings, retries, caches, events, channels, queues, recurring work, and distributed work;
- host scan sets, startup, feature flags, configuration, deployment, observability, and alerts;
- unit, integration, acceptance, end-to-end, architecture, and contract tests;
- documentation, ADRs, Project Intelligence, examples, and structurally similar functionality.

## Evidence standard

Attach evidence to every significant repository-derived conclusion about behavior, architecture, security, validation, persistence, processes, integrations, constraints, similar implementations, tests, or assumptions.

Prefer repository-relative line references:

```text
Evidence:
- `src/path/File.cs:45-71`
- `tests/path/FileTests.cs:112-146`
```

If stable line numbers are unavailable, cite the narrowest symbol:

```text
Evidence:
- `CampaignProcess.cs` -> `Handle`
- `Campaign.cs` -> `CampaignStatus`
```

Label conclusions supported only indirectly as inferences. Never claim that something exists without evidence. Use `DOES NOT EXIST` only after searching alternative terms, related modules, contracts, tests, documentation, Project Intelligence, and references; otherwise use `UNCLEAR`.

## Capability matrix

Report one row per decomposed capability:

```text
| Capability | Status | Existing implementation | Evidence |
|---|---|---|---|
| Create campaign | EXISTS | Existing create process | `...` |
| Save draft | PARTIALLY EXISTS | Draft status exists; no API found | `...` |
| Resume draft | DOES NOT EXIST | No implementation after expanded search | `...` |
| Copy campaign | UNCLEAR | Clone helper found; production use unclear | `...` |
```

## Current execution flow

Use the architecture actually present. In a Signals application, trace the process graph rather than translating it into another mediator model. A flow might look like:

```text
entry point
  -> API / UI / bot / scheduler / message trigger
  -> Signals process and lifecycle stages
  -> child processes and typed results
  -> entity and business rules
  -> Core contract
  -> repository / integration adapter
  -> transaction, event, or external effect
  -> response or background outcome
```

Identify, with evidence:

- entry point and caller type;
- identity and authentication mechanism;
- authorization boundary and ownership rule;
- validation boundary;
- business logic, process composition, and state transitions;
- transaction and persistence boundaries;
- external calls, events, channels, recurring work, and distributed work;
- host registration and configuration;
- failure and response paths.

## Similar implementation analysis

Search beyond matching names. For “save campaign draft,” also inspect incomplete forms, resumable workflows, saved sessions, order drafts, templates, or work in progress.

Report:

```text
Similar implementation found:
<Feature> uses <relevant patterns>.

Evidence:
- `...`

Potential applicability:
<What may transfer and what still needs confirmation.>
```

Prefer current-version canonical Signals patterns and compatible established application behavior. Do not convert either into new business requirements.
