<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Compilers outside a checkout

Shows whether the design-time compilers can be used by a project that is not LATTICE, as section 7 of the [architecture description sketch](../../docs/developer/sketches/architecture-description-on-the-substrate.md) asks (slice DN-0p).

```bash
mise run check:compilers-outside-checkout
```

The task exports the tree of the current commit with `git archive` to a temporary folder, which stands in for the tree at a release tag. It creates two clean virtual environments there and installs the compilers from paths of that tree. One holds the persistence compiler and its caller library with the dependencies their `pyproject.toml` files declare. The other holds every compiler the suite runs. Each test then copies a small configuration and the ontology files it needs to a folder with no checkout above it, runs the installed compiler there, runs the same compile inside the checkout, and asserts the two outputs are byte-equal.

A compiler that fails outside a checkout is a strict expected failure naming the assumption it meets, so a fix that makes it pass fails the run until the expectation is removed. The suite skips nothing.

| File | Holds |
|---|---|
| `outside_support.py` | the environment, the clean process environment, a command run and the staging of files |
| `conftest.py` | the exported tree, the two environments, the folder outside and the marker `compilers_outside_checkout` |
| `test_compilers_outside_checkout.py` | the cases, one group for each compiler |

The task installs packages from the package index and takes about half a minute, so it is on demand and never a dependency of `check`. The tree is the commit's, so a change not yet committed is in the checkout side of the comparison and not in the installed side. Pass `--basetemp` a folder outside the repository when the default temporary folder is inside it. The [Validation Pack](../../docs/developer/validation/DN-0p.md) lists each compiler with what it assumes of a checkout.
