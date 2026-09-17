# Messaging

## Purpose

`IMessageChannel` is Signals' asynchronous publish/subscribe abstraction and the transport used by distributed processes. Current providers are Azure Service Bus queues and an MsSql table with broker or long-poll listeners.

## When to use it

Use a channel directly for simple application messages when its provider semantics are explicitly acceptable. Prefer distributed processes when the message exists to invoke a Signals `Work` lifecycle with correlation/culture metadata.

Use the MsSql provider only when database-backed polling/broker behavior and its concurrency limits are understood. Use Service Bus when Azure queue infrastructure is available and application idempotency handles redelivery/acknowledgement realities.

## When not to use it

Do not treat `IMessageChannel` as exactly-once delivery, a transactional outbox, an ordered event stream, or a schema registry. Do not fire-and-forget direct publish calls when caller-visible enqueue success matters. Do not publish sensitive payloads without considering provider storage and framework logging.

When the business contract requires durable intent, deduplication, retry/terminal state, or reconciliation, apply the [reliability design gate](../architecture/reliability-design-gate.md). Provider facts here do not define an application protocol.

## Important Signals types

- `IMessageChannel`, `IChannelConfiguration`.
- `ServiceBusMessageChannel`, `ServiceBusChannelConfiguration`.
- `MsSqlMessageChannel`, `MsSqlChannelConfiguration`, `MessageListeningStrategy`.
- `SystemMessage`, `SystemMessageStatus`, `BrokerProcessor`, `LongPollingProcessor`.
- `DistributedProcessMetadata`.

## Lifecycle

Both providers derive a default channel from the message runtime/type name or accept an explicit name. Service Bus ensures a prefixed queue, serializes JSON, and sends. Subscribe creates a processor, deserializes a message, invokes a synchronous `Action<T>`, and completes a peek-lock message if the action returns normally.

MsSql publish inserts a `Pending` row. On subscribe, startup replay asynchronously reads pending rows for the channel, invokes the action, and marks each processed or pending again on exception. Normal broker/poll processing attempts to select/update a pending row to `Processing`, invokes the subscriber, then marks it `Processed`.

## Correct implementation approach

- Await manual `Publish`/`Subscribe`/`Close` tasks and surface enqueue failures when required.
- Choose globally unique, stable channel names/prefixes and version message contracts deliberately.
- Make consumers conform to the explicitly accepted repeat semantics. Persist deduplication/business completion state only according to an approved reliability contract that defines the atomic boundary.
- Throw from a direct subscriber only when the provider's retry behavior has been tested and is desired; a returned Signals fault is not an exception.
- Configure graceful shutdown to call `Close()` so processors stop accepting work.
- For distributed processes, treat the process class name and transient JSON as a deployed message contract.
- Load-test concurrency with the actual provider and number of worker instances.

## Framework constraints

- Subscriber callbacks are synchronous `Action<T>`; there is no async callback contract or cancellation token.
- Service Bus sets `AutoCompleteMessages = false`, completes after a normal callback, and uses configured `MaxConcurrentCalls`. It creates clients/senders/processors but does not dispose all created clients/senders in current source.
- Service Bus queue-creation state is a static set keyed only by unprefixed channel name. Differently configured channel instances in one process can incorrectly share creation state.
- A duplicate Service Bus subscription name on one provider instance throws through dictionary `Add`.
- MsSql startup replay reads pending rows without first acquiring the normal row lock.
- MsSql normal locking performs `SELECT` then conditional `UPDATE` without explicit update-lock hints and returns the selected row without checking affected rows. Multiple workers can race; this is a source-based concurrency risk requiring an integration test.
- Exceptions during ongoing MsSql broker/poll subscriber execution can leave a row `Processing`; broker tasks lack recovery and a long-poll exception can fault the polling loop.
- Neither provider interprets a faulted `VoidResult`, because callbacks return `void`.

## Common mistakes

- Assuming a `Task`-returning channel makes process execution async end-to-end.
- Ignoring the returned publish task outside the framework.
- Returning a fault from background work and expecting Service Bus redelivery.
- Using class names that collide as implicit channel names.
- Running several MsSql consumers without duplicate/concurrency tests.
- Omitting `Close()` on host shutdown.
- Changing DTO JSON shape without compatibility/version handling.

## Interaction with other Signals concepts

Distributed processes wrap transient data in `DistributedProcessMetadata`; background bootstrap subscribes to the process `Name`. Error management usually converts `Work` exceptions into fault results before the void channel callback returns, which affects acknowledgement. Configuration constructs one channel aspect instance and DI shares it through distributed contexts.

## Source/Wiki discrepancies

The Wiki documents providers and message status at a conceptual level but does not provide delivery guarantees. Current source does not establish exactly-once processing. In particular, normal Service Bus completion follows a callback that ignores returned background faults, and MsSql has startup/locking/recovery gaps. Design consumers for idempotency and verify the deployed provider behavior.

The repository README lists Azure Event Grid and MSMQ, but those provider projects are absent from current source.

## Relevant framework source references

- [IMessageChannel.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/05%20Aspects/08%20Communication%20channels/Signals.Aspects.CommunicationChannels/IMessageChannel.cs>)
- [ServiceBusMessageChannel.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src-extensibility/05%20Aspects/08%20Communication%20channels/Signals.Aspects.CommunicationChannels.ServiceBus/ServiceBusMessageChannel.cs>)
- [MsSqlMessageChannel.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src-extensibility/05%20Aspects/08%20Communication%20channels/Signals.Aspects.CommunicationChannels.MsSql/MsSqlMessageChannel.cs>)
- [BrokerProcessor.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src-extensibility/05%20Aspects/08%20Communication%20channels/Signals.Aspects.CommunicationChannels.MsSql/Processors/BrokerProcessor.cs>)
- [LongPollingProcessor.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src-extensibility/05%20Aspects/08%20Communication%20channels/Signals.Aspects.CommunicationChannels.MsSql/Processors/LongPollingProcessor.cs>)
- [BackgroundApplicationBootstrapConfiguration.cs](<https://github.com/EmitKnowledge/Signals/blob/fc656e85364975ec02df0706f46a5965cea4bc6a/src/15%20Hosting/Signals.Core.Background/Configuration/Bootstrapping/BackgroundApplicationBootstrapConfiguration.cs>)

## Relevant Wiki references

- [Communication channels](https://github.com/EmitKnowledge/Signals/wiki/2.8-Communication-channels)
- [Distributed process](https://github.com/EmitKnowledge/Signals/wiki/1.3-Distributed-process)
- [Configuration reference and examples](https://github.com/EmitKnowledge/Signals/wiki/6.-Configuration-reference-and-examples)
