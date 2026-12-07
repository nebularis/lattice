<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Messaging patterns, .NET idiosyncrasies and hosting environments across the .NET messaging libraries

2026-12-07

We read the source of Rebus, MassTransit 8, NServiceBus, Wolverine, Brighter, DotNetCore.CAP and the Dapr .NET SDK, and of the broker clients a layer of our own would sit on, RabbitMQ.Client 7, RabbitMQ.Stream.Client and Azure.Messaging.ServiceBus, to explain how each realises the usual messaging patterns, which features of .NET each leans on, and what changes when each runs inside IIS, as a self-hosted process or in a container. Part A takes twenty-five patterns in turn, from the envelope to the gateway between brokers, and ends each with a table and what our own layer would have to write to match. Part B explains the .NET mechanisms the libraries depend on, such as `async` and `await`, ambient context, the default container, the generic host, reflection and source generation, and what each means for F# and for generated code. Part C treats hosting and containment as patterns of their own, with each library's start, stop, health and single-instance assumptions. Part D sets the patterns against the libraries in one matrix, characterises each library's design centre, and relates both to LATTICE's requirements in [note 01](01-lattice-runtime-requirements.md) and to a model-driven generator. Four readings stand out. The libraries differ less in which patterns they offer than in where the state of each pattern lives, the broker, a table of the library's own, or process memory. Topology, type identity and the envelope are conventions in MassTransit, NServiceBus and Rebus, and explicit data in Brighter, Wolverine's explicit mode and NServiceBus's Azure Service Bus transport. Every library's single-instance work, an outbox relay, a timeout poller or a durability agent, assumes a lock or election it provides itself or leaves to the deployment. And no library speaks a RabbitMQ super stream as a single active consumer, which the stream client does directly.

This is a research note. It decides nothing.

Every statement about a library cites a numbered reference to a repository at a tag and a path, or to a page read on 2026-12-07. We cloned each repository read-only and never built or ran code from it, so a statement about behaviour is a reading of code and not an observed run, and we say so where it matters. A statement marked **hypothesis** is our inference. "Not found" means we looked in the source named and did not find it, which is weaker than absence.

## Contents

- [Versions read](#versions-read)
- [Part A. The patterns](#part-a-the-patterns)
  - [A1. Message, command, event and the envelope](#a1-message-command-event-and-the-envelope)
  - [A2. Point-to-point send and competing consumers](#a2-point-to-point-send-and-competing-consumers)
  - [A3. Publish and subscribe, and subscriptions as broker topology](#a3-publish-and-subscribe-and-subscriptions-as-broker-topology)
  - [A4. Routing](#a4-routing)
  - [A5. Request and reply, and direct reply-to](#a5-request-and-reply-and-direct-reply-to)
  - [A6. The consume pipeline](#a6-the-consume-pipeline)
  - [A7. Handler discovery and registration](#a7-handler-discovery-and-registration)
  - [A8. Retry, redelivery, back-off, circuit breaker and rate limiter](#a8-retry-redelivery-back-off-circuit-breaker-and-rate-limiter)
  - [A9. Dead letters, error queues, poison messages and replay](#a9-dead-letters-error-queues-poison-messages-and-replay)
  - [A10. Idempotent consumer, inbox and "exactly once"](#a10-idempotent-consumer-inbox-and-exactly-once)
  - [A11. Transactional outbox](#a11-transactional-outbox)
  - [A12. Unit of work per message and the transactional session](#a12-unit-of-work-per-message-and-the-transactional-session)
  - [A13. Saga and process manager](#a13-saga-and-process-manager)
  - [A14. Routing slip](#a14-routing-slip)
  - [A15. Claim check and large messages](#a15-claim-check-and-large-messages)
  - [A16. Scheduling, deferral and timeouts](#a16-scheduling-deferral-and-timeouts)
  - [A17. Ordering](#a17-ordering)
  - [A18. Concurrency limits, prefetch and back-pressure](#a18-concurrency-limits-prefetch-and-back-pressure)
  - [A19. Topology provisioning](#a19-topology-provisioning)
  - [A20. Serialisation, contract versioning, raw bodies and CloudEvents](#a20-serialisation-contract-versioning-raw-bodies-and-cloudevents)
  - [A21. Multi-tenancy and several buses in one process](#a21-multi-tenancy-and-several-buses-in-one-process)
  - [A22. Observability](#a22-observability)
  - [A23. Testing](#a23-testing)
  - [A24. Mediator in process and the modular monolith](#a24-mediator-in-process-and-the-modular-monolith)
  - [A25. Further patterns](#a25-further-patterns)
- [Part B. .NET idiosyncrasies](#part-b-net-idiosyncrasies)
- [Part C. Hosting and containment environments](#part-c-hosting-and-containment-environments)
- [Part D. Reading across](#part-d-reading-across)
- [What we could not establish](#what-we-could-not-establish)
- [Corrections our reading implies for notes 02 to 06](#corrections-our-reading-implies-for-notes-02-to-06)
- [References](#references)

## Versions read

| Solution | Version read | Commit | References |
|---|---|---|---|
| Rebus | core 8.11.0, Rebus.RabbitMq 11.0.0, Rebus.AzureServiceBus 10.7.1, Rebus.AmazonSQS 8.1.0, Rebus.SqlServer 8.4.1, Rebus.PostgreSql 9.1.1, Rebus.ServiceProvider 10.8.0, Rebus.Async 10.0.0, Rebus.TestHelpers 9.3.0, Rebus.TransactionScopes 7.0.1, Rebus.OpenTelemetry 1.5.0, Rebus.CircuitBreaker 0.0.5 | `965a379` for core, each package at its tag | [1] to [12] |
| MassTransit | 8.5.12, the last Apache-2.0 release we found, and its documentation as the repository held it on 2026-03-12 | `d9f61f7`, documentation at `e8ecd6de9` | [13], [14] |
| NServiceBus | 10.2.10, NServiceBus.RabbitMQ 11.2.2, NServiceBus.Transport.AzureServiceBus 6.6.2, NServiceBus.AmazonSQS 9.1.1 | `7df39b7`, `477750e`, `e105cc4`, `088892f` | [15] to [24] |
| Wolverine | 7.0.0-rc.7, the release candidate on `main`. The last stable release is 6.67.1, which we did not read | `8b2febf` | [25], [26] |
| Brighter | 10.8.2 | `d79d5cd` | [27] |
| DotNetCore.CAP | 10.1.0 | `601a52a` | [28] |
| Dapr | .NET SDK 1.19.1, and the RabbitMQ pub/sub component of components-contrib 1.16.0 | `70499eb`, `635fe87` | [29], [30] |
| Broker clients | RabbitMQ.Client 7.3.0, RabbitMQ.Stream.Client 1.13.0, Azure.Messaging.ServiceBus 7.20.1 (sparse checkout of its `src`). AWSSDK.SQS and AWSSDK.SimpleNotificationService were not read as source, and their behaviour is cited from the AWS service documentation | `04db999`, `0159127`, tag `Azure.Messaging.ServiceBus_7.20.1` | [31] to [33], [45] to [48] |
| .NET hosting | `Microsoft.Extensions.Hosting` at `dotnet/runtime` v10.0.0 | tag | [34] |

We read Wolverine at a release candidate because the other notes in this folder did so and because 7.0 changes defaults we discuss, such as pre-generated code in production (A7). Where a 6.x behaviour differs and matters, we did not check it.

## Part A. The patterns

Each section defines the pattern, states the failure it guards against, describes how each solution realises it, and ends with a table and what our own thin layer over the broker clients would have to implement. "Our own layer" means a library we would write over RabbitMQ.Client, RabbitMQ.Stream.Client, Azure.Messaging.ServiceBus and the AWS SDK, as note 05 section 2.6 describes. Dapr and CAP appear where they realise a pattern differently.

### A1. Message, command, event and the envelope

**Definition.** A message is a unit of data sent between components through a channel (Enterprise Integration Patterns, "Message"). A command asks one receiver to do something and has exactly one logical owner, and an event states that something happened and may have any number of subscribers. The envelope is the metadata around the body, such as an identity, a correlation identifier linking messages of one conversation, a causation identifier naming the message that caused this one, a type, a content type and a reply address. The failure it guards against is a receiver that cannot tell what a body is, which conversation it belongs to, or whether it has seen it before.

**Rebus.** The envelope is a set of string headers with the prefix `rbs2-`, among them `rbs2-msg-id`, `rbs2-msg-type`, `rbs2-corr-id`, `rbs2-in-reply-to`, `rbs2-corr-seq`, `rbs2-return-address`, `rbs2-content-type`, `rbs2-intent` (`p2p` or `pub`) and `rbs2-deferred-until` [1, `Rebus/Messages/Headers.cs` lines 14 to 141]. The type header is written by `AssignDefaultHeadersStep` from an `IMessageTypeNameConvention`, whose default writes the type's "simple assembly-qualified name", that is `Namespace.Type, Assembly` without version [1, `Rebus/Pipeline/Send/AssignDefaultHeadersStep.cs` line 87, `Rebus/Serialization/SimpleAssemblyQualifiedMessageTypeNameConvention.cs` lines 12 to 14]. On receive, the serialiser resolves that string with `Type.GetType` and fails with a `FormatException` if the type is unknown [1, `Rebus/Serialization/Json/JsonSerializer.cs` lines 132 to 139]. Rebus has no command and event types. The distinction is the verb, `Send` or `Publish`, and the `rbs2-intent` header. Correlation flows from the incoming message to outgoing ones through `FlowCorrelationIdStep` [1, `Rebus/Config/RebusConfigurer.cs` line 366]. There is no causation header separate from `rbs2-in-reply-to`.

**MassTransit 8.** The default serialiser writes a JSON envelope with `messageId`, `requestId`, `correlationId`, `conversationId`, `initiatorId`, `sourceAddress`, `destinationAddress`, `responseAddress`, `faultAddress`, `messageType` (an array), `message`, `expirationTime`, `sentTime`, `headers` and `host` [13, `src/MassTransit/Serialization/JsonMessageEnvelope.cs` lines 137 to 157]. `messageType` lists URNs of the form `urn:message:Namespace:Type` for the concrete type and every interface and base type it implements [13, `src/MassTransit.Abstractions/MessageUrn.cs` line 15], and a `[MessageUrn]` attribute overrides the URN [13, `src/MassTransit.Abstractions/Attributes/MessageUrnAttribute.cs`]. Transport headers carry `MT-` prefixed values such as `MT-Fault-ExceptionType` and `MT-Redelivery-Count` [13, `src/MassTransit.Abstractions/MessageHeaders.cs` lines 11 to 156]. `InitiatorId` names the message that caused this one, so MassTransit carries causation. Messages are any class, record or interface. Commands and events are distinguished by verb and by convention of naming, not by type.

**NServiceBus.** Headers are prefixed `NServiceBus.`, among them `NServiceBus.MessageId`, `NServiceBus.CorrelationId`, `NServiceBus.ConversationId`, `NServiceBus.RelatedTo` (the causing message), `NServiceBus.MessageIntent`, `NServiceBus.ReplyToAddress`, `NServiceBus.EnclosedMessageTypes`, `NServiceBus.TimeSent` and the W3C `traceparent`, `tracestate` and `baggage` [15, `src/NServiceBus.Core/Headers.cs` lines 11 to 263]. `EnclosedMessageTypes` is the assembly-qualified name of the type and each type in its hierarchy, joined by `;`, version and public key token included [15, `src/NServiceBus.Core/Unicast/Messages/MessageMetadata.cs` lines 52 to 61, `src/NServiceBus.Core/Pipeline/Outgoing/SerializeMessageConnector.cs` line 38]. Commands and events are distinguished by marker interfaces `ICommand` and `IEvent` or by unobtrusive conventions configured in code [15, `src/NServiceBus.Core/Conventions/Conventions.cs` lines 28 to 118], and the framework refuses to publish a command or send an event to more than one logical owner. Version 10 adds an `IEnvelopeHandler` that unwraps a foreign envelope from raw headers and body before the pipeline runs [15, `src/NServiceBus.Core/Envelopes/IEnvelopeHandler.cs`].

**Wolverine.** The `Envelope` maps to headers named in `EnvelopeConstants`, among them `id`, `correlation-id`, `conversation-id`, `causation-id`, `parent-id`, `message-type`, `saga-id`, `tenant-id`, `group-id`, `deduplication-id`, `partition-key`, `reply-uri` and `attempts` [25, `src/Wolverine/EnvelopeConstants.cs` lines 5 to 49]. On RabbitMQ the identity, correlation, content type, type and expiry go to the AMQP properties `message_id`, `correlation_id`, `content_type`, `type` and `expiration` rather than headers [25, `src/Transports/RabbitMQ/Wolverine.RabbitMQ/Internal/RabbitMqEnvelopeMapper.cs` lines 34 to 65]. The type name is chosen by an ordered list of strategies, a `[MessageIdentity]` attribute first and the CLR full name last, held in a static field shared by the whole process [25, `src/Wolverine/Util/WolverineMessageNaming.cs` lines 138 to 146]. Commands and events are not distinguished by type.

**Brighter.** A `Message` is a `MessageHeader` and a `MessageBody`. The header carries `MessageId`, `CorrelationId`, `MessageType` (an enum with values such as command, event and quit), `Topic`, `ReplyTo`, `PartitionKey`, `ContentType`, `HandledCount`, `Delayed`, the CloudEvents attributes `Source`, `Type`, `Subject`, `DataSchema`, `SpecVersion` and `TimeStamp`, and `TraceParent` and `TraceState` [27, `src/Paramore.Brighter/MessageHeader.cs` lines 162 to 379]. Requests are typed by interface, `ICommand` and `IEvent`, and the verb `Send` reaches one handler while `Publish` reaches many [27, `src/Paramore.Brighter/ICommand.cs`, `IEvent.cs`]. A message mapper per request type, written by the developer or the default JSON one, turns a request into a message and back [27, `src/Paramore.Brighter/IAmAMessageMapper.cs`]. The default channel is a Datatype Channel in the book's sense, one request type per subscription, so no type name needs to travel, and a `MapRequestType` function can choose a type per message from, for example, the CloudEvents type [27, `src/Paramore.Brighter/Subscription.cs` lines 69 to 89].

**CAP.** Headers are `cap-msg-id`, `cap-msg-name`, `cap-msg-group`, `cap-msg-type`, `cap-corr-id`, `cap-corr-seq`, `cap-callback-name`, `cap-senttime`, `cap-delaytime`, `cap-exception` and `traceparent` [28, `src/DotNetCore.CAP/Messages/Headers.cs` lines 18 to 94]. The message name is a string the publisher chooses, so the wire carries a topic and no CLR type.

**Dapr.** A published message is wrapped in a CloudEvents structured JSON document by the sidecar unless the publisher sets the metadata `rawPayload` to `true`, which the Dapr documentation says disables tracing, deduplication by message id and content type features built on the CloudEvents schema [72].

**Our own layer.** The studio's envelope is the AMQP basic properties, a dozen application headers and, for events, CloudEvents attributes as `cloudEvents:` headers (note 01, section 2.2). A layer of our own writes what we declare and nothing else.

| | Identity | Correlation and causation | Type on the wire | Command and event distinction |
|---|---|---|---|---|
| Rebus | `rbs2-msg-id` | correlation and in-reply-to | `Namespace.Type, Assembly` | verb only |
| MassTransit 8 | `messageId` in a JSON envelope | correlation, conversation, initiator | `urn:message:Namespace:Type` list | verb only |
| NServiceBus | `NServiceBus.MessageId` | correlation, conversation, related-to | assembly-qualified names joined by `;` | marker interfaces or conventions, enforced |
| Wolverine | `id` or AMQP `message_id` | correlation, conversation, causation, parent | full name or `[MessageIdentity]` alias | verb only |
| Brighter | `MessageId`, CloudEvents `id` | correlation | none needed on a Datatype Channel, CloudEvents `type` | interfaces and verb |
| CAP | `cap-msg-id` | correlation and sequence | a chosen name | none |
| Dapr | CloudEvents `id` | trace context | CloudEvents `type` | none |
| Own layer | what we declare | what we declare | what we declare | by contract |

To match, our layer would need a typed header codec per message kind generated from the contract, and a rule for causation, which the studio's write command partly carries as `id` and `sender`.

### A2. Point-to-point send and competing consumers

**Definition.** Point-to-point delivers each message to exactly one receiver (Enterprise Integration Patterns, "Point-to-Point Channel"). Competing consumers are several receivers on one channel, each message going to one of them, so throughput scales by adding receivers [49]. The failure it guards against is a single slow receiver and a single point of failure. The price is that order across messages is lost (A17).

All solutions realise this with the broker's queue. RabbitMQ delivers each message on a queue to one consumer and redelivers an unacknowledged message when the channel closes. Azure Service Bus locks a message for a peek-lock receiver for a lock duration, one minute by default, renewable by the client [44]. SQS hides a received message for a visibility timeout, 30 seconds by default [45]. Each library sends to a queue by an address it resolves, and runs several receivers by running several processes.

**Rebus** sends to an address from its `TypeBasedRouter`, mapped per type, per assembly or per namespace [1, `Rebus/Routing/TypeBased/TypeBasedRouter.cs`]. On RabbitMQ it publishes to a direct exchange, `RebusDirect` by default, with the queue name as routing key, and binds each input queue to that exchange under its own name [2, `Rebus.RabbitMq/Config/RabbitMqOptionsBuilder.cs` line 20, `Rebus.RabbitMq/RabbitMq/RabbitMqTransport.cs` line 417]. **MassTransit** sends to an endpoint address, and on RabbitMQ each receive endpoint is a queue with an exchange of the same name bound to it [14, `doc/content/3.documentation/6.transports/2.rabbitmq.md`]. **NServiceBus** routes a command to a logical endpoint configured in code with `RouteToEndpoint` and lets the transport map it to a queue [15, `src/NServiceBus.Core/Routing`]. **Wolverine** routes by explicit publishing rules or by convention (A4) and sends to a queue, an exchange or a topic endpoint [25, `src/Transports/RabbitMQ/Wolverine.RabbitMQ/Internal/RabbitMqTransportExpression.cs`]. **Brighter** posts to a `Publication` keyed by a topic, a routing key on RabbitMQ, and consumes through a `Subscription` that names the channel and the number of performers [27, `src/Paramore.Brighter/Publication.cs`, `Subscription.cs` line 107]. **CAP** has no point-to-point send. Every message is published to a topic and each consumer group gets a copy (A3).

| | Address model | Competing consumers |
|---|---|---|
| Rebus | queue name via a type router | yes, by processes on one queue |
| MassTransit 8 | endpoint URI | yes |
| NServiceBus | logical endpoint name | yes, and endpoint instances share a queue |
| Wolverine | endpoint URI from routing rules | yes |
| Brighter | topic and channel | yes, performers within a process and processes |
| CAP | topic and group | within a group only |
| Own layer | queue name from the contract | yes |

Our layer gets this from the broker directly. What it adds is the address table, which the studio already keeps in its topology contract.

### A3. Publish and subscribe, and subscriptions as broker topology

**Definition.** Publish and subscribe delivers a copy of each event to every interested subscriber (Enterprise Integration Patterns, "Publish-Subscribe Channel"). A subscription is a durable statement that a subscriber wants a kind of event, and the failure it guards against is a publisher that must know its subscribers. The question that separates libraries is where subscriptions are stored and who creates the broker objects that hold them.

**On RabbitMQ.** Rebus publishes to a topic exchange, `RebusTopics` by default, with the topic named after the concrete type's simple assembly-qualified name, and subscribing binds the subscriber's input queue to that exchange under that topic [2, `Rebus.RabbitMq/Config/RabbitMqOptionsBuilder.cs` line 25, `RabbitMqTransport.cs` lines 1151 to 1181, 1, `Rebus/Topic/DefaultTopicNameConvention.cs` line 18]. A publish names one topic, the concrete type's [1, `Rebus/Bus/RebusBus.cs` lines 206 to 247], so a subscriber to a base type does not receive a derived event unless it subscribes to the derived one. MassTransit creates a fanout exchange per message type named `Namespace:Type`, binds the exchange of each base type and interface to it, and binds each consuming endpoint's exchange to the type exchanges it consumes [14, `6.transports/2.rabbitmq.md`, `2.configuration/6.topology/1.message.md`]. NServiceBus's conventional topology does the same, a fanout exchange per type with exchange-to-exchange bindings that follow `BaseType` and `GetInterfaces()`, and offers a direct topology over a topic exchange for existing systems [16, `src/NServiceBus.Transport.RabbitMQ/Routing/ConventionalRoutingTopology.cs` lines 35 to 131, `DirectRoutingTopology.cs`]. Wolverine declares only what its configuration names, exchanges and bindings through `DeclareExchange` and `BindExchange`, or a convention per message type when `UseConventionalRouting` is called [25, `RabbitMqTransportExpression.cs`]. Brighter declares the exchange and queue a subscription names and binds by routing key [27, `src/Paramore.Brighter.MessagingGateway.RMQ.Async/ExchangeConfigurationHelper.cs`]. CAP uses one topic exchange, `cap.default.router`, and one queue per consumer group bound by message name [28, `src/DotNetCore.CAP.RabbitMQ/CAP.RabbiMQOptions.cs` lines 34 to 65]. Dapr's RabbitMQ component declares a fanout exchange per topic and a queue per consumer id [30, `pubsub/rabbitmq/metadata.go` lines 59 to 86].

**On Azure Service Bus.** Topics and subscriptions are broker objects. MassTransit creates a topic per message type and a subscription per consuming endpoint that auto-forwards to the endpoint's queue [14, `6.transports/3.azure-service-bus.md` line 118]. NServiceBus 6 defaults to a topic per event type with subscriptions forwarding to the endpoint queue, and its mapping from event types to topics is a serialisable `TopologyOptions` object with a JSON source-generated context, so the topology can be read from a file [17, `src/Transport/EventRouting/TopicTopology.cs` lines 36 to 48, `TopologyOptions.cs` lines 11 to 71, `TopologyOptionsSerializationContext.cs`]. Rebus uses a topic per type name and a subscription per input queue with forwarding [3, `Rebus.AzureServiceBus/AzureServiceBus/AzureServiceBusTransport.cs`].

**On SQS and SNS.** SQS has no publish and subscribe, so libraries publish to an SNS topic and subscribe an SQS queue to it. MassTransit uses SNS to route published messages to SQS queues, a topic per message type [14, `6.transports/4.amazon-sqs.md` lines 19 to 84]. NServiceBus maps event types to SNS topics, with a mapping table for polymorphic subscriptions [18, `src/NServiceBus.Transport.SQS/Configure/EventToTopicsMappings.cs`, `TopicCache.cs`]. Rebus.AmazonSQS has no SNS integration (note 03, section 7). Wolverine and Brighter have SNS transports [25, `src/Transports/AWS`, 27, `src/Paramore.Brighter.MessagingGateway.AWSSQS`]. CAP's AWS transport publishes to an SNS topic per message name and consumes from one SQS queue per consumer group, subscribed to those topics with protocol `sqs` [28, `src/DotNetCore.CAP.AmazonSQS/ITransport.AmazonSQS.cs` line 60, `AmazonSQSConsumerClient.cs` lines 90, 207 and 263 to 278], and its package depends on both AWS SDK packages [95].

**Subscription storage.** On these three brokers no library keeps subscriptions in a table of its own, since the bindings and subscriptions are the store. Rebus and NServiceBus keep subscription storage for transports without native publish and subscribe, which we did not examine.

| | RabbitMQ topology | Service Bus topology | SNS and SQS | Polymorphic delivery |
|---|---|---|---|---|
| Rebus | one topic exchange, routing key per concrete type | topic per type | none in Rebus.AmazonSQS | no, concrete type only |
| MassTransit 8 | fanout exchange per type, exchange-to-exchange for hierarchy | topic per type, forwarding subscriptions | SNS topic per type | yes, by topology |
| NServiceBus | fanout exchange per type, or direct over a topic exchange | topic per event, from serialisable options | SNS topic per event, mapping table | yes, by topology or mapping |
| Wolverine | what is declared, or a convention | what is declared, or a convention | what is declared, or a convention | by routing rule |
| Brighter | declared per subscription | declared per subscription | declared per subscription | no, one type per channel |
| CAP | one topic exchange, queue per group | topic and subscription per group | SNS topic per message name, SQS queue per group | no |
| Dapr | fanout exchange per topic | topic per topic | topic per topic | no |
| Own layer | as the contract states | as declared | as declared | as declared |

Our layer would hold the subscriptions in the topology contract, as the studio does, and needs a declaration step (A19). Polymorphic delivery by type hierarchy is a .NET convention our contract does not need, since the studio routes by routing key and CloudEvents type.

### A4. Routing

**Definition.** Routing decides the destination of a message. Static routing fixes a destination per message kind in configuration. Convention routing derives it from the type. Topic routing lets the broker match a routing key against binding patterns. Content-based routing reads the message to choose (Enterprise Integration Patterns, "Content-Based Router"). Polymorphic routing delivers by type hierarchy. The failure it guards against is coupling the sender to a destination, and the risk it introduces is a destination nobody can see without running the code.

**Rebus** routes sends statically through `TypeBasedRouter`, with `Map`, `MapAssemblyOf`, `MapAssemblyNamespaceOf` and `MapFallback` [1, `Rebus/Routing/TypeBased/*.cs`], and publishes by topic. A custom `IRouter` can route by content. **MassTransit** sends to an explicit address or through `EndpointConvention.Map<T>`, publishes by type and relies on the broker for polymorphism, and offers routing-key and topic exchanges on RabbitMQ through send topology configuration [14, `2.configuration/6.topology`]. **NServiceBus** routes commands statically with `RouteToEndpoint` per type, assembly or namespace, and events by the transport's topology [15, `src/NServiceBus.Core/Routing`]. **Wolverine** routes by rules, `PublishMessage<T>().ToRabbitExchange(...)` or `ToRabbitQueue(...)`, by a convention per type, or to local queues, and a routing rule can match by namespace or assembly [25, `RabbitMqSubscriberConfiguration.cs`, `RabbitMqMessageRoutingConvention.cs`]. It also routes by a partition key to a set of sharded endpoints (A17). **Brighter** routes by the topic on a publication and lets a `Subscription` choose the request type per message with `MapRequestType` [27, `Subscription.cs` line 89]. **CAP** routes by name only. **Dapr** adds declarative routing rules in a subscription that match CloudEvents attributes with expressions [71].

| | Static | Convention | Topic or routing key | Content-based | Polymorphic |
|---|---|---|---|---|---|
| Rebus | type router | assembly or namespace | via topics | custom router | no |
| MassTransit 8 | endpoint convention | endpoint names from types | RabbitMQ send topology | by consumer filter or a custom pipe | yes |
| NServiceBus | `RouteToEndpoint` | assembly or namespace | direct topology | by a behaviour | yes |
| Wolverine | publishing rules | conventional routing | yes | by rule predicates | by rule |
| Brighter | publication topic | none | yes | `MapRequestType` | no |
| Dapr | component and topic | none | none | rule expressions on CloudEvents attributes | no |
| Own layer | contract table | none | routing key computed by the sender | by code | none |

The studio computes its write routing key from the workspace id (note 01, section 2.2), which is content-based routing by the sender. Our layer has it already, and a library would need a send hook to set the routing key per message, which Rebus, MassTransit, Wolverine and Brighter expose in their send pipelines (A6).

### A5. Request and reply, and direct reply-to

**Definition.** Request and reply sends a request with a return address and a correlation identifier and waits for a reply on that address (Enterprise Integration Patterns, "Request-Reply", "Return Address", "Correlation Identifier"). RabbitMQ's direct reply-to lets a requester consume replies from the pseudo-queue `amq.rabbitmq.reply-to` on its own channel without declaring a queue, and the reply is lost if the requester's channel has gone [38]. The failure the pattern guards against is a caller that cannot match an answer to its question, and its own failure mode is a requester that waits on state another process holds.

**Rebus.** `IBus.Reply` sends to the `rbs2-return-address` of the incoming message. Awaiting a reply in code needs Rebus.Async, whose `SendRequest` stores a `TaskCompletionSource` in a `ConcurrentDictionary` held in a static field and completes it when a message with the matching `rbs2-in-reply-to` arrives [8, `Rebus.Async/AsyncBusExtensions.cs` line 23, `Internals/ReplyHandlerStep.cs` lines 25 to 53]. If the reply lands in another process that competes on the same input queue, that process has no entry, logs a warning and passes the message to the ordinary pipeline. Replies therefore need a queue per instance. We found no use of direct reply-to in Rebus.RabbitMq.

**MassTransit 8.** `IRequestClient<T>` sends with a `RequestId` and a response address and awaits the response by correlation. On RabbitMQ, version 8.5.12 also supports direct reply-to, through `CreateReplyToClientFactory` and `SetRabbitMqReplyToRequestClientFactory`, and a responder that sees a `reply_to` property answers to `amq.rabbitmq.reply-to` with the routing key it was given [13, `src/Transports/MassTransit.RabbitMqTransport/RabbitMqRequestClientExtensions.cs` lines 14 to 27, `RabbitMqTransport/RabbitMqSendTransportContext.cs` lines 76 to 257, `RabbitMqExchangeNames.cs` line 5].

**NServiceBus** replies to `NServiceBus.ReplyToAddress` and has callbacks in a separate package, which reply to an instance-specific queue. We did not read the callbacks package.

**Wolverine.** `IMessageBus.InvokeAsync<T>` sends and awaits a reply, which by default comes back to a per-node reply queue the transport declares, and `DisableSystemRequestReplyQueueDeclaration` turns that declaration off [25, `RabbitMqTransportExpression.cs`].

**Brighter.** `Call` sends a request and blocks for a reply on a reply channel named in the header's `ReplyTo` [27, `src/Paramore.Brighter/ICall.cs`, `IAmACommandProcessor.cs`]. The Mediator package's `RequestAndReactionAsync` waits for a reply event as a workflow step [27, `src/Paramore.Brighter.Mediator/Tasks.cs` line 154].

**Dapr** offers service invocation through the sidecar for synchronous calls, not request and reply over a broker.

**Our own layer.** The studio's writes path uses direct reply-to through a stream, with `correlation_id` set to the command id (note 01, section 2.2). RabbitMQ.Client 7 consumes `amq.rabbitmq.reply-to` like any queue in no-ack mode [38].

| | Mechanism | Reply matching state | Direct reply-to |
|---|---|---|---|
| Rebus | return address header | process memory, static dictionary in Rebus.Async | not found |
| MassTransit 8 | response address, request id | process memory per client | yes |
| NServiceBus | reply address, callbacks package | instance queue | not read |
| Wolverine | reply URI, per-node reply queue | process memory | not found |
| Brighter | `ReplyTo` header, reply channel | process memory | not found |
| Own layer | `reply_to` and `correlation_id` | process memory | yes, with the raw client |

Every library holds the awaiting side in process memory, so a requester that restarts loses its pending replies (Part C, in-memory state). Our layer would match replies by `correlation_id` in a dictionary per process, as each library does, and would have to decide what a lost reply means for a write the stream has already carried.

### A6. The consume pipeline

**Definition.** A consume pipeline is a chain of steps around the handler, each doing one concern such as deserialising, opening a scope, retrying, logging or committing. Its usual names are pipes and filters (Enterprise Integration Patterns, "Pipes and Filters"), middleware, and in NServiceBus behaviours. The failure it guards against is each handler repeating cross-cutting code, and its risk is an order of steps nobody states.

**Rebus.** The pipeline is a list of incoming and outgoing steps built in `RebusConfigurer`. The default incoming order is retry, deferred-message handling, data bus hydration, deserialisation, routing slips, handler activation, saga loading and dispatch, and the outgoing order is default headers, correlation flow, automatic headers, serialisation, validation and send [1, `Rebus/Config/RebusConfigurer.cs` lines 356 to 370]. A step implements `IIncomingStep.Process(context, next)`, and `PipelineStepInjector` inserts one before or after a named step type [1, same file lines 130 to 133].

```csharp
// Example: insert a step after deserialisation (Rebus)
o.Decorate<IPipeline>(c => new PipelineStepInjector(c.Get<IPipeline>())
    .OnReceive(new ExampleValidationStep(), PipelineRelativePosition.After,
               typeof(DeserializeIncomingMessageStep)));
```

**MassTransit 8.** Pipes are composed of filters, `IFilter<TContext>` with `Send(context, next)` and `Probe`, and middleware is added with `Use...` extension methods on configurators, among them `UseMessageRetry`, `UseDelayedRedelivery`, `UseScheduledRedelivery`, `UseCircuitBreaker`, `UseRateLimit`, `UseConcurrencyLimit`, `UseKillSwitch`, `UseInMemoryOutbox`, `UseMessageScope`, `UseTimeout`, `UseTransaction` and `UseConsumeFilter` [13, `src/MassTransit/Configuration/*ConfigurationExtensions.cs`]. The order is the order of configuration calls on the endpoint, which a reader must reconstruct from code. `IPipe.Probe` lets the configured pipe describe itself.

**NServiceBus.** The pipeline has stages, each with a context type, `ITransportReceiveContext`, `IIncomingPhysicalMessageContext`, `IIncomingLogicalMessageContext`, `IInvokeHandlerContext`, and connectors between stages. A behaviour derives from `Behavior<TContext>` and is registered with `endpointConfiguration.Pipeline.Register` before or after named steps, and the pipeline model is built once at start [15, `src/NServiceBus.Core/Pipeline/Behavior.cs`, `PipelineModelBuilder.cs`, `RegisterStep.cs`]. Recoverability and the outbox are fork connectors in this pipeline (A9, A11).

**Wolverine.** Middleware is code. Classes with `Before`, `After` or `Finally` methods, policies and attributes are woven into a generated handler adapter, so the "pipeline" for each message type is a C# method Wolverine writes [25, `src/Wolverine/Middleware`, `src/Wolverine/Runtime/Handlers`]. The order is visible in the generated code, which can be exported and committed (A7).

**Brighter.** The pipeline is built from attributes on the handler's `Handle` method, each with a `step` number and a `timing` of before or after, such as `[RequestLogging]`, `[UseResiliencePipeline]`, `[UseInbox]`, `[TimeoutPolicy]` and `[FallbackPolicy]` [27, `src/Paramore.Brighter/RequestHandlerAttribute.cs` line 48, `Policies/Attributes`, `Inbox/Attributes`]. The order is stated on the handler.

```csharp
// Example: a Brighter handler with an explicit pipeline order
[UseInbox(step: 0, contextKey: typeof(ExampleHandler), onceOnly: true)]
[UseResiliencePipeline("ExampleRetry", step: 1)]
public override ExampleCommand Handle(ExampleCommand command) { /* ... */ return base.Handle(command); }
```

**CAP** has one `ISubscribeFilter` with executing, executed and exception callbacks [28, `src/DotNetCore.CAP/Internal/Filter/ISubscribeFilter.cs`]. **Dapr** puts middleware in the sidecar as components.

| | Unit | How added | Where order is stated |
|---|---|---|---|
| Rebus | step | injector relative to a step type | `RebusConfigurer` defaults plus injections |
| MassTransit 8 | filter | `Use...` on a configurator | call order in configuration |
| NServiceBus | behaviour per stage | `Pipeline.Register` with before and after | step dependencies, resolved at start |
| Wolverine | generated frames | middleware classes, policies, attributes | generated code |
| Brighter | attribute handler | attributes with `step` and `timing` | the handler's attributes |
| CAP | one filter | registration | fixed |
| Own layer | function composition | code we generate | the generator's input |

Our layer could compose a pipeline as functions in a fixed, generated order, which is close to Brighter's explicit steps and Wolverine's generated method without their machinery.

### A7. Handler discovery and registration

**Definition.** Discovery finds the handlers for each message type. It can be explicit registration in code, assembly scanning by reflection at start, a naming convention, or source generation at compile time. The failure it guards against is a forgotten registration, and its own risk is that what runs is decided by what happens to be in the loaded assemblies.

**Rebus** registers handlers in the container with `AddRebusHandler<T>` or scans with `AutoRegisterHandlersFromAssemblyOf<T>` and `AutoRegisterHandlersFromAssemblyNamespaceOf<T>` [7, `Rebus.ServiceProvider/Config/ServiceCollectionExtensions.cs`]. A handler implements `IHandleMessages<T>`, and Rebus resolves every registered `IHandleMessages<T>` for the message type and its base types at dispatch.

**MassTransit 8** registers consumers with `AddConsumer<T>`, `AddConsumers(assembly)`, `AddSagaStateMachine<,>` and definitions, then `ConfigureEndpoints` creates endpoints for them by an endpoint name formatter [13, `src/MassTransit/Configuration/DefaultEndpointNameFormatter.cs`]. Registration is explicit or by scanning, and endpoint creation is by convention.

**NServiceBus 10.2** scans assemblies by default for `IHandleMessages<T>`, sagas and features. It adds source-generated registration for classes marked `[Handler]` or `[Saga]`, which yields methods such as `endpointConfiguration.Handlers.ExampleAssembly.AddAll()`, and the scanner can then be disabled. The attribute's documentation says disabling scanning "may be used to support assembly trimming and ahead-of-time compilation in a future version" [15, `src/NServiceBus.Core/HandlerAttribute.cs`]. An analyzer with code fixes applies the attributes [15, `src/NServiceBus.Core.Analyzer`].

**Wolverine** discovers by convention, classes named with the suffix `Handler` or `Consumer` and methods named `Handle`, `Handles`, `Consume` or `Consumes`, plus `[WolverineHandler]`, `IWolverineHandler` and sagas, and it can be limited to explicit types [25, `src/Wolverine/Configuration/HandlerDiscovery.cs` lines 64 to 300]. It then generates an adapter per message type. In 7.0 the production profile defaults to pre-generated code with an assertion that every generated type exists, and the core package no longer references the Roslyn compiler [25, `src/Wolverine/WolverineOptions.ProductionCodeGeneration.cs` lines 12 to 95, `src/Wolverine/Wolverine.csproj` lines 61 to 63]. A handler may be a static method, which suits F#.

**Brighter** registers handlers and mappers through `AddBrighter().AutoFromAssemblies()` or explicitly through a subscriber registry `Register<TRequest, THandler>()` and a mapper registry [27, `src/Paramore.Brighter.Extensions.DependencyInjection`, `src/Paramore.Brighter/SubscriberRegistry.cs`].

**CAP** scans the container's services and the entry assembly for methods with `[CapSubscribe("name", Group = "...")]` [28, `src/DotNetCore.CAP/Internal/IConsumerServiceSelector.Default.cs`].

**Dapr** registers topic handlers as ASP.NET Core endpoints with a `[Topic]` attribute or `MapPost(...).WithTopic(...)`, and the sidecar asks the application for its subscriptions at start [29, `src/Dapr.AspNetCore/DaprEndpointRouteBuilderExtensions.cs`].

| | Explicit | Scanning | Convention | Compile-time |
|---|---|---|---|---|
| Rebus | `AddRebusHandler<T>` | yes | interface | none |
| MassTransit 8 | `AddConsumer<T>` | yes | endpoint names | analyzers only |
| NServiceBus 10.2 | `AddHandler<T>`, generated registry | default | interface or conventions | source generator for `[Handler]` |
| Wolverine 7 | explicit type list | yes | names and methods | pre-generated adapters |
| Brighter | registries | yes | interface | none |
| CAP | none | yes | attribute | none |
| Dapr | endpoint mapping | none | attribute | none |
| Own layer | generated registration | none | none | the generator |

Our layer would register handlers in generated code, one line per contract message kind, which every library above can also accept, with scanning switched off in NServiceBus, Wolverine's explicit mode, and explicit registries in Rebus, MassTransit and Brighter.

### A8. Retry, redelivery, back-off, circuit breaker and rate limiter

**Definition.** An immediate retry calls the handler again at once in the same delivery. A delayed redelivery, also called second-level retry, returns the message to the broker to arrive again after a wait, freeing the consumer. Back-off lengthens the wait with each attempt. A circuit breaker stops consuming while a dependency fails, and a rate limiter caps the rate of handling. These guard against a transient fault becoming a lost message, and against a failing dependency being hammered. Their risk is a retry that the model of the system does not know about (note 01, section 5.5, point 4).

**Rebus.** `DefaultRetryStep` counts failures per message id in an `IErrorTracker`, in memory by default, for five delivery attempts, and moves the message to `error` after the last [1, `Rebus/Retry/Simple/RetryStrategySettings.cs` lines 14 to 29, `DefaultRetryStep.cs` lines 94 to 291]. It reads the transport's delivery count header where the transport supplies one, such as RabbitMQ's `x-delivery-count` on quorum queues [1, `DefaultRetryStep.cs` line 94, 2, `RabbitMqTransport.cs` line 715]. **Reading:** without a delivery count, the count lives in one process's memory, so with competing consumers the number of attempts can exceed the setting. Second-level retries dispatch an `IFailed<T>` to the handler, which can defer the message. Back-off and circuit breaking are in separate packages, `IBackoffStrategy` for idle polling and Rebus.CircuitBreaker at 0.0.5 [1, `RebusConfigurer.cs` line 245, 12].

**MassTransit 8.** `UseMessageRetry` retries in memory with policies such as `Immediate`, `Interval`, `Incremental` and `Exponential` and exception filters. `UseDelayedRedelivery` and `UseScheduledRedelivery` return the message to the broker with a delay through the scheduler (A16). `UseCircuitBreaker`, `UseKillSwitch` (which stops a receive endpoint when a failure rate passes a threshold), `UseRateLimit` and `UseConcurrencyLimit` complete the set [13, `src/MassTransit/Configuration/CircuitBreakerConfigurationExtensions.cs` line 16 and siblings]. Retry counts travel in `MT-Redelivery-Count` and `MT-Fault-RetryCount` [13, `MessageHeaders.cs` lines 51 to 71].

**NServiceBus.** Recoverability runs five immediate retries and three delayed retries with a ten-second increase by default, then moves the message to the error queue [15, `src/NServiceBus.Core/Recoverability/RecoverabilityComponent.cs` lines 26, 212, 213]. A custom recoverability policy is a function from the error context and configuration to an action, `ImmediateRetry`, `DelayedRetry`, `MoveToError` or `Discard` [15, `Recoverability/RecoverabilityAction.cs`, `Discard.cs`], which is close to a declarable table. Immediate retries are available only when the transport has receive transactions [15, `RecoverabilityComponent.cs` line 46]. Automatic rate limiting throttles after consecutive failures [15, `Recoverability/Settings/RateLimitSettings.cs`].

**Wolverine.** Error policies are rules from an exception type to a chain of actions, `RetryTimes`, `RetryWithCooldown`, `ScheduleRetry`, `Requeue`, `MoveToErrorQueue`, `Discard`, `PauseThenRequeue`, `AndPauseProcessing`, with jitter variants [25, `src/Wolverine/ErrorHandling/PolicyExpression.cs`], set globally, per handler or per endpoint. A listener can pause itself as a circuit breaker, and rate limits are middleware with a store [25, `src/Wolverine/RateLimiting`].

```csharp
// Example: Wolverine error policy
opts.OnException<TimeoutException>()
    .RetryWithCooldown(50.Milliseconds(), 250.Milliseconds())
    .Then.ScheduleRetry(5.Seconds(), 30.Seconds())
    .Then.MoveToErrorQueue();
```

**Brighter.** The command processor applies Polly resilience pipelines named in `[UseResiliencePipeline]` inside the process. The message pump requeues a message with a delay when a handler throws `DeferMessageAction`, rejects it to a dead letter channel on `RejectMessageAction`, and leaves it unacknowledged on `DontAckAction`, up to the subscription's `RequeueCount` with `RequeueDelay` [27, `src/Paramore.Brighter/Subscription.cs` lines 113 to 119, `Defer`, `DontAck`]. A channel that keeps failing to parse messages stops after `UnacceptableMessageLimit` [27, `Subscription.cs` line 157].

**CAP** retries a failed received message from its storage every 60 seconds up to 50 times by default [28, `src/DotNetCore.CAP/CAP.Options.cs` lines 26 to 27, `Processor/IProcessor.NeedRetry.cs`]. **Dapr** applies resiliency policies declared in YAML in the sidecar.

| | Immediate | Delayed | Count kept in | Circuit breaker | Rate limit |
|---|---|---|---|---|---|
| Rebus | yes, 5 attempts | `IFailed<T>` and defer | process memory or broker count | separate package 0.0.5 | none in core |
| MassTransit 8 | yes | scheduler or broker delay | headers | yes, and kill switch | yes |
| NServiceBus | 5 | 3 at 10 s steps | headers | automatic throttling | yes |
| Wolverine | yes | scheduled retry | envelope attempts | listener pause | yes |
| Brighter | Polly in process | requeue with delay | header `HandledCount` | Polly | Polly |
| CAP | none | storage poll | its table | none | none |
| Dapr | sidecar policies | sidecar policies | sidecar | yes | yes |
| Own layer | code | delay queue or none | headers we define | code | code |

Note 01 requires per-kind redelivery including no retry at all (requirement 10). Each library can express "no retry" for a kind, Rebus by fail-fast exceptions, MassTransit by not adding retry, NServiceBus by a policy returning `MoveToError`, Wolverine by `MoveToErrorQueue` and Brighter by `RejectMessageAction`. Our layer would carry retry as a declared table per message kind, which NServiceBus's policy function and Wolverine's rules come closest to.

### A9. Dead letters, error queues, poison messages and replay

**Definition.** A poison message fails every time. A dead letter channel takes messages the system cannot deliver or process (Enterprise Integration Patterns, "Dead Letter Channel", "Invalid Message Channel"). Replay returns a dead-lettered message to processing once the fault is fixed. The failure it guards against is a poison message blocking a queue or being lost.

The brokers differ. RabbitMQ dead-letters a message rejected without requeue, expired or over a queue length limit, to a dead-letter exchange set per queue, and adds an `x-death` header [39]. Azure Service Bus has a dead-letter subqueue per queue and subscription and moves a message there after `MaxDeliveryCount` deliveries, 10 by default, which "can't be disabled" [40]. SQS moves a message to a dead-letter queue after a redrive policy's `maxReceiveCount` [48].

**Rebus** moves a failed message to the queue `error` with an `rbs2-error-details` header and the source queue, a library-level error queue on every broker, and Rebus.AzureServiceBus can use native dead-lettering instead with `UseNativeDeadlettering` [1, `Rebus/Retry/PoisonQueues/DeadletterQueueErrorHandler.cs`, 3, `Config/AdditionalAzureServiceBusConfigurationExtensions.cs` line 22]. Replay is moving the message back, by tool or code. **MassTransit** moves faulted messages to `<queue>_error` and messages with no consumer to `<queue>_skipped`, and publishes a `Fault<T>` event [13, `src/MassTransit.Abstractions/Topology/Topology/DefaultErrorQueueNameFormatter.cs` line 6, `DefaultDeadLetterQueueNameFormatter.cs` line 6]. **NServiceBus** moves to a configured error queue with failure headers, and its platform tools retry from there. **Wolverine** moves to a dead-letter queue per endpoint or, with durable storage, to a dead-letter table that can be queried and replayed, and on RabbitMQ it can use the broker's dead-letter exchange through `CustomizeDeadLetterQueueing` and `EnableDeadLetterQueueRecovery` [25, `src/Transports/RabbitMQ/Wolverine.RabbitMQ/DeadLetterQueue.cs`, `RabbitMqTransportExpression.cs`]. **Brighter** rejects to a dead-letter channel named by `DeadLetterNamingConvention` and uses the broker's own dead-lettering where it has one [27, `src/Paramore.Brighter/DeadLetterNamingConvention.cs`, `IUseBrighterDeadLetterSupport.cs`]. **CAP** marks the row failed in its received table and offers a dashboard to retry.

| | Where failed messages go | Broker-native option | Replay |
|---|---|---|---|
| Rebus | `error` queue | Service Bus native | move back |
| MassTransit 8 | `_error`, `_skipped`, `Fault<T>` event | per transport | move back |
| NServiceBus | error queue | not default | platform tools |
| Wolverine | dead-letter queue or table | RabbitMQ DLX | query and replay from table |
| Brighter | dead-letter channel | yes where supported | requeue |
| CAP | failed rows | none | dashboard |
| Own layer | the queue's DLX as declared | yes | a tool we write |

The studio already uses the broker's dead-letter exchange `lattice.studio.dlx` with a catch-all queue (note 01, section 2.1). Our layer would declare it and write a replay tool, and every library above except NServiceBus by default can be made to use the broker's mechanism instead of its own queue.

### A10. Idempotent consumer, inbox and "exactly once"

**Definition.** An idempotent consumer handles a duplicate as if once (Enterprise Integration Patterns, "Idempotent Receiver"). An inbox records each handled message id, durably, so a duplicate is detected and skipped, ideally in the same transaction as the effect. A deduplication window bounds how long ids are kept. The failure it guards against is a redelivered message applied twice. "Exactly once" in the libraries' documentation means exactly-once effect under conditions, not exactly-once delivery, which no broker gives across a crash.

**Rebus** has no inbox. Its saga data can implement `IIdempotentSagaData`, which records handled message ids in the saga's own state [1, `Rebus/Sagas/Idempotent`]. **MassTransit** has an inbox in its transactional outbox for Entity Framework Core and MongoDB, an `InboxState` row per message id and consumer, removed after `DuplicateDetectionWindow`, 30 minutes by default [13, `src/Persistence/MassTransit.EntityFrameworkCoreIntegration/Configuration/Configuration/EntityFrameworkOutboxConfigurator.cs` line 31, `EntityFrameworkCoreIntegration/InboxCleanupService.cs` line 79]. **NServiceBus**'s outbox doubles as an inbox. On receive it looks up the message id, skips the handler if a record exists and only dispatches its stored outgoing messages, and otherwise runs the handler and stores the outgoing messages in the same storage transaction [15, `src/NServiceBus.Core/Pipeline/Incoming/TransportReceiveToPhysicalMessageConnector.cs` lines 27 to 78]. Records are kept for five days by default [15, `src/NServiceBus.Core/Reliability/Outbox/Outbox.cs` line 18]. The documentation says the outbox "simulates an atomic transaction" and that duplicates sent by an outbox endpoint "will be properly handled by deduplication in other Outbox-enabled endpoints" [19]. **Wolverine** keeps an inbox table of received envelopes in durable mode, and an explicit idempotency mode with a deduplication window of 24 hours by default [25, `src/Wolverine/DurabilitySettings.cs` lines 177, 731, `src/Wolverine/Runtime/Deduplication`]. **Brighter** has an inbox per store, applied by `[UseInbox(onceOnly: true)]` with an action on a duplicate of throw or warn [27, `src/Paramore.Brighter/Inbox/OnceOnlyAction.cs`, `src/Paramore.Brighter.Inbox.*`]. **CAP** stores every received message for retry but does not skip duplicates, so handlers must be idempotent [28, `src/DotNetCore.CAP/Persistence/IDataStorage.cs` line 32]. **Azure Service Bus** offers duplicate detection by `MessageId` within a window, 10 minutes by default [42], and SQS FIFO deduplicates within five minutes [47]. These are sender-side deduplication at the broker.

**What "exactly once" depends on.** In every library the inbox record and the effect are atomic only when both are in one database transaction, so the effect must be in the same relational store as the library's table. An effect in an RDF store, a second database or an external call is not covered (note 01, requirement 14 and section 5.2).

| | Inbox | Key | Window | Atomic with effect when |
|---|---|---|---|---|
| Rebus | none, idempotent saga data | message id | saga lifetime | saga data is the effect |
| MassTransit 8 | EF Core and MongoDB | message id and consumer | 30 min | same DbContext transaction |
| NServiceBus | outbox record | message id | 5 days | same persistence transaction |
| Wolverine | inbox table, idempotency mode | envelope id | 24 h | same database transaction |
| Brighter | inbox stores, attribute | request id and context key | store retention | same transaction if the store shares the connection |
| CAP | received table, no skip | none | none | not applicable |
| Own layer | the authoritative store's receipt | command id and digest | as declared | in the same store request |

The studio's receipts are an inbox kept in the authoritative store and keyed by the command id and a digest (note 01, requirement 16). Our layer would write the receipt in the same SPARQL Update as the effect, which no library table can join.

### A11. Transactional outbox

**Definition.** The transactional outbox writes outgoing messages to a table in the same transaction as the state change, and a relay publishes them afterwards (microservices pattern literature, "Transactional outbox"). It guards against the dual write, a state change committed without its message or a message sent without its state change. Its open questions are where the outbox lives, how the relay finds work, whether it keeps order, and what a crash between steps leaves.

**Rebus.** Outbox storage exists for SQL Server and PostgreSQL. Within a handler, `OutboxIncomingStep` opens a connection and transaction shared with the handler and commits it in the transport transaction's commit callback [5, `Rebus.SqlServer/SqlServer/Outbox/OutboxIncomingStep.cs` lines 22 to 35]. Outside a handler, `RebusTransactionScope` with `UseOutbox(connection, transaction)` writes to the same table. `OutboxForwarder` polls batches, sends each message with a short retry ladder, and marks the batch sent [5, `OutboxForwarder.cs` lines 15 to 96]. The batch query reads `SELECT TOP n ... WITH (UPDLOCK, READPAST) WHERE [Sent] = 0 ORDER BY [Id]`, so competing forwarders skip locked rows and order is by insertion within a batch but not across forwarders [5, `SqlServerOutboxStorage.cs` line 220]. The eager-send variant's query reads `WHERE [CorrelationId] = @correlationId [Sent] = 0`, missing an `AND`, which on reading would fail at the database [5, line 215]. The table stores a `MessageId` but no incoming deduplication uses it [5, `SqlServerOutboxStorage.cs` lines 47 to 57].

**MassTransit 8.** Two outboxes. The consumer outbox stores messages produced while consuming, together with the inbox row, in the consumer's `DbContext` transaction, and a delivery service sends them. The bus outbox stores messages sent outside a consumer, from a controller for example, in `OutboxMessage` rows grouped by `OutboxState`, and `BusOutboxDeliveryService` polls every `QueryDelay`, ten seconds by default, takes a lock on one outbox's state row and delivers its messages in sequence order [13, `EntityFrameworkOutboxConfigurator.cs` line 43, `EntityFrameworkCoreIntegration/BusOutboxDeliveryService.cs` lines 50 to 224]. Lock statements are generated per database provider [13, `SqlLockStatementProvider`, `OracleLockStatementProvider.cs`]. `UseInMemoryOutbox` holds messages until the consumer completes, which avoids sending on failure but is not durable.

**NServiceBus.** The outbox stores the outgoing operations with the message id in the persistence's transaction, commits, then dispatches them inline as part of handling the same incoming message and marks the record dispatched [15, `TransportReceiveToPhysicalMessageConnector.cs` lines 33 to 78]. There is no polling relay. If dispatch fails, the incoming message is retried, the record is found, and the stored operations are dispatched again. Outside a handler the transactional session does the same with a control message (A12).

**Wolverine.** In durable mode outgoing envelopes are written to its outgoing table in the handler's transaction, through middleware that enlists the database transaction of Marten or Entity Framework Core, and are sent after commit. Envelopes not confirmed are recovered by the durability agent after `OutboxStaleTime`, one hour by default, by the node that owns them or by the leader for dormant nodes [25, `src/Wolverine/DurabilitySettings.cs` lines 291 to 314, 793 to 823].

**Brighter.** `DepositPost` writes the message to the outbox inside a transaction provided by `IAmABoxTransactionProvider`, and `ClearOutbox` sends deposited messages by id after commit. `TimedOutboxSweeper` sends what was left behind and takes a distributed lock named `OutboxSweeper` so one instance sweeps [27, `src/Paramore.Brighter.Outbox.Hosting/TimedOutboxSweeper.cs` lines 51 to 260, `src/Paramore.Brighter/OutboxProducerMediator.cs`]. Outbox stores exist for SQL Server, MySQL, PostgreSQL, SQLite, Spanner, DynamoDB, Firestore and MongoDB, and lock providers for most of them [27, `src`].

```csharp
// Example: Brighter deposit then clear around a business transaction
await using var tx = await transactionProvider.GetTransactionAsync();
await repository.SaveAsync(order, tx);
var id = await commandProcessor.DepositPostAsync(new ExampleEvent(order.Id), transactionProvider);
await transactionProvider.CommitAsync();
await commandProcessor.ClearOutboxAsync(new[] { id });
```

**CAP** is built around the outbox. Publishing within `ICapTransaction`, held in an `AsyncLocal`, writes to the published table in the application's transaction, and a dispatcher sends after commit, with a retry processor that polls failed rows and can take a storage lock with `UseStorageLock` [28, `src/DotNetCore.CAP/Internal/ICapPublisher.Default.cs` lines 30 to 39, `Processor/IProcessor.NeedRetry.cs` lines 54 to 94].

**Dapr** offers an outbox for state stores. A transactional state write with outbox metadata publishes to a named pub/sub component, `outboxPublishPubsub`, in Dapr's own protocol [73].

**What a crash at each point leaves**, as we read the code:

| Crash point | Rebus | MassTransit 8 bus outbox | NServiceBus | Wolverine | Brighter | CAP |
|---|---|---|---|---|---|---|
| before commit | nothing | nothing | nothing, message redelivered | nothing | nothing | nothing |
| after commit, before send | forwarder sends later | delivery service sends later | redelivered message dispatches stored operations | durability agent recovers after stale time | sweeper sends later | retry processor sends later |
| after send, before mark | duplicate send | duplicate send | duplicate dispatch | duplicate send | duplicate send | duplicate send |

Every outbox is at least once on the send side, as note 01's model X3 states for a relay. Ordering differs. Rebus orders within a batch, MassTransit within one outbox state, Wolverine and Brighter by store query, and NServiceBus by the incoming message.

| | Where | Relay | Order | Single relay by |
|---|---|---|---|---|
| Rebus | SQL Server, PostgreSQL table | polling forwarder | by id within a batch | `UPDLOCK, READPAST` |
| MassTransit 8 | EF Core, MongoDB tables | delivery service | sequence within an outbox | row lock per outbox |
| NServiceBus | persister's outbox | inline on the incoming message | per message | the message |
| Wolverine | its outgoing table | node agents | not stated | leader and ownership |
| Brighter | many stores | clear after commit, sweeper | not stated | distributed lock |
| CAP | its published table | dispatcher, retry processor | not stated | optional storage lock |
| Dapr | state store | sidecar | not stated | sidecar |
| Own layer | the authoritative store's receipts | relay per stream | per stream sequence | declared |

Note 01 requires the outbox to be the authoritative store's own record in the same request as the change, and a relay that publishes per stream in order (requirements 14 and 15). Each library's outbox is a table of its own, so matching would mean our own relay reading receipts from the RDF or SQL store and tracking the next sequence per stream, as model X3 found correct.

### A12. Unit of work per message and the transactional session

**Definition.** A unit of work groups the effects of handling one message, the store writes and the outgoing messages, so they commit or roll back together. The transactional session extends that to code outside a handler, such as an HTTP request. The failure it guards against is a half-applied message, and in the session's case a web request that writes and publishes without an incoming message to retry.

**Rebus** has an `ITransactionContext` per message, with `OnCommit`, `OnRollback` and `OnDisposed` callbacks, and outgoing messages are sent on commit [1, `Rebus/Transport/ITransactionContext.cs`]. Outside a handler `RebusTransactionScope` creates one, and it is carried in an `AsyncLocal` [1, `Rebus/Transport/AmbientTransactionContext.cs`]. Rebus.UnitOfWork adds a per-message hook. **MassTransit** scopes each consume in a container scope and offers the consumer outbox and `UseTransaction`, which wraps consumption in a `TransactionScope` [13, `src/MassTransit/Configuration/TransactionConfiguratorExtensions.cs` line 15, `TransactionContextExtensions.cs` lines 15 to 48]. **NServiceBus** opens a synchronised storage session per message that handlers share, and the transactional session package gives the same outside a handler. It stores outgoing operations in the outbox and sends a control message, the "dispatch message", to the endpoint, which dispatches them, so that "exactly one" outcome occurs between committing and discarding [20]. A send-only endpoint needs a remote processor endpoint for that [20]. **Wolverine** wraps a handler in the database transaction of Marten or Entity Framework Core through generated middleware, with the outbox inside, and `IDbContextOutbox` or `IMessageBus` with an enrolled session gives the same outside handlers [25, `src/Persistence`]. **Brighter** uses the box transaction provider around a business transaction (A11). **CAP** uses `ICapTransaction` bound to a database transaction.

| | Per message | Outside a handler | Carried by |
|---|---|---|---|
| Rebus | transaction context with callbacks | `RebusTransactionScope` | `AsyncLocal` |
| MassTransit 8 | container scope, outbox, `UseTransaction` | bus outbox | scope and `ConsumeContext` |
| NServiceBus | synchronised storage session | transactional session with dispatch message | context parameter |
| Wolverine | generated transactional middleware | outbox-enrolled session | generated code |
| Brighter | handler code | box transaction provider | parameter |
| CAP | `ICapTransaction` | same | `AsyncLocal` |
| Own layer | one SPARQL Update request per command | the same request | explicit parameter |

Note 01 sets the write unit as one SPARQL Update request (ADR-A48, note 01 section 3). Our layer would make the unit of work an explicit value passed to the handler and serialised into one request, with outgoing messages recorded as receipts in that request.

### A13. Saga and process manager

**Definition.** A saga is a long-running transaction split into local steps, each with a compensation if a later step fails (the microservices pattern literature, after the 1987 paper "Sagas"). A process manager is a component that keeps the state of a multi-step process and decides the next step from each message it receives (Enterprise Integration Patterns, "Process Manager"). Orchestration puts the decisions in one place. Choreography lets each participant react to events without a coordinator. A library's "saga" is usually a process manager with persisted state, correlation of incoming messages to an instance, concurrency control on that state, and timeouts. The failure it guards against is a multi-step process with no owner, which leaves partial work after a failure.

**Rebus.** A saga is a handler class deriving from `Saga<TSagaData>`, whose data implements `ISagaData` with `Id` and `Revision`. `IAmInitiatedBy<T>` marks messages that may create an instance, and `CorrelateMessages` maps message properties to data properties [1, `Rebus/Sagas/Saga.cs`, `IAmInitiatedBy.cs`, `ISagaData.cs` line 19]. `LoadSagaDataStep` loads the instance before dispatch, and storage enforces optimistic concurrency on `Revision`, throwing `ConcurrencyException`, which causes a retry [1, `Rebus/Persistence/InMem/InMemorySagaStorage.cs` lines 101 to 142]. Exclusive access per correlation value is an option that serialises handling in one process [1, `Rebus/Sagas/Exclusive`]. Timeouts are deferred messages to self (A16). The saga's logic is ordinary handler code, so the states are implicit in the data.

**MassTransit 8.** Two forms. A consumer-style saga is a class implementing `ISaga` and `InitiatedBy<T>` and `Orchestrates<T>`. A state machine saga derives from `MassTransitStateMachine<TInstance>` and declares `State` and `Event` properties and transitions with `Initially`, `During`, `When`, `Then`, `TransitionTo`, `Finalize`, plus `Schedule` for timeouts and `Request` for request and reply [13, `src/MassTransit/SagaStateMachine/MassTransitStateMachine.cs`]. Correlation is by `CorrelationId` or an expression per event. Concurrency is per repository, optimistic with a row version or pessimistic with a lock, on Entity Framework Core, MongoDB, Redis, Marten, DynamoDB and others [13, `src/Persistence`]. `MassTransit.StateMachineVisualizer` exports the declared graph [13, `src/MassTransit.StateMachineVisualizer`].

```csharp
// Example: a MassTransit state machine, states and transitions declared as data
public class ExampleStateMachine : MassTransitStateMachine<ExampleState>
{
    public State Submitted { get; private set; } = null!;
    public Event<ExampleSubmitted> SubmittedEvent { get; private set; } = null!;
    public ExampleStateMachine()
    {
        InstanceState(x => x.CurrentState);
        Event(() => SubmittedEvent, e => e.CorrelateById(m => m.Message.ExampleId));
        Initially(When(SubmittedEvent).TransitionTo(Submitted));
    }
}
```

**NServiceBus.** A saga derives from `Saga<TData>`, maps correlation in `ConfigureHowToFindSaga` with a `SagaPropertyMapper`, marks starting messages with `IAmStartedByMessages<T>`, and requests timeouts with `RequestTimeout`, which uses delayed delivery [15, `src/NServiceBus.Core/Sagas`]. Creation races are settled by optimistic concurrency, and updates by pessimistic locking or optimistic concurrency depending on the persister [21]. States are implicit in the data, as in Rebus.

**Wolverine.** A saga is a class deriving from `Saga` with a `Version` for optimistic concurrency, `LatestTimeoutIds`, and handler methods named `Start`, `Handle`, `Orchestrate`, `NotFound` and so on, whose return values cascade as messages. `MarkCompleted` ends it [25, `src/Wolverine/Saga.cs` lines 11 to 85]. Storage is Marten, Entity Framework Core or the relational stores, with completed sagas retained or swept [25, `DurabilitySettings.cs` lines 568 to 574]. Timeouts are scheduled messages that subclass `TimeoutMessage`.

**Brighter** has no saga in this sense. Its Mediator package is an orchestrator of explicit steps, `Sequential`, `ExclusiveChoice`, `ParallelSplit` and `Wait`, and tasks such as `FireAndForgetAsync`, `RequestAndReactionAsync` and `RobustRequestAndReactionAsync`, run by a `Runner` and woken by a `Waker`, with a state store whose only implementation is in memory [27, `src/Paramore.Brighter.Mediator/Steps.cs` lines 51 to 296, `Tasks.cs` lines 79 to 210, `InMemoryStateStoreAsync.cs`]. These names follow workflow patterns, so it is an explicit process graph. **CAP** has no saga. **Dapr** offers workflows, durable orchestrations written as code that replays from a history, and actors with reminders [29, `src/Dapr.Workflow`, `src/Dapr.Actors`].

**Against an explicit state machine.** Note 01 asks for named states, transitions and timeouts that can be compared with a TLA+ specification, with persistence we place and time as an input (section 5.5, point 3). MassTransit's state machine declares states, events and transitions as data a program can enumerate, and its visualiser proves that. Brighter's Mediator declares steps as data. Rebus, NServiceBus and Wolverine sagas put the state machine in handler code. All of them read the clock to schedule timeouts, MassTransit and Wolverine through `TimeProvider` in places, Rebus through `IRebusTime`, which a test can replace [1, `Rebus/Time/IRebusTime.cs`]. We counted `UtcNow` in each core, 5 in Rebus, 29 in NServiceBus, 122 in MassTransit, 174 in Wolverine and 74 in Brighter, which is a reading of how far each is from time as an input, not a measure of correctness.

| | Form | States explicit | Correlation | Concurrency | Timeouts | Compensation |
|---|---|---|---|---|---|---|
| Rebus | handler class and data | no | `CorrelateMessages` | revision, optional exclusive lock | defer to self | by code |
| MassTransit 8 | state machine or class | yes, enumerable | id or expression | repository, optimistic or pessimistic | `Schedule` | by code, or routing slip |
| NServiceBus | handler class and data | no | property mapper | persister | `RequestTimeout` | by code |
| Wolverine | class with methods | no | id property | `Version` | scheduled messages | by code |
| Brighter | workflow steps | yes, as steps | job id | in memory store only | `Wait` | by step |
| Dapr | workflow code, actors | replayed code | instance id | runtime | timers | by code |
| Own layer | generated state machine | yes | declared key | store guard | time input | declared, with detector and reaper |

ADR-A48 asks for a named saga with a compensation, a detector and a reaper (note 01, section 3). No library has a detector or reaper as a concept. Our layer would generate the state machine from the declaration and keep its state in the authoritative store under a guard.

### A14. Routing slip

**Definition.** A routing slip attaches the list of processing steps to the message, and each step forwards to the next (Enterprise Integration Patterns, "Routing Slip"). With compensation, as in MassTransit's Courier, it is a saga without a central coordinator. The failure it guards against is a coordinator for a fixed sequence of steps.

**Rebus** carries an itinerary and a travelogue in headers, `rbs2-itinerary` and `rbs2-travelogue`, and `HandleRoutingSlipsStep` forwards after each step [1, `Headers.cs` lines 53 to 58, `RebusConfigurer.cs` line 360]. There is no compensation. **MassTransit**'s Courier builds a routing slip with activities, each with `Execute` and an optional `Compensate`, and runs compensations in reverse on failure, publishing routing slip events [13, `src/MassTransit/Courier`]. **NServiceBus** has none in the core. **Wolverine**, **Brighter** and **CAP** have none that we found. Brighter's Mediator `Sequential` step is the closest, with a coordinator.

| | Built in | Compensation |
|---|---|---|
| Rebus | headers and a step | no |
| MassTransit 8 | Courier | yes |
| NServiceBus, Wolverine, Brighter, CAP | no | not applicable |
| Own layer | headers | if declared |

Our layer would need a header holding the remaining steps and a step that forwards, and compensation would be a declared reverse list. Nothing in note 01 asks for it.

### A15. Claim check and large messages

**Definition.** A claim check stores a large payload elsewhere and sends a reference (Enterprise Integration Patterns, "Claim Check"). It guards against broker size limits and against large bodies slowing every hop. ADR-A30 already requires messages to carry graph references and never RDF payloads (note 01, section 3), which is a claim check by design.

**Rebus** has a data bus with storages for the file system, SQL Server, PostgreSQL, Azure Blobs and Amazon S3, and the `HydrateIncomingMessageStep` resolves attachments [1, `RebusConfigurer.cs` line 358, `Rebus/DataBus`]. **MassTransit** has `MessageData<T>` properties, stored in a repository such as Azure Storage, S3 or MongoDB, and loaded on access [13, `src/MassTransit/MessageData`]. **NServiceBus** has a claim check package, the successor to its data bus [15, `src/NServiceBus.Core/Headers.cs` line 257]. **Wolverine** has claim check options [25, `src/Wolverine/WolverineOptions.ClaimCheck.cs`]. **Brighter** has a claim check transformer with luggage stores such as S3, Azure Blob, MongoDB GridFS and Google Cloud Storage [27, `src/Paramore.Brighter.Transformers.*`], and the CloudEvents `DataRef` header [27, `MessageHeader.cs` line 213].

| | Mechanism | Stores |
|---|---|---|
| Rebus | data bus attachments | file, SQL, blob, S3 |
| MassTransit 8 | `MessageData<T>` | blob, S3, MongoDB and others |
| NServiceBus | claim check package | file, blob |
| Wolverine | claim check options | not examined |
| Brighter | transformer and luggage store | S3, blob, GridFS, GCS |
| Own layer | IRI references by contract | the RDF store |

Our layer has this already, since the studio sends IRIs and the store holds the graphs.

### A16. Scheduling, deferral and timeouts

**Definition.** Scheduling delivers a message at a future time. Deferral postpones a message the receiver is not ready for. A saga timeout is a scheduled message to the saga itself. The failure it guards against is a process that waits for ever, and the risk is a schedule that lives in one process's memory or reads the clock in a guard (PRI-56).

**What brokers give.** Azure Service Bus schedules natively. A scheduled message does not appear until its enqueue time and can be cancelled [43], and `ScheduleMessageAsync` returns a sequence number for cancellation [33, `Sender/ServiceBusSender.cs` line 437]. SQS delays a message by up to 15 minutes [46]. RabbitMQ has no native scheduling. The delayed message exchange plugin, a TTL and dead-letter cascade, or an external scheduler are the options.

**Rebus** defers with `Defer` and `DeferLocal` [1, `Rebus/Bus/IBus.cs` lines 29 to 36]. On Service Bus it uses native scheduling [3, `Config/AzureServiceBusConfigurationExtensions.cs` lines 40 to 145]. On RabbitMQ it can use the delayed message exchange plugin through `x-delayed-message` [2, `RabbitMqTransport.cs` lines 352 to 355, `Config/RabbitMqDelayedMessageExchangeExtensions.cs` line 112], or an external timeout manager in a SQL table polled by an endpoint. **MassTransit** has a scheduler abstraction with implementations on Quartz, Hangfire, the RabbitMQ delayed exchange and native Service Bus and SQS scheduling [13, `src/Scheduling`, `RabbitMqSendTransportContext.cs` line 150, `RabbitMqSendSettings.cs` line 29]. **NServiceBus** on RabbitMQ builds its own delay infrastructure with no plugin, 28 levels of exchanges and queues named `nsb.v2.delay-level-00` to `-27`, each with a TTL of a power of two seconds, so a delay is decomposed into bits, up to `2^28 - 1` seconds [16, `src/NServiceBus.Transport.RabbitMQ/DelayedDelivery/DelayInfrastructure.cs` lines 12 to 73]. On Service Bus it uses native scheduling. **Wolverine** keeps scheduled envelopes in its durable storage and polls for due ones every five seconds by default, or schedules natively where the transport can [25, `DurabilitySettings.cs` lines 834 to 839]. **Brighter** has scheduler packages for Quartz, Hangfire, TickerQ and the AWS and Azure schedulers, and an in-memory scheduler [27, `src/Paramore.Brighter.MessageScheduler.*`, `InMemoryScheduler.cs`]. **CAP** stores delayed messages and a delayed processor publishes them [28, `src/DotNetCore.CAP/Processor/IProcessor.Delayed.cs`]. **Dapr** has a jobs API and actor reminders, scheduled by its runtime.

| | RabbitMQ | Service Bus | SQS | Scheduler state |
|---|---|---|---|---|
| Rebus | delayed exchange plugin or SQL timeouts | native | native up to 15 min, else external | broker or table |
| MassTransit 8 | delayed exchange or Quartz, Hangfire | native | native or external | broker or scheduler |
| NServiceBus | 28-level delay exchanges, no plugin | native | native and its own extension | broker |
| Wolverine | durable storage polling | native | storage | its table |
| Brighter | scheduler packages | native | AWS scheduler | scheduler |
| CAP | its table | its table | its table | its table |
| Own layer | none needed today | native if used | native or table | declared |

The studio expires runs with per-message `expiration` and has no scheduled message (note 01, section 2.2). A saga timeout in our layer would be a row in the authoritative store with its due time as data, read by a relay that takes the time as an input.

### A17. Ordering

**Definition.** Ordering preserves the sequence in which messages were sent, for all messages or per key. Mechanisms are a single consumer, Azure Service Bus sessions (messages with one `SessionId` delivered in order to one receiver at a time) [41], SQS FIFO message groups, RabbitMQ's single active consumer on a queue or stream, partitioned streams such as RabbitMQ super streams with offsets, and in-process partitioning by key. The failure it guards against is a later update overtaken by an earlier one. Note 01 shows that a single active consumer is not a fence (section 2.4), so order from the broker is a property of delivery and not of effect.

**Rebus** exposes Service Bus sessions only as a header copied to and from `SessionId` [3, `AzureServiceBus/Messages/DefaultMessageConverter.cs` lines 24 to 68], and no ordered consumption. **MassTransit 8** offers single active consumer on RabbitMQ queues, a stream queue consumed over AMQP 0-9-1 with `x-stream-offset` from `FromOffset`, `FromTimestamp`, `FromFirst` or `FromLast` and an optional filter, Service Bus sessions, SQS FIFO, and an in-process partitioner by key, `UseMessagePartitioner` and `UsePartitioner` [13, `RabbitMqTransport/Configuration/RabbitMqStreamConfigurator.cs`, `RabbitMqQueueConfigurator.cs` lines 38 to 45, `src/MassTransit/Configuration/PartitionerConfigurationExtensions.cs` lines 17 to 34]. The stream consumer does not store an offset, so where to resume is the application's argument at start. **NServiceBus** has no ordering feature and its documentation treats order as not guaranteed. **Wolverine** declares queues as streams with `UseStreamsAsQueues` and consumes them over AMQP 0-9-1, has session and FIFO support, and partitions by a grouping rule, locally into ordered sharded execution or globally across nodes and endpoints [25, `RabbitMqQueue.cs` lines 12 to 19, `src/Wolverine/Runtime/Partitioning`]. **Brighter** carries a `PartitionKey` header and supports Kafka partitions and SQS FIFO groups [27, `MessageHeader.cs` line 271]. **The RabbitMQ stream client** consumes super streams as a member of a single active consumer group, `IsSuperStream` and `IsSingleActiveConsumer` with a `Reference` name, lets the application choose the offset when it becomes active through `ConsumerUpdateListener`, and lets it return flow credit by hand with `ConsumerFlowStrategy.ConsumerCredits` [32, `RabbitMQ.Stream.Client/Reliable/Consumer.cs` lines 20 to 145, `IConsumer.cs` lines 136 to 165]. That is the studio's writes path. No library we read uses this client.

| | Per-key order | RabbitMQ streams | Super stream with SAC | Offset stored by |
|---|---|---|---|---|
| Rebus | none | no | no | not applicable |
| MassTransit 8 | partitioner, sessions, FIFO, SAC queues | AMQP stream queue from a given offset | no | the application at start |
| NServiceBus | none | no | no | not applicable |
| Wolverine | partitioning, sessions, FIFO | streams as queues over AMQP | no | not found |
| Brighter | partition key, FIFO, Kafka | not found | no | Kafka only |
| CAP | none | no | no | not applicable |
| Own layer | routing key to partition | stream client | yes | the application after apply |

ADR-A59's ordering classes `none`, `per-key` and `per-key, strict` (note 01, section 3) map to a declared partition key. Our layer would compute the key and route by it as the studio does, and use the stream client for the strict class.

### A18. Concurrency limits, prefetch and back-pressure

**Definition.** Prefetch is how many unacknowledged messages a broker pushes to a consumer. A concurrency limit is how many handlers run at once. Back-pressure is a consumer slowing the producer or the broker when it cannot keep up. The failure it guards against is a consumer that takes more than it can hold and times out, and its interaction with lock durations matters (Part C).

The brokers' controls are RabbitMQ's per-channel QoS and, since version 7 of the client, a `ConsumerDispatchConcurrency` that defaults to one [31, `projects/RabbitMQ.Client/Constants.cs` line 95], a delivery acknowledgement timeout, `consumer_timeout`, 30 minutes by default [37], Service Bus's `PrefetchCount` and `MaxConcurrentCalls`, one by default [33, `Processor/ServiceBusProcessorOptions.cs` lines 36 to 132], with sessions multiplying concurrency by `MaxConcurrentSessions` [33, `Processor/ServiceBusSessionProcessorOptions.cs` lines 118 to 132], and SQS's receive batch and visibility timeout.

**Rebus** runs `NumberOfWorkers` loops, one by default, each with up to `MaxParallelism` concurrent handlers, five by default [1, `Rebus/Config/Options.cs` lines 13 to 51], and sets RabbitMQ prefetch with `Prefetch` [2, `RabbitMqTransport.cs` line 834]. **MassTransit** sets `PrefetchCount` and `ConcurrentMessageLimit` per endpoint, and `UseConcurrencyLimit` per consumer. **NServiceBus** sets `LimitMessageProcessingConcurrencyTo` per endpoint and computes prefetch from it on RabbitMQ. **Wolverine** sets per listener whether processing is inline, buffered in memory or durable, with a maximum parallelism, and per queue prefetch [25, `RabbitMqQueue.cs`]. **Brighter** sets `NoOfPerformers`, each performer a message pump, `BufferSize` and pump type, `Reactor` for synchronous or `Proactor` for asynchronous [27, `Subscription.cs` lines 42 to 137, `MessagePumpType.cs`]. **CAP** sets `ConsumerThreadCount`, one by default, and optional parallel execution [28, `CAP.Options.cs` lines 28 to 33].

| | Concurrency | Prefetch | Defaults |
|---|---|---|---|
| Rebus | workers by parallelism | per transport | 1 worker, 5 parallel |
| MassTransit 8 | per endpoint and consumer | per endpoint | broker-specific |
| NServiceBus | per endpoint | derived | processor count based |
| Wolverine | per listener mode | per queue | per mode |
| Brighter | performers, one message at a time each | buffer size | per subscription |
| CAP | consumer threads | not exposed | 1 |
| Own layer | per consumer, declared | per channel, declared | as declared |

The studio uses prefetch 1 for jobs and a bounded number for runs (note 01, section 2.3). Our layer would carry both as declared settings per consumer.

### A19. Topology provisioning

**Definition.** Provisioning creates the broker objects, exchanges, queues, bindings, topics and subscriptions. It can happen at start by the application, at deploy time by a tool, or from a declarative file the broker imports. The failure it guards against is a message published to an object that does not exist, and its risks are an application identity that needs management rights and two owners of one topology.

**Rebus** declares at start, controlled by `Declarations(declareExchanges, declareInputQueue, bindInputQueue)` on RabbitMQ, and declares the delayed exchange when used [2, `Config/RabbitMqOptionsBuilder.cs`]. Its RabbitMQ queue options still offer an `x-ha-policy` argument [2, `Config/RabbitMqQueueOptionsBuilder.cs` line 100], which RabbitMQ 4 does not honour as a queue argument (classic mirrored queues were removed in RabbitMQ 4, which we read from the broker's documentation of queue types and did not test). **MassTransit** declares at start by default, can skip consume topology per endpoint with `ConfigureConsumeTopology = false`, and can run a deploy-only start, `DeployTopologyOnly = true` with `DeployAsync`, documented for Azure Functions and console deployers [14, `2.configuration/6.topology/deploy.md`]. **NServiceBus** creates topology through installers. `EnableInstallers` runs them at start, `AddNServiceBusInstallers` runs them and stops the application, and each transport ships a command-line tool for deploy-time creation [15, `src/NServiceBus.Core/Hosting/ServiceCollectionExtensions.cs` lines 110 to 146, 16, `src/NServiceBus.Transport.RabbitMQ.CommandLine`, 17, `src/CommandLine`, 18, `src/CommandLine`]. Its Service Bus topology is serialisable JSON (A3). **Wolverine** declares what is configured when `AutoProvision()` is set and can export its configuration for inspection. **Brighter** chooses per subscription and publication with `OnMissingChannel`, `Create` (create through the SDK), `Validate` (fail if missing) or `Assume` (trust that it exists) [27, `src/Paramore.Brighter/OnMissingChannel.cs` lines 37 to 56]. **CAP** declares its exchange and group queues at start. **Dapr** declares from component metadata in its sidecar.

| | Default | Turn off | Deploy-time path | Topology as data |
|---|---|---|---|---|
| Rebus | at start | `Declarations(...)` | none | no |
| MassTransit 8 | at start | per endpoint | `DeployTopologyOnly` | no |
| NServiceBus | installers | do not enable | installers mode, CLI tools | Service Bus options JSON |
| Wolverine | if `AutoProvision` | default off | resource commands | declared in code |
| Brighter | per channel | `Validate` or `Assume` | none | declared in code |
| CAP | at start | no | none | no |
| Dapr | sidecar | component metadata | none | YAML components |
| Own layer | none, the provisioner applies | not applicable | the emitter's output | the contract |

Note 01 asks for topology accepted from a declaration the emitter writes, with any declaration by convention switchable off (section 5.5, point 1). Brighter's `Assume`, NServiceBus without installers, Wolverine without `AutoProvision`, MassTransit with consume topology off and Rebus with declarations off all allow that. Only NServiceBus's Service Bus transport reads a topology from a file.

### A20. Serialisation, contract versioning, raw bodies and CloudEvents

**Definition.** Serialisation turns a message into bytes and back. Contract versioning lets a sender and receiver at different versions understand each other, by tolerant reading, additive changes, or a version in the type or header. A raw body is a body the library does not wrap. CloudEvents is a CNCF specification of event metadata with a structured mode, where attributes and data are one JSON document, and a binary mode, where attributes are transport headers and the body is the data. Its AMQP binding prefixes application properties with `cloudEvents_` or `cloudEvents:`, prefers `_` for JMS compatibility, requires one separator per message, and asks consumers to understand both [35, lines 178 to 193]. The failure it guards against is a peer in another language or version that cannot read the message.

**Rebus** defaults to `System.Text.Json` in version 8 [1, `RebusConfigurer.cs` line 240], keeps Newtonsoft.Json available with `TypeNameHandling.All` by default in that serialiser, which embeds .NET type names in the JSON [1, `Serialization/Json/JsonSerializer.cs` lines 30 to 33], and has a "pure JSON" interoperability mode that drops them [1, `NewtonsoftJsonConfigurationExtensions.cs` lines 54 to 58]. A custom `ISerializer` can write any bytes, but the type header is still needed on receive unless the serialiser supplies the type. **MassTransit** uses `System.Text.Json` with its envelope, and `UseRawJsonSerializer` and `UseRawJsonDeserializer` read and write bare JSON with headers in transport headers [13, `src/MassTransit/Configuration/RawJsonSerializerConfigurationExtensions.cs`]. We found no CloudEvents support in 8.5.12. **NServiceBus** uses `System.Text.Json` with a source-generated context option, needs the type header, and can unwrap a foreign envelope with `IEnvelopeHandler` (A1). **Wolverine** uses `System.Text.Json` by default, maps envelopes per transport with `IRabbitMqEnvelopeMapper` and siblings, and ships interoperability with MassTransit, NServiceBus, raw JSON and CloudEvents in structured JSON mode [25, `docs/tutorials/interop.md` lines 76 to 85, `src/Wolverine/Runtime/Interop/CloudEventsMapper.cs` lines 82 to 190]. **Brighter** writes CloudEvents binary mode on RabbitMQ by default, `cloudEvents_id`, `cloudEvents_specversion`, `cloudEvents_type`, `cloudEvents_source`, `cloudEvents_time` and optional subject, data schema and trace context, beside its own headers for message type, topic and handled count [27, `src/Paramore.Brighter.MessagingGateway.RMQ.Async/RmqMessagePublisher.cs` lines 166 to 226, `HeaderNames.cs` lines 103 to 125]. It uses the `_` separator, which the binding prefers, while the studio uses `:`. A `CloudEventJsonMessageMapper` writes structured mode [27, `src/Paramore.Brighter/MessageMappers/CloudEventJsonMessageMapper.cs`]. Because the mapper is the developer's, a body may be any bytes with any content type. **CAP** serialises JSON with its headers and has no CloudEvents support. **Dapr** is CloudEvents structured by default with raw payload available [72].

**Versioning.** No library versions contracts for us. MassTransit's interface hierarchy and URNs let a type implement an old and a new contract. NServiceBus's hierarchy header lets a receiver pick the most derived type it knows. Wolverine's aliases decouple names from CLR types. Brighter's Datatype Channel and mapper put the decision in the mapper.

| | Default | Raw body | CloudEvents | Type needed on receive |
|---|---|---|---|---|
| Rebus | System.Text.Json with type header | custom serialiser | none | yes, unless supplied |
| MassTransit 8 | JSON envelope | raw JSON | not found | no for raw JSON on a typed endpoint |
| NServiceBus | System.Text.Json | envelope handler on receive | none built in | yes |
| Wolverine | System.Text.Json | envelope mapper | structured JSON | by mapper |
| Brighter | mapper per type | yes | binary with `cloudEvents_`, structured | no, Datatype Channel |
| CAP | JSON | no | none | by name |
| Dapr | CloudEvents structured | `rawPayload` | structured | by route |
| Own layer | per contract | yes | binary with `cloudEvents:` | by contract |

Our layer would generate codecs from the contract, which is what the .NET plan's DN-4a and DN-4b propose (note 01, section 4). For a library, Brighter's mapper is closest to that, with the separator to reconcile.

### A21. Multi-tenancy and several buses in one process

**Definition.** Multi-tenancy carries a tenant identity per message and isolates tenants' queues or databases. Several buses in one process let one application talk to two brokers or two virtual hosts. The failure it guards against is one tenant's traffic or data reaching another's.

**Rebus** supports several bus instances through Rebus.ServiceProvider's keyed registrations and `AddRebusService`, which runs a bus in an independent container inside the host [7, `Config/HostBuilderExtensions.cs` lines 19 to 101, `ServiceCollectionExtensions.cs` line 54]. **MassTransit** supports `MultiBus`, a second bus registered under an interface `IExampleBus : IBus` [14, `2.configuration/multibus.md`]. **NServiceBus 10** hosts several endpoints in one process through `AddNServiceBusEndpoint` with an endpoint identifier and keyed services [15, `Hosting/ServiceCollectionExtensions.cs` lines 60 to 100, `Hosting/KeyedServices`]. **Wolverine** has tenant id on the envelope, database-per-tenant storage, broker connections per tenant on RabbitMQ and Service Bus, and tenant removal [25, `EnvelopeConstants.cs` line 24, `RabbitMqTenant.cs`, `WolverineRuntime.TenantRemoval.cs`]. Its message naming is process-wide static state, so two Wolverine hosts in one process share naming strategies [25, `WolverineMessageNaming.cs` lines 138 to 160]. **Brighter** has producer registries keyed by topic and several gateways at once [27, `ProducerRegistry.cs`].

| | Several buses | Tenant on the message | Tenant isolation |
|---|---|---|---|
| Rebus | keyed or independent containers | header by convention | by bus |
| MassTransit 8 | MultiBus | header by convention | by bus |
| NServiceBus 10 | several endpoints with keys | header by convention | by endpoint |
| Wolverine | one runtime, many transports | `tenant-id` | database and broker per tenant |
| Brighter | producer registries | header by convention | by gateway |
| Own layer | one connection per broker, declared | header in the contract | declared |

Nothing in note 01 asks for tenants. The studio's `workspace` header is a partition key, not a tenant.

### A22. Observability

**Definition.** Observability here is trace context propagation across messages, metrics per endpoint, and an audit trail of what was handled. The failure it guards against is a fault that cannot be followed across services.

.NET's tracing is `System.Diagnostics.Activity` with `ActivitySource`, and metrics are `System.Diagnostics.Metrics.Meter`, which OpenTelemetry's .NET SDK reads [85]. **Rebus** emits activities and metrics through Rebus.OpenTelemetry [11]. **MassTransit** has an `ActivitySource` and a `Meter` in the core and `UseInstrumentation` [13, `src/MassTransit/Configuration`]. **NServiceBus** propagates `traceparent`, `tracestate` and `baggage` headers and emits OpenTelemetry traces and metrics [15, `Headers.cs` lines 237 to 263, `src/NServiceBus.Core/OpenTelemetry`], and sends audit copies of each processed message to an audit queue. **Wolverine** emits traces and metrics and records causation [25, `src/Wolverine/Runtime/WolverineTracing.cs`, `MetricsConstants.cs`]. **Brighter** follows CloudEvents and OpenTelemetry semantic conventions and propagates W3C trace context in headers [27, `src/Paramore.Brighter/Observability/BrighterSemanticConventions.cs`, `RmqMessagePublisher.cs` lines 194 to 205]. **CAP** has an OpenTelemetry package and `traceparent` [28, `src/DotNetCore.CAP.OpenTelemetry`]. RabbitMQ.Client 7 has its own tracing options [31, `projects/RabbitMQ.Client/ConnectionTracingOptions.cs`].

| | Trace propagation | Metrics | Audit |
|---|---|---|---|
| Rebus | separate package | separate package | none built in |
| MassTransit 8 | built in | built in | audit observers |
| NServiceBus | W3C headers | built in | audit queue |
| Wolverine | built in | built in | durable tables |
| Brighter | W3C headers | built in | outbox archive |
| Own layer | W3C or `correlation_id` | `Meter` per consumer | the store's receipts |

No record chooses a tracing standard (note 01, question 9). Our layer would add W3C `traceparent` beside `correlation_id`, which the Java and Python clients can read too.

### A23. Testing

**Definition.** Testing a messaging component means running handlers without a broker, observing what they send, controlling time, and making runs repeatable. The failure it guards against is tests that need a broker, flake with timing, or cannot reproduce an interleaving.

**Rebus** offers an in-memory transport and network, `FakeBus` that records what a handler sends, `SagaFixture` to drive a saga, and `FakeRebusTime` to set the clock [9, `Rebus.TestHelpers/FakeBus.cs`, `SagaFixture.cs`, `FakeRebusTime.cs`]. **MassTransit** has an in-memory transport and a test harness, `AddMassTransitTestHarness` with `ITestHarness`, that records consumed, published and sent messages and supports saga and state machine assertions [14, `2.configuration/test-harness.md`]. **NServiceBus** has a testing package with `TestableMessageHandlerContext` for unit tests of handlers and sagas, and an acceptance testing framework in the core repository [94, 15, `src/NServiceBus.AcceptanceTesting`]. **Wolverine** tracks message activity across a host with `TrackActivity()` and waits until all cascading work completes, and offers stub transports and a `TestMessageContext` [25, `src/Wolverine/Tracking`, `TestMessageContext.cs`]. **Brighter** has in-memory producers, consumers, inbox, outbox, scheduler and lock, and a testing package [27, `src/Paramore.Brighter/InMemory*.cs`, `src/Paramore.Brighter.Testing`]. **Dapr** has Testcontainers packages [29, `src/Dapr.Testcontainers`].

**Determinism.** None offers control of interleavings. Rebus's clock abstraction and Brighter's and Wolverine's partial use of `TimeProvider` give time control in parts.

| | In-memory transport | Recording | Time control | Interleaving control |
|---|---|---|---|---|
| Rebus | yes | `FakeBus` | `FakeRebusTime` | no |
| MassTransit 8 | yes | test harness | partial, `TimeProvider` in places | no |
| NServiceBus | acceptance tests | testable contexts | not found | no |
| Wolverine | stubs and local queues | activity tracking | partial | no |
| Brighter | in-memory everything | in-memory stores | partial | no |
| Own layer | generated in-memory | recording bus | clock input | scheduler we control |

DN-Q14 asks for a fixed clock, a counted id source and a recording bus (note 01, section 4). Our layer would supply them as constructor parameters and add a scheduler that orders deliveries from a trace, which no library offers.

### A24. Mediator in process and the modular monolith

**Definition.** A mediator dispatches a request to its handler within one process, with the same pipeline as a bus. A modular monolith runs modules in one process that talk by messages, so they can later split into services without rewriting handlers. The failure it guards against is a split that forces rewriting, and its risk is in-process semantics, such as a shared transaction, that do not survive the split.

**Rebus** can send to its own queue but has no in-process dispatch without a transport. **MassTransit** has a mediator, `AddMediator`, that runs consumers in process with the same filters [13, `src/MassTransit/Mediator`]. **NServiceBus** has no mediator. Every message goes through a transport, and a learning transport serves local development. **Wolverine** is designed for this. `IMessageBus.InvokeAsync` runs a handler in process, local queues buffer in process, and moving a message type to a broker is a routing change, and its `MediatorOnly` durability mode disables persistence [25, `DurabilitySettings.cs` lines 10 to 40]. **Brighter**'s command processor is a mediator first. `Send` and `Publish` run in process and `Post` goes to a broker, so the split is the verb [27, `src/Paramore.Brighter/CommandProcessor.cs`].

| | In process | Same handler over a broker | What changes at the split |
|---|---|---|---|
| Rebus | no | yes | not applicable |
| MassTransit 8 | mediator | yes | registration |
| NServiceBus | no | yes | not applicable |
| Wolverine | `InvokeAsync`, local queues | yes | routing rule |
| Brighter | `Send`, `Publish` | `Post` | the verb |
| Own layer | function call | generated adapter | the binding |

ADR-A50's role profiles from one composition root (note 01, section 3) are the same idea at deployment. Our layer would bind a handler either to a function call or to a consumer from one declaration.

### A25. Further patterns

**Message batching.** Wolverine batches incoming messages into one handler call [25, `WolverineOptions.Batching.cs`, `src/Wolverine/Runtime/Batching`]. MassTransit has batch consumers, `IConsumer<Batch<T>>`. Brighter has bulk producers [27, `IAmABulkMessageProducerAsync.cs`]. The studio's writer applies up to 64 commands per store request (note 01, requirement 12). Our layer would batch by offset range on the stream.

**Priority.** Rebus declares `x-max-priority` on RabbitMQ queues with `PriorityQueue` [2, `RabbitMqOptionsBuilder.cs` lines 108 to 124]. MassTransit and Wolverine pass priority through. The studio separates long jobs into their own queue instead.

**Leader election and singleton work.** Wolverine elects a leader through a lock in its node persistence and assigns agents to nodes, heart-beating and reassigning every five seconds by default [25, `src/Wolverine/Runtime/Agents/NodeAgentController.HeartBeat.cs` lines 71 to 299, `DurabilitySettings.cs` lines 817 to 890]. Brighter takes a distributed lock for its sweeper [27, `TimedOutboxSweeper.cs` line 253]. CAP takes a storage lock for retries [28]. MassTransit relies on row locks, and NServiceBus on the broker and its persisters. Part C returns to this.

**Job consumers.** MassTransit's job service runs long jobs with state machines for job, attempt and job type, concurrency limits per type and retries [13, `src/MassTransit/JobService`]. Wolverine has durable local queues and recurring schedules [25, `src/Wolverine/Runtime/Recurring`, `CronSchedule.cs`].

**Transactional middleware.** Wolverine's generated transactional middleware wraps handlers that need a store transaction, by policy [25, `src/Persistence`].

**Gateways and bridges between brokers.** NServiceBus has a messaging bridge, a separate package we did not read. MassTransit's riders connect Kafka and Event Hubs beside a bus [14, `1.concepts/riders.md`]. Wolverine can listen on one transport and publish to another in one host. Brighter's `CombinedProducerRegistryFactory` and `CombinedChannelFactory` mix transports [27].

**Control bus.** Brighter's service activator has a control bus to start and stop channels at run time [27, `src/Paramore.Brighter.ServiceActivator/ControlBus`]. Wolverine has agent commands between nodes.

| | Batching | Priority | Leader election | Job consumers | Bridge |
|---|---|---|---|---|---|
| Rebus | no | RabbitMQ priority | no | no | no |
| MassTransit 8 | batch consumers | pass-through | no | job service | riders |
| NServiceBus | no | no | no | no | bridge package |
| Wolverine | batching | pass-through | yes | durable queues | yes |
| Brighter | bulk produce | no | lock for sweeper | no | combined registries |
| Own layer | by offset range | separate queues | declared singleton | not needed | not needed |

## Part B. .NET idiosyncrasies

This part explains the features of .NET the libraries lean on, for a reader who knows distributed systems but not .NET in depth, and for each says which library depends on it, where it bites, and what it means for F# and for generated code.

### B1. `async`, `await`, `Task`, `ValueTask`, cancellation and `ConfigureAwait`

**What it is.** A .NET method marked `async` returns a `Task` or `Task<T>`, an object that completes later, and `await` suspends the method until the awaited task completes without blocking a thread. The compiler rewrites the method into a state machine. `ValueTask<T>` avoids an allocation when the result is often available at once, but "may only be awaited once" and may not be read before completion [78]. A `CancellationToken` is a cooperative signal passed as a parameter through every call. Nothing cancels code that does not check it. `ConfigureAwait(false)` tells an await not to resume on the captured synchronisation context, which matters in UI and old ASP.NET, and in ASP.NET Core and console hosts there is no such context, so it matters only for library code that may be called from one.

**In the libraries.** All of them are asynchronous end to end in the versions read. RabbitMQ.Client 7 made the client asynchronous only, `IChannel` with `BasicPublishAsync`, `BasicConsumeAsync` and `AsyncEventingBasicConsumer`, and publisher confirmations became channel options, `PublisherConfirmationsEnabled` and `PublisherConfirmationTrackingEnabled`, both `false` by default [31, `projects/RabbitMQ.Client/CreateChannelOptions.cs` lines 66 to 84]. Rebus's `IHandleMessages<T>.Handle` returns `Task`. MassTransit uses `Task` throughout and `ValueTask` internally. NServiceBus passes a `CancellationToken` through the context and has analyzers that warn when one is not forwarded [15, `src/NServiceBus.Core.Analyzer`]. Wolverine generates code that awaits what the handler returns. Brighter keeps two worlds, synchronous `Handle` with a `Reactor` pump and asynchronous `HandleAsync` with a `Proactor` pump, and the RabbitMQ gateway has synchronous and asynchronous packages [27, `MessagePumpType.cs`, `src/Paramore.Brighter.MessagingGateway.RMQ.Sync`, `RMQ.Async`].

**Where it bites.** A lock cannot span an `await` with the `lock` statement, so code that held a lock while publishing in Java must be rewritten, which note 01 records for the run registry (section 4). Blocking on a task with `.Result` or `.Wait()` from a thread-pool thread can starve the pool. Brighter's `Dispatcher.Dispose` blocks on `End().Wait(ShutdownTimeout)` and its documentation warns that it parks a thread [27, `src/Paramore.Brighter.ServiceActivator/Dispatcher.cs` lines 204 to 298]. Rebus's hosted service stops by calling `IBus.Dispose()` synchronously (Part C).

**F#.** F# has two forms. `async { }` builds a cold `Async<'T>` that runs when started and carries a cancellation token implicitly, and `task { }`, since F# 6, builds a hot .NET `Task` with the same semantics as C#'s `async` [79], [80]. Handlers called by a .NET library must return `Task`, so `task { }` is the natural form, and `Async.StartAsTask` converts the other. `ValueTask` is returned by `task` only through conversion, and `backgroundTask { }` ignores a synchronisation context.

**Generated code.** A generator should emit `Task`-returning methods that take and forward a `CancellationToken`, and avoid `ValueTask` in public signatures unless the result is consumed once.

### B2. Ambient context with `AsyncLocal`

**What it is.** `AsyncLocal<T>` holds a value that flows with the logical call across `await`s, copied into child tasks, so code deep in a call chain can read "the current" something without a parameter [75]. A change made in a child does not flow back to the parent. `Activity.Current`, the current trace span, is an `AsyncLocal`.

**In the libraries.** Rebus carries the current transaction context in `AmbientTransactionContext`, an `AsyncLocal`, and `MessageContext.Current` reads it [1, `Rebus/Transport/AmbientTransactionContext.cs`]. CAP keeps the current `ICapTransaction` in an `AsyncLocal` inside its publisher [28, `ICapPublisher.Default.cs` lines 30 to 39]. Brighter uses one to suppress an ambient scope and reads `Activity.Current` while publishing, with a comment that it "flows via AsyncLocal" [27, `src/Paramore.Brighter/AmbientScopeSuppression.cs`, `RmqMessageProducer.cs` line 169]. MassTransit uses `AsyncLocal` for its log context and passes `ConsumeContext` explicitly [13, `src/MassTransit/LogContext.cs`]. NServiceBus passes the context as a parameter and uses `AsyncLocal` only in logging [15, `src/NServiceBus.Core/Logging/LogManager.cs`]. Wolverine injects `IMessageContext` into generated code.

**Where it bites.** Ambient state is invisible in signatures, leaks into work started from it, such as a fire-and-forget task, and is lost where a library starts work on a new execution context. A handler that starts background work inside a Rebus transaction context can send through the ambient context after it has completed.

**F# and generated code.** F#'s `async { }` flows `AsyncLocal` as .NET does. Generated code should pass context explicitly, as NServiceBus and Wolverine do, so a reader and a model see it.

### B3. `System.Transactions` and `TransactionScope`

**What it is.** `TransactionScope` creates an ambient transaction that ADO.NET connections opened inside it enlist in automatically. A transaction that enlists a second durable resource escalates to a distributed transaction coordinated by MSDTC on Windows. Across `await`, the ambient transaction flows only if the scope is created with `TransactionScopeAsyncFlowOption.Enabled` [76]. Since .NET 7, distributed transactions work only on Windows and only after setting `TransactionManager.ImplicitDistributedTransactions`, which is marked Windows-only and not trim-compatible [77].

**Why it is discouraged with brokers.** RabbitMQ, Azure Service Bus and SQS are not resource managers that enlist in `System.Transactions`, so a scope around a database write and a publish does not make them atomic. It only defers the publish to commit if the library arranges that. Service Bus has its own transactions within one namespace, which do not span a database.

**In the libraries.** Rebus.TransactionScopes makes a Rebus transaction context follow an ambient scope, so sends happen on commit [10]. MassTransit's `UseTransaction` wraps consumption in a scope and `CreateTransactionScope` creates one from a context [13, `TransactionContextExtensions.cs` lines 15 to 48]. NServiceBus has a `TransportTransactionMode.TransactionScope` for transports that enlist, such as SQL Server, beside `None`, `ReceiveOnly` and `SendsAtomicWithReceive` [15, `src/NServiceBus.Core/Transports/TransportTransactionMode.cs`]. Wolverine and Brighter use explicit database transactions. Every outbox in A11 exists because a scope cannot span a broker.

**F# and generated code.** A scope is ambient and disposable, so F# needs `use` and must pass the async flow option. A generator should not emit `TransactionScope`. One store request is the unit (A12).

### B4. `Microsoft.Extensions.DependencyInjection`

**What it is.** The default container registers services with a lifetime, singleton (one per container), scoped (one per scope) or transient (new each time), and resolves constructor parameters. A scope is created explicitly, and the libraries create one per message. A captive dependency is a longer-lived service holding a shorter-lived one, such as a singleton holding a scoped database context, and the container detects it when built with `validateScopes: true`, which the development environment turns on by default [74]. Keyed services, since .NET 8, register several implementations of one service under keys. `IServiceProvider` can be injected and asked for services at run time, which turns it into a service locator and hides dependencies.

**In the libraries.** Rebus creates an async scope per message unless one exists in the transaction context [7, `Rebus.ServiceProvider/ServiceProvider/DependencyInjectionHandlerActivator.cs` lines 42 to 57]. MassTransit creates a scope per consume and `UseMessageScope` and `UseServiceScope` adjust it. NServiceBus 10 registers each endpoint with keyed services when several share a host [15, `Hosting/KeyedServices`]. Wolverine inspects registrations when it generates code and resolves services by constructor in generated code, falling back to the service locator only where it cannot, which it reports. Brighter resolves handlers through a handler factory with a configurable lifetime [27, `HandlerLifetimeScope.cs`]. Note 02 covers the container itself.

**Where it bites.** A handler registered as singleton that takes a scoped context captures the first one. A library that resolves from `IServiceProvider` in its own code is a service locator the composition root cannot see.

**F#.** Constructor injection works with F# classes. Functions as handlers need a wrapper class or a library that accepts delegates, which Wolverine does with static methods.

**Generated code.** A generator can emit the registrations and build the provider with scope validation on in every environment.

### B5. The generic host

**What it is.** `Microsoft.Extensions.Hosting` runs an application as a set of `IHostedService`s with a lifetime. `StartAsync` is called on each in registration order and `StopAsync` in reverse order, sequentially unless `ServicesStartConcurrently` or `ServicesStopConcurrently` is set [34, `Internal/Host.cs` lines 89 to 245, `HostOptions.cs` lines 42 to 50]. `IHostedLifecycleService` adds `StartingAsync`, `StartedAsync`, `StoppingAsync` and `StoppedAsync` [58]. `ShutdownTimeout` bounds stopping and defaults to 30 seconds, `StartupTimeout` is infinite by default, and `BackgroundServiceExceptionBehavior` defaults to `StopHost`, so an unhandled exception in a background service stops the application [34, `HostOptions.cs` lines 24 to 60]. `BackgroundService` is a base class whose `ExecuteAsync` runs for the host's life. In .NET 10 the whole of `ExecuteAsync` runs on a background thread through `Task.Run`, where before .NET 10 its synchronous part ran during start and blocked other services [34, `BackgroundService.cs` line 46, 60]. `IOptions<T>` binds configuration sections to classes, with `IOptionsMonitor<T>` for reload and validation at start with `ValidateOnStart` [89]. Health checks are registered services exposed over HTTP by ASP.NET Core [65].

**In the libraries.** Each library registers one hosted service, Rebus `RebusBackgroundService`, MassTransit `MassTransitHostedService`, NServiceBus `EndpointHostedService` (an `IHostedLifecycleService`), Wolverine its runtime, Brighter `ServiceActivatorHostedService` and `TimedOutboxSweeper` (Part C gives the detail and source).

**Where it bites.** Start order follows registration order, so whether the bus starts before the web server or after it depends on where the library is registered, and a consumer can receive before the application's own start work is done. A library whose `StopAsync` ignores the token or outlasts `ShutdownTimeout` is cut off, or holds the host past it.

**F# and generated code.** A generator can emit the host with registrations in a stated order, and set `ShutdownTimeout` from the deployment model (Part C).

### B6. Reflection, scanning, generics, expression trees, emitted code and source generators

**What it is.** Reflection inspects types at run time. Assembly scanning loads assemblies and reflects over every type to find handlers. Open generics, such as `IHandleMessages<>`, are closed at run time for each message type, and generic variance (`in` and `out` on interfaces) lets `IHandleMessages<Base>` receive a `Derived` where the interface is contravariant. Expression trees are code as data that can be compiled to delegates at run time. `Reflection.Emit` writes new types and methods at run time. Roslyn run-time compilation compiles C# source in the running process. Source generators run in the C# compiler and add source at build time, and do not run for F# projects. Trimming removes unreferenced code at publish, and Native AOT compiles ahead of time with no JIT, so neither tolerates emitting code at run time or reflecting over types the trimmer could not see, without annotations [62], [83].

**In the libraries.** Rebus reflects over handler interfaces and uses `Type.GetType` on the type header [1]. MassTransit 8.5.12 uses `Reflection.Emit` and expression compilation, carries no trimming annotations, and builds proxies for interface messages (note 04, section 2.5, confirmed by our reading of `DynamicImplementationBuilder`). NServiceBus 10.2 scans by default and offers a source generator, and marks its core AOT-compatible only in an unreleased 10.3 (note 04, section 3.4, and A7). Wolverine generates C# and, in development, compiles it with Roslyn through a separate package, and in 7.0 production defaults to pre-generated code that can be committed, with Roslyn out of the core package [25, `Wolverine.csproj` lines 61 to 74]. Its handler discovery carries a trimming justification that AOT applications use static mode [25, `HandlerDiscovery.cs` line 387]. Brighter reflects over attributes to build pipelines and ships Roslyn analyzers [27, `src/Paramore.Brighter.Analyzer`].

**What it means.** Start-up time grows with scanning and run-time compilation. Trimming and AOT exclude run-time emission. Static visibility of what will run is highest where registration and pipelines are generated source, NServiceBus's registry and Wolverine's pre-generated adapters, and lowest where scanning decides.

**F#.** Source generators do not run on F# code, so NServiceBus's generated registry needs the handlers in a C# project or explicit `AddHandler<T>` calls. Wolverine's generated adapters call F# handlers, and its repository has F# test fixtures [25, `wolverine_fsharp.slnx` lines 13 to 17].

**Generated code.** Our own generator can emit what a source generator would, in C# or F#, without depending on Roslyn in the F# compiler.

### B7. Message type identity

**What it is.** A CLR type has a namespace, a name and an assembly, and an assembly-qualified name adds version, culture and public key token. A .NET library that puts a type name on the wire ties the wire to the CLR type. Interfaces as message contracts, which MassTransit allows, mean a message has many names. Inheritance lets one message satisfy subscribers of its base types.

**In the libraries.** Rebus writes `Namespace.Type, Assembly`, MassTransit a list of `urn:message:Namespace:Type`, NServiceBus assembly-qualified names with version joined by `;`, and Wolverine the full name or an alias (A1). Brighter and CAP send no CLR name. A non-.NET peer must therefore write these names to be routed and deserialised, Rebus's header, MassTransit's envelope or raw JSON on a typed endpoint, NServiceBus's header naming a type the receiver can load, or Wolverine's alias. NServiceBus loads the most derived type it knows from the list, so a peer can send a name the receiver maps.

**F# and generated code.** F# records and unions have CLR names like any type, with nested types written with `+`. A generator should give each contract message a stable alias independent of the CLR name, which MassTransit's `[MessageUrn]`, Wolverine's `[MessageIdentity]` and a custom Rebus `IMessageTypeNameConvention` accept.

### B8. Serialisers

**What it is.** `System.Text.Json` is the platform serialiser, fast and strict by default, with source-generated contexts that avoid reflection and work with trimming and AOT [81]. Newtonsoft.Json is the older third-party serialiser, more permissive, whose `TypeNameHandling` embeds type names and has a history of deserialisation vulnerabilities when type names come from the wire. C# records serialise as their properties, and `init` and `required` members are honoured by `System.Text.Json`. Nullable reference types are a compile-time annotation and do not by themselves reject `null` on deserialisation.

**F# types.** F# records serialise with `System.Text.Json` as classes with a constructor. `option` and discriminated unions did not serialise usefully until .NET 11, which adds discriminated union support "reflection-only", not usable with source generation or Native AOT [82]. The third-party FSharp.SystemTextJson package, at 1.4.36 on NuGet, has filled that gap [91]. Structural equality of F# records makes two messages with the same fields equal, which C# records also give.

**In the libraries.** Rebus 8 defaults to `System.Text.Json` and keeps Newtonsoft with `TypeNameHandling.All` as an option (A20). MassTransit 8 uses `System.Text.Json` with a Newtonsoft package. NServiceBus uses `System.Text.Json` with source-generated contexts possible. Wolverine uses `System.Text.Json`. Brighter's default mapper uses `System.Text.Json` with its own converters [27, `src/Paramore.Brighter/JsonConverters`]. MassTransit's own telemetry and NServiceBus's topology options use source-generated contexts [13, `src/MassTransit/UsageTracking/UsageTelemetrySerializerContext.cs`, 17, `TopologyOptionsSerializationContext.cs`].

**Generated code.** A generator for contract types can emit a source-generated `JsonSerializerContext` in C#. For F#, it would emit converters or C# contract types, since source generation does not run on F#.

### B9. Logging and diagnostics

**What it is.** `ILogger<T>` is the logging abstraction, with structured message templates and source-generated logging methods. `DiagnosticSource` is an older event stream for instrumentation. `Activity` and `ActivitySource` model trace spans, `Meter` models metrics, and OpenTelemetry's .NET SDK exports both [85].

**In the libraries.** NServiceBus has its own `LogManager` with an adapter to `ILogger`. Rebus has `IRebusLoggerFactory` with adapters. MassTransit, Wolverine and Brighter log through `ILogger`, and Brighter uses source-generated log methods [27, `src/Paramore.Brighter.ServiceActivator/Proactor.cs` lines 104 to 325]. All emit activities (A22).

**F# and generated code.** `ILogger` works from F#, but source-generated log methods need C#. A generator can emit them in C#.

### B10. Threading, the thread pool, channels and concurrency limits

**What it is.** .NET runs asynchronous continuations on a shared thread pool that grows slowly when threads block. `System.Threading.Channels` are asynchronous bounded or unbounded queues with back-pressure on write when bounded [84]. `SemaphoreSlim` limits concurrency with `WaitAsync`. TPL Dataflow blocks combine both.

**In the libraries.** Rebus runs worker loops with a parallelism limit (A18). Wolverine's receivers use buffered blocks and drain them at stop [25, `src/Wolverine/Runtime/WorkerQueues/NativeAckReceiver.cs` lines 554 to 580]. Brighter runs one pump per performer, each handling one message at a time, so concurrency equals performers [27, `Performer.cs`, `Proactor.cs`]. RabbitMQ.Client 7 dispatches consumer callbacks with a concurrency of one per channel by default [31, `Constants.cs` line 95]. The stream client's flow strategy decides when credit is requested (A17).

**Where it bites.** Blocking in a handler starves the pool for every other consumer, which is why the studio runs long jobs on a thread of their own (note 01, section 2.3). In a container with a CPU limit the pool's sizing follows the limit (Part C).

**F# and generated code.** F# `MailboxProcessor` is an actor-like agent, which note 01's "one mailbox per run" resembles (section 4). A generator can emit a bounded channel per partition key.

### B11. Packaging

**What it is.** A package targets one or more frameworks, such as `net8.0` and `net10.0`. Central package management sets versions once in `Directory.Packages.props` [86]. A lock file, `packages.lock.json`, records the resolved graph and a locked-mode restore fails if it would change [87]. Strong naming signs an assembly identity, which matters for .NET Framework binding and little for .NET [88]. Package signing proves the publisher. Analyzers and source generators ship inside packages under `analyzers/` and run in the consumer's build.

**In the libraries.** Rebus targets `net8.0`, `net10.0`, `net11.0` and `netstandard2.0` (note 03, opening). MassTransit 8.5.12 and NServiceBus 10.2.10 target .NET 10, and NServiceBus packs its analyzers into the package [15, `src/NServiceBus.Core/NServiceBus.Core.csproj` lines 4 to 45]. MassTransit strong-names with a key in the repository [13, `MassTransit.snk`]. Wolverine ships its analyzers with the package and uses central package management [25, `Directory.Packages.props`, `src/Wolverine.Analyzers`]. Analyzers in a package run in our build and can fail it under `TreatWarningsAsErrors`, which LATTICE sets (note 01, section 4).

**F# and generated code.** Analyzers for C# do not analyse F#. A generator's output should build under LATTICE's `Directory.Build.props`, warnings as errors.

### B12. F# specifics

**Handlers as functions or classes.** Libraries discover classes implementing an interface. F# can write classes, but its idiom is functions in modules, which compile to static classes. Wolverine accepts static methods as handlers. Others need a class wrapper. **Modules and discovery.** A module's functions are static methods of a static class, which conventions based on class names and instance methods do not find. **Currying against constructor injection.** F# composes dependencies by partial application, `handle deps msg`, where libraries inject constructor parameters, so a thin class closes over a curried function. **`Result` and exceptions.** Every library's retry is triggered by an exception. An F# handler that returns `Error` completes successfully from the library's view, so a mapping from `Result` to an exception or to an explicit acknowledgement decision is needed, which Brighter's `DeferMessageAction` and `RejectMessageAction` and Wolverine's return-value continuations make explicit [27, `Defer`, 25, `HandlerContinuation.cs`]. **Structural equality** of records helps deduplication by value in tests.

### B13. Licence checks and telemetry at run time

**MassTransit 8.5.12** sends usage telemetry by default, once, five minutes after the bus starts, to a host assembled in code as `string.Join(".", "usage-tracking", "masstransit", "io")`, with bus, endpoint and host data, and turns it off with `DisableUsageTelemetry()`, with `MASSTRANSIT_USAGE_TELEMETRY=false`, under a debugger, or in the test harness [13, `src/MassTransit/UsageTracking/UsageTracker.cs` lines 43 to 270, 14, `2.configuration/usage-telemetry.md`]. Note 04 records the same. **NServiceBus 10.2.10** reads its licence once, at start, where an expired licence logs one error by status. With an expired licence it always stamps audited messages with `$.diagnostics.license.expired` = `true`, and it logs "Your license has expired" per message only when a debugger is attached, through `LogErrorOnInvalidLicenseBehavior` on each incoming message and again after each audit. It opens a browser only for an expired trial licence with a debugger attached in an interactive session [15, `src/NServiceBus.Core/Licensing/LicenseReminder.cs` lines 26 to 36, `AuditInvalidLicenseBehavior.cs` lines 15 to 22, `LicenseManager.cs` lines 28 to 31, 64 to 66 and 102 to 107]. This is a reading of the code, and note 04, section 1.2, quotes it. We found no outbound HTTP call in `NServiceBus.Core` [15, a search for `HttpClient` and `WebRequest`], which answers note 04's open question for the core at this version but not for transports or the platform tools. **Rebus**, **Wolverine**, **Brighter**, **CAP** and **Dapr** have no licence check that we found. We did not search them for telemetry calls beyond OpenTelemetry.

## Part C. Hosting and containment environments

This part treats where a messaging component runs as a set of patterns. It covers three environments, ASP.NET Core in IIS, a self-hosted process on Kestrel or with no web server, and standalone containers, then the patterns that follow, then each library.

### C1. ASP.NET Core in IIS

**In-process and out-of-process.** The ASP.NET Core Module either hosts the application inside the IIS worker process, `w3wp.exe`, which is the in-process model, or forwards requests to a separate Kestrel process, the out-of-process model [50], [51]. In both, IIS decides when the process starts and stops, so a message consumer's life is tied to IIS's process management, not to the broker's work.

**Recycling.** An application pool recycles on a schedule, every 29 hours by default [54], after an idle time-out of 20 minutes by default with no requests [52], [55], on memory limits, and on a change to `web.config` or the application files unless `disallowRotationOnConfigChange` is set [52]. With overlapped rotation, the default unless `disallowOverlappingRotation` is set, IIS starts the new worker process before the old one has stopped [56], so for a moment two processes consume from the same queues. The old process gets `shutdownTimeLimit`, 90 seconds by default for the pool, before it is terminated [55], and in an out-of-process deployment the module's own `shutdownTimeLimit`, 10 seconds by default, governs the Kestrel process when `app_offline.htm` appears [53]. Particular's documentation says that recycling an IIS process "causes the hosted NServiceBus endpoint to shutdown and restart" [22].

**Always running.** A consumer in IIS receives nothing until the first HTTP request starts the process. Microsoft documents setting the pool's start mode to `AlwaysRunning`, the idle time-out to zero, and the Application Initialization module with `preloadEnabled` so IIS sends a request at pool start [52], [57]. It also says that "if the app only hosts background services, avoid IIS hosting and use a Windows Service" [52].

**Identity and configuration.** The worker runs as the pool identity, a virtual account by default, which needs rights to the broker credentials and stores [52]. Settings come from `web.config` environment variables or the host's configuration. A web garden, `maxProcesses` above one, runs several worker processes for one pool [55], and several sites running the same application create several consumers, both of which matter for any singleton work (C4).

**History, for contrast only.** On .NET Framework, background work inside ASP.NET registered with `IRegisteredObject` or used `HostingEnvironment.QueueBackgroundWorkItem` to get a short notice before an app domain shut down. These do not exist in ASP.NET Core, where `IHostedService` replaces them with the generic host's start and stop (B5).

### C2. Self-hosted on Kestrel or with no web server

**Lifetime.** A console or service process runs the generic host. `ConsoleLifetime`, the default, stops the host on SIGTERM, SIGINT or Ctrl+C [58]. `UseWindowsService` or `AddWindowsService` integrates with the Windows service control manager [59]. `UseSystemd` sets `SystemdLifetime`, which notifies systemd that the service is ready and stopping and logs in systemd's format [92]. In the runtime source at v10.0.0 it sends the ready and stopping states, and we found no watchdog notification [34, `Microsoft.Extensions.Hosting.Systemd/src/SystemdLifetime.cs` lines 101 to 108].

**Shutdown budget.** `HostOptions.ShutdownTimeout`, 30 seconds by default, bounds the whole stop, and Kestrel drains HTTP requests within it [58], [34]. Hosted services stop in reverse registration order unless `ServicesStopConcurrently` is set (B5). A background service that throws stops the host by default (B5).

**Web and worker in one process, or apart.** A `WebApplication` hosts HTTP and consumers together, which suits a send-only web front with consumers elsewhere, as Particular recommends for web applications that scale out [22]. A worker with no HTTP surface still needs a health endpoint or a file or process signal for its supervisor (C4). Behind a reverse proxy, forwarded headers middleware restores the client's scheme and address [64].

**Single instance.** A self-hosted process is often assumed to be the only instance, which holds until it is deployed twice, so each library's singleton assumptions matter here as in containers (C4).

### C3. Standalone containers

**Signals and PID 1.** A container's main process is PID 1 and must handle SIGTERM itself. The .NET host does, through `ConsoleLifetime`, if the process is started directly and not through a shell that does not forward signals. Kubernetes sends SIGTERM, waits the termination grace period, 30 seconds by default, then sends SIGKILL [66].

**Three clocks.** The grace period, the host's `ShutdownTimeout`, and the broker's hold on in-flight messages interact. If the grace period is shorter than the host's time-out, the process is killed mid-drain. If a handler outlasts the broker's hold, the message is redelivered to another replica while the first still works on it, after Service Bus's lock duration, one minute by default unless renewed [44], SQS's visibility timeout, 30 seconds by default [45], or RabbitMQ's `consumer_timeout`, 30 minutes by default [37]. **Hypothesis.** A deployment model should state all three and check grace period ≥ host shutdown time-out ≥ longest expected handler, and lock or visibility time-out ≥ longest handler or renewed.

**Probes.** Kubernetes distinguishes liveness (restart if failing), readiness (remove from service endpoints if failing) and start-up (hold the other probes until it passes) [67]. ASP.NET Core health checks can be split into readiness and liveness endpoints [65]. For a consumer, readiness has no traffic to route, so the useful signals are "connected and consuming" for liveness and "started" for start-up. Wolverine, MassTransit and Brighter provide health checks (C6).

**Rolling updates and autoscaling.** A rollout runs old and new replicas together, so both versions compete on the same queues, which needs contract compatibility (A20). KEDA scales a deployment by queue length, with scalers for RabbitMQ (`QueueLength` and rate modes), Azure Service Bus (`messageCount`, 5 by default) and SQS (`queueLength`, 5 by default) [68], [69], [70]. Scaling to zero stops every replica, so work that only a running replica does, an outbox relay, a polling scheduler (A16) or a leader, stops too, and a scheduled message in a library's table is not delivered until something starts a replica.

**Identity.** Workload identity on Kubernetes, managed identity on Azure and IAM roles for service accounts on AWS give a pod a cloud identity without a connection string. RabbitMQ has no such identity integration in the clients we read, so credentials come from mounted secrets or the environment.

**Resources.** The garbage collector treats a container's memory limit as physical memory and sets a heap hard limit of 75 % of it by default when the limit is set [61]. Server GC, `DOTNET_gcServer=1`, uses a heap per core and more memory, workstation GC less [61]. The thread pool and `Environment.ProcessorCount` follow the CPU limit, so a library default derived from the processor count, such as CAP's parallel thread count [28, `CAP.Options.cs` line 31], shrinks with it.

**Images.** Microsoft publishes chiselled and distroless images with no shell and a non-root user [63]. Native AOT shrinks start-up and image size but excludes run-time code generation (B6). Read-only file systems break anything that writes to disk at run time, such as Wolverine's dynamic code mode writing generated source, which its static mode avoids. **Hypothesis**, from B6.

**Sidecars.** Dapr runs as a sidecar container. Its graceful shutdown is set by `dapr.io/graceful-shutdown-seconds`, 5 seconds by default, which must fit in the pod's grace period [71]. A service mesh sidecar can be terminated before the application finishes draining unless ordered.

**Serverless.** In Azure Functions and AWS Lambda the platform owns the receive loop and the instance count, so a library runs inside a function invocation. Wolverine has a `Serverless` durability mode that disables persistence and requires inline endpoints [25, `DurabilitySettings.cs` lines 28 to 31], and MassTransit documents a deploy-only start for topology in Functions [14, `2.configuration/6.topology/deploy.md`].

### C4. The patterns that follow

**Graceful shutdown and drain.** On stop, a consumer stops taking new messages, lets in-flight handlers finish within a budget, acknowledges or abandons what it holds, and closes connections. It applies in all three environments, and its budget is the smallest of the host's time-out, the supervisor's grace period and, in IIS, the pool's shutdown limit.

**The worker and web split.** HTTP and message handling run as separate deployables, so a web scale-out does not multiply consumers and a consumer does not live under IIS recycling. Microsoft's IIS guidance and Particular's web hosting guidance both point to it [52], [22].

**The always-on consumer.** A consumer must run with no inbound HTTP. In IIS that needs `AlwaysRunning`, preload and no idle time-out. Self-hosted processes and containers are always on by nature.

**Singleton consumer and leader election.** Some work must run on one instance at a time, an outbox relay, a scheduler poller, a saga time-out sweeper, or a stream's single active consumer. The ways are a lock in a store (Brighter's sweeper, CAP's storage lock, Rebus's row locks), an elected leader (Wolverine), the broker's own exclusivity (RabbitMQ single active consumer), or one replica by deployment. Note 01 shows that the broker's single active consumer is not a fence (section 2.4), so a lock or a guard in the store is still needed for safety.

**Competing consumers under autoscaling.** Adding replicas adds consumers on the same queues (A2). It is safe for idempotent handlers and unordered work, and needs partitioning for per-key order (A17).

**The outbox relay as a separate deployable.** Running the relay as its own singleton process avoids every replica polling the outbox and makes its instance count explicit. NServiceBus's transactional session remote processor is an instance of this [20].

**Health and readiness for a bus.** A bus is healthy when it is connected and its consumers are running, which libraries expose as health checks (C6).

**Configuration and identity by environment.** Connection strings, secrets and identities come from the environment, with a cloud identity where the broker supports one.

**Topology at deploy time or at start.** Declaring at start needs a management-capable identity in every replica and races when many replicas start together. Declaring at deploy time with a tool lets replicas run with a least-privilege identity (A19).

**In-memory state does not survive a recycle or a scale-in.** Rebus.Async's static reply dictionary [8], Rebus's in-memory error tracker [1], MassTransit's in-memory outbox, and any library's awaiting request client lose their state when a process stops, which IIS does on its schedule and an autoscaler does on its own.

**The sidecar.** Dapr moves broker access, retries and pub/sub into a separate process with its own life, configured by YAML and talking to the application over HTTP or gRPC.

### C5. Comparison by environment

| Concern | IIS in-process or out-of-process | Self-hosted on Kestrel or no web server | Standalone container |
|---|---|---|---|
| Process lifetime | IIS decides, recycle every 29 h, idle 20 min, config changes [52], [54] | the host and its supervisor | the orchestrator |
| Shutdown budget | pool `shutdownTimeLimit` 90 s, module 10 s out-of-process, host 30 s [53], [55] | host 30 s, service manager's limit | grace period 30 s, host 30 s [66] |
| Always-on | needs `AlwaysRunning`, preload, no idle time-out [52] | yes | yes |
| Instance count | overlap during recycle, web gardens, several sites [55], [56] | as deployed | replicas, rollouts, autoscaling |
| Identity | pool identity [52] | service account | workload identity or mounted secrets |
| Scaling | by server | by deployment | by replica count, KEDA [68] to [70] |
| Observability | IIS logs, stdout log option | host logging, systemd journal | stdout, probes, sidecar collectors |

### C6. Each library in these environments

**Rebus.** `AddRebus` registers `RebusBackgroundService`, whose `StartAsync` awaits the bus's creation and whose `StopAsync` calls `IBus.Dispose()` without using the token [7, `ServiceProvider/Internals/RebusBackgroundService.cs` lines 10 to 25]. Disposal stops workers and waits up to `WorkerShutdownTimeout`, one minute by default [1, `Rebus/Config/Options.cs` line 29], which is longer than the host's 30-second default. **Reading:** a stop can therefore outlast the host's budget, and the host cannot cancel the synchronous call. `AddRebusService` runs a bus in an independent container with its own hosted service [7, `Config/HostBuilderExtensions.cs` line 101]. Rebus assumes nothing about being alone except where it keeps state in memory, the error tracker and Rebus.Async (C4). We found no health check package in the repositories we read and no documented IIS guidance.

**MassTransit 8.** `MassTransitHostedService` starts the bus without waiting unless `WaitUntilStarted` is set, and stops it within `StopTimeout` if set, with a separate `ConsumerStopTimeout` [13, `src/MassTransit/MassTransitHostedService.cs` lines 30 to 60, `MassTransitHostOptions.cs` lines 14 to 31]. Not waiting means the web server can accept requests before the bus is connected. It registers a bus health check [13, `src/MassTransit/Monitoring/BusHealthCheck.cs`]. Its delivery service for the bus outbox runs in every replica and serialises by row locks, so no election is needed. It documents a deploy-only start for Functions (C3). Its usage telemetry records whether it runs in Docker or Kubernetes [13, `UsageTracker.cs` lines 250 to 251].

**NServiceBus.** `EndpointHostedService` is an `IHostedLifecycleService` that starts and stops the endpoint, or does nothing when the application runs in installer mode [15, `src/NServiceBus.Core/Hosting/EndpointHostedService.cs` lines 10 to 55]. Particular's documentation recommends send-only endpoints in web applications that scale out, warns about IIS recycling [22], and provides a container template, noting that "each Docker container must include a `license.xml` file" [23]. The outbox has no relay to elect (A11). Delayed delivery on RabbitMQ needs no poller (A16). We did not find a health check in the core.

**Wolverine.** The runtime is itself the hosted service, and a `StopWolverineBeforeItsServicesAreDisposed` disposable makes sure it stops before the container disposes services [25, `src/Wolverine/HostBuilderExtensions.cs` line 311, `Runtime/StopWolverineBeforeItsServicesAreDisposed.cs` lines 15 to 30]. On stop it drains each endpoint, stopping the listener, then waiting for in-flight handlers up to `DrainTimeout`, 30 seconds by default, then drains its stores [25, `Runtime/WolverineRuntime.HostService.cs` lines 825 to 850, `DurabilitySettings.cs` line 1536]. In the default `Balanced` mode it assumes several nodes and elects a leader by a lock in its node storage, which assigns durability agents, scheduled job polling and exclusive listeners to nodes, heart-beating every few seconds and treating a node as stale after one minute [25, `DurabilitySettings.cs` lines 154, 817 to 890, `Runtime/Agents/NodeAgentController.HeartBeat.cs` lines 293 to 299], [26]. `Solo` mode is for one node, and `Serverless` for functions (C3). It registers broker health checks [25, `src/Transports/RabbitMQ/Wolverine.RabbitMQ/Internal/RabbitMqHealthCheck.cs`]. Scaling to zero stops the leader and with it scheduled delivery from storage.

**Brighter.** `ServiceActivatorHostedService` starts the dispatcher with `Receive()` and stops it with `End()` [27, `src/Paramore.Brighter.ServiceActivator.Extensions.Hosting/ServiceActivatorHostedService.cs` lines 42 to 87]. `End` posts a quit message to each channel, each pump finishes its current message, acknowledges and stops, and the dispatcher waits up to its `ShutdownTimeout`, 10 seconds by default [27, `Dispatcher.cs` lines 113 to 298, `MessagePump.cs` line 61]. The outbox sweeper, archiver and stale message monitor are hosted services that take a distributed lock, so they may run in every replica [27, `src/Paramore.Brighter.Outbox.Hosting`]. Health checks exist for the sweeper and the dispatcher [27, `Outbox.Hosting/HealthChecks`, `src/Paramore.Brighter.ServiceActivator.Extensions.Diagnostics`].

**Dapr.** The application is an ordinary ASP.NET Core process, and the sidecar owns broker connections, retries and shutdown of subscriptions, with its own graceful shutdown default of five seconds [71]. In IIS there is no sidecar model. Dapr presumes a self-hosted sidecar process or Kubernetes.

**CAP.** Its bootstrapper is a hosted service that starts processors for dispatch, retry, delayed messages and collection, which run in every instance and coordinate only with `UseStorageLock` [28, `src/DotNetCore.CAP/Internal/IBootstrapper.Default.cs`, `Processor`].

| | IIS | Self-hosted | Container | Serverless |
|---|---|---|---|---|
| Rebus | works with always-on settings, stop can exceed host budget | works | works, set grace period above one minute or shorten `WorkerShutdownTimeout` | not documented |
| MassTransit 8 | works with always-on settings | works | works, health check, row-locked outbox delivery | deploy-only topology documented |
| NServiceBus | documented, recycling restarts the endpoint, send-only recommended for web | works | template and licence file | not read |
| Wolverine | works with always-on settings, leader churn on recycle **hypothesis** | works | works, `Balanced` election, drain 30 s | `Serverless` mode |
| Brighter | works with always-on settings | works | works, locks for sweeper | not documented |
| Dapr | no sidecar model | sidecar process | sidecar, 5 s shutdown | separate model |
| CAP | works with always-on settings | works | works, storage lock optional | not documented |

### C7. What this implies for LATTICE and for a generator

**Hypotheses.** A deployment model would carry, for each deployable, its role profile (ADR-A50), its instance count or range, whether it holds a singleton role (relay, scheduler, reaper, stream consumer) and how that role is fenced, its shutdown budget and the supervisor's grace period, and for each queue or stream it consumes the broker's lock, visibility or consumer time-out and the longest expected handler. A generator could check the inequalities in C3 and refuse a deployment where a singleton has no fence or where scale to zero would stop a relay with pending receipts. The studio's writer is a singleton per partition by the broker's single active consumer and safe by the store's guard (note 01, section 2.4), which is the fenced singleton pattern done by hand. The outbox relay planned in model X3 is a candidate for the separate-deployable pattern.

## Part D. Reading across

### D1. Matrix of patterns by solution

Each cell is one of **built in**, **limits** (built in with limits), **extension** (a separate package or custom code the library is designed for), or **absent**. The section gives the evidence.

| Pattern | Rebus | MassTransit 8 | NServiceBus | Wolverine | Brighter | CAP | Dapr | Own layer |
|---|---|---|---|---|---|---|---|---|
| A1 envelope of our own design | limits | limits | limits | extension | built in | absent | limits | built in |
| A2 competing consumers | built in | built in | built in | built in | built in | limits | built in | built in |
| A3 pub/sub topology | limits | built in | built in | built in | built in | limits | built in | extension |
| A4 routing | built in | built in | built in | built in | limits | limits | built in | extension |
| A5 request and reply | extension | built in | extension | built in | limits | absent | absent | extension |
| A5 direct reply-to | absent | built in | not read | absent | absent | absent | absent | built in |
| A6 pipeline | built in | built in | built in | built in | built in | limits | extension | extension |
| A7 explicit registration | built in | built in | built in | built in | built in | absent | built in | built in |
| A8 retry and back-off | limits | built in | built in | built in | built in | limits | built in | extension |
| A8 circuit breaker | extension | built in | limits | built in | built in | absent | built in | extension |
| A9 broker dead-lettering | limits | limits | limits | built in | built in | absent | built in | built in |
| A10 inbox | absent | limits | built in | built in | built in | absent | limits | extension |
| A11 outbox | limits | built in | built in | built in | built in | built in | limits | extension |
| A12 transactional session | built in | built in | extension | built in | built in | built in | absent | extension |
| A13 saga as explicit state machine | absent | built in | absent | absent | limits | absent | limits | extension |
| A13 saga with persisted state | built in | built in | built in | built in | limits | absent | built in | extension |
| A14 routing slip | limits | built in | absent | absent | absent | absent | absent | extension |
| A15 claim check | built in | built in | extension | built in | built in | absent | absent | built in |
| A16 scheduling on RabbitMQ | extension | extension | built in | built in | extension | built in | built in | extension |
| A17 super stream with SAC | absent | absent | absent | absent | absent | absent | absent | built in |
| A17 per-key order | absent | built in | absent | built in | limits | absent | absent | extension |
| A18 concurrency and prefetch | built in | built in | built in | built in | built in | limits | built in | built in |
| A19 provisioning switchable off | built in | built in | built in | built in | built in | absent | limits | built in |
| A19 topology from a file | absent | absent | limits | absent | absent | absent | built in | built in |
| A20 raw bodies | extension | limits | extension | extension | built in | absent | built in | built in |
| A20 CloudEvents binary | absent | absent | absent | absent | built in | absent | absent | extension |
| A21 several buses | built in | built in | built in | built in | built in | absent | built in | extension |
| A22 trace propagation | extension | built in | built in | built in | built in | extension | built in | extension |
| A23 in-memory testing | built in | built in | limits | built in | built in | limits | limits | extension |
| A23 time control | built in | limits | absent | limits | limits | absent | absent | extension |
| A24 in-process mediator | absent | built in | absent | built in | built in | absent | absent | extension |
| C4 graceful drain | limits | built in | built in | built in | built in | limits | built in | extension |
| C4 singleton by lock or election | limits | limits | absent | built in | limits | limits | absent | extension |
| C4 health checks | absent | built in | absent | built in | built in | absent | built in | extension |

"Own layer" cells say what the broker clients give us directly (built in) and what we would write (extension).

### D2. Each solution's design centre

**Rebus** is a small, conventional service bus whose centre is the handler and the transport abstraction. Its pipeline of steps is short and inspectable, and its configuration is code with one injector for steps. It makes simple send, publish, defer and sagas easy, and testing with a fake bus and clock easy. It makes non-.NET peers, ordered consumption, streams and an inbox hard, and it keeps retry counts and request replies in process memory.

**MassTransit 8** is a full framework whose centre is the typed message and the broker topology it derives from types. It realises nearly every pattern, with a state machine for sagas, Courier for routing slips, outboxes with an inbox, job consumers and riders. It makes polymorphic publish, sagas as state machines and broker-native features easy. It makes a wire of our own design, a topology from a file and a static view of what will run hard, since its topology and envelope come from types and its runtime emits code. Its 8.x line is the last Apache-2.0 one (note 04).

**NServiceBus** is a framework whose centre is the logical endpoint and its recoverability, with the outbox as an inbox and a pipeline of stages. It makes reliable handling, recoverability policy, deploy-time installers and Service Bus topology from JSON easy. It makes a foreign wire, ordering and in-process mediation hard, and its licence is the reason the other notes treat it separately.

**Wolverine** is a runtime whose centre is code generation, handlers as plain methods with middleware woven into generated adapters, and a durable store with node agents. It makes in-process and remote handling one model, error policies, partitioning and durable scheduling easy, and in 7.0 it makes the generated code a committed artefact. It makes running without its store hard once durability is on, since leadership, scheduling and recovery live there, and its naming and some state are process-wide.

**Brighter** is a command processor whose centre is the explicit request, handler and mapper, with a service activator for consumption. It states pipelines in attributes, transports and topology per subscription, provisioning with `OnMissingChannel`, and CloudEvents in binary mode. It makes a wire of our design and an explicit structure easy. It makes sagas hard, since its workflow package has only an in-memory store, and it has no stream consumer.

**CAP** is an outbox-first event bus whose centre is the published and received tables. It makes "publish with the database transaction" easy and little else, with no point-to-point send, no saga and no CloudEvents.

**Dapr** is a sidecar runtime whose centre is the CloudEvents-wrapped pub/sub building block and declarative components. It makes language neutrality and declarative topology easy, and makes broker-specific features, such as super streams and direct reply-to, hard to reach.

**Our own layer** has no design centre until we give it one. Its centre would be the contract file and the emitter, with everything else written and owned.

### D3. What the patterns imply for LATTICE's needs

**Hypotheses**, from note 01 and the patterns above.

The studio already realises by hand, without a library: point-to-point and competing consumers on its job and run queues (A2), publish and subscribe with server-named queues per instance on the events exchange (A3), sender-computed content-based routing for writes (A4), direct reply-to through a stream (A5), per-kind redelivery including none (A8), broker dead-lettering (A9), an idempotent consumer with receipts in the authoritative store (A10), a claim check by IRI (A15), expiry instead of scheduling (A16), per-key order through a super stream with a single active consumer and offsets stored after apply (A17), prefetch per consumer (A18), topology from a contract file (A19), raw bodies and binary CloudEvents (A20), and a fenced singleton per partition (C4).

It lacks, or has only in plans: an outbox relay that publishes receipts per stream in order (A11, model X3), a named saga with detector and reaper (A13, ADR-A48), a deterministic harness that drives interleavings (A23, DN-Q14), trace propagation beyond `correlation_id` (A22), and a declarative retry table and circuit breaker (A8, finding F17 of the multi-store plan).

The patterns no library realises in LATTICE's form are the ones the studio's safety rests on, receipts in the authoritative store, offsets stored after apply on a super stream, and a relay per stream. The patterns every library realises well, retries, dead letters, scheduling and pipelines, are the ones the studio needs least, since it chose expiry, no retry and the broker's dead-lettering.

### D4. What a model-driven generator would need from each pattern

| Declarative input | Rebus | MassTransit 8 | NServiceBus | Wolverine | Brighter | Own layer |
|---|---|---|---|---|---|---|
| topology (exchanges, queues, bindings, DLX) | declarations off, created elsewhere | consume topology off or deploy-only | installers off, Service Bus JSON | `AutoProvision` off, declared in code | `OnMissingChannel.Assume` | the emitter's file |
| routes | type router calls | endpoint conventions, send topology | `RouteToEndpoint` calls | publishing rules | publications | generated table |
| message identity | type name convention | `[MessageUrn]` | type names | `[MessageIdentity]` | mapper per type | contract |
| codecs | `ISerializer` | raw JSON or custom serialiser | envelope handler and serialiser | envelope mapper | message mapper | generated |
| handler registration | `AddRebusHandler<T>` | `AddConsumer<T>` | `AddHandler<T>`, generated registry | explicit types, pre-generated adapters | registries | generated |
| retry policy | retry settings, fail-fast | `Use...` calls | recoverability policy function | error policy rules | attributes, subscription settings | declared table |
| saga states and transitions | handler code | state machine declaration | handler code | handler code | workflow steps | generated state machine |
| outbox boundary | `UseOutbox` scope | outbox configuration | outbox and session | durable mode | deposit and clear | one store request |
| ordering class | none | partitioner, SAC | none | partitioning rules | partition key | partition key |
| deployment facts | worker shutdown timeout | stop time-outs | none | durability mode, drain time-out | dispatcher time-out | deployment model |

Brighter and Wolverine's explicit mode accept the most inputs as declarations in code a generator can write. MassTransit accepts saga state machines as declarations, which suits model X6 and DN-5b. NServiceBus accepts Service Bus topology as a file. None accepts the deployment facts of Part C as data, so a generator would carry those in its own model.

## What we could not establish

- Behaviour at run time. Every statement is a reading of code at the versions named. We did not observe a shutdown, a recycle, a redelivery or a rollout.
- AWSSDK.SQS and SNS were not read as source. Statements about SQS rest on the AWS service documentation.
- Wolverine 6.67.1, the last stable release, was not read. Where 7.0 changed a default, such as pre-generated code in production, 6.x may differ.
- NServiceBus's callbacks, bridge, transactional session and testing packages were not read as source, only as documentation.
- Whether RabbitMQ 4 rejects or ignores Rebus's `x-ha-policy` queue argument was not tested.
- Rebus.Async's behaviour when a reply reaches a competing instance was read, not observed, and what the ordinary pipeline then does depends on the handlers registered.
- Rebus's `WorkerShutdownTimeout` exceeding the host's `ShutdownTimeout` was read, not observed, and the host's handling of a synchronous `StopAsync` past its time-out was not tested.
- Brighter's ordering guarantees for outbox sweeps, Wolverine's outbox order, and CAP's dispatch order were not stated in the code we read.
- Telemetry calls other than OpenTelemetry in Rebus, Wolverine, Brighter, CAP and Dapr were not searched for exhaustively.
- We did not read the Azure Functions or AWS Lambda integrations of any library.

## Corrections our reading implies for notes 02 to 06

1. **MassTransit and direct reply-to.** Note 04, section 9, lists as a weakness that "neither RabbitMQ streams nor direct reply-to were found". MassTransit 8.5.12 supports direct reply-to through `CreateReplyToClientFactory` and `SetRabbitMqReplyToRequestClientFactory` [13, `src/Transports/MassTransit.RabbitMqTransport/RabbitMqRequestClientExtensions.cs` lines 14 to 27], and note 04's own section 8 records a stream queue consumed over AMQP from a given offset. The weakness line contradicts both.
2. **CloudEvents binary mode.** Note 06, section 1, says no library was found to produce CloudEvents in the AMQP binary binding. Note 05 already refines this, and our reading confirms that Brighter's RabbitMQ gateway writes binary-mode attributes on every message [27, `RmqMessagePublisher.cs` lines 166 to 226]. Note 06 should also say that Brighter uses the `cloudEvents_` separator where the studio uses `cloudEvents:`, both permitted by the binding, which asks consumers to understand both [35].
3. **Rebus's outbox query.** Note 03 records a "malformed eager-send query" as not verified. Our reading of `SqlServerOutboxStorage.cs` line 215 at 8.4.1 confirms a missing `AND` between the correlation and sent conditions [5].
4. **The stream client's credit.** Note 01 lists returning flow credit as messages are processed as a probe question. RabbitMQ.Stream.Client 1.13.0 exposes a manual credit strategy, `ConsumerFlowStrategy.ConsumerCredits` [32, `IConsumer.cs` lines 136 to 165], so the question becomes whether it behaves as documented, not whether it exists. Note 01 is not among the notes being corrected, so we record this for the synthesis.
5. **NServiceBus telemetry.** Notes 04 and 06 leave open whether NServiceBus sends telemetry. We found no outbound HTTP in `NServiceBus.Core` 10.2.10 (B13), which narrows the question to the transports and tools.

## References

Repositories were cloned on 2026-12-07 at the tag or commit named and read without building. Pages were read on 2026-12-07.

1. Rebus, tag 8.11.0, commit `965a379`. https://github.com/rebus-org/Rebus
2. Rebus.RabbitMq, tag 11.0.0, commit `7e8933d`. https://github.com/rebus-org/Rebus.RabbitMq
3. Rebus.AzureServiceBus, tag 10.7.1, commit `82a2acf`. https://github.com/rebus-org/Rebus.AzureServiceBus
4. Rebus.AmazonSQS, tag 8.1.0, commit `a270df2`. https://github.com/rebus-org/Rebus.AmazonSQS
5. Rebus.SqlServer, tag 8.4.1, commit `1ee018e`. https://github.com/rebus-org/Rebus.SqlServer
6. Rebus.PostgreSql, tag 9.1.1, commit `b483514`. https://github.com/rebus-org/Rebus.PostgreSql
7. Rebus.ServiceProvider, tag 10.8.0, commit `6549b59`. https://github.com/rebus-org/Rebus.ServiceProvider
8. Rebus.Async, tag 10.0.0, commit `fcb4e34`. https://github.com/rebus-org/Rebus.Async
9. Rebus.TestHelpers, tag 9.3.0, commit `115c261`. https://github.com/rebus-org/Rebus.TestHelpers
10. Rebus.TransactionScopes, tag 7.0.1, commit `268c226`. https://github.com/rebus-org/Rebus.TransactionScopes
11. Rebus.OpenTelemetry, tag 1.5.0, commit `f9c0446`. https://github.com/rebus-org/Rebus.OpenTelemetry
12. Rebus.CircuitBreaker, tag 0.0.5, commit `f1551bb`. https://github.com/rebus-org/Rebus.CircuitBreaker
13. MassTransit, tag v8.5.12, commit `d9f61f7`. https://github.com/MassTransit/MassTransit
14. MassTransit documentation, `doc/content` in the MassTransit repository at commit `e8ecd6de9` of 2026-03-12, the last commit before the documentation was removed from the repository by commit `87b5dc0c0`. https://github.com/MassTransit/MassTransit
15. NServiceBus, tag 10.2.10, commit `7df39b7`. https://github.com/Particular/NServiceBus
16. NServiceBus.RabbitMQ, tag 11.2.2, commit `477750e`. https://github.com/Particular/NServiceBus.RabbitMQ
17. NServiceBus.Transport.AzureServiceBus, tag 6.6.2, commit `e105cc4`. https://github.com/Particular/NServiceBus.Transport.AzureServiceBus
18. NServiceBus.AmazonSQS, tag 9.1.1, commit `088892f`. https://github.com/Particular/NServiceBus.AmazonSQS
19. Particular Software, "Outbox". https://docs.particular.net/nservicebus/outbox.md
20. Particular Software, "Transactional session". https://docs.particular.net/nservicebus/transactional-session.md
21. Particular Software, "Saga concurrency". https://docs.particular.net/nservicebus/sagas/concurrency.md
22. Particular Software, "Web application hosting". https://docs.particular.net/nservicebus/hosting/web-application.md
23. Particular Software, "Docker Container Host". https://docs.particular.net/nservicebus/hosting/docker-host.md
24. Particular Software, "Recoverability". https://docs.particular.net/nservicebus/recoverability.md
25. Wolverine, tag V7.0.0-rc.7, commit `8b2febf`, including `docs/`. https://github.com/JasperFx/wolverine
26. Wolverine documentation, "Troubleshooting and Leadership Election". https://wolverinefx.net/guide/durability/leadership-and-troubleshooting
27. Brighter, tag 10.8.2, commit `d79d5cd`. https://github.com/BrighterCommand/Brighter
28. DotNetCore.CAP, tag v10.1.0, commit `601a52a`. https://github.com/dotnetcore/CAP
29. Dapr .NET SDK, tag v1.19.1, commit `70499eb`. https://github.com/dapr/dotnet-sdk
30. Dapr components-contrib, tag v1.16.0, commit `635fe87`, `pubsub/rabbitmq/metadata.go`. https://github.com/dapr/components-contrib
31. RabbitMQ .NET client, tag v7.3.0, commit `04db999`. https://github.com/rabbitmq/rabbitmq-dotnet-client
32. RabbitMQ stream .NET client, tag v1.13.0, commit `0159127`. https://github.com/rabbitmq/rabbitmq-stream-dotnet-client
33. Azure SDK for .NET, tag `Azure.Messaging.ServiceBus_7.20.1`, `sdk/servicebus/Azure.Messaging.ServiceBus/src`. https://github.com/Azure/azure-sdk-for-net
34. .NET runtime, tag v10.0.0, `src/libraries/Microsoft.Extensions.Hosting/src/Internal/Host.cs`, `HostOptions.cs`, `src/libraries/Microsoft.Extensions.Hosting.Abstractions/src/BackgroundService.cs`, `src/libraries/Microsoft.Extensions.Hosting.Systemd/src/SystemdLifetime.cs`. https://github.com/dotnet/runtime
35. CloudEvents, "AMQP Protocol Binding for CloudEvents", section 3.1.3.1. https://raw.githubusercontent.com/cloudevents/spec/main/cloudevents/bindings/amqp-protocol-binding.md
36. RabbitMQ, "Streams and Super Streams". https://www.rabbitmq.com/docs/streams
37. RabbitMQ, "Consumers", delivery acknowledgement timeout. https://www.rabbitmq.com/docs/consumers
38. RabbitMQ, "Direct Reply-to". https://www.rabbitmq.com/docs/direct-reply-to
39. RabbitMQ, "Dead Letter Exchanges". https://www.rabbitmq.com/docs/dlx
40. Microsoft Learn, "Service Bus dead-letter queues". https://learn.microsoft.com/en-us/azure/service-bus-messaging/service-bus-dead-letter-queues
41. Microsoft Learn, "Message sessions". https://learn.microsoft.com/en-us/azure/service-bus-messaging/message-sessions
42. Microsoft Learn, "Duplicate detection". https://learn.microsoft.com/en-us/azure/service-bus-messaging/duplicate-detection
43. Microsoft Learn, "Message sequencing and timestamps". https://learn.microsoft.com/en-us/azure/service-bus-messaging/message-sequencing
44. Microsoft Learn, "Message transfers, locks, and settlement". https://learn.microsoft.com/en-us/azure/service-bus-messaging/message-transfers-locks-settlement
45. AWS, "Amazon SQS visibility timeout". https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.html
46. AWS, "Amazon SQS delay queues". https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-delay-queues.html
47. AWS, "Exactly-once processing in Amazon SQS". https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/FIFO-queues-exactly-once-processing.html
48. AWS, "Using dead-letter queues in Amazon SQS". https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.html
49. Enterprise Integration Patterns, "Competing Consumers". https://www.enterpriseintegrationpatterns.com/patterns/messaging/CompetingConsumers.html
50. Microsoft Learn, "ASP.NET Core Module (ANCM) for IIS". https://learn.microsoft.com/en-us/aspnet/core/host-and-deploy/aspnet-core-module
51. Microsoft Learn, "In-process hosting with IIS and ASP.NET Core". https://learn.microsoft.com/en-us/aspnet/core/host-and-deploy/iis/in-process-hosting
52. Microsoft Learn, "Advanced configuration of the ASP.NET Core Module and IIS". https://learn.microsoft.com/en-us/aspnet/core/host-and-deploy/iis/advanced
53. Microsoft Learn, "web.config file", ASP.NET Core Module attributes. https://learn.microsoft.com/en-us/aspnet/core/host-and-deploy/iis/web-config
54. Microsoft Learn, IIS configuration reference, "Periodic Restart Settings". https://learn.microsoft.com/en-us/iis/configuration/system.applicationhost/applicationpools/add/recycling/periodicrestart/
55. Microsoft Learn, IIS configuration reference, "Process Model Settings for an Application Pool". https://learn.microsoft.com/en-us/iis/configuration/system.applicationhost/applicationpools/add/processmodel
56. Microsoft Learn, IIS configuration reference, "Recycling Settings for an Application Pool". https://learn.microsoft.com/en-us/iis/configuration/system.applicationhost/applicationpools/add/recycling/
57. Microsoft Learn, "IIS 8.0 Application Initialization". https://learn.microsoft.com/en-us/iis/get-started/whats-new-in-iis-8/iis-80-application-initialization
58. Microsoft Learn, ".NET Generic Host". https://learn.microsoft.com/en-us/dotnet/core/extensions/generic-host
59. Microsoft Learn, "Create Windows Service using BackgroundService". https://learn.microsoft.com/en-us/dotnet/core/extensions/windows-service
60. Microsoft Learn, "BackgroundService runs all of ExecuteAsync as a Task" (.NET 10 breaking change). https://learn.microsoft.com/en-us/dotnet/core/compatibility/extensions/10.0/backgroundservice-executeasync-task
61. Microsoft Learn, "Runtime configuration options for garbage collection". https://learn.microsoft.com/en-us/dotnet/core/runtime-config/garbage-collector
62. Microsoft Learn, "Native AOT deployment". https://learn.microsoft.com/en-us/dotnet/core/deploying/native-aot/
63. Microsoft Learn, ".NET container images". https://learn.microsoft.com/en-us/dotnet/core/docker/container-images
64. Microsoft Learn, "Configure ASP.NET Core to work with proxy servers and load balancers". https://learn.microsoft.com/en-us/aspnet/core/host-and-deploy/proxy-load-balancer
65. Microsoft Learn, "Health checks in ASP.NET Core". https://learn.microsoft.com/en-us/aspnet/core/host-and-deploy/health-checks
66. Kubernetes, "Pod Lifecycle", termination of pods. https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/
67. Kubernetes, "Configure Liveness, Readiness and Startup Probes". https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/
68. KEDA, "RabbitMQ Queue" scaler, 2.18. https://keda.sh/docs/2.18/scalers/rabbitmq-queue/
69. KEDA, "Azure Service Bus" scaler, 2.18. https://keda.sh/docs/2.18/scalers/azure-service-bus/
70. KEDA, "AWS SQS Queue" scaler, 2.18. https://keda.sh/docs/2.18/scalers/aws-sqs/
71. Dapr, "Dapr arguments and annotations for daprd, CLI, and Kubernetes". https://docs.dapr.io/reference/arguments-annotations-overview/
72. Dapr, "Publishing and subscribing to messages without CloudEvents". https://docs.dapr.io/developing-applications/building-blocks/pubsub/pubsub-raw/
73. Dapr, "How-To: Enable the transactional outbox pattern". https://docs.dapr.io/developing-applications/building-blocks/state-management/howto-outbox/
74. Microsoft Learn, "Dependency injection guidelines". https://learn.microsoft.com/en-us/dotnet/core/extensions/dependency-injection-guidelines
75. Microsoft Learn, "AsyncLocal<T> Class". https://learn.microsoft.com/en-us/dotnet/api/system.threading.asynclocal-1
76. Microsoft Learn, "TransactionScopeAsyncFlowOption Enum". https://learn.microsoft.com/en-us/dotnet/api/system.transactions.transactionscopeasyncflowoption
77. Microsoft Learn, "TransactionManager.ImplicitDistributedTransactions Property". https://learn.microsoft.com/en-us/dotnet/api/system.transactions.transactionmanager.implicitdistributedtransactions
78. Microsoft Learn, "ValueTask<TResult> Struct". https://learn.microsoft.com/en-us/dotnet/api/system.threading.tasks.valuetask-1
79. Microsoft Learn, "Task expressions" (F#). https://learn.microsoft.com/en-us/dotnet/fsharp/language-reference/task-expressions
80. Microsoft Learn, "Async programming in F#". https://learn.microsoft.com/en-us/dotnet/fsharp/tutorials/async
81. Microsoft Learn, "How to use source generation in System.Text.Json". https://learn.microsoft.com/en-us/dotnet/standard/serialization/system-text-json/source-generation
82. Microsoft Learn, "Supported types in System.Text.Json", F# discriminated unions. https://learn.microsoft.com/en-us/dotnet/standard/serialization/system-text-json/supported-types
83. Microsoft Learn, "Prepare .NET libraries for trimming". https://learn.microsoft.com/en-us/dotnet/core/deploying/trimming/prepare-libraries-for-trimming
84. Microsoft Learn, "System.Threading.Channels library". https://learn.microsoft.com/en-us/dotnet/core/extensions/channels
85. Microsoft Learn, "Adding distributed tracing instrumentation". https://learn.microsoft.com/en-us/dotnet/core/diagnostics/distributed-tracing-instrumentation-walkthroughs
86. Microsoft Learn, "Central Package Management". https://learn.microsoft.com/en-us/nuget/consume-packages/central-package-management
87. Microsoft Learn, "PackageReference in project files", locking dependencies. https://learn.microsoft.com/en-us/nuget/consume-packages/package-references-in-project-files
88. Microsoft Learn, "Strong naming" (library guidance). https://learn.microsoft.com/en-us/dotnet/standard/library-guidance/strong-naming
89. Microsoft Learn, "Options pattern in .NET". https://learn.microsoft.com/en-us/dotnet/core/extensions/options
90. Microsoft Learn, "Background tasks with hosted services in ASP.NET Core". https://learn.microsoft.com/en-us/aspnet/core/fundamentals/host/hosted-services
91. NuGet, FSharp.SystemTextJson version index. https://api.nuget.org/v3-flatcontainer/fsharp.systemtextjson/index.json
92. Microsoft Learn, "SystemdHostBuilderExtensions.UseSystemd Method". https://learn.microsoft.com/en-us/dotnet/api/microsoft.extensions.hosting.systemdhostbuilderextensions.usesystemd
93. Particular Software, "Assembly scanning". https://docs.particular.net/nservicebus/hosting/assembly-scanning.md
94. Particular Software, "Testing NServiceBus". https://docs.particular.net/nservicebus/testing.md
95. NuGet, `DotNetCore.CAP.AmazonSQS` 10.1.0 nuspec. https://api.nuget.org/v3-flatcontainer/dotnetcore.cap.amazonsqs/10.1.0/dotnetcore.cap.amazonsqs.nuspec
