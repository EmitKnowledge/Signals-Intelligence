# Release compatibility and rollback

Use this check when a change can affect independently delivered clients and services, including an older tab calling an updated host. Skip it for isolated presentation changes with no version dependency.

## Establish which versions can meet

Identify the deployed and candidate frontend artifacts and server revisions. Trace the operation through the actual client, gateway and host. Check rollout topology, cached bundles, open sessions, service workers, feature flags and any existing compatibility window. Distinguish deployed evidence from the current checkout. Name unknown versions explicitly.

For each reachable pairing, record the expected behavior, observation, evidence source and status. Use the same actor, resource and inputs. Compare serialized fields, defaults, authorization, response and fault mapping, visible recovery and any durable effects. Include a negative path. A fixture can demonstrate client handling but cannot prove host acceptance.

| Frontend | Server | Decision to verify |
|---|---|---|
| Existing | Existing | Establish the baseline and identify pre-existing failures. |
| Existing | Candidate | Can older sessions continue using the operation during a server-first rollout or frontend rollback? |
| Candidate | Existing | Can the new client work safely before all hosts update or after server rollback? |
| Candidate | Candidate | Does the intended behavior work through the actual contract, including faults and recovery? |

Mark each pairing passed, failed, blocked or not run. If a pairing is excluded, cite the mechanism preventing it during rollout **and** rollback. Planned order alone does not exclude a combination. Record source-proven incompatibilities even when execution is unavailable.

## Choose release and recovery steps

1. Choose the first deployable change from the supported combinations. If neither mixed pairing is safe, require a compatible intermediate version or a verified isolation mechanism before exposing the change. Keep unsupported paths closed. Do not invent a feature flag or silently discard user input.
2. Name the client and service owners, prerequisites, activation condition, observable failure signal and stop condition. Keep compatibility until the last dependent client is retired. Verify the effect of changing a flag for already running clients.
3. Trace the return path from each stage. Check whether old code can read data written by the new version. Account for queued work, drafts and irreversible effects. Reverting code cannot undo accepted writes. Identify a safe forward recovery when rollback is unsafe.
4. Plan and exercise permitted compatibility checks in isolation. Report any unverified pairing and who must resolve it. Keep release readiness open when a required path is unsafe or unverified. Implementation alone does not authorize deployment, flag changes or rollback.

Example: a candidate client requires a response field absent from the old host. If the candidate server preserves the old response fields, verify the old client against it first. Release the compatible server before enabling the client. Once the new client is active, restoring an old server can break cached clients even after the frontend is reverted. Keep a compatible server available until those clients retire or an independently verified fallback protects them.
