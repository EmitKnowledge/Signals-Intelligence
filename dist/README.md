# EMIT Signals Codex Developer Package

## What this is

A Codex knowledge and development-policy package for implementing functionality in projects built with EMIT Signals. It contains runtime guidance, approved architecture and patterns, procedural Skills, curated examples, and completion checks. It does not contain framework source, application source, evaluation data, or internal analysis.

For frontend tasks, use the [frontend workflow](.signals/docs/frontend/workflow.md) to locate the owning code and the [guardrails](.signals/docs/frontend/guardrails.md) to choose verification evidence.

## Installation

Copy the **contents** of `dist/` into the root of the target Signals repository.

```text
MySignalsApplication/
├── AGENTS.md
├── README.md and normal project files
├── .agents/
│   └── skills/
├── .signals/
│   ├── docs/
│   ├── examples/
│   ├── templates/
│   └── metadata/
└── application source...
```

Do not normally copy the `dist` directory itself to `MySignalsApplication/dist`. Instead:

```text
dist/AGENTS.md     → MySignalsApplication/AGENTS.md
dist/.agents/      → MySignalsApplication/.agents/
dist/.signals/     → MySignalsApplication/.signals/
```

If the target already has a root `AGENTS.md` or `README.md`, merge deliberately so project-specific instructions remain and the Signals navigation paths still resolve.

## Normal developer usage

Open the target project root in Codex. Give the task, acceptance criteria and scope. The agent uses `AGENTS.md` to select the requested stage. Start with clarification when decisions remain open. Onboard persistently only when requested.

- **Frontend only.** Use [frontend solution design](.agents/skills/signals-frontend-solution-design/SKILL.md) for focused plans, [frontend implementation](.agents/skills/signals-frontend-implement-feature/SKILL.md) for changes, [frontend verification](.agents/skills/signals-frontend-verification/SKILL.md) for checks and [frontend review](.agents/skills/signals-frontend-code-review/SKILL.md) for findings.
- **Backend only.** Use [solution design](.agents/skills/signals-solution-design/SKILL.md), [feature implementation](.agents/skills/signals-implement-feature/SKILL.md) or a narrower specialist, [testing](.agents/skills/signals-testing/SKILL.md) and [code review](.agents/skills/signals-code-review/SKILL.md) as applicable.
- **Combined.** General skills coordinate the frontend and server contributions to one design, contract, verification plan and review. Keep client and server evidence distinct.

See [PROMPT-EXAMPLES.md](PROMPT-EXAMPLES.md) for practical prompts.

## Clarifying a requirement

Use the [`signals-requirement-analysis-and-clarification`](.agents/skills/signals-requirement-analysis-and-clarification/SKILL.md) Skill when a user story, bug, task, investigation, or informal request is not yet ready for technical design. It inspects the actual application, reconstructs existing behavior, cites material findings, identifies constraints and contradictions, asks only evidence-backed questions that require human judgment, and returns a clarified requirement without implementing or planning the change.

## Consuming an API from the frontend

Use [frontend API consumption](.agents/skills/signals-frontend-api-consumption/SKILL.md) for handwritten and generated clients. Trace the request, session policy and visible result before deciding whether the caller, client or server needs to change.

## Planning frontend changes

Use [frontend solution design](.agents/skills/signals-frontend-solution-design/SKILL.md) to map clarified criteria to existing components, state, client contracts, tasks and verification. For a combined solution, contribute to the parent design under the original requirements.

## Designing frontend interactions

Use [frontend UI design](.agents/skills/signals-frontend-ui-design/SKILL.md) to propose the layout, states and recovery of a screen or control using the established design system. Preserve agreed requirements when contributing to a broader technical design.

## Verifying frontend behavior

Use [frontend verification](.agents/skills/signals-frontend-verification/SKILL.md) for UI checks, regression tests and release evidence. Combine it with [Signals testing](.agents/skills/signals-testing/SKILL.md) when verifying actual server behavior.

## Reviewing frontend changes

Use [frontend code review](.agents/skills/signals-frontend-code-review/SKILL.md) to trace a diff through affected interactions and consumers. For a full-stack review, check both sides of the public contract and return a single set of findings. Review alone makes no edits.

## Designing before implementation

Use the [`signals-solution-design`](.agents/skills/signals-solution-design/SKILL.md) Skill when a ticket and its business requirements are already agreed but the implementation needs an evidence-backed technical design. It inspects the actual application, cites current-state claims, classifies every architectural change, traces each requirement through tests and tasks, and does not implement the feature.

## Onboarding an existing project

Whole-project onboarding selects each applicable specialist automatically. For a targeted request, use [backend onboarding](.agents/skills/signals-backend-onboarding/SKILL.md) or [frontend onboarding](.agents/skills/signals-frontend-onboarding/SKILL.md) directly. Inspection leaves no notes. A standalone refresh checks for file changes outside its own backend or frontend notes directory against an external snapshot.

Use the [`signals-project-onboarding`](.agents/skills/signals-project-onboarding/SKILL.md) Skill after installing the package into an established Signals application. It inspects the application in read-only mode and creates or refreshes evidence-backed Project Intelligence under `.signals/project/`. It preserves human-authored overrides, exposes conflicts and unknowns, verifies that application files were not changed, and leaves certification to a separate review workflow.

## Starting a new project

Use the [`signals-bootstrap-project`](.agents/skills/signals-bootstrap-project/SKILL.md) Skill to create a new solution from the pinned official Signals Boilerplate. The workflow verifies the source revision, safely renames the `App.*` project graph, regenerates solution identifiers, neutralizes sample credentials, preserves this knowledge package, and requires a baseline build plus architecture reconciliation.

## Project-specific instructions

A project may extend the global Signals rules with repository-specific or nested `AGENTS.md` files. Start from [`.signals/templates/PROJECT-AGENTS.template.md`](.signals/templates/PROJECT-AGENTS.template.md). Use [`.signals/templates/NESTED-AGENTS.template.md`](.signals/templates/NESTED-AGENTS.template.md) for a narrower module or legacy area.

Do not duplicate generic Signals framework guidance in project instructions. Document project domains, build/test commands, compatibility contracts, reusable processes, and explicitly approved deviations.

## Package identity

See [VERSION](VERSION), [MANIFEST.md](MANIFEST.md), [source provenance](.signals/metadata/SOURCES.md), and [version metadata](.signals/metadata/VERSION.md).
