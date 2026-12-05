<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# The literate tools outside a checkout

Shows whether a project that is not LATTICE can run LATTICE's literate and versioning tools from a fetched release, as the [sketch of the literate tools in another project](../../docs/developer/sketches/literate-tools-in-other-projects.md) asks (slice OD-RC4b).

```bash
mise run check:literate-outside-checkout
```

The task exports the tree of the current commit with `git archive` to a temporary folder, which stands in for a fetched release. Each test copies the invented project under `project/` from that tree to a folder of its own, commits it in a repository of its own, and runs the tools of the tree over it with this checkout's interpreter and no `PYTHONPATH`.

| Test | Asserts | Debt |
|---|---|---|
| licence | an extracted `.ttl` carries the project's data licence | TD-275 |
| links | a relative link is published under the project's link template | TD-275 |
| version bump | `version:bump`'s tools write the catalog and the release register inside the project's root, with the project's address and licence, and leave the tree alone | TD-276 |
| catalog check | `ontology_catalog.py check` passes on the project's root | TD-276 |
| authoring errors | each of five broken READMEs exits non-zero with a message naming its line, and no traceback | TD-277 |
| LATTICE | every literate module in LATTICE's catalogue extracts from the tree with `--check`, so its output has not changed by a byte | |

An assertion a later slice turns green is a strict expected failure naming its debt row, so a fix that makes it pass fails the run until the expectation is removed. The suite skips nothing.

| File | Holds |
|---|---|
| `project/` | the invented project, its `repository-catalogue.md` and one module, `widget`, in the layout of ADR-A126 |
| `literate_support.py` | the clean process environment, a command run, a git command and the test for a checkout above a folder |
| `conftest.py` | the exported tree, the copy of the project and the marker `literate_outside_checkout` |
| `test_literate_outside_checkout.py` | the cases |

The tree is the commit's, so a change to the tools or to `project/` not yet committed is not tested. Pass `--basetemp` a folder outside the repository when the default temporary folder is inside it. The task runs on demand and is never a dependency of `check`.
