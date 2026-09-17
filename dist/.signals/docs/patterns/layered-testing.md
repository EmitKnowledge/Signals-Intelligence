# Layered tests with Signals static-state isolation

**Classification:** CANONICAL (approved pattern 25).

Use container-free Domain tests; minimally bootstrapped specification tests; mediator process tests; real isolated repository tests; local-stub adapter contract tests; `WebMediator` contract tests; Worker/message/scheduler/startup tests; architecture tests; and opt-in live smoke tests.

Bootstrap once per compatible non-parallel collection. Use separate processes for incompatible Web/Worker/provider graphs. Remember that every `BaseSpecification` constructor reaches static bootstrap and most Signals global state has no reset.

Direct public lifecycle-stage calls are permitted only as narrow unit tests and must be paired with the mediated/host proof defined by the testing architecture. Do not use them as pipeline proof, scan all output DLLs, share production-like resources, depend on sleeps, or count commented/unconditional tests as coverage.

Consult [testing architecture](../architecture/testing-architecture.md), then apply [`signals-testing`](../../../.agents/skills/signals-testing/SKILL.md).
