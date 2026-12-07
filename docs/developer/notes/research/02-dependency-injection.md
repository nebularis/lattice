<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Composing a .NET application: the default container, open-source containers and hand-written composition

2026-12-07

We compared three ways to compose the .NET 10 runtime components LATTICE's platform layer will need. They are `Microsoft.Extensions.DependencyInjection` with the generic host, the open-source containers and the compile-time generators around it, and composition we write ourselves, in pure DI and in F#'s functional forms. We read package metadata from NuGet, advisories from OSV and NVD, and each project's own repository and documentation. Three findings stand out. Every major messaging library now assumes the `Microsoft.Extensions.DependencyInjection` abstraction, and two of them dropped their own container adapters. Several containers have stopped moving (Unity, Ninject, Castle Windsor, StrongInject, and Grace, whose author has announced its sunset), and two of their ASP.NET Core adapters resolve transitive dependencies with known advisories. Microsoft has said it will not build a source-generated container, so compile-time composition comes from third parties or from our own generator. Source generators run only in the C# compiler, which matters for F# cores.

This is a research note. It decides nothing.

Every factual claim cites a numbered reference, read on 2026-12-07. A statement marked **hypothesis** is our inference. "Not verified" means we looked and could not confirm it. Several hosts were unreachable from our session (learn.microsoft.com, the Autofac, Particular, MassTransit and .NET Foundation sites, and the blogs of cited authors), so we read the same documents from their source repositories where they exist and say where we relied on a search engine's summary.

## 1. Scope and method

- **Metadata.** Latest version, publication date, licence expression, owners, reserved-prefix status and download counts come from the NuGet search and registration APIs [1][2]. Transitive dependencies come from each package's dependency groups for `net10.0`, or the nearest framework below it, resolved to the lowest version each range admits, which is NuGet's default [3]. Our resolver is a simplification of NuGet's, so `dotnet list package --vulnerable --include-transitive` on a real project is the check that settles it.
- **Advisories.** OSV [4] was queried by package name, and again for every package and resolved version in each closure. OSV imports GitHub's reviewed advisories for NuGet, so GHSA identifiers appear in its results. The GitHub advisory API itself was not reachable from our session. NVD [5] was queried by keyword for each container's name.
- **Signing and provenance.** We downloaded each package and read the signer certificates in `.signature.p7s`, the `<repository>` element of the `.nuspec`, and whether a symbol package exists [3].
- **Maintenance.** Release history from the registration API [1], plus each repository's README and page where reachable [20]–[38].

Versions and dates in this note are as of 2026-12-07. .NET 11 shipped on 2026-11-10 (the `11.0.0` packages of `Microsoft.Extensions.*` carry that date [1]), and the platform targets .NET 10.

## 2. Option 1, `Microsoft.Extensions.DependencyInjection` and the generic host

### 2.1 Project facts

| Fact | `Microsoft.Extensions.DependencyInjection` | `Microsoft.Extensions.Hosting` |
|---|---|---|
| Licence (SPDX) | MIT [1] | MIT [1] |
| Latest, date | 11.0.0, 2026-11-10, with 10.0.15 the same day for the .NET 10 line [1] | 11.0.0, 2026-11-10 [1] |
| Cadence | monthly servicing releases on the .NET 10 line, 10.0.9 to 10.0.15 between June and November 2026 [1] | same [1] |
| Downloads | 8.72 billion, and 14.28 billion for `.Abstractions` [2] | 1.81 billion [2] |
| Owners on NuGet, reserved prefix | aspnet, dotnetframework, Microsoft, prefix reserved [2] | same [2] |
| Source and governance | `dotnet/runtime`, built from the `dotnet/dotnet` repository [3][12] | same |
| Direct, transitive dependencies on `net10.0` | 1 (`.Abstractions`), 1 [3] | 22 direct, 31 transitive, all `Microsoft.Extensions.*` [3] |
| Signed | author-signed by Microsoft Corporation and repository-signed by NuGet [3] | same [3] |
| Advisories | none in OSV for either package [4], none in NVD by name [5] | none in the closure at resolved versions [4] |

The runtime README states the contribution bar as "The APIs and functionality are mature, but do get extended occasionally" [12]. End of life follows the .NET support policy, and no commercial turn is possible under MIT for released versions.

### 2.2 Features

- **Lifetimes and scopes.** Singleton, scoped and transient [8]. A scoped service resolved from the root becomes a de facto singleton, and scope validation catches it [6].
- **Validation at build time.** `ServiceProviderOptions.ValidateScopes` and `ValidateOnBuild` are both set to "is the environment Development" by the host builder [13]. `ValidateOnBuild` does not validate open generic services [14]. **Hypothesis.** It cannot see dependencies that a factory lambda resolves, since the lambda is opaque to the container, so a graph built from factories validates weakly.
- **Keyed services.** `AddKeyedSingleton`, `AddKeyedScoped`, `AddKeyedTransient`, `[FromKeyedServices]` and `KeyedService.AnyKey`, with .NET 10 throwing when `GetKeyedService` is called with `AnyKey` [6][9]. Keyed services need version 8.0 or later [36].
- **What it leaves out.** Microsoft lists property injection, child containers, custom lifetime management, `Func<T>` for lazy initialisation and convention-based registration as reasons to replace it [7]. It has no decorator API (Scrutor adds one [32]) and no interception.
- **Disposal.** It disposes what it creates, calling `DisposeAsync` on `IAsyncDisposable` services [7]. Async factories are discouraged, since they can deadlock [7].
- **Diagnostics.** Exceptions at build or resolve time. It has no graph visualisation (not verified beyond the documentation we read).
- **Native AOT and trimming.** Microsoft considers it safe for trimmed and Native AOT applications since the work tracked in dotnet/runtime#44432, closed 2024-08-30 [15]. Resolution still uses runtime reflection, which an ASP.NET Core proposal cites as a start-up cost [16], while ASP.NET Core's Native AOT guidance asks for source generators in place of unbounded reflection [11].
- **Source generation.** On closing #44432 a .NET team member wrote "I don't believe we will add support for a source generated DI system", and another wrote "The current model is incompatible with source generators" and "We would need to design a new system that was statically analyzable to make this work" [15]. A 2025 request was closed as a duplicate of dotnet/runtime#82679, with the comment that it "has been filed at least 5 times" [16]. We found no Microsoft source-generated container in 2026.

### 2.3 The contract other libraries conform to

`IServiceCollection`, `ServiceDescriptor` and `IServiceProvider`, with `IServiceProviderFactory<TBuilder>` for replacing the provider, are the contract that Autofac, DryIoc, Grace, Lamar, LightInject, Stashbox and Unity adapt to [12]. Microsoft's own list of containers for ASP.NET Core adds Simple Injector and leaves out Unity and StructureMap [7]. Section 5.2 weighs this contract against the conforming container argument.

## 3. Option 2, open-source containers and compile-time generators

### 3.1 Project facts

Downloads are NuGet totals for the core package. "Prefix" is NuGet's reserved-prefix (verified owner) mark. "Last stable" is the newest non-prerelease. All packages other than Microsoft's are repository-signed by NuGet only, with no author signature [3].

| Library | SPDX licence | Last stable, date | Releases in 2026 | Downloads | NuGet owners, prefix | Direct, transitive deps on `net10.0` (adapter included) | Advisories at resolved versions [4][5] |
|---|---|---|---|---|---|---|---|
| Autofac | MIT [1][20] | 9.3.5, 2026-12-07, adapter 11.0.3 same day [1] | 7 [1] | 627 M [2] | Autofac, no prefix on core, prefix on adapter [2] | 0 core, 2 with adapter [3] | none |
| Lamar | MIT [1] | 16.0.0, 2026-05-29 [1] | 1 [1] | 13.5 M [2] | one personal owner, no prefix [2] | 36 with adapter, including JasperFx, FastExpressionCompiler, ImTools, Polly.Core and Spectre.Console [3] | none |
| DryIoc | MIT [1] | 6.0.1, 2026-12-05, after 6.0.0 on 2026-11-21 and two years of previews [1] | 2 [1] | 22.1 M [2] | one personal owner, prefix [2] | 0 core, 2 with adapter [3] | none |
| Simple Injector | MIT [1] | 5.6.0, 2026-06-28 [1] | 3 [1] | 87.1 M [2] | a personal owner and a contributors account, prefix [2] | 4 core, 12 with `Integration.ServiceCollection` 5.5.0 of 2023-10-15 [1][3] | none |
| LightInject | MIT [1] | 7.1.1, 2026-09-30 [1] | 3 [1] | 16.5 M [2] | one personal owner, no prefix [2] | 0 core, 2 with adapter [3] | none |
| Stashbox | MIT [1] | 5.22.0, 2026-12-02 [1] | 7 or more [1] | 1.7 M [2] | one personal owner, no prefix [2] | 0 core, 2 with adapter [3] | none |
| Grace | MIT [25] (no SPDX expression in the package, licence URL only) [1] | 7.2.1, 2021-08-02, last prerelease 2023-01-14 [1] | 0 | 3.5 M [2] | one personal owner, no prefix [2] | 0 core, 2 with adapter [3] | none |
| Unity | Apache-2.0 per repository [26] (no SPDX expression in the package) [1] | `Unity.Container` 5.11.11, 2021-01-29, adapter 5.11.5 of 2019-12-12 [1] | 0 | 125 M [2] | three, prefix [2] | 16 with adapter [3] | **GHSA-ghhp-997w-qr28** (CVE-2021-26701, critical, .NET Core remote code execution) in `System.Text.Encodings.Web` 4.5.0, reached through `Microsoft.AspNetCore.Hosting.Abstractions` 2.2.0, affected below 4.5.1, fixed in 4.5.1, 4.7.2 and 5.0.1 [4] |
| Ninject | Apache-2.0 OR MS-PL, dual by the user's choice [27] (licence URL only in the package) [1] | 3.3.6, 2022-05-27, the 4.0 betas unlisted [1] | 0 | 76.9 M [2] | four, no prefix [2] | 10 [3] | none |
| Castle Windsor | Apache-2.0 [28] (licence URL only in the package) [1] | 6.0.0, 2023-07-20, `Castle.Core` 5.2.1 of 2025-03-09 [1] | 0 | 92.9 M [2] | castleproject and one personal owner, prefix [2] | 13 with adapter [3] | **GHSA-8g4q-xg66-9fp4** (CVE-2024-43485, high, denial of service) in `System.Text.Json` 6.0.0, reached through `Microsoft.Extensions.DependencyModel` 6.0.0, affected 6.0.0 to below 6.0.10, fixed in 6.0.10 and 8.0.5 [4] |
| Scrutor (helper) | MIT [1] | 7.0.0, 2025-11-24 [1] | 0 | 339 M [2] | one personal owner, no prefix [2] | 2, both Microsoft [3] | none |
| Jab (generator) | MIT [1] | 0.12.0, 2025-09-12 [1] | 0 | 0.24 M [2] | one personal owner, no prefix [2] | 0 [3] | none |
| Pure.DI (generator) | MIT [1] | 2.5.11, 2026-11-25 [1] | many, weekly in October and November [1] | 0.38 M [2] | one personal owner, prefix [2] | 0 [3] | none |
| StrongInject (generator) | MIT [1] | 1.4.4, 2022-05-15, CI prereleases to 2022-05-24 [1] | 0 | 0.61 M [2] | one personal owner, no prefix [2] | 3 [3] | none |
| Injectio (registration generator) | MIT [1] | 6.3.0, 2026-10-26 [1] | 6 [1] | 0.55 M [2] | an organisation account, no prefix [2] | 0 [3] | none |
| ServiceScan.SourceGenerator | MIT [1] | 3.2.2, 2026-07-25 [1] | 4 or more [1] | 1.35 M [2] | one personal owner, no prefix [2] | 0 [3] | none |
| AutoRegisterInject (registration generator) | not stated as an SPDX expression in the package [1] | 2.0.3, 2026-06-24 [1] | 4 [1] | 0.28 M [2] | one personal owner, no prefix [2] | 0 [3] | none |

Notes on the table.

- **No advisory names any container itself.** OSV returned no entry for any container or generator package by name [4], and NVD keyword searches returned none (the one "Lamar" hit is an unrelated banking app, CVE-2017-9585) [5]. Unity's `Unity.Container` declares `Microsoft.NETCore.App` 1.0.5 for its `netcoreapp1.0` target, a range with advisories fixed in 1.0.7, but that target is not selected on .NET 10 [1][4].
- **Lamar's closure.** Lamar 16 requires `JasperFx` 1.10.1 or later, so a default restore takes 1.10.1, which brings `Microsoft.Extensions.Hosting`, `Polly.Core`, `Spectre.Console`, `FastExpressionCompiler` and `ImTools` into a container [3]. Later JasperFx releases add `System.Linq.Dynamic.Core` [1], whose history holds GHSA-w65q-jcmv-28gj (CVE-2023-32571, critical, fixed in 1.3.0) and GHSA-4cv2-4hjh-77rx (CVE-2024-51417, high, fixed in 1.6.0). JasperFx 3.22 requires 1.7.4 or later, which neither affects [4].
- **The two flagged adapters.** Both advisories sit in old Microsoft packages that a stale adapter pins as a lower bound. On .NET 10 a project can override them with a direct reference, and the shared framework may supply newer assemblies at run time. **Hypothesis.** NuGet audit would still report them at restore, and a project with warnings as errors would fail.
- **Licences without an SPDX expression.** Grace, Unity, Ninject, Castle Windsor and AutoRegisterInject publish a licence URL or file in place of an expression [1]. We took the licence from the repository [25]–[28] for all but AutoRegisterInject, whose licence we did not verify.
- **SourceLink and reproducible builds.** Every package but Simple Injector, Castle Windsor and Ninject names a repository commit in its `.nuspec` [3]. Symbol packages exist on NuGet for Autofac, Stashbox, Scrutor and StrongInject [3], and DryIoc and Injectio embed a portable PDB [3]. We did not verify SourceLink in each assembly, and none of the projects states that its build is reproducible (not verified).
- **.NET Foundation.** Unity's repository says it is a .NET Foundation project [26]. The Foundation's site was not reachable, so membership of the others is not verified. `Microsoft.Extensions.*` lives in `dotnet/runtime`, a .NET Foundation repository (not verified on the Foundation's site).

### 3.2 Maintenance, governance and bus factor

| Library | State on 2026-12-07 | Evidence |
|---|---|---|
| Autofac | active, an organisation with several packages released the same day | 7 core releases in 2026, multitenant and dynamic proxy packages released 2026-12-07 [1], 6 open issues and 1 open pull request [54a] |
| DryIoc | active, one maintainer | 6.0.0 after previews from January 2024 to November 2024 [1], 23 open issues [54b] |
| Lamar | released once in 2026, one maintainer, commercial support offered by the maintainer's company [22] | a search engine attributed "Lamar is going to be discontinued in the near future" to the repository [24], but the README on `master` and the repository page we fetched carry no such notice [22][23]. The sources disagree, so this is not verified |
| Simple Injector | active, small team | 5.5.1 to 5.6.0 in 2026 after a gap from August 2024 [1], 39 open issues [54c] |
| LightInject | active, one maintainer | 3 releases in 2026 [1] |
| Stashbox | active, one maintainer | frequent releases [1] |
| Grace | **sunset by its author** | the README opens with "After many years of development I am making the decision to sunset Grace", naming the built-in container's evolution and pointing to a new project built on the Microsoft container [25] |
| Unity | **no release since January 2021** | no archive banner and no maintenance statement on the repository [26][54d] |
| Ninject | **no stable release since May 2022** | 84 open issues, no releases listed on GitHub [27] |
| Castle Windsor | **no release since July 2023** | `Castle.Core`, which Autofac's and others' interception use, last released 2025-03-09 [1]. 88 open issues [28] |
| StrongInject | **no release since May 2022** | 19 open issues, no maintenance statement [35][54e] |
| Jab | slow, one maintainer | one release in 2025, 20 open issues [1][54f] |
| Pure.DI | active, one maintainer, very frequent releases | 333 versions, 3 open issues [1][54g] |

**Bus factor.** NuGet ownership is a weak proxy. Lamar, DryIoc, LightInject, Stashbox, Scrutor, Jab, Pure.DI, StrongInject, ServiceScan and AutoRegisterInject each have a single personal owner [2]. We could not count active committers, since the GitHub API was not reachable and the repository pages did not render contributor counts (not verified).

**Commercial turns.** None of the containers has announced one. In the wider ecosystem, MassTransit 9 moved to a commercial licence (section 3.6) and Lamar's maintainer sells support [22].

### 3.3 Features

"Yes" means the project's documentation states it. "nv" means we believe it from the library's general reputation but did not verify it in a source read for this note.

| Feature | MS DI | Autofac | DryIoc | Lamar | Simple Injector | LightInject | Stashbox | Jab | Pure.DI | StrongInject |
|---|---|---|---|---|---|---|---|---|---|---|
| Singleton, scoped, transient | yes [8] | yes [21] | yes, plus scoping to an ancestor in the graph [19] | nv | nv | yes, plus custom lifetimes [56] | nv | yes [33] | yes [34] | yes, three scopes [35] |
| Keyed or named | yes [6] | yes [21] | yes, any key type [19] | nv | nv | named [56] | nv | via `[FromKeyedServices]` [33] | tags [34] | nv |
| Decorators | no, Scrutor [32] | yes [20][21] | yes [19] | nv | yes [29] | nv | nv | nv | nv | yes [35] |
| Open generics | yes, not validated on build [14] | yes, warns under AOT [21] | yes | nv | nv | yes [56] | nv | nv | prefers marker types [34] | nv |
| Interception | no | via `Autofac.Extras.DynamicProxy` on `Castle.Core` [1][20] | nv | nv | nv | separate package, nv | nv | no | yes [34] | no |
| Child or per-tenant containers | no [7] | nested lifetime scopes [20], `Autofac.Multitenant` [1] | nested scopes [19] | nested containers, nv | no, nv | scopes [56] | `Stashbox.AspNetCore.Multitenant` [31] | scopes only [33] | scopes [34] | nv |
| Modules | extension methods by convention | yes [21] | nv | registries, nv | packages, nv | `ICompositionRoot`, `RegisterFrom` [56] | nv | `[Import]` of module interfaces [33] | setups, nv | yes [35] |
| Property injection | no [7] | yes [21] | nv | nv | nv | yes [56] | nv | no, nv | members [34] | nv |
| Build-time or start-up verification | `ValidateOnBuild` in Development [13] | no, nv | `container.Validate()` [19] | nv | `container.Verify()` [29] | recursive dependency detection [56] | nv | at compile time [33] | at compile time [34] | at compile time [35] |
| Graph diagnostics | exceptions | DOT graph package [20] | diagnostics via `Validate` [19] | nv | yes [29] | logging [56] | nv | compiler diagnostics | compiler diagnostics [34] | compiler diagnostics [35] |
| Async disposal | yes [7] | yes [21] | nv | nv | nv | yes [56] | nv | yes [33] | yes [34] | nv |
| Native AOT | supported [15] | most features, open generics over value types fail at run time [21] | compile-time T4 generation emits a reflection-free container [19] | nv | nv | nv | nv | yes [33] | yes, no reflection [34] | yes [35] |

Injectio, ServiceScan.SourceGenerator and AutoRegisterInject are not containers. They generate `IServiceCollection` registrations at compile time, from attributes (Injectio, AutoRegisterInject) or from a declared scan (ServiceScan), so that the default container gets explicit registrations without run-time assembly scanning [36][37][38]. Scrutor does the same by reflection at run time and adds decorators [32]. Injectio also generates decorator registrations [36].

### 3.4 Performance and memory

| Benchmark | Date | What it measured | Finding |
|---|---|---|---|
| IocPerformance [17][18] | last commit 2023-07-20, and Stashbox's README calls it archived [31] | resolution of singleton, transient, combined and complex graphs, and preparation, on an i5-6260U, with MS DI 7.0.0, Autofac 7.0.1, DryIoc 4.8.5, Lamar 8.0.1 and Pure.DI 2.0.0 [17] | MS DI, DryIoc, Grace, Lamar, LightInject, Stashbox and Pure.DI resolve within a small factor of hand-written code, while Autofac, Unity, Windsor and Ninject are one to three orders slower on complex graphs. Lamar took 2,516 ms to prepare against 22 ms for MS DI [17] |
| DryIoc's own BenchmarkDotNet suite [19] | run on .NET 11 with DryIoc 6.0.0, MS DI 11.0.0, Autofac 9.3.4, Lamar 16.0.0, Grace 7.2.1, so late 2026 | registering, opening a scope and resolving a 40-dependency graph cold, then warm | cold, MS DI 89.6 µs and 73 KB, DryIoc 68.5 µs, Autofac 363 µs and 344 KB, Lamar 4,639 µs, Grace 15,895 µs. Warm, DryIoc 1.6 µs, MS DI 3.8 µs, Autofac 40.7 µs [19] |

Both benchmarks are three years old or written by one of the contestants. IocPerformance measured versions several majors behind those in the table above [17]. DryIoc's suite is the author's own [19]. Neither measures a compile-time generator against the current default container under Native AOT. **Hypothesis.** For a service that resolves a handful of scoped graphs per message, container resolution time is small next to I/O to a triple store, and start-up cost (Lamar's preparation, Grace's cold start, Roslyn compilation in Wolverine's dynamic mode [40]) matters more than steady-state resolution.

Reflection and expression compilation. MS DI resolves by run-time reflection [16]. DryIoc compiles expressions with FastExpressionCompiler and interprets where `System.Reflection.Emit` is missing [19]. Autofac compiles expression trees for generated factories and metadata views [21]. The source generators emit plain C# with no reflection [33][34][35].

### 3.5 F# friendliness

- **Source generators are a C# compiler feature.** Microsoft introduced them as "a new C# compiler feature" (read through a search engine's summary of the announcement [55]). **Hypothesis.** Jab, Pure.DI, StrongInject, Injectio, ServiceScan and AutoRegisterInject cannot run on an F# project, so their composition class must live in a C# project that references the F# assemblies. That fits a C# host over F# cores and does not fit an all-F# service.
- **Reflection containers see F# classes as ordinary classes.** An F# class with a primary constructor is constructor-injectable. Section 4.3 covers where F# and a container fit badly.

### 3.6 Messaging libraries and their containers

| Library | Licence | Containers it requires or supports | Evidence |
|---|---|---|---|
| Wolverine (`WolverineFx` 6.67.1, 2026-12-06) | MIT [1] | Since 3.0 it no longer replaces the built-in provider with Lamar and "uses the .NET conforming container directly". It "has only been tested against the default `ServiceProvider`", and other conforming containers are "theoretically possible" [39]. Since 6.0, `ServiceLocationPolicy` defaults to `NotAllowed`, so handler dependencies must be registered in forms its code generator can see through, such as `AddScoped<TInterface, TImpl>()` and not an opaque factory lambda [39][40]. Static code generation removes Roslyn from production and is the first step to Native AOT [40] | [39][40] |
| Rebus (`Rebus` 8.11.0, 2026-11-26) | MIT [1] | Its own `BuiltinHandlerActivator` with no container, an adapter for `Microsoft.Extensions.DependencyInjection` (`Rebus.ServiceProvider` 10.8.0), and adapters for Autofac (9.0.0), Simple Injector (9.0.0), Castle Windsor, Unity, DryIoc and LightInject [1][41][42] | [1][41][42] |
| MassTransit | **v9 commercial**, packages licensed by Massient, Inc. at `massient.com/license` [3]. v8 stays Apache-2.0 [44] and was still released on 2026-10-21 (8.5.12) [1] | `Microsoft.Extensions.DependencyInjection.Abstractions` only. Its Autofac and Simple Injector packages stopped at 7.3.1 [1]. The announcement says v8 remains open source and v9 needs a commercial licence (read through a search engine's summary [43]) | [1][3][43] |
| NServiceBus (10.2.10, 2026-11-19) | RPL-1.5, or Particular's commercial licence for software that is not released under the RPL [46] | Since version 8 it "no longer provides adapters for external dependency injection containers" and uses "any container that conforms to the `Microsoft.Extensions.DependencyInjection` abstraction", through an externally managed mode. Property injection was dropped [45] | [45][46] |

**Hypothesis.** A container that is not the default constrains the choice of messaging library, and the reverse. Wolverine's code generation favours plain type registrations in the default container, and NServiceBus and MassTransit assume the abstraction. Rebus is the only one with first-class adapters for other containers and a container-free mode. NServiceBus's RPL-1.5 and MassTransit 9's commercial terms bear on the constraint that a non-commercial licence be available.

## 4. Option 3, composition we write ourselves

### 4.1 Pure DI and a composition root

Pure DI is "Dependency Injection without a DI Container", a term Mark Seemann coined in 2014 to replace "Poor Man's DI" [50]. The object graph is built by hand in one composition root, so the compiler checks every edge and lifetimes are explicit. Seemann argues a container earns its place with convention over configuration, and that an explicit composition root suits pure DI [52]. Later he wrote that he only uses singleton and transient lifetimes and prefers "the explicit lifetime matching I get from Pure DI" [52].

Costs, as **hypotheses**. Scoped lifetimes and disposal must be written by hand, which ASP.NET Core and the messaging libraries expect from `IServiceProvider` (section 5.3). Every new dependency edits the root, and that root grows with the number of components.

### 4.2 The functional forms in F#

| Form | How it composes | Fits LATTICE's goals |
|---|---|---|
| Partial application | a function takes its dependencies as leading arguments, and the root applies them. Seemann calls this equivalent to dependency injection and argues that, used this way, it "isn't functional", since it makes the caller impure [49] | the signature states every dependency, which a generator can emit. A curried function has no nominal type a container can resolve |
| Dependency rejection | move effects to the edge. A pure core takes the data an impure shell read and returns the decision, which the shell acts on [48]. Seemann's example turns `tryAccept` from taking a `createReservation` function into returning `Reservation option` [48] | removes most dependencies from the core, so most components need no composition at all |
| Records of functions | a record such as `{ ReadGraph: Iri -> Async<Graph>; Commit: Commit -> Async<unit> }` stands for a port, and the root builds one per adapter | structural, easy to replace in tests, and easy to generate. A container can register an instance or a factory, but not construct one |
| Interfaces as arguments | an F# object expression or class implements a .NET interface passed as an argument | interoperates with C# and with containers, since an interface has a type to resolve |
| Reader pattern and environment objects | functions take one environment value, a record or an object implementing several small interfaces, and a computation expression threads it | one parameter per function, with capabilities named by interface. Adds a computation expression to learn |
| Capability-based design | a function receives only the capabilities, as functions or narrow interfaces, it may use | least privilege as a type, which suits multi-store work where a component must not reach a store it was not granted |

We did not reach the F# authors' sites from our session, so this table rests on Seemann's posts [48][49][50] and our own reading of the forms.

### 4.3 F# inside an ASP.NET host, and where F# and a container fit badly

The usual pattern is that the host's `IServiceCollection` holds framework services and adapters, and F# handlers receive what they need from the request's service provider. Giraffe, the F# web framework, documents `ctx.GetService<'T>()` on `HttpContext` as its way to reach registered services [53], which is service location at the edge (section 5.1). An F# class with a primary constructor is constructor-injectable, so a C# Razor layer can depend on F# application services registered as classes. Where they fit badly, as **hypotheses** we did not test for this note:

- **Modules.** An F# module compiles to a static class, so it cannot be registered or constructor-injected, and its functions must receive dependencies as arguments.
- **Curried functions.** A container resolves by type, and `A -> B -> C` is an `FSharpFunc` with no name to tell two such functions apart. Registering functions needs a wrapper type or a key.
- **Records.** A container cannot build a record whose fields are functions, so each needs a factory registration, which `ValidateOnBuild` cannot see into [14].
- **Lifetimes.** A singleton closure that captured a scoped service is a captive dependency [7] that no container check can detect, since the capture happens in our code.
- **Source generators.** None runs on F# (section 3.5).

## 5. Cross-cutting concerns

### 5.1 The service locator anti-pattern

Seemann's 2010 argument is that a service locator hides a class's dependencies and moves errors from compile time to run time [51]. Microsoft's guidelines say to avoid it, including the variant of injecting a factory that resolves at run time [7]. Where each option tempts it:

- **MS DI.** `IServiceProvider` is injectable anywhere, and `IServiceScopeFactory` in background services is the documented way to reach scoped services [6]. Wolverine 6 now fails at start-up on service location in its generated code unless a type is allow-listed [39].
- **Unity.** Its README lists a service location capability, which it says allows clients to store or cache the container, as an advantage [26].
- **Giraffe.** `ctx.GetService` is the documented path [53].
- **Generators.** Pure.DI and Jab generate `Resolve<T>` or `GetService` methods too [33][34], though their roots are typed properties.
- **Pure DI and functional forms.** No locator exists unless we build one.

### 5.2 The conforming container argument and Microsoft's contract

Seemann named the Conforming Container an anti-pattern in 2014, a common interface over many containers with adapters per container [47]. His listed consequences include that it "pushes novice users towards the Service Locator anti-pattern", "pulls in the direction of the lowest common denominator", "stifles innovation" and "makes it more difficult to avoid using a DI Container" [47]. `IServiceCollection` and `IServiceProvider` are such a contract, with registration and resolution [12].

As we read the libraries examined here, the contract has prevailed since. Grace's author sunset it citing the built-in container [25], NServiceBus and MassTransit removed their own adapters [1][45], and Wolverine moved from Lamar to the contract [39]. The lowest-common-denominator effect shows in NServiceBus dropping property injection [45] and in Simple Injector refusing to conform. Simple Injector's integration says "you do **not** replace ASP.NET's built-in container" and uses one-way cross-wiring of framework services into its own container [30]. **Hypothesis.** For LATTICE the contract is the integration point every library expects, and the question is what we put behind it, not whether to use it.

### 5.3 What changes when a third-party container replaces the default

- **Semantics differ under the same interface.** NServiceBus listed the behaviours it had to align with the abstraction, multiple registrations of a component and "the last registration of the same component wins" [45]. Wolverine warns that the default provider "is stricter than some third-party containers about service resolution and lifetime scoping" [39].
- **Validation moves.** `ValidateOnBuild` belongs to the default provider [13][14]. A replacement brings its own verification or none.
- **Libraries tested only on the default.** Wolverine says so explicitly [39].
- **Adapters lag.** Simple Injector's `Integration.ServiceCollection` last released in 2023 [1], Unity's adapter in 2019 and Castle Windsor's in 2023, both now with flagged transitive dependencies (section 3.1).
- **AOT and trimming.** A reflection container adds its own warnings, for example Autofac's open generics and assembly scanning [21].

### 5.4 Testing

`WebApplicationFactory<TEntryPoint>` runs the real host in memory. `ConfigureTestServices` registers replacements after the application's own registrations, and `WithWebHostBuilder` scopes them to one test [10]. This rests on "last registration wins", which holds for the default container [45]. **Hypothesis.** With a third-party container the override must be expressed in that container's terms, and a source-generated container cannot be overridden at run time at all unless the generated root exposes a seam. Pure DI and the functional forms are tested by calling functions with test doubles, with no host.

## 6. Generated code and mix-and-match

### 6.1 As a target for generated code

| Option | Explicit, declarative surface | Generator can emit | Verified at build time | Avoids scanning and hidden convention |
|---|---|---|---|---|
| MS DI with explicit registration modules | yes, `AddX<TService, TImpl>()` calls in extension methods | registrations or whole modules, in C# or F# | in Development at start-up, not open generics or factories [13][14] | yes, if we write no scanning |
| MS DI plus Scrutor | no, scanning by convention [32] | the scan criteria | no | no |
| MS DI plus a registration generator (Injectio, ServiceScan, AutoRegisterInject) | attributes or declared scans [36][37][38] | attributes on types | compile-time generation, run-time validation as MS DI | the scan happens at compile time, so the wiring is visible in generated source |
| Autofac, DryIoc, Lamar, LightInject, Stashbox | builder APIs, modules | registrations | `Validate` or `Verify` where offered [19][29] | each also offers assembly scanning, which a team can avoid |
| Pure.DI, Jab, StrongInject | attributes or a setup DSL in C# [33][34][35] | the setup class | yes, at compile time [33][34][35] | yes |
| Pure DI, hand-written | plain constructor calls | the whole root, in C# or F# | by the compiler | yes |
| F# functional forms | function application | the whole root in F# | by the compiler | yes |

**Hypothesis.** A model-driven generator, such as the TLA+-based multi-store work intends, gains most from a target whose output a reviewer can read and a compiler can check. That favours either emitting explicit `IServiceCollection` registrations or emitting the composition root itself. A container whose correctness depends on scanning gives the generator nothing to emit and the reviewer nothing to read.

### 6.2 Mix and match of runtime components

| Need | MS DI | Reflection containers | Compile-time generators | Pure DI and F# |
|---|---|---|---|---|
| A component ships its own registration module | `IServiceCollection` extension method, by convention | first-class modules, Autofac and LightInject [21][56] | Jab `[Import]` modules [33], Pure.DI setups [34] | a function that takes the component's dependencies and returns its ports |
| Replace an implementation by configuration | register conditionally on options, or keyed services [6] | the same, plus named registrations | at compile time only, unless the root takes a factory argument | branch in the root on configuration |
| Plug-in loading at run time | `AssemblyLoadContext` plus a module convention, no built-in support | assembly scanning and module discovery, Autofac `RegisterAssemblyModules` [21] | not possible without a run-time fallback | not possible without reflection |
| Several hosts composing different subsets | each host calls the modules it wants | same | one generated root per host | one root per host |
| Per-tenant composition | not supported [7] | Autofac.Multitenant [1], Stashbox multitenant [31] | not supported, nv | explicit |

**Hypothesis.** Run-time plug-in loading and Native AOT pull in opposite directions. If components are selected per deployment and not per process start, per-host composition at build time covers mix-and-match without plug-in loading.

## 7. Comparison over all options

Scale, + good, o mixed, − poor, for LATTICE's stated constraints. Each mark summarises the sections above and is itself a judgement.

| Criterion | MS DI | Autofac | DryIoc | Lamar | Simple Injector | LightInject | Stashbox | Grace | Unity | Ninject | Windsor | Jab | Pure.DI | StrongInject | Pure DI, C# | F# functional |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Licence permissive, non-commercial use free | + MIT | + MIT | + MIT | + MIT | + MIT | + MIT | + MIT | + MIT | + Apache-2.0 | + dual | + Apache-2.0 | + MIT | + MIT | + MIT | n/a | n/a |
| Maintenance in 2026 | + | + | + | o | + | + | + | − sunset | − | − | − | o | + | − | n/a | n/a |
| Bus factor | + | + | − | − | o | − | − | − | o | o | o | − | − | − | ours | ours |
| Advisory exposure at resolved versions | + none | + none | + none | o none, wide closure | + none | + none | + none | + none | − critical transitive | + none | − high transitive | + none | + none | + none | + | + |
| Dependency footprint | + | + | + | − 36 | + | + | + | + | o | o | o | + 0 | + 0 | + | + | + |
| Signed by author | + | o repo only | o | o | o | o | o | o | o | o | o | o | o | o | n/a | n/a |
| Native AOT | + | o | o, + with T4 generation | nv | nv | nv | nv | nv | nv | nv | nv | + | + | + | + | + |
| F# friendliness | o | o | o | o | o | o | o | o | o | o | o | − C# only | − C# only | − C# only | o C# root | + |
| Build-time verification | o Development only | − nv | o `Validate` | nv | + `Verify` | o | nv | nv | nv | nv | nv | + compiler | + compiler | + compiler | + compiler | + compiler |
| Messaging libraries | + all four | o Rebus native, others through the abstraction | o | o Wolverine tested | − non-conforming | o | o | − | − | − | o | o through `IServiceProvider` [33] | o | − | o via a host container | o via a host container |
| Target for generated code | + explicit modules | o | o | o | o | o | o | o | − | − | o | + | + | + | + | + |
| Mix and match | o | + modules, multitenant | o | o | o | + | o, multitenant | − | − | − | o | o | o | o | o | o |

## 8. Trade-offs, stated as hypotheses

1. **The default container is the integration contract whatever else we choose.** Every messaging library assumes it [39][42][43][45], and ASP.NET Core and `WebApplicationFactory` are built on it [10]. A second container behind it adds an adapter, its own semantics and its own advisory surface, and gains features we can mostly do without (decorators, property injection, interception).
2. **Explicit registration modules without scanning give a generator something to emit and a reviewer something to read.** The cost is that `ValidateOnBuild` misses open generics and factory lambdas [14], so verification needs a test that resolves every root.
3. **Compile-time containers move verification to the compiler but tie composition to C#** [55]. They also sit beside the default provider, not in place of it, for ASP.NET Core and messaging, which would mean two composition mechanisms.
4. **F# cores composed functionally need little or no container.** Dependency rejection removes most edges [48], and the remainder are function arguments a generator can emit. The container is then confined to the host edge, where adapters, framework services and messaging live.
5. **Single-maintainer libraries carry more continuity risk than their advisory record shows.** Grace's sunset [25] and Unity's, Ninject's, Windsor's and StrongInject's silence [1] are the evidence, and stale adapters are where the advisories appeared (section 3.1).
6. **Messaging licences constrain more than container licences do.** MassTransit 9's commercial licence [3][43] and NServiceBus's RPL-1.5 [46] are the terms that bear on "a non-commercial licence available", not the container's.

## 9. Combinations worth considering

| Combination | What it is | What it gives up |
|---|---|---|
| A. Default container, explicit modules, no scanning | each runtime component ships one `IServiceCollection` extension method that registers its types explicitly, and each host calls the modules it composes. A test builds every host's provider with `ValidateOnBuild` and resolves every root | decorators and interception, unless written by hand, and compile-time verification |
| B. A plus a registration generator | as A, with Injectio or ServiceScan generating the registration calls from attributes or declared scans in C# projects | adds a single-maintainer build-time dependency, and only for C# |
| C. Default container at the host edge, F# cores composed functionally | F# domain and store layers take dependencies as functions, records of functions or narrow interfaces, with effects at the edge. A thin composition module per host, in F# or C#, builds them and registers the results in the host's `IServiceCollection` for ASP.NET Core and messaging | some boilerplate at the edge, and two styles of composition to teach |
| D. C with the composition root generated from the model | the model-driven generator emits the F# composition module and the registration module for each host | requires the generator to know lifetimes and scopes, which the model would then have to state |
| E. A compile-time container for C# hosts | Pure.DI or Jab builds the C# side, with the default provider still serving ASP.NET Core and messaging | two containers in one process, and no F# |
| F. A reflection container behind the contract | Autofac for modules, multitenancy and interception | adapter, AOT warnings [21], slower cold start [19], and a library some messaging stacks have not tested [39] |

## 10. Evidence that would decide between them

- A spike of one runtime component in combinations A, C and D, measuring lines of composition code, how much a generator must know, and what the compiler and `ValidateOnBuild` catch when an edge is removed.
- Cold start and steady-state resolution under Native AOT for the default container, Pure.DI and Jab on .NET 10, on a graph shaped like ours, since the published benchmarks are three years old or written by a contestant [17][19].
- Whether Wolverine, Rebus or another messaging library is chosen, since that fixes how handlers are resolved [39][42].
- `dotnet list package --vulnerable --include-transitive` on a spike project for each candidate, to confirm or correct section 3.1.
- Whether any component needs run-time plug-in loading or per-tenant composition, which are the only needs here that the default container cannot meet [7].

## 11. Open questions

1. Are runtime components selected per deployment, so that composition can happen at build time, or per process start from configuration?
2. Should lifetimes and scopes be stated in the model the generator reads, or decided in hand-written host code?
3. Is an all-F# service a goal, which would rule out the source-generated containers, or is a C# host over F# cores acceptable?
4. Does the platform need interception or decorators for cross-cutting concerns such as commit metadata, or are these better as explicit wrappers?
5. Which messaging library, given the licence findings in section 3.6?
6. How do we verify a composition root in CI when part of it is factory lambdas or functions that no container can inspect?

## References

All read on 2026-12-07.

1. NuGet registration API, `https://api.nuget.org/v3/registration5-semver1/<id>/index.json`, for each package named in this note
2. NuGet search API, `https://azuresearch-usnc.nuget.org/query?q=packageid:<id>`, for downloads, owners and the reserved-prefix mark
3. NuGet flat container, `https://api.nuget.org/v3-flatcontainer/<id>/index.json` and `.../<id>/<version>/<id>.nuspec` and `.nupkg`, for dependencies, repository metadata, licence files and signatures, and `https://globalcdn.nuget.org/symbol-packages/<id>.<version>.snupkg` for symbol packages
4. OSV query API, `https://api.osv.dev/v1/query`, with `{"package":{"name":"<id>","ecosystem":"NuGet"}}`, with and without a version
5. NVD CVE API 2.0, `https://services.nvd.nist.gov/rest/json/cves/2.0?keywordSearch=<name>`
6. .NET documentation, Dependency injection overview, `https://raw.githubusercontent.com/dotnet/docs/main/docs/core/extensions/dependency-injection/overview.md` (ms.date 2026-01-26)
7. .NET documentation, Dependency injection guidelines, `https://raw.githubusercontent.com/dotnet/docs/main/docs/core/extensions/dependency-injection/guidelines.md` (ms.date 2026-01-14)
8. .NET documentation, Service lifetimes, `https://raw.githubusercontent.com/dotnet/docs/main/docs/core/extensions/dependency-injection/service-lifetimes.md`
9. ASP.NET Core documentation, Dependency injection, `https://raw.githubusercontent.com/dotnet/AspNetCore.Docs/main/aspnetcore/fundamentals/dependency-injection.md`
10. ASP.NET Core documentation, Integration tests, `https://raw.githubusercontent.com/dotnet/AspNetCore.Docs/main/aspnetcore/test/integration-tests.md`
11. ASP.NET Core documentation, Native AOT, `https://raw.githubusercontent.com/dotnet/AspNetCore.Docs/main/aspnetcore/fundamentals/native-aot.md`
12. `Microsoft.Extensions.DependencyInjection` README, `https://raw.githubusercontent.com/dotnet/runtime/main/src/libraries/Microsoft.Extensions.DependencyInjection/README.md`
13. `HostingHostBuilderExtensions.cs`, `https://raw.githubusercontent.com/dotnet/runtime/main/src/libraries/Microsoft.Extensions.Hosting/src/HostingHostBuilderExtensions.cs`
14. `ServiceProviderOptions.cs`, `https://raw.githubusercontent.com/dotnet/runtime/main/src/libraries/Microsoft.Extensions.DependencyInjection/src/ServiceProviderOptions.cs`
15. dotnet/runtime issue 44432, `https://github.com/dotnet/runtime/issues/44432`
16. dotnet/aspnetcore issue 62104, `https://github.com/dotnet/aspnetcore/issues/62104`
17. IocPerformance, `https://github.com/danielpalme/IocPerformance`
18. IocPerformance commit history, `https://github.com/danielpalme/IocPerformance/commits/main`
19. DryIoc README, `https://raw.githubusercontent.com/dadhi/DryIoc/master/README.md`
20. Autofac README, `https://raw.githubusercontent.com/autofac/Autofac/develop/README.md`
21. Autofac documentation, Native AOT and Trimming, `https://raw.githubusercontent.com/autofac/Documentation/master/docs/advanced/native-aot-trimming.rst`
22. Lamar README, `https://raw.githubusercontent.com/JasperFx/lamar/master/README.md`
23. Lamar repository page, `https://github.com/jasperfx/Lamar`
24. Web search summary attributing a discontinuation notice to the Lamar repository, query "Lamar IoC container future maintenance", not confirmed by [22] or [23]
25. Grace README, `https://raw.githubusercontent.com/ipjohnson/Grace/master/README.md`, and repository page `https://github.com/ipjohnson/Grace`
26. Unity READMEs, `https://raw.githubusercontent.com/unitycontainer/unity/master/README.md` and `https://raw.githubusercontent.com/unitycontainer/container/master/README.md`, and repository page `https://github.com/unitycontainer/unity`
27. Ninject README, `https://raw.githubusercontent.com/ninject/Ninject/master/README.md`, and repository page `https://github.com/ninject/Ninject`
28. Castle Windsor README, `https://raw.githubusercontent.com/castleproject/Windsor/master/README.md`, and repository page `https://github.com/castleproject/Windsor`
29. Simple Injector README, `https://raw.githubusercontent.com/simpleinjector/SimpleInjector/master/README.md`
30. Simple Injector documentation, ASP.NET Core integration, `https://raw.githubusercontent.com/simpleinjector/Documentation/master/source/aspnetintegration.rst`
31. Stashbox README, `https://raw.githubusercontent.com/z4kn4fein/stashbox/master/README.md`
32. Scrutor README, `https://raw.githubusercontent.com/khellang/Scrutor/master/README.md`
33. Jab README, `https://raw.githubusercontent.com/pakrym/jab/main/README.md`
34. Pure.DI README, `https://raw.githubusercontent.com/DevTeam/Pure.DI/master/README.md`
35. StrongInject README, `https://raw.githubusercontent.com/YairHalberstadt/stronginject/main/README.md`
36. Injectio README, `https://raw.githubusercontent.com/loresoft/Injectio/main/README.md`
37. ServiceScan.SourceGenerator README, `https://raw.githubusercontent.com/Dreamescaper/ServiceScan.SourceGenerator/main/README.md`
38. AutoRegisterInject README, `https://raw.githubusercontent.com/patrickklaeren/AutoRegisterInject/main/README.md`
39. Wolverine migration guide, `https://raw.githubusercontent.com/JasperFx/wolverine/main/docs/guide/migration.md`
40. Wolverine code generation guide, `https://raw.githubusercontent.com/JasperFx/wolverine/main/docs/guide/codegen.md`
41. Rebus README, `https://raw.githubusercontent.com/rebus-org/Rebus/master/README.md`
42. Rebus.ServiceProvider README, `https://raw.githubusercontent.com/rebus-org/Rebus.ServiceProvider/master/README.md`
43. MassTransit, Announcing MassTransit v9, `https://masstransit.io/introduction/v9-announcement`, read through a search engine's summary since the host was unreachable from our session
44. MassTransit README on `develop`, `https://raw.githubusercontent.com/MassTransit/MassTransit/develop/README.md`, which still states Apache 2.0 for the source
45. Particular documentation, NServiceBus 7 to 8 dependency injection changes, `https://raw.githubusercontent.com/Particular/docs.particular.net/master/nservicebus/upgrades/7to8/dependency-injection.md`
46. NServiceBus 10.2.10 package licence file, `https://api.nuget.org/v3-flatcontainer/nservicebus/10.2.10/nservicebus.10.2.10.nupkg` (`LICENSE.md`)
47. Mark Seemann, Conforming Container, 2014-05-19, `https://blog.ploeh.dk/2014/05/19/conforming-container/`, read from `https://raw.githubusercontent.com/ploeh/ploeh.github.com/master/_posts/2014-05-19-conforming-container.html`
48. Mark Seemann, Dependency rejection, 2017-02-02, `https://blog.ploeh.dk/2017/02/02/dependency-rejection/`, read from the same repository
49. Mark Seemann, Partial application is dependency injection, 2017-01-30, `https://blog.ploeh.dk/2017/01/30/partial-application-is-dependency-injection/`, read from the same repository
50. Mark Seemann, Pure DI, 2014-06-10, `https://blog.ploeh.dk/2014/06/10/pure-di/`, read from the same repository
51. Mark Seemann, Service Locator is an Anti-Pattern, 2010-02-03, `https://blog.ploeh.dk/2010/02/03/ServiceLocatorisanAnti-Pattern/`, read from the same repository
52. Mark Seemann, When to use a DI Container, 2012-11-06, `https://blog.ploeh.dk/2012/11/06/WhentouseaDIContainer/`, read from the same repository, including the author's comment of 2015-08-18
53. Giraffe documentation, `https://raw.githubusercontent.com/giraffe-fsharp/Giraffe/master/DOCUMENTATION.md`
54. Repository pages for issue and pull request counts. a `https://github.com/autofac/Autofac`, b `https://github.com/dadhi/DryIoc`, c `https://github.com/simpleinjector/SimpleInjector`, d `https://github.com/unitycontainer/container`, e `https://github.com/YairHalberstadt/stronginject`, f `https://github.com/pakrym/jab`, g `https://github.com/DevTeam/Pure.DI`
55. Microsoft, Introducing C# Source Generators, `https://devblogs.microsoft.com/dotnet/introducing-c-source-generators/`, read through a search engine's summary since the host was unreachable from our session
56. LightInject README, `https://raw.githubusercontent.com/seesharper/LightInject/master/readme.md`
