---
name: signals-requirement-analysis-and-clarification
description: Analyze and clarify software requirements before implementation by investigating the repository, reconstructing existing behavior, identifying architectural and business constraints, decomposing capabilities, surfacing evidence-backed risks and contradictions, and asking prioritized questions until the requirement is ready for implementation planning. Use for user stories, bugs, tasks, investigations, feature descriptions, change requests, acceptance criteria, or loosely written requirements when Codex must establish what should change before using signals-solution-design or another implementation-planning workflow.
---

# Signals requirement analysis and clarification

Establish **what must be implemented and under which constraints**. Do not design the solution or modify repository files.

Follow this lifecycle:

`Requirement -> Repository investigation -> Existing behavior -> Constraints -> Unknowns -> Questions -> Clarified requirement`

## Keep the analysis read-only

- Do not implement, edit files, generate migrations, run formatting or generation commands, create a technical plan, or introduce abstractions.
- Investigate before asking questions. Never ask the user for facts the repository can reasonably establish.
- Do not let repository conventions decide business behavior that requires confirmation.
- Treat authentication and authorization separately.
- Never invent business rules, silently resolve contradictions, or present an inference as confirmed.
- Accept structured tickets and informal prose without asking the user to reformat the input.
- Continue clarification across turns until no blocking question remains. Preserve prior answers and do not repeat resolved questions.
- When ready, identify the appropriate design handoff below. Clarification alone ends with the agreed behavior. Continue into design only when the user requests that stage.

## Parse and decompose the requirement

Extract the stated objective, actors, behaviors, acceptance criteria, constraints, and exclusions. Break multi-behavior requirements into independently understandable capabilities. Preserve ambiguity instead of prematurely interpreting it.

Examples of separate capabilities include persisting an incomplete object, listing owned drafts, resuming one, duplicating an existing object, changing copied values, and deciding which related resources are reused.

Maintain an internal decision ledger with four states:

- `CONFIRMED`: explicitly stated by the user or requirement.
- `DERIVED FROM CODE`: established from repository evidence.
- `ASSUMED`: safe, non-critical convention the user may reject.
- `OPEN`: unresolved decision or ambiguity.

## Establish the repository and Signals evidence boundary

1. Locate the application and repository roots from actual solution, project, source, test, deployment, Git, and instruction boundaries.
2. Read every applicable `AGENTS.md`, instruction file, architecture rule, ADR, coding standard, and project-specific knowledge file.
3. For a Signals application, identify the installed knowledge cohort and target Signals version. Apply the [version compatibility gate](../../../.signals/docs/architecture/signals-version-compatibility.md) and [source precedence](../../../.signals/docs/agent/source-precedence.md).
4. Read existing **.signals/project/** intelligence and human overrides when present, but verify material task-specific claims against the current repository. Report stale or conflicting intelligence.
5. If the repository or relevant source is unavailable, explain that evidence-based analysis cannot begin. Do not replace repository evidence with plausible assumptions.

## Investigate before asking

Use requirement terms as initial search terms, expand to domain synonyms and structurally similar features, and follow references through entry points, Signals processes, domain logic, contracts, persistence, integrations, hosts, tests, and response paths. Search before creating concepts and do not infer absence from a superficial search.

Read [repository investigation and evidence](references/repository-investigation.md) for the required search procedure, evidence standard, status matrix, and execution-flow reconstruction. Consult the package [search-before-create procedure](../../../.signals/docs/agent/search-before-create.md) when the feature graph is unclear.

Read [domain and risk checks](references/domain-risk-checks.md) for the analysis dimensions that apply conditionally, including authorization, lifecycle, copying, persistence, integrations, concurrency, privacy, compatibility, and failure modes.

## Analyze existing behavior and constraints

For every capability, assign exactly one status:

- `EXISTS`
- `PARTIALLY EXISTS`
- `DOES NOT EXIST`
- `UNCLEAR`

Distinguish findings as `Explicit requirement`, `Existing business rule`, `Inferred behavior`, or `Open question`.

Classify technical constraints as `HARD CONSTRAINT`, `EXISTING CONVENTION`, `LIKELY CONSTRAINT`, or `UNKNOWN`.

Reconstruct the current execution flow using the repository's actual architecture. Identify the entry point, authentication and authorization boundaries, validation, business logic, state transitions, persistence, integrations, events/messages, hosts, and response path. Do not impose a conventional layered architecture where none exists.

Inspect tests and documentation because they may encode rules absent from production code. Report conflicts among the ticket, acceptance criteria, implementation, tests, documentation, Project Intelligence, and user answers as explicit contradictions.

## Assess impact without planning implementation

Group relevant areas as `DIRECTLY AFFECTED`, `POTENTIALLY AFFECTED`, or `UNLIKELY TO CHANGE`.

Treat this as behavioral and dependency impact analysis, not a list of implementation tasks. Include evidence for classifications derived from the repository.

## Form targeted questions

Convert only material unresolved items into questions. Prefer about 5–15 high-value questions per round. Ask another round only if answers expose meaningful new ambiguity.

Prioritize each question:

- `BLOCKING`: no safe design or implementation is possible without the answer.
- `IMPORTANT`: a default is possible, but the decision materially affects architecture or behavior.
- `OPTIONAL`: evidenced project conventions can safely apply if the user has no preference.

Every question must explain why it arises, cite evidence where repository behavior is relevant, and offer concrete alternatives when they are genuinely clear. Do not force multiple choice when explanation is needed. Avoid generic prompts such as “Authorization?” or “Error handling?”.

State safe, non-critical assumptions instead of asking about every detail. Give each assumption a basis and evidence, and make it easy to reject. Never use assumptions for critical business behavior.

Read [clarification and output](references/clarification-and-output.md) before producing the analysis, questions, readiness assessment, or final clarified requirement.

## Evaluate readiness after every round

Assign one status without numeric scoring:

- `NOT READY`
- `PARTIALLY READY`
- `READY FOR IMPLEMENTATION PLANNING`

Explain the status and list remaining blocking decisions. Continue until the following are understood or deliberately ruled irrelevant:

- business behavior and actors;
- ownership and authorization;
- important validation rules;
- states and transitions;
- persistence and data lifecycle;
- significant failure behavior;
- major technical constraints and compatibility effects;
- contradictions.

When no blocking questions remain, return `READY FOR IMPLEMENTATION PLANNING` and a concise `Clarified Requirement`. Preserve ticket details, original requirement IDs, approved decisions, exclusions and evidence. Keep assumptions separate. Do not implement or produce a plan during clarification.

## Select the design handoff

| Requested next stage | Destination |
|---|---|
| Interaction or appearance only | [Frontend UI design](../signals-frontend-ui-design/SKILL.md) for the affected controls and states. |
| Focused frontend technical plan | [Frontend solution design](../signals-frontend-solution-design/SKILL.md) with the agreed criteria and relevant frontend source. No formal ticket format is needed. Identify unavailable server evidence separately. |
| Backend or formal Signals design | [Signals solution design](../signals-solution-design/SKILL.md) with its required ticket details and numbered business requirements. |
| Combined frontend and server plan | Signals solution design owns one document. Frontend solution design contributes under the same identifiers. Apply the formal input check once. |

Reuse material already supplied across turns. Request only genuinely missing inputs for the selected stage. A client calling an unchanged public operation does not by itself require a combined design.
