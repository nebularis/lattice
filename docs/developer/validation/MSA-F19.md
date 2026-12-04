<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: MSA-F19, the persistence command starts with its declared dependencies

**Unit:** [`multi-store-architecture`](../status/multi-store-architecture.md)
**Plan:** [multi-store-architecture](../plans/multi-store-architecture.md), MSA-F19.
**Placement:** T0, public. The persistence compiler's command line, nothing domain-specific.
**Status:** built 2026-12-04.

## Invariant

`compile`, `instantiate`, `export-recipes`, `hygiene` and `gaps` start on an install that holds rdflib and `lattice-persistence` alone. Only `witness` needs `pyshacl`, which the `test` extra installs, and it is an internal check that runs in a LATTICE checkout. No generated output changes.

## What changed

- `tools/persistence/src/persistence/cli.py` imports the witness module inside `cmd_witness` and no longer at the top.
- `tools/persistence/README.md` states the limit under `witness`.
- `tools/persistence/tests/test_cli_starts.py` holds the tests below.

## Tests

| ID | Given, when, then | Level | Kind | Pass criterion |
|---|---|---|---|---|
| MSA-F19-T1 | Given an interpreter where `import pyshacl` raises, when each of the five subcommands is run with `--help`, then it exits 0 and prints its usage. Five cases | L1 | positive | exit 0 and the usage line |
| MSA-F19-T2 | Given the same interpreter, when `witness` is run, then it fails and the error names `pyshacl`. It shows that T1 passes because the import is deferred, and not because the block does nothing | L1 | negative | a non-zero exit and `pyshacl` in the error |

## One command

```bash
mise exec -- python -m pytest tools/persistence/tests/test_cli_starts.py -q
```

Run 2026-12-04 on macOS arm64, Python 3.14.7. Result: 6 passed.

## Not covered

- An install from an exported tree in an environment that never held `pyshacl`. `mise run check:compilers-outside-checkout` covers it with `test_persistence_command_starts_with_its_declared_dependencies`, which `main` holds as a strict expected failure since slice DN-0p merged. This branch does not hold that test yet. The mark is removed in the change that merges `main` into this branch, or this branch into `main`, whichever comes first, and that check is run there.
