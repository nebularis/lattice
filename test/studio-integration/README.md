<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Studio integration tests

Runs each topology declared in `topologies/` on the [studio harness](../../tools/testing/studio_harness/README.md) ([ADR-A150](../../docs/architecture/decisions/ADR-A150-performance-integration-and-load-testing.md)). A run starts a studio on ports, data and names of its own, so it never touches a developer's store or a running `studio:up` stack, and it stops everything it started.

```bash
mise run studio:integration
mise run studio:integration -- --runner compose
```

The first runs every component as a local process, the second in Docker Compose. It needs the jars already built under `platform/*/target` (`mise run studio:up` builds them) and the staged assets, which the task builds. It takes about a minute with processes and a few minutes with Compose the first time, while images build.

The task is on demand and never a dependency of `check` (SQ-D7). The tests carry the marker `studio_integration`, and the root pytest configuration collects only `tools`, so nothing here runs unless asked.

| File | Holds |
|---|---|
| `topologies/single.toml` | one writer, one worker |
| `topologies/pair.toml` | two writers, two workers |
| `topologies/runs.toml` | one writer, the Python worker, a run worker and two service instances |
| `test_runs.py` | the failure cases of the run protocol on a real stack, by stopping, continuing and killing the run worker and a service instance, with a tab that subscribes over Web MQTT (`mise run studio:runs`, marker `studio_runs`) |
| `test_libraries.py` | on the `single` topology and through the HTTP API alone, a library that reads a second library is published and followed by another workspace, which compiles and dry runs a scheme over it, publishes the scheme pinned to the first library's version, follows the library's new version and still compiles the scheme's version against the one it pinned (slice SVA-M2c). It builds the topology of its own and shares nothing with the smoke test |
| `test_smoke.py` | for each topology, starts it, runs the smoke scenario, stops it, and asserts that no process or container it started remains, its run folder is gone and its port is closed |

A topology is added by adding a file to `topologies/`. Output is printed with the time of each step, so run with `-s` (the task does).
