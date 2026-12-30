# Frontend review output

Follow the requested review format and repository severity scale. Otherwise lead with the most consequential supported issue. Keep a small review brief. Do not require empty sections.

## Severity

| Level | Impact |
|---|---|
| P1 | Reachable loss of important data, unauthorized disclosure or a critical workflow blocked without a practical workaround |
| P2 | Material incorrect behavior, inaccessible interaction, compatibility break or measured slowdown in a supported flow |
| P3 | Limited but actionable defect with a specific affected consumer and consequence |

Rank by reach, impact and recovery cost. A rare interaction can still cause severe harm. Insufficient evidence belongs in a question or coverage gap. Do not use a low severity to disguise uncertainty.

## Finding

Use one compact entry per root cause. Include these facts in prose where possible.

1. **Severity, category and title.** Describe what fails for whom.
2. **Location.** Anchor to the changed file and line or symbol. Include the other side of a contract when material.
3. **Trigger and evidence.** Give the shortest reachable sequence, expected outcome and observed or source-derived behavior. Identify the changed decision responsible. Distinguish reproduction from a static trace.
4. **Impact and correction.** Explain the user or consumer cost and the smallest correction that restores the contract.
5. **Regression check.** State an observable assertion that fails before the correction and passes afterward.

### Example

**P2 · State · Late failure hides the current results** — `search.ts`, `loadResults`

The changed rejection handler sets the shared error even after a newer request succeeds. If A fails after B finishes, the error panel hides B's valid results. The success branch already checks the request ID. Apply the same check on rejection. Resolve B, reject A and assert B stays visible without an error. This conclusion comes from the handler and rendering branch. The interaction was not executed.

## Close the review

State the scope and checks actually performed. Report missing evidence and unresolved decisions separately with the smallest next check. If no supported defects remain, say “No actionable findings in the reviewed scope” and identify material untested behavior. Do not imply approval of unreviewed functionality.
