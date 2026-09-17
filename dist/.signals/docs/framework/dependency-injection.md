# Dependency injection

## Purpose

Signals uses a static `SystemBootstrapper` facade over a pluggable DI adapter. Application implementations can be auto-registered with `[Export(typeof(IContract))]`, and process/specification dependencies are normally property-injected with `[Import]`.

Implemented adapters are Autofac, Microsoft.Extensions.DependencyInjection, and Simple Injector.

## When to use it

Use `[Export]` for one application implementation of an interface that must be discovered during Signals bootstrap. Use `[Import]` on settable instance properties of processes, specifications, and other container-created or explicitly bootstrapped objects. Use constructor injection in ordinary services when the chosen container can construct them.

Use `Mediator.For<TProcess>()` in a test when a specific process's injectable property must be replaced before execution.

## When not to use it

Do not put `[Import]` on fields; only properties are selected. Do not construct processes with `new` and expect a usable context. Do not use `SystemBootstrapper` as a service locator throughout ordinary application code when an injected contract is available.

Do not register multiple `[Export]` implementations for the same definition type and expect selection by order.

## Important Signals types

- `SystemBootstrapper`, `IRegistrationService`, `IServiceContainer`.
- `ExportAttribute`, `ImportAttribute`, `PropertyInjector`.
- Autofac, DotNetCore, and SimpleInjector `RegistrationService`/`ServiceContainer` implementations.
- `ConfigurationBootstrapper`, `ProcessFactory`, `ProcessRepository`.

## Lifecycle

Bootstrap registers configured aspect objects, framework services/contexts, the mediator/factory/executor, the process repository, and every discovered process. In current 4.x source, process discovery, convention-selected aspect discovery, and `[Export]` discovery all inspect each supplied root assembly plus its direct references, but with different filters: processes require a concrete `IBaseProcess<>`; convention-selected aspect types also require a full name beginning `Signals`; exports require `[Export]` and have no namespace filter. The walk is one hop, not recursive. `SystemBootstrapper.Init` registers the export set, builds the container, and stores it in a static field.

Framework/process/export types and authentication, authorization, and permission-manager registrations use transient defaults. Most configured provider factories are invoked during bootstrap and their returned objects are passed to instance-registration overloads: Autofac/SimpleInjector register a singleton instance; DotNetCore registers a transient descriptor whose factory returns the same captured object. The observable configured provider object is therefore shared.

## Correct implementation approach

- Select explicit root assemblies and prune direct host/project references so their effective one-hop closure contains every required process/aspect/export and no unused implementation.
- Keep exactly one `[Export]` implementation per contract in the scanned graph.
- Put `[Import]` on settable properties; make test-visible setters accessible enough for the chosen test strategy.
- Treat processes and contexts as transient/mutable. Treat configured aspect objects as shared unless a custom registration path proves otherwise.
- Register ASP.NET Core services into the selected adapter before Signals builds it; with Autofac, populate the builder before `AddSignals`.
- Bootstrap manually created specifications/objects only when needed; specifications already bootstrap themselves in their constructors.
- Isolate or serialize tests that reinitialize `SystemBootstrapper`.

## Framework constraints

- `SystemBootstrapper` holds one process-wide container. Rebootstrapping replaces it globally.
- `[Export]` requires an interface definition type. Duplicate definition exports cause bootstrap failure rather than multi-binding.
- Missing registrations commonly resolve as `null`; Simple Injector's wrapper also catches resolution exceptions and returns `null`.
- The shared `PropertyInjector` scans instance properties, including non-public ones, but not `[Import]` fields. Recursive injection behavior differs: the DotNetCore wrapper recursively traverses child properties/fields; Autofac and Simple Injector rely primarily on their native property selection plus non-recursive manual bootstrap.
- Registration callback/lifetime semantics are adapter-specific. Do not infer one adapter's scoping behavior from another.
- Configured aspect construction happens before the container is built and can have immediate side effects, such as opening database or Redis connections.
- Omitting an assembly from the explicit root array does not exclude it when a supplied root directly references it; references-of-references are not guaranteed to be scanned.

## Common mistakes

- Assuming all internally registered aspects are transient because the Wiki says so.
- Expecting two `[Export]` implementations to form a collection.
- Treating the marker array as the complete graph, either missing a required reference-of-a-reference or accidentally registering an omitted-but-directly-referenced adapter.
- Adding `[Import]` to a field.
- Holding mutable request state in an exported/shared aspect object.
- Running tests that bootstrap different containers in parallel.
- Treating DotNetCore's `AddTransient(provider => instance)` label as creation of a new instance.

## Interaction with other Signals concepts

DI creates every process and its typed context. Configuration selects and constructs optional aspect providers before registering them. Specifications bootstrap their imports when instantiated. `Mediator` uses the process factory, which resolves from `SystemBootstrapper`. Static DI state is a primary reason test isolation matters.

## Source/Wiki discrepancies

The Wiki says all `[Export]` types and all internal Signals aspects are transient. Exported implementation types and framework type registrations are transient by default, but many configured objects are registered as already-created instances (or factories returning the same captured object). This includes logging, auditing, cache, localization, storage, channel, task-registry, permission-provider, benchmarking, JSON-settings, strategy-handler, and SMTP objects. Authentication, authorization, and permission-manager type registrations remain transient.

## Relevant framework source references

- [SystemBootstrapper.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/05%20Aspects/01%20Bootstrapping%20and%20DI/Signals.Aspects.DI/SystemBootstrapper.cs>)
- [PropertyInjector.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/05%20Aspects/01%20Bootstrapping%20and%20DI/Signals.Aspects.DI/Helpers/PropertyInjector.cs>)
- [ExportAttribute.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/05%20Aspects/01%20Bootstrapping%20and%20DI/Signals.Aspects.DI/Attributes/ExportAttribute.cs>)
- [ImportAttribute.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/05%20Aspects/01%20Bootstrapping%20and%20DI/Signals.Aspects.DI/Attributes/ImportAttribute.cs>)
- [ConfigurationBootstrapper.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Configuration/Bootstrapping/ConfigurationBootstrapper.cs>)
- [ApplicationBootstrapConfiguration.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Configuration/Bootstrapping/ApplicationBootstrapConfiguration.cs>)
- [ProcessRepository.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processing/Execution/ProcessRepository.cs>)
- [ReflectionsHelper.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core.Common/Reflection/ReflectionsHelper.cs>)
- [Autofac RegistrationService.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src-extensibility/05%20Aspects/01%20Bootstrapping%20and%20DI/Signals.Aspects.DI.Autofac/RegistrationService.cs>)
- [DotNetCore RegistrationService.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src-extensibility/05%20Aspects/01%20Bootstrapping%20and%20DI/Signals.Aspects.DI.DotNetCore/RegistrationService.cs>)
- [SimpleInjector RegistrationService.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src-extensibility/05%20Aspects/01%20Bootstrapping%20and%20DI/Signals.Aspects.DI.SimpleInjector/RegistrationService.cs>)

## Relevant Wiki references

- [Dependency injection](https://github.com/EmitKnowledge/Signals/wiki/2.1-Dependency-injection)
- [Configuration reference and examples](https://github.com/EmitKnowledge/Signals/wiki/6.-Configuration-reference-and-examples)
- [Testing](https://github.com/EmitKnowledge/Signals/wiki/4.-Testing)
