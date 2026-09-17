# Domain and risk checks

Consider every category, but investigate and surface only those relevant to the requirement. Ask questions only when repository evidence and requirement text cannot safely resolve a material issue.

## Identity, access, and ownership

Analyze authentication separately from authorization.

For authentication, determine whether access is authenticated or anonymous and how user, service, API-key, OAuth/OIDC, JWT, cookie, Entra ID, tenant, organization, and external identities are represented.

For authorization, inspect roles, claims, policies, permissions, ownership, participation, tenant and organization boundaries, resource-level checks, administrator overrides, and Core authorization processes. Establish who may create, view, edit, delete, resume, copy, approve, cancel, or archive. Do not assume copied resources inherit ownership or permissions.

## Validation and business rules

Separate:

- transport validation and sanitation;
- Core specifications and business preconditions;
- Domain invariants and state-dependent validation;
- persistence constraints.

Find required fields, lengths, ranges, enumerations, cross-field rules, uniqueness, database constraints, and rules that differ by lifecycle state. For partial or copied objects, determine when full validity is required and how historical data behaves if related data later changes.

Record hidden constraints such as active-record limits, date bounds, duplicate prevention, immutability, customer or organization rules, billing effects, approvals, retention, and archival. Do not invent regulatory or compliance requirements.

## Process and state

Determine the starting condition, actors, process family, lifecycle stages, child-result short-circuiting, decisions, states, transitions, completion, cancellation, retries, compensation, side effects, notifications, external calls, recurring triggers, and distributed work. Identify unanswered transitions: whether submitted/completed items may change, whether completed items may be copied, and when an object becomes immutable.

## Data and persistence

Inspect database technology, tables/documents, relationships, ownership fields, timestamps, statuses, deletion, audit, versioning, serialization, indexes, uniqueness, migrations, transactions, and concurrency handling.

Clarify when material whether data is historical, audited, expiring, deletable, attributable to an original, or subject to optimistic concurrency.

## Copy, clone, reuse, template, and resume semantics

Whenever any of these concepts appears, classify every relevant property or child resource as:

- `COPIED`
- `RESET`
- `RECALCULATED`
- `REFERENCED`
- `RECREATED`
- `USER SELECTED`

Use a table:

```text
| Property | Behavior | Basis / unresolved decision |
|---|---|---|
| Name | COPIED | User may edit later |
| ID | RECREATED | New aggregate identity |
| CreatedAt | RESET | New lifecycle |
| Owner | USER SELECTED | Requires confirmation |
| Status | RESET | New item starts as Draft |
| Media | REFERENCED | Existing storage model; confirm lifecycle |
```

Explicitly analyze ownership, permissions, original-object linkage, lifecycle, child objects, uploaded assets, dependent resources, and validity of historical values. Turn unclear material behavior into questions.

## Integrations and distributed behavior

Inspect Core contracts and adapter implementations, protocols, authentication, data mapping, source of truth, timeouts, retries, idempotency, caching, rate limits, acknowledgement, redelivery, compensation, and synchronous/asynchronous boundaries. Determine what happens on unavailability, duplicate delivery, partial completion, interruption, or dependency deletion. Do not assume Signals provides transactions, retries, idempotency, leases, or compensation implicitly.

## Concurrency and idempotency

When multiple requests, users, workers, or browser sessions may touch the same state, inspect duplicate submission, concurrent edits, optimistic concurrency, locks, idempotency keys, message deduplication, leases, overlap control, and transaction boundaries. Surface material unresolved behavior rather than speculative edge cases.

## Security and privacy

Check for personal, sensitive, financial, medical, credential, token, or secret data; access, audit, and retention concerns; and leakage across users, tenants, or organizations. Identify relevant risks and ask for confirmation when needed. Do not manufacture compliance obligations.

## Backward compatibility and migrations

Assess effects on public routes, process and channel names, message shapes, configuration keys, localization keys, API and SDK consumers, stored and historical data, workflows, Workers, events/messages, integrations, UI/bot/mobile clients, serialized contracts, migrations, and feature flags. Distinguish direct changes from possible downstream effects.

## Technical constraints

Inspect layer and dependency boundaries, supported runtimes and Signals cohort, framework limitations, database restrictions, deployment topology, distributed-system and messaging boundaries, transactions, existing abstractions, public contracts, clients, host scanning, and feature-flag mechanisms.

Classify each as `HARD CONSTRAINT`, `EXISTING CONVENTION`, `LIKELY CONSTRAINT`, or `UNKNOWN`, with evidence.

## Failure prompts

For each important operation ask internally:

- What if it fails or is interrupted halfway?
- What if it happens twice?
- What if a required child result faults?
- What if the dependency or referenced data no longer exists?
- What if the data changes between read and write?
- What if access is revoked?

Surface only answers and questions that materially change business behavior or solution design.

## Impact categories

Classify affected processes, contracts, adapters, hosts, data, workflows, tests, and operations as `DIRECTLY AFFECTED`, `POTENTIALLY AFFECTED`, or `UNLIKELY TO CHANGE`. Cite repository evidence; do not turn this into an implementation plan.
