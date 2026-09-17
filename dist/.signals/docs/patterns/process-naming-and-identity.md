# Descriptive process names and stable identity

**Classification:** CANONICAL (approved pattern 30).

Name new processes with action plus subject, such as `SearchPatients`, `GetPatientDetails`, or `ProcessDueAlerts`. Ensure names are unique in relevant authorization/channel/lock scan spaces. Use stable feature terms across layers and capability/provider-appropriate adapter names.

Treat endpoint namespace/class routes, distributed process/channel names, message types, specification localization keys, and configuration keys as compatibility contracts. Version or coordinate migrations; correct new misspellings without copying legacy identifiers.

Do not add bare `List`, `Details`, `Add`, `Edit`, or `Sync`, numeric namespace folders, generic helper ownership, or casual public/distributed renames.

Consult [naming/namespaces](../architecture/naming-and-namespaces.md), then apply [`signals-code-review`](../../../.agents/skills/signals-code-review/SKILL.md) during review.
