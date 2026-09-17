# API-to-Core through `Continue`

**Classification:** CANONICAL (approved pattern 2).

Use this at every non-transparent HTTP-to-Core boundary.

Required flow: sanitize → validate public shape → derive trusted fields → map a Core-owned request → `Continue`/`ContinueWith` → check `IsFaulted` → propagate/map the fault → map only successful payload and result metadata.

Do not use direct mediator dispatch when one logical correlation is intended, read a child payload before the fault check, omit `TotalCount`/fault metadata, or expose an entity only to avoid mapping.

Consult [process composition](../framework/process-composition.md) and [results/errors](../framework/results-and-errors.md), then apply [`signals-api-process`](../../../.agents/skills/signals-api-process/SKILL.md).
