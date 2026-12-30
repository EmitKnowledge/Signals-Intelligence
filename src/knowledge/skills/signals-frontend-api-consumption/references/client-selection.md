# Client selection and generation

## Find the authoritative owner

| Evidence | Follow | Change location |
|---|---|---|
| Handwritten repository or client | Injection or factory → configured transport → feature method → consumer | Extend the existing operation owner when a new mapping is needed. Preserve its return shape for other consumers. |
| Generated operations | Operation ID → generated request and response types → custom transport → generator configuration → schema | Change the authoritative input or generator configuration when in scope. Keep display transformations outside generated files. |
| Hybrid client | Handwritten service → generated operation → interceptor → view model | Identify where headers, cancellation, envelope unwrapping and errors are handled. Avoid applying a transform twice. |
| Multiple clients or hosts | Active entry, registration, base path, routing, deployment and tests | Choose by evidence from the requested flow. Never pick a wrapper solely by its name. |

### Handwritten client example

A settings editor calls a repository whose base already includes the API prefix. The transport rejects non-success status codes. A feature function inspects application faults and unwraps the result. Compare the feature's serialized revision with the save DTO before changing transport behavior. Adding the prefix in the feature would duplicate it for this client.

### Generated client example

A list uses a generated POST search. Its shared transport returns a response object, the service returns its data, and the view reads a list and total count. A second operation with a similar name belongs to a different route. Trace the service import and operation URL. Preserve the list metadata and avoid an additional unwrap. The verb alone does not establish whether retries are safe.

## Regenerate only when required

1. Locate the committed schema or approved source, operation selector, generator version, package manager, custom transport and output roots. Check scripts, lockfiles, build targets and CI. A generated header can identify the tool but cannot establish the command or correct environment.
2. Identify the mismatch. If the UI passes the wrong shape to an accurate generated operation, fix the caller. If the server differs from its published description, establish which contract and version must be supported before regenerating.
3. Record pending edits, including generated files and untracked work. Use a clean isolated output when supported. Never overwrite unrelated user edits or fetch an arbitrary live schema. If the approved input, command or permission is missing, report the exact dependency.
4. Use the repository command in the owning workspace. Inspect added, removed and renamed operations, optionality, enum changes, request options, return types and unrelated churn. Follow repository policy for checked-in artifacts. Investigate unexpected drift before accepting it.
5. Verify the adapter and consuming build. Compare actual request serialization and returned values with a representative handler or fixture. When deterministic generation is expected, repeat in isolation and compare the output.

## Compatibility decision

Check deployed client/server combinations relevant to rollout. A new mandatory field can break an older caller. A new enum member can break a closed client mapping. Confirm the agreed default, fallback or coordinated release. Where no compatible behavior is defined, record the affected callers and hold that boundary for a decision.
