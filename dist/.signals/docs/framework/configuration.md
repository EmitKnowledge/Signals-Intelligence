# Configuration and bootstrap

## Purpose

Signals configuration has two distinct layers:

- static typed configuration documents derived from `BaseConfiguration<T>` and loaded by an `IConfigurationProvider`;
- bootstrap options that select DI and optional aspect providers and define the assembly scan set.

File and MsSql typed-configuration providers are implemented. Web and background hosts add their own required configuration documents.

## When to use it

Use file configuration for deployment-owned, read-only JSON. Use MsSql configuration when runtime read/update behavior is explicitly required and the initialization/table behavior is acceptable. Use bootstrap configuration to activate only the aspects the host actually needs.

## When not to use it

Do not use `BaseConfiguration<T>.Instance` as request-specific state. Do not call `Update` with a file provider. Do not assume assigning a different MsSql table or column name after construction caused that schema to be created.

Do not use Signals typed configuration as a secret-management system; it stores/deserializes plain configuration values and may be logged during verbose bootstrap diagnostics.

## Important Signals types

- `BaseConfiguration<T>`, `IConfigurationProvider`.
- `FileConfigurationProvider`, `MsSqlConfigurationProvider`.
- `ApplicationConfiguration`, `WebApplicationConfiguration`, `BackgroundApplicationConfiguration`.
- `ApplicationBootstrapConfiguration`, `FluentApplicationBootstrapConfiguration`.
- `FluentWebApplicationBootstrapConfiguration`, `BackgroundApplicationBootstrapConfiguration`, `FluentBackgroundApplicationBootstrapConfiguration`.
- `ConfigurationBootstrapper`.
- `ValidateObjectAttribute` for nested DataAnnotations validation.

## Lifecycle

`UseProvider` loads and validates a typed configuration, stores the provider on it, and assigns a static instance per closed configuration type. On `Instance` access, `ReloadOnAccess` can reload and replace that static instance. `Reload()` performs the same operation explicitly. `Update(newValue)` replaces the static instance first and then calls the provider's update method.

All hosts require `ApplicationConfiguration` before bootstrap. Web additionally requires `WebApplicationConfiguration`; background additionally requires `BackgroundApplicationConfiguration`. Bootstrap discovers constructible aspect implementations, creates configured providers, registers framework services/processes/exports, optionally assigns global `JsonConvert.DefaultSettings`, and starts web/background-specific facilities.

## Correct implementation approach

- Load every required framework configuration before calling `AddSignals`/`Bootstrap`.
- Derive custom configuration classes from `BaseConfiguration<T>`, return a stable non-empty `Key`, use DataAnnotations, and add `[ValidateObject]` to nested objects/collections that require recursive validation.
- For file providers, use an explicit absolute/base-directory path and ensure the JSON file is deployed.
- For MsSql, pass a custom table name in the constructor if the provider must create it; create custom-column schemas separately.
- Build one explicit assembly list containing process, export, host, and selected provider assemblies.
- Configure only aspects used by that host and handle optional context services as nullable.
- Set one consistent Newtonsoft configuration before distributed payloads or web results are serialized.

## Framework constraints

- Configuration instances and providers are static per type and process-wide; there is no built-in tenant/request scope.
- File `Update` throws `MissingMethodException`. Because `BaseConfiguration.Update` replaces `_instance` before invoking the provider, a failed file update can still leave the new value in process memory; avoid the call entirely.
- Validation runs `Validator.TryValidateObject(..., validateAllProperties: true)` only on the root unless nested properties use `ValidateObjectAttribute`.
- MsSql provider construction immediately ensures the table exists. Loading a missing key inserts a default serialized `new T()` row, which can then fail required-field validation.
- `ReloadOnAccess` causes storage IO on every static `Instance` access and is not synchronized by `BaseConfiguration<T>`.
- Aspect discovery considers types in each supplied root and its direct references whose full names begin with `Signals`. A convention-based custom aspect outside that namespace will not be selected by `ApplicationBootstrapConfiguration` merely because it implements the contract.
- Authentication and authorization implementation discovery uses `SingleOrDefault`; multiple matching implementations fail bootstrap.

## Common mistakes

- Treating bootstrap options and typed configuration documents as the same mechanism.
- Loading only `ApplicationConfiguration` in a web/background host.
- Setting `MsSqlConfigurationProvider.TableName` in an object initializer and expecting the constructor-created table to use it.
- Calling `ApplicationConfiguration.Instance` before `UseProvider`.
- Omitting provider assemblies from the effective root-plus-direct-reference discovery graph, or assuming omission from the root list excludes a directly referenced provider.
- Enabling `ReloadOnAccess` on frequently accessed configuration without accounting for file/database IO.
- Assuming a custom provider in any application namespace is discovered by convention.

## Interaction with other Signals concepts

Bootstrap feeds DI, process discovery, host routing/subscriptions/scheduling, and every optional aspect. Configuration validation failures occur before normal process execution and therefore are not process results. Global Newtonsoft settings affect API request/response and distributed-message serialization. Static configuration contributes to cross-test interference.

## Source/Wiki discrepancies

The Wiki accurately distinguishes file and MsSql update support, but it does not state that a failed file `Update` has already replaced the in-memory static instance.

The Wiki's custom aspect extension examples imply any matching implementation can be found. Current provider discovery filters implementation type names to the `Signals` prefix; application-namespaced custom aspect providers require a compatible extension/registration approach and a focused bootstrap test.

## Relevant framework source references

- [BaseConfiguration.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/05%20Aspects/02%20Configuration/Signals.Aspects.Configuration/BaseConfiguration.cs>)
- [FileConfigurationProvider.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src-extensibility/05%20Aspects/02%20Configuration/Signals.Aspects.Configuration.File/FileConfigurationProvider.cs>)
- [MsSqlConfigurationProvider.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src-extensibility/05%20Aspects/02%20Configuration/Signals.Aspects.Configuration.MsSql/MsSqlConfigurationProvider.cs>)
- [ApplicationBootstrapConfiguration.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Configuration/Bootstrapping/ApplicationBootstrapConfiguration.cs>)
- [ConfigurationBootstrapper.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Configuration/Bootstrapping/ConfigurationBootstrapper.cs>)
- [WebApplicationBootstrapConfiguration.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/15%20Hosting/Signals.Core.Web/Configuration/Bootstrapping/WebApplicationBootstrapConfiguration.cs>)
- [BackgroundApplicationBootstrapConfiguration.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/15%20Hosting/Signals.Core.Background/Configuration/Bootstrapping/BackgroundApplicationBootstrapConfiguration.cs>)

## Relevant Wiki references

- [Configuration](https://github.com/EmitKnowledge/Signals/wiki/2.2-Configuration)
- [Configuration reference and examples](https://github.com/EmitKnowledge/Signals/wiki/6.-Configuration-reference-and-examples)
- [Hosting](https://github.com/EmitKnowledge/Signals/wiki/3.-Hosting)
