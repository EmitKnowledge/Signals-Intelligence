# Named reusable Core use-case process

**Classification:** CANONICAL (approved pattern 4).

Represent each distinct reusable command, query, calculation, or orchestration as a focused, action-subject Core `BusinessProcess` with deliberate `Auth`, `Validate`, and `Handle` stages, inward ports, typed results, and explicit child composition. Put each process in its own matching `.cs` file; keep Domain classes and records in separate files in the Domain project, never in or nested under the process.

Use Domain behavior for private pure logic. Use a distributed or recurring process only when the execution boundary requires it.

Do not parse HTTP in Core, import concrete adapters, create processes only for DI, use bare generic names, call lifecycle methods directly in production orchestration, present direct-stage tests as pipeline proof, or assume multiple repository calls are atomic.

Consult [business processes](../framework/business-processes.md), [layer responsibilities](../architecture/layer-responsibilities.md), then apply [`signals-business-process`](../../../.agents/skills/signals-business-process/SKILL.md).
