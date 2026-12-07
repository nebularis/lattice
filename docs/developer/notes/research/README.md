<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Research on messaging and composition for LATTICE's .NET runtime

2026-12-07

This folder gathers what LATTICE's platform layer needs from a .NET messaging and dependency injection library, and what the candidates offer against it. It is evidence for a later decision on de-coupled runtime components and is not a decision itself.

These are research notes. They decide nothing.

## The notes

| Note | What it covers |
|---|---|
| [06, synthesis](06-synthesis.md) | Read first. Sets the candidates against the goals, the constraints and the requirements, lists the routes worth testing, the contradictions, what is not verified and the open questions |
| [01, LATTICE's runtime requirements](01-lattice-runtime-requirements.md) | What LATTICE's records, branches and models require of a library, as 33 numbered requirements and 12 open questions |
| [02, dependency injection](02-dependency-injection.md) | The default .NET container, open-source containers and compile-time generators, and composition we write ourselves, in C# and F# |
| [03, Rebus](03-rebus.md) | Rebus and its RabbitMQ, Azure Service Bus, Azure Tables and Amazon SQS integrations, its outbox, wire format, advisories and supply chain |
| [04, MassTransit and NServiceBus](04-masstransit-and-nservicebus.md) | The licence position of both, their capabilities, advisories and supply chain, and their fit as targets for generated code |
| [05, Wolverine and the other options](05-wolverine-and-other-options.md) | Wolverine in depth, then Brighter, CAP, Dapr, SlimMessageBus and the rest, licence drift in the .NET ecosystem, and a thin layer of our own over the brokers' clients |

## How the notes were produced

Sources were fetched on 2026-12-07. We preferred primary sources, such as licence files, package metadata, source code at a named commit, vendor pages and advisory databases, and each claim cites its source. Nothing was built or run. A statement marked hypothesis is our inference. Several documentation hosts and the GitHub API were unreachable from the sessions that wrote the notes, so some statements rest on a repository copy of a page or are marked not verified, as each note says. Note 01 reads LATTICE's own records and branches rather than outside sources.
