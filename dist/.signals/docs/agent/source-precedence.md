# Source precedence

Use the narrowest authoritative source for the question being answered. A repeated production shape is evidence, not permission to copy it.

## Two kinds of authority

- **Runtime truth:** Verified behavior of the exact Signals version used by the target application determines which APIs exist and what code can execute. No product or architecture decision can override that fact.
- **Normative intent:** Explicit human decisions and applicable repository instructions determine desired behavior, compatibility scope, risk policy, and architecture within what the target runtime supports.
- **Reviewed guidance:** The sources below apply only after selecting the target version and question type.

If a required product decision is absent—retention, 403 versus 404, delivery guarantee, system of record, partial-success policy, transaction boundary, or compatibility timing—do not invent it. Make the unresolved decision visible and implement only what is safe without it.

## Precedence for implementation decisions

Use this order:

1. Current Signals framework behavior represented by this knowledge version, checked against the exact installed package cohort.
2. Packaged Signals framework documentation in [`.signals/docs/framework/`](../framework/overview.md).
3. Packaged Signals Boilerplate architecture in [`.signals/docs/architecture/`](../architecture/canonical-solution-structure.md).
4. Approved `CANONICAL` patterns in [`patterns/index.md`](../patterns/index.md).
5. Current-project conventions, after checking them against the higher authorities and preserving compatibility.
6. `ACCEPTABLE` historical patterns, for maintenance or migration context only.
7. [`LEGACY` patterns](../references/legacy-patterns.md), only to recognize or migrate existing behavior.

Apply the [Signals version compatibility gate](../architecture/signals-version-compatibility.md) first. For 4.x edge behavior such as GET/POST execution, binding-attribute placement, static state, caching, message acknowledgement, or provider limits, verified exact-version source/tests outrank prose. Do not project those internals onto a 1.x-3.x application. For an older-major module, use package-compatible syntax only through the version gate, never because another application happens to use it.

Current-project code remains the primary source for reuse, callers, compatibility contracts, business invariants, and operational topology. Repeated usage does not promote a shape above the packaged canonical architecture.

The architecture rule is ownership and dependency direction, not numeric folders. Do not create empty layers or perform cosmetic mass moves merely to resemble the layout.

## Frontend evidence

Use the [frontend workflow](../frontend/workflow.md) to identify the owner of the specific interaction. Verify framework behavior against the installed version and active configuration. Route registration, build inputs and the running host determine which implementation serves a URL. A dependency in a manifest alone cannot establish that.

Treat project notes as leads when they conflict with current code. Preserve explicit human decisions and report any difference between intended and observed behavior. A starter layout or example supplies a possible implementation only where its assumptions hold.

## Conflict handling

- Runtime fact conflicts with guidance: obey verified runtime behavior and document the constraint.
- Product intent requests an API/behavior the installed runtime does not support: surface the conflict and obtain an upgrade or alternative-design decision; do not pretend the runtime supports it.
- Boilerplate conflicts with architecture: follow the architecture's stated refinement; preserve Boilerplate behavior only when compatibility requires it.
- Production conflicts with canonical guidance: retain existing behavior only as a scoped maintenance decision; do not copy it to new work.
- Two production examples differ: classify the business invariant, trust boundary, failure policy, and deployment topology; choose no approach by frequency alone.
- An external source link is unavailable: continue with the packaged knowledge and the current project; normal operation must not depend on external repositories.

## Evidence labels

- **Canonical:** preferred for new implementation.
- **Acceptable:** may remain in existing code; use the stronger target documented in the pattern for new work.
- **Legacy:** understand for compatibility or migration; never copy as current-version new-work precedent. Package-compatible legacy-major syntax is allowed only under the version gate.
- **Unresolved:** requires an explicit product, deployment, legal, security, or operational decision.
