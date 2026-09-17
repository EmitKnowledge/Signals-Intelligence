# API processes

## Purpose

API processes are Signals' ASP.NET Core endpoint boundary. They add conventional routing, request binding, DTO sanitization, HTTP context access, method/documentation metadata, response serialization, response headers, and output caching around process execution.

## When to use it

Use an explicit `ApiProcess<TRequest,TResponse>` when the endpoint needs boundary authorization, identity extraction, request/response mapping, transport validation, or HTTP context access. Use `AutoApiProcess` only when exposing an underlying business process without a custom response and with no meaningful boundary logic. Use `ProxyApiProcess` when request and/or response mapping is the endpoint's principal job.

## When not to use it

Do not make an API process the reusable business implementation. Do not use current-source `PUT`, `PATCH`, or `DELETE` attributes expecting the body to run: the dispatcher executes concrete process calls only for `GET` and `POST`. `HEAD` and `OPTIONS` are metadata/header paths.

Do not use Auto/Proxy wrappers when the edge must derive trusted actor data, enforce endpoint-specific policy, or prevent clients from supplying domain-owned fields.

## Important Signals types

- `ApiProcess<TResponse>`, `ApiProcess<TRequest,TResponse>`.
- `AutoApiProcess<...>`, `ProxyApiProcess<...>`.
- `SignalsApiAttribute`, `SignalsApiMethod`.
- `IDtoData`, `DtoData<T>`, `HtmlSanitizer`.
- `IApiProcessContext`, `IHttpContextWrapper`, `WebMediator`.
- `SignalsParameterBindingAttribute`, `BaseModelBinder`, `FromQuery`, `FromBody`, `FromForm`, `FromHeader`.
- `OutputCacheAttribute`, `ResponseHeaderAttribute`, `CorsAttribute`, `ContentSecurityPolicyAttribute`.

## Lifecycle

`WebMediator.Dispatch` runs custom URL handlers, resolves a process by route/type/method filters, handles `HEAD` or `OPTIONS`, creates and attaches a wrapped HTTP context, checks server output cache, binds the request, executes the foreground pipeline, then runs ordered result handlers.

For a typed request, API execution accepts an instance or JSON string, deserializes if needed, calls `request?.Sanitize(new HtmlSanitizer())`, and then runs the underlying lifecycle. An explicit API process runs `Auth` → `Validate` → `Handle`. Auto/Proxy processes dispatch their underlying business process directly and do not have their own three-stage lifecycle.

## Correct implementation approach

- Decorate each endpoint with `[SignalsApi(HttpMethod = GET|POST)]`; avoid relying on the `ANY` default.
- Implement `IDtoData.Sanitize` for untrusted string fields, including nested values that require cleaning. Sanitization is not validation.
- Put `[SignalsParameterBinding(typeof(...))]` on the API process class, not on the DTO.
- Prefer an explicit API adapter when mapping the authenticated principal into a request. Never trust a client-supplied actor id when the host can derive it.
- Check and map child faults explicitly in Proxy response mapping; do not turn a business fault into a successful API result.
- Treat route namespaces as public contract. The route is `/api/` plus the full type name with the assembly-name prefix removed and dots converted to slashes.
- Use `FileResult` for downloads and `NativeResponse = true` only with a successful `MethodResult<T>` whose wrapper should be removed.

## Framework constraints

- API input has zero or one DTO. A request DTO must implement `IDtoData`.
- Only `GET` and `POST` execute the process body in current source. `PUT`, `PATCH`, and `DELETE` can match/filter and appear in metadata but return a default success without process execution.
- Default binding is query for `GET`/`DELETE` and body for `POST`/`PUT`, but the execution limitation makes only the GET/POST defaults useful.
- Route selection is cached only by raw URL, even though selection also depends on HTTP method. Do not define different process types for the same route under different verbs.
- The default binder is cached only by process full name. An `ANY` process first reached by one method can retain that method's binder for later requests.
- `WebMediator.Dispatch` uses `Task.Run` around synchronous dispatch; process methods are not async.
- OpenAPI output is Swagger/OpenAPI 2.0 and `/api/spec` assumes an `ICache` provider.

## Common mistakes

- Putting the binding attribute on the DTO because the Wiki example does so.
- Declaring `PUT`, `PATCH`, or `DELETE` endpoints without an integration test proving the handler runs.
- Sharing one route between method-specific process classes or using `ANY` with method-dependent binding.
- Treating sanitization as proof that required fields or business invariants are valid.
- Using server output caching for user-specific or body-dependent responses.
- Assuming Auto/Proxy dispatch preserves the wrapper's correlation chain. Those wrappers call `Context.Mediator.Dispatch`, which creates a fresh process correlation.

## Interaction with other Signals concepts

API processes use the foreground pipeline and therefore class authentication, authorization, guards, logging, auditing, error handling, and critical notification. Explicit adapters normally compose business processes. Output caching uses the configured `ICache`. Error result types determine HTTP status handlers. `IApiProcessContext` adds HTTP state to the base execution context.

## Source/Wiki discrepancies

- The Wiki places `SignalsParameterBindingAttribute` on the DTO. Source reads it from `processType`; the current correct placement is the API process class.
- The Wiki correctly notes the GET/POST-only limitation, despite the wider enum and binding table.
- The Wiki describes Auto API as returning the underlying result. Source returns the runtime result object through a `VoidResult`-typed contract, so payload members are not available at compile time and API metadata cannot express the concrete payload. Use Proxy or an explicit API process when typed response mapping/documentation matters.

## Relevant framework source references

- [ApiProcess.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processes/Api/ApiProcess.cs>)
- [AutoApiProcess.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processes/Api/AutoApiProcess.cs>)
- [ProxyApiProcess.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processes/Api/ProxyApiProcess.cs>)
- [ApiProcessAttribute.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processes/Api/ApiProcessAttribute.cs>)
- [WebMediator.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/15%20Hosting/Signals.Core.Web/Execution/WebMediator.cs>)
- [RouteFilter.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/15%20Hosting/Signals.Core.Web/Execution/Filters/RouteFilter.cs>)
- [SignalsParameterBindingAttribute.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processing/Input/Http/ModelBinding/SignalsParameterBindingAttribute.cs>)

## Relevant Wiki references

- [API process](https://github.com/EmitKnowledge/Signals/wiki/1.2-API-process)
- [Hosting](https://github.com/EmitKnowledge/Signals/wiki/3.-Hosting)
- [Configuration reference and examples](https://github.com/EmitKnowledge/Signals/wiki/6.-Configuration-reference-and-examples)
