# Project Intelligence contract

Use this contract for whole-project onboarding or refresh. Paths are relative to the verified Signals runtime root.

## Contents

- [Required tree](#required-tree)
- [File responsibilities](#file-responsibilities)
- [PROJECT.yaml](#projectyaml)
- [Evidence and confidence](#evidence-and-confidence)
- [Overrides](#overrides)
- [Conflicts and precedence](#conflicts-and-precedence)
- [Status and certification](#status-and-certification)

## Required tree

```text
.signals/project/
├── PROJECT.md
├── PROJECT.yaml
├── architecture/
│   ├── OVERVIEW.md
│   ├── STRUCTURE.md
│   ├── DEPENDENCIES.md
│   ├── DATA-FLOW.md
│   └── INTEGRATIONS.md
├── domain/
│   ├── GLOSSARY.md
│   ├── ENTITIES.md
│   ├── WORKFLOWS.md
│   ├── BUSINESS-RULES.md
│   └── INVARIANTS.md
├── engineering/
│   ├── CONVENTIONS.md
│   ├── PATTERNS.md
│   ├── TESTING.md
│   └── TECHNICAL-DEBT.md
├── requirements/
│   ├── FEATURES.md
│   └── REQUIREMENTS-INDEX.md
├── history/
│   ├── DECISIONS.md
│   ├── KNOWN-PROBLEMS.md
│   └── LEGACY-BEHAVIOR.md
├── overrides/
│   ├── PROJECT-RULES.md
│   ├── DOMAIN-CORRECTIONS.md
│   └── ARCHITECTURE-CORRECTIONS.md
├── onboarding/
│   ├── STATUS.md
│   ├── CONFLICTS.md
│   └── CERTIFICATION.md
└── tasks/
```

Do not pre-populate this tree with application facts in the Signals framework package. The onboarding initializer materializes it only inside the installed application.

## Conditional specialist notes

Add `backend/OVERVIEW.md` for verified backend implementations and `frontend/OVERVIEW.md` for verified frontend implementations under the project directory. Include additional host or surface notes only when useful. The initializer creates neither directory. A specialist can create its own notes before full onboarding, so the presence of one folder does not establish project readiness.

During full onboarding the parent owns all writes, links active overviews from the project index and consolidates conflicts, evidence gaps and status. A standalone refresh changes only its own subtree. Report cross-layer discrepancies there and in the handoff. Preserve shared records, sibling knowledge, overrides and certification. Treat prior project status as historical if new evidence contradicts it.

## File responsibilities

### Entry points

- `PROJECT.md`: concise orientation for another agent; summarize and link rather than repeat every detail.
- `PROJECT.yaml`: machine-readable roots, lifecycle state, and policy switches. Keep it minimal and stable.
- `tasks/`: reserved for later task-specific intelligence; onboarding does not create task records without a task.

Use these `PROJECT.md` headings:

```markdown
# <Project Name>

## Purpose
## Technology
## Project Structure
## Architecture
## Domain
## Important Workflows
## Persistence
## Integrations
## Testing
## Project Conventions
## Signals Differences
## Legacy Considerations
## Human Overrides
## Known Conflicts
## Onboarding Status
```

### Architecture

- `OVERVIEW.md`: applications/hosts, responsibilities, major boundaries, architecture style, and deployment shape.
- `STRUCTURE.md`: repository, solution, project/module, and important directory map with evidence-backed responsibilities.
- `DEPENDENCIES.md`: project/package relationships, inward/outward dependency direction, registrations, and notable coupling.
- `DATA-FLOW.md`: major request, message, scheduled, persistence, and integration flows; focus on cross-boundary reasoning.
- `INTEGRATIONS.md`: external systems, direction, trigger, protocol, authentication mechanism, ownership, failure/retry/idempotency behavior, and evidence. Never record credentials.

### Domain

- `GLOSSARY.md`: important business terms and project-specific meanings.
- `ENTITIES.md`: major entities/aggregates, identities, relationships, ownership, and lifecycle.
- `WORKFLOWS.md`: important business processes and state transitions, not method-level call lists.
- `BUSINESS-RULES.md`: evidence-backed rules, permissions, validations, limits, and exceptions.
- `INVARIANTS.md`: conditions that must remain true and the boundaries enforcing them.

### Engineering

- `CONVENTIONS.md`: observed naming, namespaces, layout, async, serialization, mapping, configuration, logging, and error practices.
- `PATTERNS.md`: repeated architectural/process/persistence/integration shapes and where they apply.
- `TESTING.md`: test projects/frameworks, organization, fixtures, mocking, infrastructure, commands found in project documentation or CI, and coverage gaps. Do not run commands that write during onboarding.
- `TECHNICAL-DEBT.md`: observed debt, risky coupling, obsolete components, or incomplete migrations. Separate evidence from recommendations and do not turn onboarding into a remediation plan.

For a material difference, use:

```markdown
## <Area>

### Existing Project Convention
<what the application does>

### Signals Standard
<current packaged guidance>

### Project Rule
<how future ordinary work should preserve or safely extend this project>

### Evidence
- `<path>`

### Confidence
HIGH | MEDIUM | LOW | CONFLICTING
```

### Requirements and history

- `FEATURES.md`: durable capabilities and their current implementation status, not a ticket dump.
- `REQUIREMENTS-INDEX.md`: compact mapping from requirement/story/bug identifiers to durable conclusions and current evidence.
- `DECISIONS.md`: decisions and rationale only when supported; mark superseded decisions.
- `KNOWN-PROBLEMS.md`: recurring or unresolved problems with current impact and evidence.
- `LEGACY-BEHAVIOR.md`: behavior retained for compatibility, including why and where it is enforced.

### Overrides and onboarding

- `overrides/*.md`: human-authored, authoritative corrections and rules. Never automatically edit an existing file.
- `STATUS.md`: completeness, unknowns, conflicts, human review, safety result, and next step.
- `CONFLICTS.md`: material contradictions, including override-versus-inference conflicts.
- `CERTIFICATION.md`: certification record owned by a human or separate certification workflow. Onboarding may create the empty placeholder but must not certify.

## PROJECT.yaml

Interpret `source.root` relative to the Signals runtime root, not relative to `PROJECT.yaml`. Use a stable relative path when possible.

Minimum shape:

```yaml
project:
  name: ""
  description: ""

source:
  root: "."

onboarding:
  status: "in_progress"

intelligence:
  generated: false
  reviewed: false
  certified: false

rules:
  inherit_signals_rules: true
  preserve_existing_architecture: true
  require_evidence: true
  detect_conflicts: true

project_overrides:
  path: "overrides"
```

Infer the name and root only when reliable. Do not invent a business description. Preserve unknown/custom keys during refresh. Change only affected values and never reorder valid configuration gratuitously.

## Evidence and confidence

Follow the [working-tree evidence procedure](evidence-freshness.md). Confidence describes support for a conclusion. Local state describes where the evidence exists. High confidence in an untracked implementation is compatible with unknown deployment status.

Important architectural, domain, workflow, rule, convention, integration, legacy, and historical conclusions require evidence. Prefer paths relative to the application root.

Evidence may include current source, tests, database schema, migrations, configuration schemas, documentation, requirement identifiers, bug identifiers, pull requests, approved decisions, Git history, and human overrides. Never copy a secret merely because it appears in evidence; cite the containing file at the safest useful granularity.

Use exactly these confidence values:

- `HIGH`: multiple strong current sources agree, or one authoritative source directly defines the behavior.
- `MEDIUM`: credible evidence supports the conclusion but coverage or corroboration is incomplete.
- `LOW`: indirect or sparse evidence; preserve as an explicit unknown or hypothesis, not settled truth.
- `CONFLICTING`: credible evidence disagrees.

Use this form for business rules and adapt it for other material conclusions:

```markdown
## <Rule>

### Rule
<description>

### Evidence
- `path/to/File`
- `path/to/Test`
- `BUG-123`
- `US-456`

### Confidence
HIGH

### Notes
<scope, exceptions, uncertainty, or current-versus-historical distinction>
```

Use `Not discovered` or `Not available` with the searches performed when evidence is absent. Do not convert absence into a negative claim.

## Overrides

Apply this rule without exception:

```text
HUMAN OVERRIDE WINS
```

Read all override files before analysis and again before consolidation. Do not rewrite even whitespace in an existing override. Cite the override in generated intelligence, record any contrary current implementation as a conflict, and avoid silently changing the override's meaning.

## Conflicts and precedence

Use this default precedence for operational guidance:

1. Human project overrides
2. Current production implementation
3. Current automated tests
4. Explicit approved architecture decisions
5. Recent accepted requirements
6. Current documentation
7. Historical requirements
8. Historical documentation

Recency alone does not prove correctness. Preserve meaningful contradictions even when precedence supplies a working interpretation.

Use:

```markdown
# Project Intelligence Conflicts

## Conflict: <name>

### Evidence A
<claim and evidence>

### Evidence B
<claim and evidence>

### Impact
<reasoning or implementation risk>

### Status
REQUIRES_HUMAN_REVIEW
```

Allowed conflict statuses are `RESOLVED_BY_OVERRIDE`, `NON_BLOCKING`, `REQUIRES_HUMAN_REVIEW`, and `BLOCKING`.

## Status and certification

Use this `STATUS.md` shape:

```markdown
# Signals Intelligence Project Onboarding

## Status
READY_FOR_CERTIFICATION

## Repository Discovery
COMPLETE

## Architecture Discovery
COMPLETE

## Domain Discovery
COMPLETE

## Engineering Discovery
COMPLETE

## Test Discovery
COMPLETE

## Integration Discovery
COMPLETE

## Historical Knowledge
COMPLETE | PARTIAL | NOT_AVAILABLE

## Project Intelligence
GENERATED

## Human Overrides
APPLIED | NONE

## Application Read-Only Guard
PASS | FAIL | LIMITED

## Critical Unknowns
<None or concise list>

## Critical Conflicts
<None or concise list>

## Human Review Required
<None or concise list>

## Recommended Next Step
Review `onboarding/CONFLICTS.md` and certify the project using a completed historical Bug or User Story.
```

Overall statuses are `IN_PROGRESS`, `BLOCKED`, `REVIEW_REQUIRED`, and `READY_FOR_CERTIFICATION`. `CERTIFIED` is not an onboarding status. On success, keep `intelligence.reviewed` and `intelligence.certified` false.
