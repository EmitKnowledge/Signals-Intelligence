# Frontend intelligence contract

## Evidence

Give each material fact a repository-relative path and symbol or line. Identify the relevant workspace for duplicate filenames. Use these labels where certainty affects a decision.

| Label | Meaning |
|---|---|
| Source verified | Active registration or a call chain establishes the claim. |
| Runtime observed | Existing evidence shows the event in a named environment and revision. State what was exercised. |
| Inferred | Evidence suggests a conclusion. Name the missing check. |
| Unresolved | Sources disagree or the owner cannot be established. State the impact and next discriminating check. |

For example, if a host fallback and a client router both mention the same path, inspect the direct request first. The host may return the shell while the router selects the view. Record both owners. If deployment rules are unavailable, qualify direct refresh behavior even when client navigation is clear.

## Note layout

Use the following structure for the generated overview. The output directory is relative to the installed Signals root. In inspection mode return only the relevant findings in chat.

```text
.signals/project/frontend/
  OVERVIEW.md
  <surface>.md       optional for independently owned surfaces
```

Start the overview with scope and evidence limits. Provide a route index with entry pattern, action or role, serving host, rendering and navigation owners, source pointer and optional relative note link. Keep shared contracts and conflicts in one place. Choose stable surface names from actual application boundaries. A single surface usually needs only the overview.

For each surface include the applicable rows below. Use a short explanation for material unknowns. Leave irrelevant rows out.

| Topic | Evidence to preserve |
|---|---|
| Runtime and delivery | Manifest and resolved versions, entry, base path, production build input, output, host mapping and deployment conditions |
| Representative flow | URL or action → route → layout/view → state → client or local source → outcome. Include deep-link and refresh differences. |
| Shared behavior | Component and style owners, theme/load order, keyboard and focus behavior, validation, locale selection and fallback |
| Data and access | Contract source, generated or manual client, session boundary, server enforcement, response and fault mapping, retry and cancellation behavior |
| Verification | Working directory, commands found in source, representative test locations, evidence already available and checks still pending |
| Conflicts | Intended behavior, observed evidence, impact and decision needed. Preserve human overrides verbatim in their original files. |

## Refresh

1. Compare the previous route index with active registrations, build inputs and shared consumers. Recheck earlier unknowns. Keep unaffected surfaces intact for partial requests.
2. Update only generated facts supported by changed evidence. Mark superseded paths when they still explain compatibility. Never silently delete a human annotation or an unverified surface.
3. Keep ordering and names stable. Avoid run timestamps, machine paths and reformatting. Identical evidence should produce no file changes.
4. Verify relative links and evidence locations. Check new and untracked notes as well as tracked diffs. Keep external snapshots private and remove only your own temporary snapshot when verification and investigation are complete.

## Outcomes

- **Complete** means the requested scope is mapped with evidence. For persistent runs the guard and note diff must also pass. State any pending runtime checks.
- **Review required** means competing owners, stale overrides or missing evidence affect a material conclusion. Describe the smallest decision or check needed.
- **Blocked** means the requested operation could not safely complete, including guard failure. Report any usable partial findings.

These outcomes describe this task only. Do not update the project's onboarding status, review flags or certification.
