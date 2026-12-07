<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Composing a .NET application: the default container, open-source containers and hand-written composition

2026-12-07

We compared three ways to compose the .NET 10 runtime components LATTICE's platform layer will need. They are `Microsoft.Extensions.DependencyInjection` with the generic host, the open-source containers and the compile-time generators around it, and composition we write ourselves, in pure DI and in F#'s functional forms. We read package metadata from NuGet, advisories from OSV and NVD, and each project's own repository and documentation. Three findings stand out. Every major messaging library now assumes the `Microsoft.Extensions.DependencyInjection` abstraction, and two of them dropped their own container adapters. Several containers have stopped moving (Unity, Ninject, Castle Windsor, StrongInject, and Grace, whose author has announced its sunset), and two of their ASP.NET Core adapters pin old Microsoft packages that carry known advisories, which a `net10.0` project prunes in favour of the shared framework, so a default restore reports none (section 12). Microsoft has said it will not build a source-generated container, so compile-time composition comes from third parties or from our own generator. Source generators run only in the C# compiler, which matters for F# cores.

This is a research note. It decides nothing.

Every factual claim cites a numbered reference, read on 2026-12-07. A statement marked **hypothesis** is our inference. "Not verified" means we looked and could not confirm it. Several hosts were unreachable from our session (learn.microsoft.com, the Autofac, Particular, MassTransit and .NET Foundation sites, and the blogs of cited authors), so we read the same documents from their source repositories where they exist and say where we relied on a search engine's summary. A verification pass the same day cloned every repository named here, read the hosts that had become reachable and ran a real NuGet restore. Section 12 lists what it confirmed and corrected, and the text below carries its results.

## 1. Scope and method

- **Metadata.** Latest version, publication date, licence expression, owners, reserved-prefix status and download counts come from the NuGet search and registration APIs [1][2]. Transitive dependencies come from each package's dependency groups for `net10.0`, or the nearest framework below it, resolved to the lowest version each range admits, which is NuGet's default [3]. Our resolver is a simplification of NuGet's, so `dotnet list package --vulnerable --include-transitive` on a real project is the check that settles it. We ran that check with the .NET SDK 10.0.404 on one throwaway `net10.0` project per package [57]. It differs from our resolver in one respect that matters, since the SDK prunes from a `net10.0` closure every package the shared framework already supplies (`NuGet.targets` lines 85 to 97 in the SDK) [57].
- **Advisories.** OSV [4] was queried by package name, and again for every package and resolved version in each closure. OSV imports GitHub's reviewed advisories for NuGet, so GHSA identifiers appear in its results. The GitHub advisory API itself was not reachable from our session. NVD [5] was queried by keyword for each container's name.
- **Signing and provenance.** We downloaded each package and read the signer certificates in `.signature.p7s`, the `<repository>` element of the `.nuspec`, and whether a symbol package exists [3].
- **Maintenance.** Release history from the registration API [1], plus each repository's README and page where reachable [20]–[38]. In the verification pass, commit history, tags, licence files and project files come from a clone of each repository at the head commit named in [58].

Versions and dates in this note are as of 2026-12-07. .NET 11 shipped on 2026-11-10 (the `11.0.0` packages of `Microsoft.Extensions.*` carry that date [1]), and the platform targets .NET 10.

## 2. Option 1, `Microsoft.Extensions.DependencyInjection` and the generic host

### 2.1 Project facts

| Fact | `Microsoft.Extensions.DependencyInjection` | `Microsoft.Extensions.Hosting` |
|---|---|---|
| Licence (SPDX) | MIT [1], and `LICENSE.TXT` of `dotnet/runtime` at `v10.0.15` [59] | MIT [1][59] |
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
- **Validation at build time.** `ServiceProviderOptions.ValidateScopes` and `ValidateOnBuild` are both set to "is the environment Development" by the host builder [13]. At tag `v10.0.15` of `dotnet/runtime`, `CreateDefaultServiceProviderOptions` in `src/libraries/Microsoft.Extensions.Hosting/src/HostingHostBuilderExtensions.cs` lines 334 to 342 sets `ValidateScopes = isDevelopment` and `ValidateOnBuild = isDevelopment`, `ConfigureDefaults` uses it at line 200 and `HostApplicationBuilder.cs` at line 108, and `HostBuilder.cs` lines 351 to 354 switch both on in Development when the default factory is in use [59]. Outside Development both default to `false` (`ServiceProviderOptions.cs` lines 19 and 27). `ValidateOnBuild` does not validate open generic services [14], which the same file states in its remarks (line 25) and `ServiceProvider.ValidateService` enforces by returning early for any service type that is generic and not constructed (`ServiceProvider.cs` lines 219 to 224) [59]. It also cannot see dependencies that a factory lambda resolves. `CallSiteFactory.cs` lines 481 to 487 turn a factory registration into a `FactoryCallSite` that holds only the delegate (`FactoryCallSite.cs` lines 10 to 16), so validation reaches the factory and no further [59]. A graph built from factories therefore validates weakly.
- **Keyed services.** `AddKeyedSingleton`, `AddKeyedScoped`, `AddKeyedTransient`, `[FromKeyedServices]` and `KeyedService.AnyKey`, with .NET 10 throwing when `GetKeyedService` is called with `AnyKey` [6][9]. Keyed services need version 8.0 or later [36].
- **What it leaves out.** Microsoft lists property injection, child containers, custom lifetime management, `Func<T>` for lazy initialisation and convention-based registration as reasons to replace it [7]. It has no decorator API (Scrutor adds one [32]) and no interception.
- **Disposal.** It disposes what it creates, calling `DisposeAsync` on `IAsyncDisposable` services [7]. Async factories are discouraged, since they can deadlock [7].
- **Diagnostics.** Exceptions at build or resolve time, and an `EventSource` named `Microsoft-Extensions-DependencyInjection` that reports each provider built, with its counts of singleton, scoped, transient and generic services, and each service resolved (`DependencyInjectionEventSource.cs` lines 15, 56 and 88) [59]. We found no graph visualisation in the source.
- **Native AOT and trimming.** Microsoft considers it safe for trimmed and Native AOT applications since the work tracked in dotnet/runtime#44432, closed 2024-08-30 [15]. The source agrees, since `src/libraries/Directory.Build.props` line 52 sets `IsAotCompatible` for every source project, and `ServiceProvider.cs` line 37 defines the feature switch `VerifyOpenGenericServiceTrimmability` [59]. Resolution still uses runtime reflection, which an ASP.NET Core proposal cites as a start-up cost [16], while ASP.NET Core's Native AOT guidance asks for source generators in place of unbounded reflection [11].
- **Source generation.** On closing #44432 a .NET team member wrote "I don't believe we will add support for a source generated DI system", and another wrote "The current model is incompatible with source generators" and "We would need to design a new system that was statically analyzable to make this work" [15]. A 2025 request was closed as a duplicate of dotnet/runtime#82679, with the comment that it "has been filed at least 5 times" [16]. We found no Microsoft source-generated container in 2026. Issue threads are not part of a clone and github.com was not reachable from our session, so these quotations still rest on the pages as first read and were not checked again.

### 2.3 The contract other libraries conform to

`IServiceCollection`, `ServiceDescriptor` and `IServiceProvider`, with `IServiceProviderFactory<TBuilder>` for replacing the provider, are the contract that Autofac, DryIoc, Grace, Lamar, LightInject, Stashbox and Unity adapt to [12]. Microsoft's own list of containers for ASP.NET Core adds Simple Injector and leaves out Unity and StructureMap [7]. Section 5.2 weighs this contract against the conforming container argument.

## 3. Option 2, open-source containers and compile-time generators

### 3.1 Project facts

Downloads are NuGet totals for the core package. "Prefix" is NuGet's reserved-prefix (verified owner) mark. "Last stable" is the newest non-prerelease. All packages other than Microsoft's are repository-signed by NuGet only, with no author signature [3].

| Library | SPDX licence | Last stable, date | Releases in 2026 | Downloads | NuGet owners, prefix | Direct, transitive deps on `net10.0` (adapter included) | Advisories at resolved versions [4][5] |
|---|---|---|---|---|---|---|---|
| Autofac | MIT [1][20] | 9.3.5, 2026-12-07, adapter 11.0.3 same day [1] | 7 [1] | 627 M [2] | Autofac, no prefix on core, prefix on adapter [2] | 0 core, 2 with adapter [3] | none |
| Lamar | MIT [1][58] | 16.0.0, 2026-05-29 [1], untagged in the repository, whose latest tag is `v15.0.1` of 2025-07-20, with 16.0.0 set by commit `1470edb` of 2026-05-28 [58] | 1 [1] | 13.5 M [2] | one personal owner, no prefix [2] | 36 with adapter, including JasperFx, FastExpressionCompiler, ImTools, Polly.Core and Spectre.Console [3] | none |
| DryIoc | MIT [1] | 6.0.1, 2026-12-05, after 6.0.0 on 2026-11-21 and two years of previews [1] | 2 [1] | 22.1 M [2] | one personal owner, prefix [2] | 0 core, 2 with adapter [3] | none |
| Simple Injector | MIT [1] | 5.6.0, 2026-06-28 [1] | 3 [1] | 87.1 M [2] | a personal owner and a contributors account, prefix [2] | 4 core, 12 with `Integration.ServiceCollection` 5.5.0 of 2023-10-15 [1][3], and 8 transitive under the SDK's default pruning [57] | none |
| LightInject | MIT [1] | 7.1.1, 2026-09-30 [1] | 3 [1] | 16.5 M [2] | one personal owner, no prefix [2] | 0 core, 2 with adapter [3] | none |
| Stashbox | MIT [1] | 5.22.0, 2026-12-02 [1] | 7 or more [1] | 1.7 M [2] | one personal owner, no prefix [2] | 0 core, 2 with adapter [3] | none |
| Grace | MIT, `License.md` [25][58] (no SPDX expression in the package, licence URL only) [1] | 7.2.1, 2021-08-02, last prerelease 2023-01-14 [1] | 0 | 3.5 M [2] | one personal owner, no prefix [2] | 0 core, 2 with adapter [3] | none |
| Unity | Apache-2.0 per repository [26] (no SPDX expression in the package) [1] | `Unity.Container` 5.11.11, 2021-01-29, adapter 5.11.5 of 2019-12-12 [1] | 0 | 125 M [2] | three, prefix [2] | 16 with adapter [3], confirmed by a restore with pruning off, and 12 under the SDK's default pruning, which drops `System.Text.Encodings.Web` [57] | **GHSA-ghhp-997w-qr28** (CVE-2021-26701, critical, .NET Core remote code execution) in `System.Text.Encodings.Web` 4.5.0, reached through `Microsoft.AspNetCore.Hosting.Abstractions` 2.2.0, affected below 4.5.1, fixed in 4.5.1, 4.7.2 and 5.0.1 [4]. A default `net10.0` restore reports none, and NuGet audit raises NU1904 for it only with pruning off [57] |
| Ninject | Apache-2.0 OR MS-PL, dual by the user's choice [27] (licence URL only in the package) [1] | 3.3.6, 2022-05-27, the 4.0 betas unlisted [1] | 0 | 76.9 M [2] | four, no prefix [2] | 10 [3] with pruning off, 0 under the SDK's default pruning [57] | none |
| Castle Windsor | Apache-2.0 [28] (licence URL only in the package) [1] | 6.0.0, 2023-07-20, `Castle.Core` 5.2.1 of 2025-03-09 [1] | 0 | 92.9 M [2] | castleproject and one personal owner, prefix [2] | 13 with adapter [3], confirmed with pruning off, and 8 under the SDK's default pruning, which drops `System.Text.Json` [57] | **GHSA-8g4q-xg66-9fp4** (CVE-2024-43485, high, denial of service) in `System.Text.Json` 6.0.0, reached through `Microsoft.Extensions.DependencyModel` 6.0.0, affected 6.0.0 to below 6.0.10, fixed in 6.0.10 and 8.0.5 [4]. A default `net10.0` restore reports none, and NuGet audit raises NU1903 for it only with pruning off [57] |
| Scrutor (helper) | MIT [1] | 7.0.0, 2025-11-24 [1] | 0 | 339 M [2] | one personal owner, no prefix [2] | 2, both Microsoft [3] | none |
| Jab (generator) | MIT [1] | 0.12.0, 2025-09-12 [1] | 0 | 0.24 M [2] | one personal owner, no prefix [2] | 0 [3] | none |
| Pure.DI (generator) | MIT [1] | 2.5.11, 2026-11-25 [1] | many, weekly in October and November [1] | 0.38 M [2] | one personal owner, prefix [2] | 0 [3] | none |
| StrongInject (generator) | MIT [1] | 1.4.4, 2022-05-15, CI prereleases to 2022-05-24 [1] | 0 | 0.61 M [2] | one personal owner, no prefix [2] | 1 with pruning off, 0 under default pruning [57], against 3 by our own resolver [3] | none |
| Injectio (registration generator) | MIT [1] | 6.3.0, 2026-10-26 [1] | 6 [1] | 0.55 M [2] | an organisation account, no prefix [2] | 0 [3] | none |
| ServiceScan.SourceGenerator | MIT [1] | 3.2.2, 2026-07-25 [1] | 4 or more [1] | 1.35 M [2] | one personal owner, no prefix [2] | 0 [3] | none |
| AutoRegisterInject (registration generator) | MIT, `LICENSE.txt` [58], not stated as an SPDX expression in the package [1] | 2.0.3, 2026-06-24 [1] | 4 [1] | 0.28 M [2] | one personal owner, no prefix [2] | 0 [3] | none |

Notes on the table.

- **No advisory names any container itself.** OSV returned no entry for any container or generator package by name [4], and NVD keyword searches returned none (the one "Lamar" hit is an unrelated banking app, CVE-2017-9585) [5]. Unity's `Unity.Container` declares `Microsoft.NETCore.App` 1.0.5 for its `netcoreapp1.0` target, a range with advisories fixed in 1.0.7, but that target is not selected on .NET 10 [1][4].
- **Lamar's closure.** Lamar 16 requires `JasperFx` 1.10.1 or later, so a default restore takes 1.10.1, which brings `Microsoft.Extensions.Hosting`, `Polly.Core`, `Spectre.Console`, `FastExpressionCompiler` and `ImTools` into a container [3]. Later JasperFx releases add `System.Linq.Dynamic.Core` [1], whose history holds GHSA-w65q-jcmv-28gj (CVE-2023-32571, critical, fixed in 1.3.0) and GHSA-4cv2-4hjh-77rx (CVE-2024-51417, high, fixed in 1.6.0). JasperFx 3.22 requires 1.7.4 or later, which neither affects [4].
- **The two flagged adapters.** Both advisories sit in old Microsoft packages that a stale adapter pins as a lower bound. A real restore with the .NET SDK 10.0.404 on a `net10.0` project reports no vulnerable package for either adapter, since the SDK prunes `System.Text.Encodings.Web` and `System.Text.Json` from the closure as packages the shared framework supplies [57]. With `RestoreEnablePackagePruning` set to `false`, restore raises NU1904 for GHSA-ghhp-997w-qr28 and NU1903 for GHSA-8g4q-xg66-9fp4, and the closures grow to the 16 and 13 packages our own resolver found [57]. Our earlier hypothesis, that NuGet audit would report them at restore, is refuted for a single-target `net10.0` project and holds only where pruning is off, as in a project that also targets a framework below .NET 10. The adapters remain stale, and a project that disables pruning or multi-targets would see them.
- **Licences without an SPDX expression.** Grace, Unity, Ninject, Castle Windsor and AutoRegisterInject publish a licence URL or file in place of an expression [1]. The licence files in the clones read MIT for Grace and AutoRegisterInject, Apache-2.0 for Unity and Castle Windsor, and a choice of Apache-2.0 or MS-PL for Ninject [58].
- **SourceLink and reproducible builds.** Every package but Simple Injector, Castle Windsor and Ninject names a repository commit in its `.nuspec` [3]. Symbol packages exist on NuGet for Autofac, Stashbox, Scrutor and StrongInject [3], and DryIoc and Injectio embed a portable PDB [3]. In the project files, `Microsoft.SourceLink.GitHub` is referenced by Autofac and its adapter, DryIoc (`src/Directory.Build.props` line 48), LightInject, Stashbox, Grace, Unity, Ninject, Scrutor, Jab and StrongInject, and by none of Lamar, Simple Injector, Castle Windsor, Pure.DI, Injectio, ServiceScan.SourceGenerator and AutoRegisterInject [58]. Ninject added it on its main branch in commit `e6e5d3e` of 2022-01-15, but the project file at tag `3.3.6` lacks it, which matches the missing commit in that package's `.nuspec` [58][3]. `ContinuousIntegrationBuild` or `Deterministic` appears in the builds of Autofac, DryIoc, Stashbox, Scrutor, StrongInject and Injectio [58]. No build file we searched signs packages with an author certificate, which matches the repository-only signatures [58][3]. None of the projects states that its build is reproducible, and we did not rebuild any package to test it.
- **.NET Foundation.** The Foundation's site now answers, but its project list is rendered by a script from a data service we did not query, so membership comes from each repository's own notice. Unity's repositories say "Unity Container is a .NET Foundation project" (`unitycontainer/container` `README.md` lines 26 to 28) [26][58], and `dotnet/runtime` requires the .NET Foundation CLA (`CONTRIBUTING.md` line 150) [59]. No other clone mentions the Foundation in its top-level documents or project files [58], which leaves the others' membership unconfirmed.

### 3.2 Maintenance, governance and bus factor

| Library | State on 2026-12-07 | Evidence |
|---|---|---|
| Autofac | active, an organisation with several packages released the same day | 7 core releases in 2026, multitenant and dynamic proxy packages released 2026-12-07 [1], 6 open issues and 1 open pull request [54a] |
| DryIoc | active, one maintainer | 6.0.0 after previews from January 2024 to November 2024 [1], 23 open issues [54b] |
| Lamar | released once in 2026, one maintainer, commercial support offered by the maintainer's company [22], **no discontinuation notice at the head commit** | the README at `7361b4c` (2026-05-28) has no such notice. The history explains the search result [24]. Commit `c5f2b93` of 2024-05-22, by the maintainer, opened the README with "Lamar is going to be discontinued in the near future. It's Microsoft's world, and we're all just living in it", and commit `c4c277b`, authored 2024-11-13 by a contributor and committed by the maintainer on 2024-11-18 with the message "Remove the info that Lamar will be discontinued", deleted it. Tags `V14.0.0` onwards carry the README without it [58]. The repository therefore announced discontinuation for six months in 2024 and withdrew it, and has released 15.0 and 16.0 since |
| Simple Injector | active, one author of every commit in the last year [58] | 5.5.1 to 5.6.0 in 2026 after a gap from August 2024 [1], 39 open issues [54c] |
| LightInject | active, one maintainer | 3 releases in 2026 [1] |
| Stashbox | active, one maintainer | frequent releases [1] |
| Grace | **sunset by its author** | the README opens with "After many years of development I am making the decision to sunset Grace", naming the built-in container's evolution and pointing to a new project built on the Microsoft container [25]. The notice arrived in commit `773441d` of 2025-02-08, "Depreciation Notice", and the head commit `15d29dd` of 2026-08-06 only adds to the README. The repository has no tags [58] |
| Unity | **no release since January 2021** | no archive banner and no maintenance statement in the READMEs of `unitycontainer/container`, `unitycontainer/unity` or the adapter repository. Last commits 2021-06-14, 2023-02-20 and 2021-06-14 [26][54d][58] |
| Ninject | **no stable release since May 2022** | 84 open issues, no releases listed on GitHub [27]. One commit on `main` in 36 months, the last on 2024-06-14, latest tag `4.0.0-beta.1` of 2022-10-05, and no maintenance statement in the README [58] |
| Castle Windsor | **no release since July 2023** | `Castle.Core`, which Autofac's and others' interception use, last released 2025-03-09 [1]. 88 open issues [28]. Last commit 2023-08-10, latest tag `v6.0.0` of 2023-07-20, no maintenance statement in the README [58] |
| StrongInject | **no release since May 2022** | 19 open issues, no maintenance statement [35][54e]. Last commit 2022-05-24, latest tag `1.4.4` [58] |
| Jab | slow, one maintainer | one release in 2025, 20 open issues [1][54f]. No commit since 2025-09-12 and no tags in the repository [58] |
| Pure.DI | active, one maintainer, very frequent releases | 333 versions, 3 open issues [1][54g] |

**Bus factor.** NuGet ownership is a weak proxy. Lamar, DryIoc, LightInject, Stashbox, Scrutor, Jab, Pure.DI, StrongInject, ServiceScan and AutoRegisterInject each have a single personal owner [2]. The clones give commit authorship on the default branch [58]. We counted distinct human authors, merging identities that share a name or an e-mail address and leaving out bots (dependabot, renovate, GitHub Actions and the Copilot coding agent), over the 12 and 36 months to 2026-12-07.

| Repository | Licence file | Last commit | Latest tag, date | Authors 12 m, commits | Authors 36 m, commits | Top author's share, 12 m and 36 m |
|---|---|---|---|---|---|---|
| `autofac/Autofac` | MIT | 2026-12-06 | `v9.3.5`, 2026-12-06 | 4, 216 | 13, 379 | 93 %, 87 % |
| `autofac/Autofac.Extensions.DependencyInjection` | MIT | 2026-12-06 | `v11.0.3`, 2026-12-06 | 2, 89 | 3, 150 | 98 %, 91 % |
| `JasperFx/lamar` | MIT | 2026-05-28 | `v15.0.1`, 2025-07-20 | 2, 7 | 11, 77 | 57 %, 61 % |
| `dadhi/DryIoc` | MIT | 2026-11-29 | `v6.0.1`, 2026-11-29 | 3, 54 | 4, 348 | 96 %, 99 % |
| `simpleinjector/SimpleInjector` | MIT | 2026-06-30 | `v5.6`, 2026-06-28 | 1, 25 | 2, 53 | 100 %, 98 % |
| `seesharper/LightInject` | MIT | 2026-09-30 | `v7.1.1`, 2026-09-30 | 1, 16 | 2, 51 | 100 %, 98 % |
| `z4kn4fein/stashbox` | MIT | 2026-12-02 | `5.22.0`, 2026-12-02 | 2, 49 | 4, 78 | 97 %, 96 % |
| `ipjohnson/Grace` | MIT | 2026-08-06 | none | 1, 1 | 1, 3 | 100 %, 100 % |
| `unitycontainer/container` | Apache-2.0 | 2021-06-14 | `5.11.10.1193`, 2020-11-23 | 0 | 0 | n/a |
| `ninject/Ninject` | Apache-2.0 or MS-PL | 2024-06-14 | `4.0.0-beta.1`, 2022-10-05 | 0 | 1, 1 | n/a, 100 % |
| `castleproject/Windsor` | Apache-2.0 | 2023-08-10 | `v6.0.0`, 2023-07-20 | 0 | 0 | n/a |
| `khellang/Scrutor` | MIT | 2025-11-24 | `v7.0.0`, 2025-11-24 | 0 | 17, 89 | n/a, 59 % |
| `pakrym/jab` | MIT | 2025-09-12 | none | 0 | 7, 40 | n/a, 70 % |
| `DevTeam/Pure.DI` | MIT | 2026-12-02 | `2.5.11`, 2026-11-25 | 4, 652 | 6, 1478 | 98 %, 98 % |
| `YairHalberstadt/stronginject` | MIT | 2022-05-24 | `1.4.4`, 2022-04-03 | 0 | 0 | n/a |
| `loresoft/Injectio` | MIT | 2026-12-07 | `v6.3.0`, 2026-10-26 | 2, 31 | 4, 78 | 96 %, 94 % |
| `Dreamescaper/ServiceScan.SourceGenerator` | MIT | 2026-07-25 | `3.2.2`, 2026-07-25 | 4, 18 | 6, 99 | 55 %, 89 % |
| `patrickklaeren/AutoRegisterInject` | MIT | 2026-06-24 | `2.0`, 2026-06-06 | 1, 8 | 2, 29 | 100 %, 75 % |

In every active container repository but Lamar, one author wrote 87 % or more of the commits over 36 months, Autofac included. Lamar's lower share comes from 7 commits in the last year. DryIoc's maintainer was joined in that year by 85 commits from the Copilot coding agent, which we did not count. On this evidence every container has a bus factor of one, the organisation behind Autofac notwithstanding, and Grace shows that an active single maintainer can end a project by announcement.

**Commercial turns.** None of the containers has announced one. In the wider ecosystem, MassTransit 9 moved to a commercial licence (section 3.6) and Lamar's maintainer sells support [22].

### 3.3 Features

"Yes" means the project's documentation or source states it. Each cell first marked "nv" in the draft was settled in the verification pass from the clone at the commit in [58], with the file named in the cell. "Not documented" means the documentation we read does not mention it, which is not proof that it is absent.

| Feature | MS DI | Autofac | DryIoc | Lamar | Simple Injector | LightInject | Stashbox | Jab | Pure.DI | StrongInject |
|---|---|---|---|---|---|---|---|---|---|---|
| Singleton, scoped, transient | yes [8] | yes [21] | yes, plus scoping to an ancestor in the graph [19] | yes, the same semantics as the default container (`lifetime.md`) [60] | yes, plus custom lifestyles (`lifetimes.rst`) [61] | yes, plus custom lifetimes [56] | yes, plus named scope, per-request, auto and custom lifetimes (`guides/lifetimes.md`) [62] | yes [33] | yes [34] | yes, three scopes [35] |
| Keyed or named | yes [6] | yes [21] | yes, any key type [19] | named instances (`registration/*.md`), and `IKeyedServiceProvider` in `src/Lamar/IServiceContext.cs` [60] | **no, by design**, since keyed registration "invariably leads to" dependence on the container (`howto.rst` lines 246 to 259) [61] | named [56] | named (`guides/basics.md` line 103) [62] | named with `[FromNamedServices]`, and `[FromKeyedServices]` recognised (README lines 101 to 121) [33] | tags [34] | not documented in the README [35] |
| Decorators | no, Scrutor [32] | yes [20][21] | yes [19] | yes (`decorators.md`) [60] | yes [29] | yes in the source (`Decorate` in `src/LightInject/LightInject.cs` lines 3051 to 3066), not in the README [56][58] | yes (`advanced/decorators.md`) [62] | not in the feature list (README lines 57 to 66) [33] | yes (`readme/decorator.md`, README line 447) [34] | yes [35] |
| Open generics | yes, not validated on build [14] | yes, warns under AOT [21] | yes (`docs/DryIoc.Docs/OpenGenerics.md`) [63] | yes (`generics.md`) [60] | yes, including partially closed types (`advanced.rst` lines 11 and 27) [61] | yes [56] | yes (`advanced/generics.md` line 41) [62] | yes in the source (`src/Jab/ServiceProviderBuilder.cs` line 117) [58] | prefers marker types [34] | generic types and generic factory methods (README lines 234 and 464) [35] |
| Interception | no | via `Autofac.Extras.DynamicProxy` on `Castle.Core` [1][20] | decorators with Castle DynamicProxy (`Interception.md`) [63] | interceptors and activators, no proxies (`decorators.md`) [60] | an example extension to copy, not a package (`InterceptionExtensions.rst`) [61] | a separate repository, `seesharper/LightInject.Interception` [58] | decorators with Castle DynamicProxy (`advanced/decorators.md` line 383) [62] | no | yes [34] | no |
| Child or per-tenant containers | no [7] | nested lifetime scopes [20], `Autofac.Multitenant` [1] | nested scopes [19], child containers (`KindsOfChildContainer.md`) [63] | nested containers per request, and no child containers yet, as its documentation warns (`nested-containers.md`) [60] | not documented [61] | scopes [56] | child containers (`advanced/child-containers.md`) [62], `Stashbox.AspNetCore.Multitenant` [31] | scopes only [33] | scopes, dependent compositions (README line 484) [34] | not documented in the README [35] |
| Modules | extension methods by convention | yes [21] | no module type, the Autofac migration guide shows the equivalent (`FaqAutofacMigration.md` line 289) [63] | `ServiceRegistry` (`registration/registry-dsl.md`) [60] | `IPackage` in `SimpleInjector.Packaging` (`howto.rst` line 617) [61] | `ICompositionRoot`, `RegisterFrom` [56] | `ICompositionRoot` and `ComposeBy` (`guides/advanced-registration.md` line 599) [62] | `[Import]` of module interfaces [33] | setups and dependent compositions (README line 484) [34] | yes [35] |
| Property injection | no [7] | yes [21] | yes, `PropertiesAndFields` (`SpecifyDependencyAndPrimitiveValues.md` line 140) [63] | opt-in setter injection (`setter-injection.md`) [60] | off by default, through `IPropertySelectionBehavior` (`advanced.rst` line 484) [61] | yes [56] | properties and fields bound by configuration (`configuration/registration-configuration.md` line 309) [62] | not in the feature list [33] | members [34] | not documented in the README [35] |
| Build-time or start-up verification | `ValidateOnBuild` in Development [13] | **no, by design** (`docs/faq/container-analysis.rst`) [64] | `container.Validate()` [19] | `AssertConfigurationIsValid()` (`diagnostics/validating-container-configuration.md`) [60] | `container.Verify()` [29] | recursive dependency detection [56] | `Validate()` walks the whole resolution tree (`diagnostics/validation.md` line 6) [62] | at compile time [33] | at compile time [34] | at compile time [35] |
| Graph diagnostics | exceptions and an event source [59] | DOT graph package [20] | diagnostics via `Validate` [19] | `WhatDoIHave()`, build plans (`diagnostics/`) [60] | yes [29] | logging [56] | registration diagnostics (`diagnostics/utilities.md` line 106) [62] | compiler diagnostics | compiler diagnostics [34] | compiler diagnostics [35] |
| Async disposal | yes [7] | yes [21] | yes, `IAsyncDisposable` handled in `src/DryIoc/Container.cs` [58] | yes, since version 7 (`disposing.md`) [60] | yes, since version 5.2 (`lifetimes.rst` line 215) [61] | yes [56] | yes (`guides/scopes.md` line 335) [62] | yes [33] | yes [34] | yes, through `RunAsync` and `ResolveAsync` (README line 1081) [35] |
| Native AOT | supported, `IsAotCompatible` [15][59] | most features, open generics over value types fail at run time [21], and `IsAotCompatible` in `src/Autofac/Autofac.csproj` line 63 [58] | compile-time T4 generation emits a reflection-free container (README line 28) [19], and `RequiresUnreferencedCode` on its expression API (`src/DryIoc/Expression.cs` line 71) [58] | no AOT or trimming annotation in `src/Lamar/Lamar.csproj` or the source [58] | no annotation, and the package targets `netstandard1.0` to `netstandard2.1`, `net45` and `net461` (`src/SimpleInjector/SimpleInjector.csproj` line 5) [58] | no annotation, and it compiles with `System.Reflection.Emit` or expression trees (README line 212) [56][58] | no annotation, and it compiles expression trees at run time (`src/Extensions/ExpressionExtensions.cs` line 58) with an option for an external compiler (`configuration/container-configuration.md` line 555) [58][62] | yes [33] | yes, no reflection [34] | yes [35] |

Injectio, ServiceScan.SourceGenerator and AutoRegisterInject are not containers. They generate `IServiceCollection` registrations at compile time, from attributes (Injectio, AutoRegisterInject) or from a declared scan (ServiceScan), so that the default container gets explicit registrations without run-time assembly scanning [36][37][38]. Scrutor does the same by reflection at run time and adds decorators [32]. Injectio also generates decorator registrations [36].

### 3.4 Performance and memory

| Benchmark | Date | What it measured | Finding |
|---|---|---|---|
| IocPerformance [17][18] | last commit 2023-07-20, and Stashbox's README calls it archived [31] | resolution of singleton, transient, combined and complex graphs, and preparation, on an i5-6260U, with MS DI 7.0.0, Autofac 7.0.1, DryIoc 4.8.5, Lamar 8.0.1 and Pure.DI 2.0.0 [17] | MS DI, DryIoc, Grace, Lamar, LightInject, Stashbox and Pure.DI resolve within a small factor of hand-written code, while Autofac, Unity, Windsor and Ninject are one to three orders slower on complex graphs. Lamar took 2,516 ms to prepare against 22 ms for MS DI [17] |
| DryIoc's own BenchmarkDotNet suite [19] | run on .NET 11 with DryIoc 6.0.0, MS DI 11.0.0, Autofac 9.3.4, Lamar 16.0.0, Grace 7.2.1, so late 2026 | registering, opening a scope and resolving a 40-dependency graph cold, then warm | cold, MS DI 89.6 µs and 73 KB, DryIoc 68.5 µs, Autofac 363 µs and 344 KB, Lamar 4,639 µs, Grace 15,895 µs. Warm, DryIoc 1.6 µs, MS DI 3.8 µs, Autofac 40.7 µs [19] |

Both benchmarks are three years old or written by one of the contestants. IocPerformance measured versions several majors behind those in the table above [17]. DryIoc's suite is the author's own [19]. Neither measures a compile-time generator against the current default container under Native AOT. **Hypothesis.** For a service that resolves a handful of scoped graphs per message, container resolution time is small next to I/O to a triple store, and start-up cost (Lamar's preparation, Grace's cold start, Roslyn compilation in Wolverine's dynamic mode [40]) matters more than steady-state resolution.

Reflection and expression compilation. MS DI resolves by run-time reflection [16]. DryIoc compiles expressions with FastExpressionCompiler and interprets where `System.Reflection.Emit` is missing [19]. Autofac compiles expression trees for generated factories and metadata views [21]. The source generators emit plain C# with no reflection [33][34][35].

### 3.5 F# friendliness

- **Source generators are a C# compiler feature.** Microsoft introduced them on 2020-04-29 as "a new C# compiler feature that lets C# developers inspect user code and generate new C# source files" [55], a passage the verification pass read on the page itself. **Hypothesis.** Jab, Pure.DI, StrongInject, Injectio, ServiceScan and AutoRegisterInject cannot run on an F# project, so their composition class must live in a C# project that references the F# assemblies. That fits a C# host over F# cores and does not fit an all-F# service.
- **Reflection containers see F# classes as ordinary classes.** An F# class with a primary constructor is constructor-injectable. Section 4.3 covers where F# and a container fit badly.

### 3.6 Messaging libraries and their containers

| Library | Licence | Containers it requires or supports | Evidence |
|---|---|---|---|
| Wolverine (`WolverineFx` 6.67.1, 2026-12-06) | MIT [1] | Since 3.0 it no longer replaces the built-in provider with Lamar and "uses the .NET conforming container directly". It "has only been tested against the default `ServiceProvider`", and other conforming containers are "theoretically possible" [39]. Since 6.0, `ServiceLocationPolicy` defaults to `NotAllowed`, so handler dependencies must be registered in forms its code generator can see through, such as `AddScoped<TInterface, TImpl>()` and not an opaque factory lambda [39][40]. Static code generation removes Roslyn from production and is the first step to Native AOT [40]. Confirmed at tag `V6.67.1` (`fe0a0b4`) in `docs/guide/migration.md` lines 413 to 420, `docs/guide/codegen.md` lines 4 to 10, and `src/Wolverine/WolverineOptions.cs` line 513, which defaults `ServiceLocationPolicy` to `NotAllowed` [65] | [39][40][65] |
| Rebus (`Rebus` 8.11.0, 2026-11-26) | MIT [1] | Its own `BuiltinHandlerActivator` with no container, an adapter for `Microsoft.Extensions.DependencyInjection` (`Rebus.ServiceProvider` 10.8.0), and adapters for Autofac (9.0.0), Simple Injector (9.0.0), Castle Windsor, Unity, DryIoc and LightInject [1][41][42]. The other adapters last released in 2023 (Autofac, Simple Injector, DryIoc, LightInject) or 2021 (Unity) [1]. `Rebus.ServiceProvider` at `10.8.0` (`6549b59`) depends on `Microsoft.Extensions.DependencyInjection` in the range `[8, 12)`, so it admits .NET 11 packages and not yet a later major [66] | [1][41][42][66] |
| MassTransit | **v9 commercial**, packages licensed by Massient, Inc. at `massient.com/license` [3]. v8 stays Apache-2.0 [44] and was still released on 2026-10-21 (8.5.12) [1] | `Microsoft.Extensions.DependencyInjection.Abstractions` only. Its Autofac and Simple Injector packages stopped at 7.3.1 [1]. The announcement says v8 remains open source and v9 needs a commercial licence. Our first pass read it through a search engine's summary [43], since masstransit.io refused our session, and the reconciliation pass read its source in the repository's history, where it says "With MassTransit v9, we are transitioning to a commercial licensing model" [72]. In the clone, commit `b5b4f50` of 2022-01-22 deleted the Autofac, Simple Injector, StructureMap and Windsor integration projects, and at tag `v8.5.12` (`d9f61f7`) `src/MassTransit/MassTransit.csproj` line 35 references `Microsoft.Extensions.DependencyInjection.Abstractions`, with `LICENSE` Apache-2.0 [67]. The 9.0.0 `.nuspec` names `massient.com/license` and a repository `Massient/MassTransit` [3] that a clone could not read without credentials, so the v9 source is not public | [1][3][43][67][72] |
| NServiceBus (10.2.10, 2026-11-19) | RPL-1.5, or Particular's commercial licence for software that is not released under the RPL [46] | Since version 8 it "no longer provides adapters for external dependency injection containers" and uses "any container that conforms to the `Microsoft.Extensions.DependencyInjection` abstraction", through an externally managed mode. Property injection was dropped from its default container, though "might still be supported by the third party containers" [45]. The verification pass read the same text on `docs.particular.net` [45]. At tag `10.2.10` (`7df39b7`) `src/NServiceBus.Core/NServiceBus.Core.csproj` line 16 references `Microsoft.Extensions.Hosting` 10.0.9 directly, `EndpointWithExternallyManagedContainer.cs` provides the externally managed mode, and `LICENSE.md` states RPL 1.5 or Particular's licence agreement [68] | [45][46][68] |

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

The draft of this table rested on Seemann's posts [48][49][50] and our own reading of the forms. The verification pass read the F# series it had not reached. "Six approaches to dependency injection" (2020-12-20) lists dependency retention, dependency rejection, which it credits to Seemann, dependency parameterisation with partial application, dependency injection with the Reader monad, and dependency interpretation with interpreters or free monads, and describes rejection as keeping all I/O and other impure code at the edges of the domain [69]. "Dependency injection using the Reader monad" (2020-12-22) covers the Reader row [70], and "A functional approach to authorization" (2015-01-18) presents capability-based design as the principle of least authority [71]. The rows above agree with these sources.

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

Seemann named the Conforming Container an anti-pattern in 2014, a common interface over many containers with adapters per container [47]. The verification pass read the article on the blog itself, "Conforming Container", `https://blog.ploeh.dk/2014/05/19/conforming-container/`, and found each quotation below there verbatim. His listed consequences include that it "pushes novice users towards the Service Locator anti-pattern", "pulls in the direction of the lowest common denominator", "stifles innovation" and "makes it more difficult to avoid using a DI Container" [47]. `IServiceCollection` and `IServiceProvider` are such a contract, with registration and resolution [12].

As we read the libraries examined here, the contract has prevailed since. Grace's author sunset it citing the built-in container [25], Lamar's README announced its discontinuation from May to November 2024 and pointed users to the built-in container before the notice was withdrawn [58], NServiceBus and MassTransit removed their own adapters [1][45], and Wolverine moved from Lamar to the contract [39]. The lowest-common-denominator effect shows in NServiceBus dropping property injection [45] and in Simple Injector refusing to conform. Simple Injector's integration says "you do **not** replace ASP.NET's built-in container" and uses one-way cross-wiring of framework services into its own container [30]. **Hypothesis.** For LATTICE the contract is the integration point every library expects, and the question is what we put behind it, not whether to use it.

### 5.3 What changes when a third-party container replaces the default

- **Semantics differ under the same interface.** NServiceBus listed the behaviours it had to align with the abstraction, multiple registrations of a component and "the last registration of the same component wins" [45]. Wolverine warns that the default provider "is stricter than some third-party containers about service resolution and lifetime scoping" [39].
- **Validation moves.** `ValidateOnBuild` belongs to the default provider [13][14]. A replacement brings its own verification or none.
- **Libraries tested only on the default.** Wolverine says so explicitly [39].
- **Adapters lag.** Simple Injector's `Integration.ServiceCollection` last released in 2023 [1], Unity's adapter in 2019 and Castle Windsor's in 2023, both pinning Microsoft packages with advisories that a `net10.0` restore prunes and any project with pruning off reports (section 3.1).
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
| Per-tenant composition | not supported [7] | Autofac.Multitenant [1], Stashbox multitenant [31] | no built-in support. Pure.DI's comparison with Autofac says it can build a composition per tenant from tags, factories or arguments without the same run-time capabilities (`readme/art_pure_di_vs_autofac/art_eng_pure_di_vs_autofac.md` line 685), and the Jab and StrongInject READMEs do not mention tenants [58] | explicit |

**Hypothesis.** Run-time plug-in loading and Native AOT pull in opposite directions. If components are selected per deployment and not per process start, per-host composition at build time covers mix-and-match without plug-in loading.

## 7. Comparison over all options

Scale, + good, o mixed, − poor, for LATTICE's stated constraints. Each mark summarises the sections above and is itself a judgement.

| Criterion | MS DI | Autofac | DryIoc | Lamar | Simple Injector | LightInject | Stashbox | Grace | Unity | Ninject | Windsor | Jab | Pure.DI | StrongInject | Pure DI, C# | F# functional |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Licence permissive, non-commercial use free | + MIT | + MIT | + MIT | + MIT | + MIT | + MIT | + MIT | + MIT | + Apache-2.0 | + dual | + Apache-2.0 | + MIT | + MIT | + MIT | n/a | n/a |
| Maintenance in 2026 | + | + | + | o | + | + | + | − sunset | − | − | − | o | + | − | n/a | n/a |
| Bus factor | + | o one author, 87 % over 36 months | − | − | − | − | − | − | − | − | − | − | − | − | ours | ours |
| Advisory exposure at resolved versions | + none | + none | + none | o none, wide closure | + none | + none | + none | + none | o critical, pruned on `net10.0` | + none | o high, pruned on `net10.0` | + none | + none | + none | + | + |
| Dependency footprint | + | + | + | − 36 | + | + | + | + | o | + 0 | o | + 0 | + 0 | + | + | + |
| Signed by author | + | o repo only | o | o | o | o | o | o | o | o | o | o | o | o | n/a | n/a |
| Native AOT | + | o | o, + with T4 generation | − no annotation | − no annotation | − run-time emit | − run-time compile | − no annotation | − no annotation | − no annotation | − no annotation | + | + | + | + | + |
| F# friendliness | o | o | o | o | o | o | o | o | o | o | o | − C# only | − C# only | − C# only | o C# root | + |
| Build-time verification | o Development only | − none by design | o `Validate` | o `AssertConfigurationIsValid` | + `Verify` | o | o `Validate` | − none found | − none found | − none found | o misconfiguration diagnostic | + compiler | + compiler | + compiler | + compiler | + compiler |
| Messaging libraries | + all four | o Rebus native, others through the abstraction | o | o Wolverine tested | − non-conforming | o | o | − | − | − | o | o through `IServiceProvider` [33] | o | − | o via a host container | o via a host container |
| Target for generated code | + explicit modules | o | o | o | o | o | o | o | − | − | o | + | + | + | + | + |
| Mix and match | o | + modules, multitenant | o | o | o | + | o, multitenant | − | − | − | o | o | o | o | o | o |

## 8. Trade-offs, stated as hypotheses

1. **The default container is the integration contract whatever else we choose.** Every messaging library assumes it [39][42][43][45], and ASP.NET Core and `WebApplicationFactory` are built on it [10]. A second container behind it adds an adapter, its own semantics and its own advisory surface, and gains features we can mostly do without (decorators, property injection, interception).
2. **Explicit registration modules without scanning give a generator something to emit and a reviewer something to read.** The cost is that `ValidateOnBuild` misses open generics and factory lambdas [14], so verification needs a test that resolves every root.
3. **Compile-time containers move verification to the compiler but tie composition to C#** [55]. They also sit beside the default provider, not in place of it, for ASP.NET Core and messaging, which would mean two composition mechanisms.
4. **F# cores composed functionally need little or no container.** Dependency rejection removes most edges [48], and the remainder are function arguments a generator can emit. The container is then confined to the host edge, where adapters, framework services and messaging live.
5. **Single-maintainer libraries carry more continuity risk than their advisory record shows.** Grace's sunset [25], Lamar's withdrawn notice of discontinuation [58] and Unity's, Ninject's, Windsor's and StrongInject's silence [1][58] are the evidence, and stale adapters are where the advisories appeared, even though a `net10.0` restore prunes them (section 3.1).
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
- `dotnet list package --vulnerable --include-transitive` on the spike project itself, with the target frameworks it will really have, since section 3.1 shows that pruning on `net10.0` decides whether the stale adapters' advisories appear [57].
- Whether any component needs run-time plug-in loading or per-tenant composition, which are the only needs here that the default container cannot meet [7].

## 11. Open questions

1. Are runtime components selected per deployment, so that composition can happen at build time, or per process start from configuration?
2. Should lifetimes and scopes be stated in the model the generator reads, or decided in hand-written host code?
3. Is an all-F# service a goal, which would rule out the source-generated containers, or is a C# host over F# cores acceptable?
4. Does the platform need interception or decorators for cross-cutting concerns such as commit metadata, or are these better as explicit wrappers?
5. Which messaging library, given the licence findings in section 3.6?
6. How do we verify a composition root in CI when part of it is factory lambdas or functions that no container can inspect?

## 12. Verification from source, 2026-12-07

Each repository was cloned at the commit in [58] or [59], and nothing from a clone was built or run. The one run was a NuGet restore of throwaway projects that reference each package and compile nothing [57].

| Claim | Verdict | Evidence |
|---|---|---|
| Lamar announces its discontinuation | **refuted for the head commit**, explained by history | notice added in `c5f2b93` (2024-05-22), removed in `c4c277b` (2024-11-18), absent at head `7361b4c` [58] |
| Grace is sunset by its author | confirmed | `README.md` line 2, added in `773441d` (2025-02-08) [58] |
| Unity, Ninject, Castle Windsor and StrongInject carry no maintenance notice | confirmed | READMEs at the heads in [58], last commits 2021 to 2024 |
| Licences of all containers and generators, AutoRegisterInject included | confirmed, AutoRegisterInject settled as MIT | licence files in the clones [58] |
| Unity's adapter reaches GHSA-ghhp-997w-qr28 and Castle Windsor's reaches GHSA-8g4q-xg66-9fp4 | **corrected** | a default `net10.0` restore prunes both packages and reports no vulnerable package. With pruning off, NU1904 and NU1903 appear [57] |
| NuGet audit would report them at restore (hypothesis) | **refuted** for a single-target `net10.0` project | as above [57] |
| Transitive counts for Unity 16, Windsor 13, Simple Injector 12, Ninject 10 | confirmed with pruning off, **corrected** to 12, 8, 8 and 0 under the default | [57] |
| StrongInject's 3 transitive dependencies | **corrected** to 1 with pruning off, 0 under the default | [57] |
| Lamar's 36 transitive dependencies, through `JasperFx` 1.10.1 | confirmed | [57], `src/Lamar/Lamar.csproj` [58] |
| Lamar 16.0.0 as the latest release | confirmed on NuGet, but untagged in the repository | [1][58] |
| `ValidateScopes` and `ValidateOnBuild` default to Development in the host builder | confirmed | `HostingHostBuilderExtensions.cs` lines 334 to 342 at `v10.0.15` [59] |
| `ValidateOnBuild` skips open generics | confirmed | `ServiceProvider.cs` lines 219 to 224, `ServiceProviderOptions.cs` line 25 [59] |
| Validation cannot see into factory lambdas (hypothesis) | confirmed | `CallSiteFactory.cs` lines 481 to 487, `FactoryCallSite.cs` lines 10 to 16 [59] |
| The default container is AOT-compatible | confirmed in the build | `src/libraries/Directory.Build.props` line 52 [59] |
| Closing of dotnet/runtime#44432 and its stated reason | still open | issue threads are not in a clone and github.com was not reachable |
| Wolverine dropped Lamar, is tested only on the default provider, and refuses service location in generated code | confirmed | `V6.67.1`, `migration.md` lines 413 to 420, `codegen.md` lines 4 to 10, `WolverineOptions.cs` line 513 [65] |
| NServiceBus 8 dropped its adapters and uses the abstraction | confirmed, with the qualification on property injection | `docs.particular.net` [45], `NServiceBus.Core.csproj` and `EndpointWithExternallyManagedContainer.cs` at `10.2.10` [68] |
| MassTransit 8 uses only the abstraction | confirmed | commit `b5b4f50` and `MassTransit.csproj` line 35 at `v8.5.12` [67] |
| MassTransit 9 is commercial | confirmed from the package and the announcement, its source not public | the 9.0.0 `.nuspec` names a commercial licence URL [3]. The 9.3.0 package's `NuGet.README.md` says "MassTransit is a commercial product that must be licensed", its nuspec gives `https://massient.com/license` and "Copyright 2007-2026 Massient, Inc.", and the announcement in the repository's history says v9 moves to a commercial licence [72], agreeing with note 04, section 14. The v9 repository is not public |
| Rebus.ServiceProvider builds on the abstraction | confirmed, with a new finding that it caps the package below version 12 | `Rebus.ServiceProvider.csproj` [66] |
| DryIoc 6's compile-time T4 step | confirmed | DryIoc `README.md` line 28 [19][58] |
| Conforming Container quotations | confirmed on the blog | [47] |
| Other quotations from the same blog [48]–[52] | confirmed on the blog | each page read on `blog.ploeh.dk` |
| Source generators are a C# compiler feature | confirmed on the page | [55] |
| F# functional forms | confirmed against the F# series | [69][70][71] |
| Feature cells marked "nv" | settled, each with its file | section 3.3, [58]–[64] |
| .NET Foundation membership | confirmed for Unity and `dotnet/runtime` only | repository notices [26][59], the Foundation's list is script-rendered |
| SourceLink and signing | settled from project files, reproducibility still open | section 3.1 notes [58] |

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
24. Web search summary attributing a discontinuation notice to the Lamar repository, query "Lamar IoC container future maintenance", not confirmed by [22] or [23], and explained by the README history in [58]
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
43. MassTransit, Announcing MassTransit v9, `https://masstransit.io/introduction/v9-announcement`, read through a search engine's summary since the host was unreachable from our session, and still refused in the verification pass
44. MassTransit README on `develop`, `https://raw.githubusercontent.com/MassTransit/MassTransit/develop/README.md`, which still states Apache 2.0 for the source
45. Particular documentation, NServiceBus 7 to 8 dependency injection changes, `https://raw.githubusercontent.com/Particular/docs.particular.net/master/nservicebus/upgrades/7to8/dependency-injection.md`, and the published page `https://docs.particular.net/nservicebus/upgrades/7to8/dependency-injection`
46. NServiceBus 10.2.10 package licence file, `https://api.nuget.org/v3-flatcontainer/nservicebus/10.2.10/nservicebus.10.2.10.nupkg` (`LICENSE.md`)
47. Mark Seemann, Conforming Container, 2014-05-19, `https://blog.ploeh.dk/2014/05/19/conforming-container/`, read from `https://raw.githubusercontent.com/ploeh/ploeh.github.com/master/_posts/2014-05-19-conforming-container.html` and, in the verification pass, on the blog itself, as were [48]–[52]
48. Mark Seemann, Dependency rejection, 2017-02-02, `https://blog.ploeh.dk/2017/02/02/dependency-rejection/`, read from the same repository
49. Mark Seemann, Partial application is dependency injection, 2017-01-30, `https://blog.ploeh.dk/2017/01/30/partial-application-is-dependency-injection/`, read from the same repository
50. Mark Seemann, Pure DI, 2014-06-10, `https://blog.ploeh.dk/2014/06/10/pure-di/`, read from the same repository
51. Mark Seemann, Service Locator is an Anti-Pattern, 2010-02-03, `https://blog.ploeh.dk/2010/02/03/ServiceLocatorisanAnti-Pattern/`, read from the same repository
52. Mark Seemann, When to use a DI Container, 2012-11-06, `https://blog.ploeh.dk/2012/11/06/WhentouseaDIContainer/`, read from the same repository, including the author's comment of 2015-08-18
53. Giraffe documentation, `https://raw.githubusercontent.com/giraffe-fsharp/Giraffe/master/DOCUMENTATION.md`
54. Repository pages for issue and pull request counts. a `https://github.com/autofac/Autofac`, b `https://github.com/dadhi/DryIoc`, c `https://github.com/simpleinjector/SimpleInjector`, d `https://github.com/unitycontainer/container`, e `https://github.com/YairHalberstadt/stronginject`, f `https://github.com/pakrym/jab`, g `https://github.com/DevTeam/Pure.DI`
55. Microsoft, Introducing C# Source Generators, 2020-04-29, `https://devblogs.microsoft.com/dotnet/introducing-c-source-generators/`, first read through a search engine's summary and, in the verification pass, on the page itself
56. LightInject README, `https://raw.githubusercontent.com/seesharper/LightInject/master/readme.md`
57. NuGet restore with the .NET SDK 10.0.404, one console project per package targeting `net10.0` with `NuGetAuditMode` `all`, the latest stable version of each of `Microsoft.Extensions.Hosting`, `Autofac.Extensions.DependencyInjection`, `Lamar.Microsoft.DependencyInjection`, `DryIoc.Microsoft.DependencyInjection`, `SimpleInjector.Integration.ServiceCollection`, `LightInject.Microsoft.DependencyInjection`, `Stashbox.Extensions.DependencyInjection`, `Grace.DependencyInjection.Extensions`, `Unity.Microsoft.DependencyInjection`, `Ninject`, `Castle.Windsor.Extensions.DependencyInjection`, `Scrutor`, `Jab`, `Pure.DI`, `StrongInject`, `Injectio`, `ServiceScan.SourceGenerator` and `AutoRegisterInject`, then `dotnet list package --vulnerable --include-transitive` and `dotnet list package --include-transitive`, repeated for Unity, Castle Windsor, Ninject, StrongInject and Simple Injector with `RestoreEnablePackagePruning` set to `false`. The pruning default is in the SDK's `NuGet.targets`, lines 85 to 97
58. Clones of `https://github.com/<repository>` at these head commits, with commit history, tags, licence files, project files and documentation sources read from them: `autofac/Autofac` `ef45d9f3d8`, `autofac/Autofac.Extensions.DependencyInjection` `1a276e88f7`, `JasperFx/lamar` `7361b4c20c`, `dadhi/DryIoc` `9d48389852`, `simpleinjector/SimpleInjector` `db4b1b3491`, `seesharper/LightInject` `b943de2168`, `seesharper/LightInject.Microsoft.DependencyInjection` `25dde34026`, `z4kn4fein/stashbox` `210ddcb3e7`, `ipjohnson/Grace` `15d29dd51a`, `unitycontainer/container` `7c89f7cb33`, `unitycontainer/unity` `da5d843880`, `unitycontainer/microsoft-dependency-injection` `0a428ed1b8`, `ninject/Ninject` `01c86efb64`, `castleproject/Windsor` `77216d1bbf`, `khellang/Scrutor` `7f315dab5b`, `pakrym/jab` `05a5520c71`, `DevTeam/Pure.DI` `0cca0b3322`, `YairHalberstadt/stronginject` `f877bde7da`, `loresoft/Injectio` `12464b5559`, `Dreamescaper/ServiceScan.SourceGenerator` `88c338ad48`, `patrickklaeren/AutoRegisterInject` `5c96f4f1f8`
59. `dotnet/runtime` at tag `v10.0.15` (`a3788b7149`), a sparse clone of `src/libraries/Microsoft.Extensions.DependencyInjection`, `Microsoft.Extensions.DependencyInjection.Abstractions` and `Microsoft.Extensions.Hosting`, with the repository's root files
60. Lamar documentation source, `docs/guide/ioc/` in `JasperFx/lamar` at `7361b4c20c`
61. Simple Injector documentation source, `source/` in `https://github.com/simpleinjector/Documentation` at `1024f59ca7`
62. Stashbox documentation source, `docs/docs/` in `z4kn4fein/stashbox` at `210ddcb3e7`
63. DryIoc documentation source, `docs/DryIoc.Docs/` in `dadhi/DryIoc` at `9d48389852`
64. Autofac documentation source, `https://github.com/autofac/Documentation` at `16c8387b93`
65. `JasperFx/wolverine` at tag `V6.67.1` (`fe0a0b464`)
66. `rebus-org/Rebus.ServiceProvider` at `6549b598f0`, tag `10.8.0`, `Rebus.ServiceProvider/Rebus.ServiceProvider.csproj` lines 31 to 48 and `README.md` line 5
67. `MassTransit/MassTransit` at tag `v8.5.12` (`d9f61f764c`), the last 8.x tag and the head of both `develop` and `master`
68. `Particular/NServiceBus` at tag `10.2.10` (`7df39b7`), branch head `341274cbf8`
69. Six approaches to dependency injection, 2020-12-20, `https://fsharpforfunandprofit.com/posts/dependencies/`
70. Dependency injection using the Reader monad, 2020-12-22, `https://fsharpforfunandprofit.com/posts/dependencies-3/`
71. A functional approach to authorization, 2015-01-18, `https://fsharpforfunandprofit.com/posts/capability-based-security/`
72. MassTransit, "Announcing MassTransit v9", `doc/content/1.introduction/v9-announcement.md` at commit `e8ecd6de956a1ee47d00eaa4024ee3b5512c10ae` (2026-03-12) of https://github.com/MassTransit/MassTransit, the last commit before the documentation was removed, and the `NuGet.README.md` and nuspec of the `MassTransit` 9.3.0 package from `https://api.nuget.org/v3-flatcontainer/masstransit/9.3.0/masstransit.9.3.0.nupkg`, text files only, read 2026-12-07
