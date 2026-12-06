<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# The literate and versioning tools in a project that is not LATTICE (sketch)

**Unit type:** slices OD-RC4a to OD-RC4f of `improved-ontology-documentation`
**Status:** raised 2026-12-05. Every question answered by the maintainer on 2026-12-05, and built by OD-RC4b to OD-RC4g on 2026-12-06. The slices are briefed in the [plan](../plans/improved-ontology-documentation.md#briefs-for-od-rc4a-to-od-rc4f-2026-12-05).
**Touches:** `tools/literate_extract.py`, `tools/literate_grammar.py`, `tools/extract_bumped.py`, `tools/ontology_catalog.py`, `tools/ontology_releases.py`, `tools/lattice_repo_catalogue.py`, `repository-catalogue.md`, ADR-A121, TD-275, TD-276, TD-277

## 1. The need

A project built on LATTICE writes its ontology as LATTICE's layers do, a literate README in the layout of ADR-A126 from which the Turtle is extracted. It runs the extractor and the tasks that follow it from the LATTICE release it pins. A run on 2026-12-05, from an archive of `main` over a module of another project and outside a checkout, showed that the extractor runs there on Python 3.11 or later with no third-party package. It also showed three faults, recorded as TD-275, TD-276 and TD-277. Until they are fixed, a release of LATTICE does not give such a project what it needs.

What the run measured is that the tools start and where they fail. It did not measure a whole cycle of authoring, extraction, a version bump and a catalog check in the other project, which slice OD-RC4b adds as a test.

**Done looks like this.** A project that is not LATTICE, holding a `repository-catalogue.md` of its own and a module in ADR-A126's layout, runs the extractor and the tasks that follow it from a fetched LATTICE release. It gets files under its own licence, links to its own repository, a catalog and a release register in its own tree, and a message with a line number for every authoring error. LATTICE's own output does not change by a byte.

## 2. The principle

A tool reads the root it is given and the catalogue of that root, through `tools/lattice_repo_catalogue.py`, and never derives a root or a project's value from where the tool file is (STD-273). A value that differs between projects is stated once, in that project's catalogue, and LATTICE states its own values the same way. The tools stay on the standard library, which is what lets a project run them from a fetched tree.

```mermaid
flowchart LR
  subgraph today["Today"]
    T1["constants in the tools: licence, link base, tag prefixes"]
    T2["the tool's own tree: catalog, release register"]
    T3["LATTICE's own known defects"]
  end
  subgraph after["After"]
    A1["the root's catalogue, [conventions]"]
    A2["--root, passed through"]
    A3["nothing to list, the two files fixed"]
  end
  T1 --> A1
  T2 --> A2
  T3 --> A3
```

## 3. Where the tools assume LATTICE

Found by reading on 2026-12-05. The three debt rows hold what the run met. The rest was found by reading the code they name and the tools beside it.

| Assumption | Where | Row |
|---|---|---|
| `MPL-2.0` as the licence of every extracted `.ttl` and `.thy` | `tools/literate_extract.py`, `SPDX_TTL` and `SPDX_THY` | TD-275 |
| A relative link becomes an address under LATTICE's repository, in section 1's description and in section 6's values | `tools/literate_grammar.py`, `REPOSITORY_BLOB` and `_absolute` | TD-275 |
| The tag in that address strips LATTICE's own IRI path prefixes, written twice | `tools/literate_grammar.py` and `tools/ontology_releases.py`, `NAME_PREFIXES` | TD-275 |
| A module is under `ontology/` | 28 sites in the seven tools here, and `lattice_repo_catalogue.py`'s `Path("ontology") / name` | TD-275 |
| `extract_bumped.py` runs `ontology_catalog.py write` and `ontology_releases.py write` with no root | `tools/extract_bumped.py` | TD-276 |
| `ontology_catalog.py` and `ontology_releases.py` default their root from `__file__` | both tools' `ROOT` | TD-276, TD-87 |
| The release register is LATTICE's own file, with LATTICE's raw-content address | `tools/ontology_releases.py`, `REGISTER` and `RAW` | TD-276 |
| `extract_bumped.py` passes LATTICE's `tools/proofs` and `tools/reference` | `tools/extract_bumped.py`, `extract_args` | TD-276 |
| The generated XML catalog carries `MPL-2.0` | `tools/ontology_catalog.py`, `XML_HEADER` | TD-275 |
| `ontology_catalog.py check` fails on any root that lacks LATTICE's two known defects | `tools/ontology_catalog.py`, `KNOWN_DEFECTS` | TD-276 |
| Every error `scan()` raises, about twenty, and two that `plan()` raises, end in a traceback | `tools/literate_extract.py`, `main` | TD-277 |

## 4. Questions

**RC4-Q1. Where does a project state its licence, its link base and its tag naming?** (a) Keys in its catalogue's `[conventions]`, with LATTICE's values as LATTICE's own entries. ADR-A121's schema refuses unknown keys, so this takes an addendum, and every tool then reads one place. (b) Flags on each tool, which every caller passes, the hooks, the mise tasks and `extract_bumped.py`. A forgotten flag is silent, which is the present fault in another form. (c) Section 2 of each README, which repeats the value in every module. **Answered 2026-12-05, (a), now ADR-A121.**

**RC4-Q2. Is the licence one value for a project, or several?** The tools write two kinds of file, extracted and generated data (`.ttl`, `.thy`, `.py` and the XML catalog), and generated documents (the release register). LATTICE uses MPL-2.0 for the first and CC-BY-SA-4.0 for the second. (a) One value. (b) One value for each of the two kinds. (c) One value for each module. **Answered 2026-12-05, (b), now ADR-A121.**

**RC4-Q3. What does a relative link in a README become?** Section 5 sets out the options. **Answered 2026-12-05, (a), a template in the catalogue that the extractor fills, now ADR-A121.**

**RC4-Q4. Is `ontology/` configurable?** (a) A convention a project follows, with TD-275 narrowed to say so. (b) A conventions key, which touches 13 tools and the catalogue reader. **Answered 2026-12-05, (a), now ADR-A121.**

**RC4-Q5. Where do the catalog's known defects live?** (a) A file in the root being checked, in the `path | reason` form of `tools/lattice_repo_catalogue_exceptions.txt`. (b) A catalogue key. (c) Fix the two MORK example files, each of which imports `Mork#` with a stray fragment, and delete the list. **Answered 2026-12-05, (c) where the fix needs no MORK release, otherwise (a).**

**RC4-Q6. Which unit owns the work?** (a) `dotnet-services`, beside DN-0p, as TD-275 proposed. (b) `improved-ontology-documentation`, which owns the extractor and the catalogue, and whose OD-RC4 already plans that the extractor read the catalogue. (c) A unit of its own. **Answered 2026-12-05, (b), as slices beside OD-RC4 that leave its qualified names and `extends` chain alone.**

The maintainer also placed in scope, on 2026-12-05, the release register's root and address and the proofs and reference paths (TD-276), and every error `scan()` raises (TD-277).

## 5. RC4-Q3, a relative link

### What happens today

A README's section 1 and section 6's values are published as text in the module's spec document, so a relative link, which means nothing outside the repository, is made absolute at extraction. `_absolute` in `tools/literate_grammar.py` does it.

1. It resolves the link against the README's directory, `ontology/<module>`, and refuses one that leaves the repository.
2. It takes the release tag of the module's default spec document, from the version IRI in section 2. `release_tag` drops the IRI's host, then strips the first of LATTICE's prefixes (`neuro-semantic/lattice`, `neuro-semantic`, `ontologies`), joins the rest with hyphens and adds `-v` and the version.
3. It writes `https://github.com/nebularis/lattice/blob/` + the tag + `/` + the path.

For example, a link `../mork/README.md#3-model` in `ontology/surface/README.md`, whose spec carries `https://www.nebularis.org/neuro-semantic/lattice/surface/0.23.0`, becomes `https://github.com/nebularis/lattice/blob/surface-v0.23.0/ontology/mork/README.md#3-model`. A README with no version in section 2 already gets a refusal with its line.

The tag rule is written a second time in `tools/ontology_releases.py`, which names the tags the maintainer creates, so the two must agree or a published link names a tag that is never made.

### The proposal

The template is stated in the catalogue, and the extractor fills it.

```toml
[conventions.links]
blob = "https://github.com/nebularis/lattice/blob/{tag}/{path}"
tag-prefixes = [["neuro-semantic", "lattice"], ["neuro-semantic"], ["ontologies"]]
```

- **Defined** in the root's `repository-catalogue.md`, under `[conventions.links]`, beside the licence keys of RC4-Q1. This block is for illustration, and LATTICE's own entry would state today's values.
- **Read** by `tools/lattice_repo_catalogue.py`, which refuses at load a `blob` without `{path}` or with a placeholder other than `{tag}` and `{path}`, so `mise run check:catalogue` reports a malformed template before any extraction.
- **Filled** by `_absolute` at extraction. `{path}` is what step 1 gives today. `{tag}` is what step 2 gives, with the prefixes from `tag-prefixes` in place of the constant. `tools/ontology_releases.py` reads the same `tag-prefixes`, so the rule is written once.
- **Absent** `[conventions.links]` means a relative link is refused, with the README's line and a message naming the key. A README with no relative link extracts as it does today.
- **A `blob` without `{tag}`** is allowed, for example `https://example.org/repo/blob/main/{path}`, for a project that publishes no tags. Its links then follow a branch, which the project chooses knowingly.

LATTICE's extracted files do not change, since its entry states today's values.

### The alternatives

| | Where the template lives | Consequence |
|---|---|---|
| (a) | the catalogue, as above | one place for every tool, checked at load. Needs the ADR-A121 addendum of RC4-Q1 |
| (b) | section 2 of each README, a row naming where it is published | the value repeats in every module, and the release tool, which names the tags, does not read READMEs for it |
| (c) | the git remote of the checkout | an archive or a fetched release has no remote, and ADR-A121 has a tool never ask git for a root |
| (d) | none, a relative link is always refused | the simplest, and LATTICE's READMEs, which use relative links, would all have to change, which breaks "LATTICE's output does not change" |

**Answered 2026-12-05, (a).**

## 6. Out of scope

The grammar itself, the layout of ADR-A126, qualified names and the `extends` chain of OD-RC4, and packaging the tools for installation, which is OD-RC5.
