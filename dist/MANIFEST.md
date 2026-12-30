# Distribution manifest

| Component | Purpose |
|---|---|
| `AGENTS.md` | Primary Codex instruction entry point for a Signals application. |
| `README.md` | Developer installation and usage guide. |
| `PROMPT-EXAMPLES.md` | Practical task, bug, ticket, review, and testing prompts. |
| `VERSION` | Semantic version of this knowledge package. |
| `MANIFEST.md` | Package contents and purpose. |
| `.agents/skills/` | Reusable procedural workflows for requirement analysis and clarification, read-only onboarding, evidence-backed solution design, Boilerplate-based project bootstrap, implementation, process families, validation, authorization, data access, external integrations, testing, and review. |
| `.signals/docs/framework/` | Self-contained Signals framework behavior needed for normal application development. |
| `.signals/docs/frontend/` | [Frontend workflow](.signals/docs/frontend/workflow.md) and [guardrails](.signals/docs/frontend/guardrails.md) for [UI design](.agents/skills/signals-frontend-ui-design/SKILL.md), [technical design](.agents/skills/signals-frontend-solution-design/SKILL.md), [code review](.agents/skills/signals-frontend-code-review/SKILL.md), [API consumption](.agents/skills/signals-frontend-api-consumption/SKILL.md) and [verification](.agents/skills/signals-frontend-verification/SKILL.md). |
| `.signals/docs/architecture/` | Canonical solution structure, dependency, placement, startup, compatibility, reliability, naming, and testing rules. |
| `.signals/docs/agent/` | Decision tree, implementation workflow, search-before-create policy, anti-patterns, precedence, and definition of done. |
| `.signals/docs/patterns/` | Approved canonical and acceptable implementation pattern cards. |
| `.signals/docs/references/` | Self-contained canonical-example index and conceptual legacy-pattern guide. |
| `.signals/examples/` | Small curated code examples with no dependency on another application. |
| `.signals/templates/` | Templates for project-level and nested Codex instructions. |
| `.signals/metadata/` | Knowledge version and authoritative source provenance. |

Full project onboarding creates `.signals/project/` at runtime and coordinates the applicable specialists. [Backend onboarding](.agents/skills/signals-backend-onboarding/SKILL.md) and [frontend onboarding](.agents/skills/signals-frontend-onboarding/SKILL.md) can also inspect without writes or refresh only their respective subdirectories. The distribution does not contain pre-generated application facts.

Internal analysis, production snapshots, evaluation material, upstream repositories, and build utilities are intentionally excluded.
