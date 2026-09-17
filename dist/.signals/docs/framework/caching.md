# Caching

## Purpose

Signals exposes application caching through `ICache` and web response caching through `[OutputCache]`. In-memory and Redis providers are implemented. Both store `CacheEntry` objects with absolute or sliding expiration metadata.

## When to use it

Use `Context.Cache` for data that is safe to recompute, has an explicit stable key, and has a clear invalidation owner. Use server output caching only for successful responses whose complete identity is represented by the framework's limited key. Use client caching only for genuinely public responses.

## When not to use it

Do not cache authorization-sensitive, per-user, per-tenant, request-body-dependent, or side-effecting endpoint results with Signals output caching. Do not use cache as durable state, a distributed lock, or an idempotency ledger.

Avoid the current providers when their source-level expiry behavior is unacceptable without a verified fix or wrapper.

## Important Signals types

- `ICache`, `CacheEntry`, `CacheExpirationPolicy`, `ICacheConfiguration`.
- `InMemoryCache`, `InMemoryCacheConfiguration`.
- `RedisCache`, `RedisCacheConfiguration`.
- `OutputCacheAttribute`, `CacheLocation`.
- `IsCachedFactoryFilter`, `CacheResultHandler`.

## Lifecycle

Application cache `Set` stamps `CreatedOn`/`LastAccessedOn`, fills missing expiry settings from provider configuration, and stores the entry. `Get` retrieves and updates access metadata, applies provider-specific expiry behavior, and returns either the entry/value or null. `Invalidate` removes by key.

For web output caching, a factory filter checks server cache before process execution. After a non-faulted response, `CacheResultHandler` stores an absolute-expiry entry for server locations and/or adds `Cache-Control: max-age=..., public` for client locations. Faulted results are not stored.

## Correct implementation approach

- Define keys that include every business dimension: tenant, actor if safe/necessary, version, locale, filters, and schema version.
- Check for a null cache provider where caching is optional.
- Invalidate or version all derived keys after authoritative writes.
- Prefer explicit `CacheEntry` with both `ExpirationTime` and `ExpirationPolicy` when behavior must not depend on provider defaults.
- Treat a cache miss as normal and make population idempotent.
- Restrict `[OutputCache(Location = Server)]` to GET-like, non-personalized responses with safe query-only identity; avoid `ClientAndServer` unless public browser/proxy caching is intended.
- Add provider-level tests for expiry and invalidation before relying on Redis/in-memory semantics operationally.

## Framework constraints

- `Get<T>` supports reference types only.
- In-memory data lives in one `InMemoryCache` instance and is neither cross-host nor durable. Configured aspect registration normally makes that instance shared within a bootstrapped process.
- A `CacheEntry` with no policy/time resolves to `DateTime.MinValue` and is expired unless the provider supplies defaults during `Set`.
- `InMemoryCache.Get` calls `InvokeGet` before checking expiry. For sliding entries, a stale entry is refreshed before the test and therefore does not expire when first accessed after an idle interval.
- `RedisCache.Get` re-saves every live entry via `Set`, which resets both `CreatedOn` and `LastAccessedOn`; repeated reads extend nominal absolute expiration.
- Redis's expired-entry branch calls `Invalidate`, whose implementation calls `Get` again. If Redis still returns an entry whose logical expiration is past, this path recurses.
- Output-cache keys contain the process full name and, when configured, serialized selected query values. They omit request body, HTTP method, current user/tenant, and query parameter names.
- A server-cache hit resolves a global `IHttpContextWrapper` instead of using the context passed to the filter.

## Common mistakes

- Caching POST/body-dependent responses under one process key.
- Using output cache on authenticated/personalized endpoints.
- Assuming `CacheLocation.Client` is private; the handler emits `public`.
- Assuming `Absolute` Redis expiry remains anchored to the first write.
- Assuming in-memory sliding entries will be rejected after an idle period.
- Forgetting that two host processes have different in-memory caches.
- Treating the Wiki's high-level expiration description as proof of provider edge behavior.

## Interaction with other Signals concepts

The cache provider is selected during configuration/bootstrap and exposed on every base process context. API output caching is a web-layer use of the same `ICache`. Cached responses bypass process authentication, authorization, guards, validation, and execution because the factory filter runs after process creation/context wrapping but before the process executor; this makes correct cache identity security-critical.

## Source/Wiki discrepancies

The Wiki documents absolute/sliding policies and output-cache variation at a high level. It omits the in-memory stale sliding-entry behavior, Redis resetting of absolute creation time, Redis recursive expired invalidation path, and the output key's missing body/user/method identity. Implement according to source and cover the intended behavior with tests.

## Relevant framework source references

- [ICache.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/05%20Aspects/05%20Caching/Signals.Aspects.Caching/ICache.cs>)
- [CacheEntry.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/05%20Aspects/05%20Caching/Signals.Aspects.Caching/Entries/CacheEntry.cs>)
- [InMemoryCache.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src-extensibility/05%20Aspects/05%20Caching/Signals.Aspects.Caching.InMemory/InMemoryCache.cs>)
- [RedisCache.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src-extensibility/05%20Aspects/05%20Caching/Signals.Aspects.Caching.Redis/RedisCache.cs>)
- [OutputCacheAttribute.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/15%20Hosting/Signals.Core.Web/Behaviour/OutputCacheAttribute.cs>)
- [IsCachedFactoryFilter.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/15%20Hosting/Signals.Core.Web/Execution/FactoryFilters/IsCachedFactoryFilter.cs>)
- [CacheResultHandler.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/15%20Hosting/Signals.Core.Web/Execution/ExecutionHandlers/CacheResultHandler.cs>)

## Relevant Wiki references

- [Caching](https://github.com/EmitKnowledge/Signals/wiki/2.7-Caching)
- [API process](https://github.com/EmitKnowledge/Signals/wiki/1.2-API-process)
- [Hosting](https://github.com/EmitKnowledge/Signals/wiki/3.-Hosting)

