# Pattern: External API integration

## Projects inspected

All production repositories. Deep traces: F shared integration client, G client/RestSharp layers, H infrastructure client, I Shipmondo repository, and A instrument integration. Reconciled with [`layer-responsibilities.md`](../../docs/architecture/layer-responsibilities.md), [`dependency-rules.md`](../../docs/architecture/dependency-rules.md), and [`feature-placement.md`](../../docs/architecture/feature-placement.md).

## Implementation A — shared resilient/logged client base (Project F)

### Files/classes and architecture

F [`BaseClient.cs`](<../../../production/Project-F/20 Domain/25 Integrations/App.Domain.Integrations/BaseClient.cs>) centralizes configured HTTP behavior, rate limiting, an error strategy/retry path, and third-party request/response/failure logs; provider-specific interfaces and clients expose operations to processes.

Advantages: consistent resilience and diagnostics; provider adapters remain testable; throttling policy is shared. Concerns: retry safety is operation-specific; logged payloads may contain secrets/PII; a broad base class can couple unrelated providers; transient versus business failures must remain distinct.

## Implementation B — Core integration client plus service adapters (Project G)

G [`Clients/Base/BaseClient.cs`](<../../../production/Project-G/05 Core/05 Integrations/App.Core.Integrations/Clients/Base/BaseClient.cs>) supports optional Polly retry and integration logging, while provider-specific services map operations. The infrastructure [`BaseRestSharpService.cs`](<../../../production/Project-G/04 Infrastructure/02 Services/Base/App.Infrastructure.Services.Base/BaseRestSharpService.cs>) disables TLS certificate validation globally, a severe deployment/security concern.

Advantages: centralized retry/logging and granular contracts. Concerns: duplicate client abstractions across layers; global certificate bypass; optional resilience can lead to per-client inconsistency.

## Implementation C — provider-specific repository boundary (Project I)

I [`Shipmondo/ShippingOrderRepository.cs`](<../../../production/Project-I/02 Infrastructure/02 IntegrationRepositories/Shipmondo/ShippingOrderRepository.cs>) builds authenticated requests through a base repository, checks non-success status, and deserializes typed responses behind a Core contract.

Advantages: explicit provider boundary and failure check; little abstraction overhead. Concerns: no visible shared retry/rate-limit/structured log/idempotency policy; “repository” naming can obscure remote semantics.

## Differences

A optimizes cross-provider policy; B is similar but split across architectural layers; C keeps policy local. A's remote instrument writes demonstrate the weak alternative: an HTTP call whose response is not checked can turn a failed provider mutation into application success.

## Signals mechanisms involved

Imported integration contracts, configuration, caching, logging, typed process faults, distributed/recurrent retries, and critical error handling. Signals does not make remote calls transactional or idempotent.

## Relationship to Boilerplate

Boilerplate defines architecture seams but no full production integration client. The architecture guidance confirms provider-neutral contracts in Core Contracts and protocol/configuration/telemetry mechanics in `App.Integrations.<Provider>`, with cross-provider orchestration and compensation retained in Core. F supplies the strongest reusable candidate, constrained by operation-specific retry and privacy rules.

## Candidate preferred approach

Expose narrow provider/domain ports; centralize transport, timeout, authentication, correlation, safe redacted telemetry, rate limiting, and failure translation; classify operations before retry; require idempotency keys or reconciliation for mutations; validate every response; and never bypass TLS validation.

## Possible legacy approaches

Unchecked RestSharp responses, global TLS callbacks, hardcoded configuration, one retry policy for reads and writes, raw request/response logging, and provider DTO leakage into Core.

## Confidence

**Confidence: HIGH.**

## Questions requiring human judgement

- Which provider mutations support idempotency keys or status reconciliation?
- What fields must be redacted from integration logs?
- Is the TLS bypass active in any deployed Project G host?
