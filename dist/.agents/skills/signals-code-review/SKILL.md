---
name: signals-code-review
description: Review Signals application changes for correctness, architecture, security, fault handling, data access, distributed or recurring reliability, startup, compatibility, and tests. Use for code, design, or pull-request reviews, architecture conformance checks, regression audits, or approved-pattern and anti-pattern analysis; do not modify code unless explicitly asked.
---

# Signals code review

## Purpose

Produce an evidence-backed, risk-ranked review against current Signals behavior and the approved architecture without imposing unrelated generic .NET patterns.

Review only unless the user also requests implementation.

For a full-stack diff, use [frontend code review](../signals-frontend-code-review/SKILL.md) for the affected interaction and trace shared contract issues across both sides. Return one finding per root cause with evidence and user impact. For a frontend-only diff use the frontend specialist directly. Keep a server-only review within its requested scope. Review does not authorize fixes.

## Gather inputs

- Identify the review scope or diff, target feature, application, and Signals version.
- Identify the intended behavior, affected hosts, and known compatibility or operational constraints.
- Collect available test and build evidence.

## Consult documentation

Read [`source-precedence.md`](../../../.signals/docs/agent/source-precedence.md), [`anti-patterns.md`](../../../.signals/docs/agent/anti-patterns.md), and [`definition-of-done.md`](../../../.signals/docs/agent/definition-of-done.md). Select only matching pattern cards and Signals/architecture pages. Use [`legacy-patterns.md`](../../../.signals/docs/references/legacy-patterns.md) only to identify existing shapes, never as the review target.

## Search

1. Inspect the full diff/scope and find repository instructions.
2. Trace changed entry points through Core, children, ports/adapters, persistence/providers, background work, hosts, and tests.
3. Search all callers and compatibility identifiers before flagging a rename/contract change.
4. Search adjacent approved implementations to distinguish a defect from a deliberate local convention.
5. Verify claims against the target Signals version; do not project 4.x internals onto older packages blindly.

## Review

1. Reconstruct the intended process graph, trust boundary, failure policy, local atomicity boundary, and deployment topology.
2. Check search-before-create/reuse, construct choice, layer ownership, dependencies, naming, DTO boundaries, security, validation, fault propagation, data safety, reliability, startup, compatibility, and tests. For every changed process input, verify an ordered specification chain covers existence, access/ownership, current state, and all complex business preconditions before `Handle`.
3. Prioritize only actionable findings that can cause incorrect behavior, security/reliability loss, compatibility breakage, or material maintainability regression.
4. For each finding, identify the exact location, failure scenario, violated approved rule, and smallest safe correction.
5. Separate required fixes from unresolved product/operational decisions and optional improvements. If no findings exist, say so and note residual testing risks.

## Avoid

- Do not recommend another mediator, validation framework, result family, repository framework, controller-owned workflow, or unnecessary layer when Signals/approved architecture owns the concern.
- Do not treat style preference, production frequency, or a legacy example as canonical evidence.
- Do not claim a child fault throws, composition is atomic, distributed success proves delivery, or default no-overlap spans replicas.
- Do not modify files, send messages, or change external state during review unless explicitly authorized.

## Verify tests

Verify that tests cover every changed risk using the layers in [`testing-architecture.md`](../../../.signals/docs/architecture/testing-architecture.md). When permitted, run focused existing tests/build/static checks; do not add or alter tests in a review-only request. Flag missing route/method, security, fault, mapping, transaction, provider, replay, overlap, startup, architecture, or compatibility coverage.

## Verify completion

- Order findings by severity and tie them to precise code and evidence.
- Confirm the review covers the full feature and host graph and target version, not only isolated files.
- Confirm each recommendation follows an approved Signals pattern and preserves compatibility or identifies migration needs.
- State test gaps and unresolved human decisions explicitly, and propose no unsupported framework substitute.
