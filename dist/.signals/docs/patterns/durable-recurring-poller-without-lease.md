# Durable recurring poller without an atomic lease convention

**Classification:** ACCEPTABLE for existing jobs (approved pattern 21).

Retain durable due/pending inventory and per-item outcomes while migrating. Keep business work normally in Core and Worker limited to scheduling/lifecycle.

For new multi-instance work, apply the [reliability design gate](../architecture/reliability-design-gate.md). Reuse a specifically approved repository claim/lease or persistent-provider contract or stop for a decision covering ownership, fencing/expiry, batch and retry/poison state, time, recovery, two-instance tests, and shutdown. This card does not authorize inventing that protocol.

Do not assume default no-overlap is cluster-wide, use self-HTTP for in-process work, ignore child faults, or return unconditional success after required failures.

Consult [recurring processes](../framework/recurring-processes.md), [feature placement](../architecture/feature-placement.md), then apply [`signals-recurring-process`](../../../.agents/skills/signals-recurring-process/SKILL.md).
