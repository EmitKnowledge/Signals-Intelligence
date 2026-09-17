# Typed expected faults and centralized unexpected errors

**Classification:** CANONICAL (approved pattern 23).

Use Signals result types and coded/typed errors for expected validation, authorization, absence, conflict, and business outcomes. Let unexpected infrastructure defects reach centralized handling or translate them once while preserving safe diagnostic/correlation information. Model partial outcomes explicitly.

Check every child result. Be aware that `Fail(child)` copies errors but not the child's `IsSystemFault` flag; do not silently lose retry/system classification when it matters.

Do not return null, throw for ordinary outcomes, expose internal exception text, blanket catch/log/`Ok`, or expect `[Critical]` to fire for returned faults.

Consult [results/errors](../framework/results-and-errors.md), then apply [`signals-business-process`](../../../.agents/skills/signals-business-process/SKILL.md).
