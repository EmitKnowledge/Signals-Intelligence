# Processes

## Purpose

A Signals process is a DI-created unit of work with a `VoidResult`-based contract, execution metadata, a typed context, and framework-managed execution. `BaseProcess<TResponse>` supplies the process name, correlation id, caller name, execution stack, result helpers, validation entry point, composition helpers, and an in-process per-process-name lock.

## When to use it

Represent application use cases as one of the built-in process types when the use case should participate in the Signals execution pipeline, be discoverable by a host, or be callable through `Mediator`.

Choose a process boundary that expresses the execution mode rather than a folder convention: business, HTTP API, distributed foreground/background, or recurring.

## When not to use it

Do not turn low-level mapping, formatting, entity behavior, or trivial pure functions into processes solely to obtain DI. Do not derive a new consumer process family directly from `BaseProcess<TResponse>`: `BaseContext` and `ExecuteProcess` are internal extension points.

Do not call `Auth`, `Validate`, `Handle`, `Map`, `Work`, `ShouldExecute`, or `Sync` directly in application orchestration. Doing so bypasses execution handlers and/or framework-managed mapping, metadata, messaging, logging, and scheduling. Narrow direct public-stage unit tests are allowed only under the paired-proof rules in [testing](testing.md).

## Important Signals types

- `IBaseProcess`, `IBaseProcess<TResponse>`, `BaseProcess<TResponse>`.
- `ProcessRepository`, `IProcessFactory`, `IProcessExecutor`, `Mediator`.
- `ProcessExecutionStackEntry`.
- `BusinessProcess<...>`, `ApiProcess<...>`, `DistributedProcess<...>`, `RecurringProcess<TResponse>`.
- `VoidResult` and its payload-bearing subtypes.

## Lifecycle

At bootstrap, `ProcessRepository` scans each supplied root assembly and its directly referenced assemblies for non-abstract classes implementing `IBaseProcess<>`; each is registered in DI. The scan is one hop, not a recursive project-graph walk. Invocation resolves a process, then `ProcessExecutor` runs it through the selected pipeline. The explicit `IBaseProcess<TResponse>.ExecuteProcess` implementation pushes the process and arguments onto the execution stack. Foreground execution pops one entry after the pipeline returns.

The foreground pipeline order is authentication → authorization → guards → error logging → auditing → error management → critical notification → concrete process execution. Distributed background work omits authentication, authorization, and guards.

## Correct implementation approach

- Give every concrete process its own `.cs` file named for the process class. Do not define Domain entities, value objects, domain records, or other Domain types in that file or as nested types of the process; place them in the Domain project in their own source files.
- Keep each process responsible for a recognizable use case and return one `VoidResult` subtype consistently.
- Invoke entry processes via `Mediator.Dispatch` or a host. Invoke children via `Continue`/`ContinueWith` when they are part of the same logical chain.
- Use `Name` only when deliberate channel/feature naming behavior is understood. Its default is the runtime class name.
- Use `Description` when audit event metadata benefits from it.
- Treat `CorrelationId`, `CallerProcessName`, and `ExecutionStack` as framework metadata; let composition helpers propagate them.
- Use `SpinLock` only for same-process-name coordination inside one CLR process, and keep the locked region minimal.

## Framework constraints

- `TResponse` must inherit `VoidResult` and support `new()`.
- Built-in input arity is fixed by concrete process base classes.
- Discovery sees supplied roots plus each root's direct references. Omitting a root marker does not exclude a directly referenced process assembly, while a reference-of-a-reference is not guaranteed to be seen. A process outside that effective set cannot be resolved by the factory.
- `Name` defaults to the class name, not the fully qualified type name. Distributed channel names and permission features can therefore collide across namespaces when names are duplicated.
- `SpinLock` is held in a static `ConcurrentDictionary<string, object>` and coordinates neither other application processes nor other host instances.
- Foreground stack cleanup is not in a `finally`; an exception that escapes the outer pipeline can leave the stack entry on that process instance.

## Common mistakes

- Defining several processes in one `.cs` file, grouping them in a partial container class, or co-locating Domain classes/records inside a process file.
- Defining two semantically unrelated processes with the same overridden `Name`, then using distributed execution or locking.
- Reusing a process instance across calls. Processes carry mutable correlation, caller, stack, context, and sometimes feature state; resolve a fresh instance for each top-level invocation.
- Ignoring a fault returned by a child process.
- Expecting the base class to provide transactions or async execution.
- Using class inheritance to share process attributes. Core authentication, authorization, API, output-cache, and guard attributes are not uniformly inherited; verify each attribute's `AttributeUsage`.

## Interaction with other Signals concepts

DI creates and property-injects processes. Configuration chooses aspect providers used by process contexts. Composition determines metadata propagation. Results control pipeline logging and web response selection. API, distributed, and recurring types add boundary-specific lifecycle rules described in their own documents.

## Source/Wiki discrepancies

The Wiki shows a custom process type overriding `internal BaseContext` and `ExecuteProcess` and calling internal `SetProcess`. That code is accessible only within the framework/friend assemblies, not from an ordinary application project. Applications should use the built-in process families.

## Relevant framework source references

- [BaseProcess.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processes/Base/BaseProcess.cs>)
- [ProcessRepository.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processing/Execution/ProcessRepository.cs>)
- [ProcessFactory.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processing/Execution/ProcessFactory.cs>)
- [ProcessExecutor.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processing/Execution/ProcessExecutor.cs>)
- [ProcessExecutionStackEntry.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/10%20Core/Signals.Core/Processing/Execution/ProcessExecutionStackEntry.cs>)

## Relevant Wiki references

- [Processes](https://github.com/EmitKnowledge/Signals/wiki/1.-Processes)
- [Architecture and solution structure](https://github.com/EmitKnowledge/Signals/wiki/5.-Architecture-and-solution-structure)
