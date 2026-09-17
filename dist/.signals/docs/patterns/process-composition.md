# `Continue` composition with explicit failure policy

**Classification:** CANONICAL (approved pattern 20).

Compose an independently reusable/secured/validated child with `Continue`/`ContinueWith`. Check its result before payload access or dependent work. Declare every child required/fail-fast, required/compensating, or optional/best-effort; persist per-step outcomes when success can be partial.

Use direct mediator dispatch only to start a deliberate new logical execution. Use methods/Domain behavior for private implementation steps that do not need a separate lifecycle.

Do not ignore results, use exception-only failure detection, create process cycles, assume shared transactions, or call compensation without checking/recording its outcome.

Consult [process composition](../framework/process-composition.md), then apply [`signals-business-process`](../../../.agents/skills/signals-business-process/SKILL.md).
