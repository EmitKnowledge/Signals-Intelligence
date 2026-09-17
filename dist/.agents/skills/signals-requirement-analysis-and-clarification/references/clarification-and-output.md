# Clarification and output contract

## Contents

- [First analysis response](#first-analysis-response)
- [Question construction](#question-construction)
- [Assumptions](#assumptions)
- [Contradictions](#contradictions)
- [Readiness after every round](#readiness-after-every-round)
- [Final clarified requirement](#final-clarified-requirement)

## First analysis response

Before asking questions, produce a concise analysis with this structure. Omit a section only when genuinely irrelevant, and say when investigation could not establish an answer.

```text
# Requirement Analysis

## 1. Requirement summary
## 2. Capability breakdown
## 3. Existing implementation
## 4. Current execution flow
## 5. Relevant constraints
## 6. Similar implementations
## 7. Potential impact
## 8. Identified ambiguities
## 9. Contradictions
## 10. Assumptions
## 11. Questions
## 12. Readiness
```

Include the capability/status matrix in “Existing implementation.” Put evidence immediately next to the claim it supports.

## Question construction

Use 5–15 high-value questions per round as a guideline, not a quota. Do not generate questions from every possible category.

Each question should contain:

1. a short decision title and `BLOCKING`, `IMPORTANT`, or `OPTIONAL` priority;
2. the observed context and why the decision matters;
3. evidence when the context comes from the repository;
4. clear alternatives when genuine options exist;
5. one direct question.

Example:

```text
Q1 — Ownership [BLOCKING]

The entity records `CreatedByUserId`, but current access appears organization-based.

Evidence:
- `Campaign.cs:45-51`
- `CampaignAuthorizationProcess.cs:28-64`

Should saved builds be private to the creator, shared with the organization,
controlled by existing Campaign permissions, or use another rule?
```

Never ask vague prompts such as “Authorization?”, “Validation?”, or “Errors?”. Do not ask questions already answered by the requirement, acceptance criteria, code, tests, documentation, project instructions, Project Intelligence, or earlier clarification. Maintain the decision ledger across rounds.

Question categories to consider include business behavior and processes, actors, constraints, authentication, authorization, ownership, input/domain validation, state transitions, persistence, lifecycle, copying, integrations, APIs, UI/bot behavior, concurrency, idempotency, failure and error handling, audit, security, privacy, performance, scalability, compatibility, migration, observability, notifications, distributed/recurring work, configuration, feature flags, testing, and deployment.

## Assumptions

Use an assumption only for a non-critical detail that can safely follow a demonstrated convention:

```text
Assumption A1:
New endpoints use the existing API versioning mechanism.

Basis:
All endpoints in this bounded context use it.

Evidence:
- `...`
```

Let the user reject it. Never use assumptions to decide critical business behavior, authorization, ownership, irreversible lifecycle changes, or externally visible compatibility.

## Contradictions

Do not silently choose between conflicting sources:

```text
CONTRADICTION C1

Requirement:
Users can edit completed builds.

Existing rule:
Completed campaigns are immutable.

Evidence:
- `...`

Clarification required:
Should the requirement change immutability, or should editing happen only through copying?
```

## Readiness after every round

Use exactly one non-numeric status:

- `NOT READY`: essential investigation or multiple fundamental decisions remain.
- `PARTIALLY READY`: the main behavior is understood, but one or more blocking decisions remain.
- `READY FOR IMPLEMENTATION PLANNING`: no blocking ambiguity remains and major behavior, access, lifecycle, data, failures, constraints, and compatibility are sufficiently defined.

Explain the basis and enumerate remaining blocking decisions. Optional decisions may follow evidenced conventions.

## Final clarified requirement

When ready, stop clarification and output:

```text
Status: READY FOR IMPLEMENTATION PLANNING

# Clarified Requirement

## Objective
## Actors
## Preconditions
## Functional requirements
FR-01 ...

## Authorization rules
AUTH-01 ...

## Validation rules
VAL-01 ...

## Business rules
BR-01 ...

## Process
## State transitions
## Data requirements
## Failure behavior
## Integration behavior

## Technical constraints
TC-01 ...

## Backward compatibility requirements

## Confirmed decisions
D-01 ...

## Accepted assumptions
A-01 ...

## Repository evidence
- `...`
```

Include only confirmed decisions and assumptions the user explicitly accepted or did not reject after they were clearly presented. Make the result directly consumable by [`signals-solution-design`](../../signals-solution-design/SKILL.md). Do not append an implementation plan or start coding.
