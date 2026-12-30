# Working-tree evidence and refresh

Apply this procedure in every onboarding mode. Inspection keeps results in memory. A specialist refresh changes only its own notes. Full onboarding records shared conclusions once and links the relevant specialist evidence.

## Establish the baseline

1. Find the Git worktree owning each application, including nested repositories. The common application root may have no Git metadata. From each worktree run `git --no-optional-locks rev-parse --show-toplevel`, `git --no-optional-locks rev-parse --verify HEAD` and `git --no-optional-locks status --porcelain=v1 -uall`. Record the relative repository name and revision, never machine paths. Exclude the installed knowledge package and generated notes from application evidence. Keep them in safety checks.
2. For a material claim based on a changed file, compare the relevant symbol with HEAD, the index and working copy using scoped Git diffs. Distinguish staged and unstaged edits. Inspect relevant untracked files as local evidence. A dirty file can contain unchanged behavior. Attribute changes at the claim level. Do not print secrets, diff dumps or unrelated filenames in notes.
3. Label evidence **committed**, **staged**, **modified**, **untracked**, **mixed** or **unknown**. A missing HEAD, inaccessible history or source archive leaves provenance unknown where it cannot be verified. Continue source inspection. Never stage, reset, stash or fetch. Treat deletions and renames as reasons to retrace callers.
4. Keep deployment evidence separate. A commit, local build or test cannot establish deployment. Identify a release or runtime observation and its environment when available. Otherwise mark deployment unverified. Local changes alone neither block onboarding nor prove production behavior.

## Record and recheck

Keep a compact evidence section in each applicable overview. Group claims with the same sources. Include repository and revision, relative path and symbol, local state, conclusion and open checks. Cross-repository claims need evidence for both sides. Record the last revision actually checked for that claim. Avoid volatile dates and repository-wide churn.

On every refresh compare the prior evidence with current ownership, registrations, versions, relevant callers and tests. Compare the earlier commit to HEAD for relevant tracked paths when history is available. Always reread pending sources and their consumers even when HEAD and status labels are identical. Detect changed local behavior by comparing the actual contract or invariant to the notes. A clean status cannot rule out a new commit. If the old revision is missing, verify from current sources and disclose the missing history.

| Observation | Action |
|---|---|
| Unrelated commit, same evidence | Preserve valid text and ordering. Do not advance every revision mechanically. |
| Claim or owner changed | Recheck dependent conclusions and update affected generated sections with current evidence. Retain human corrections. |
| Evidence missing or contradictory | Label the affected conclusion stale or unresolved. State the missing check. Do not silently reuse it as current. |
| Other side of a shared contract changed | Recheck the relevant counterpart if available. Report the affected operation and discrepancy in the authorized notes and handoff. Leave sibling notes, shared status and certification untouched during a partial run. |
| Full run after a partial refresh | Compare both live sources with both overviews. Resolve or record discrepancies in the project conflict record and roll up material gaps before declaring readiness. |

Before reporting success, recheck source state for concurrent changes. Reinspect changed evidence or mark affected conclusions unverified. A successful file guard verifies scope only. It says nothing about the accuracy of saved claims.
