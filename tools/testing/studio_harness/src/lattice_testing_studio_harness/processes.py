# SPDX-License-Identifier: MPL-2.0
"""The `processes` runner. Fuseki, RabbitMQ, the writers, the service and the workers as local processes, started by the stack script's own functions, on free ports, in a folder of the run's own."""

from __future__ import annotations

import os
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from . import _build, reaper
from ._tools import catalogue, stack as stack_module
from .client import Client
from .topology import HarnessError, Studio, Topology, free_ports, new_run_id, queue_consumers, queue_counts

READY_TIMEOUT = 240.0
# Files the developer's own stack downloaded, seeded into the cache so a first run does not download them again.
SEED = ("jena-fuseki-server-*.jar", "rabbitmq-server-*")
RUNS_QUEUE = "lattice.studio.runs"
RDF_RUNS_QUEUE = "lattice.studio.runs.rdf"


def _erl() -> Optional[str]:
    """`erl` from the path, or else from the Erlang `mise.toml` pins, which `bootstrap:erlang` installs where a cloud session's setup
    disables it in mise, found as the stack's own RabbitMQ finds it."""
    erl = shutil.which("erl")
    if erl is not None:
        return erl
    erlang = stack_module.bootstrap_erlang
    folder = erlang.find(erlang.pinned((catalogue.find_root(None) / "mise.toml").read_text(encoding="utf-8")))
    return str(folder / "erl") if folder is not None and (folder / "erl").exists() else None


def certificate(into: Path) -> Tuple[Path, Path, Path]:
    """A server certificate, its key and the CA that signed it, in PEM, for the broker's TLS in a run, made by Erlang's `public_key`, which RabbitMQ already needs, so no platform needs openssl. The chain is signed with SHA-256, since TLS libraries refuse the default SHA-1."""
    into.mkdir(parents=True, exist_ok=True)
    cert, key, ca = into / "cert.pem", into / "key.pem", into / "ca.pem"
    program = (
        "K = [{key, {rsa, 2048, 65537}}, {digest, sha256}], "
        "#{server_config := C} = public_key:pkix_test_data(#{server_chain => #{root => K, peer => K}, client_chain => #{root => K, peer => K}}), "
        "{KT, KD} = proplists:get_value(key, C), "
        f"ok = file:write_file(\"{cert.as_posix()}\", public_key:pem_encode([{{'Certificate', proplists:get_value(cert, C), not_encrypted}}])), "
        f"ok = file:write_file(\"{ca.as_posix()}\", public_key:pem_encode([{{'Certificate', D, not_encrypted}} || D <- proplists:get_value(cacerts, C)])), "
        f"ok = file:write_file(\"{key.as_posix()}\", public_key:pem_encode([{{KT, KD, not_encrypted}}])), "
        "halt()."
    )
    erl = _erl()
    if erl is None:
        raise HarnessError("making the broker's certificate needs Erlang. Run this through mise, whose task bootstrap:erlang installs the pinned one")
    subprocess.run([erl, "-noshell", "-eval", program], check=True, capture_output=True, timeout=60)
    return cert, key, ca


def _seed(cache: Path, from_dir: Path) -> None:
    import shutil
    cache.mkdir(parents=True, exist_ok=True)
    for pattern in SEED:
        for source in from_dir.glob(pattern):
            if source.is_file() and not (cache / source.name).exists():
                shutil.copyfile(source, cache / source.name)


class ProcessStudio(Studio):
    def __init__(self, topology: Topology, root: Optional[Path] = None) -> None:
        self.topology = topology
        self.root = catalogue.find_root(root)
        self.run_id = new_run_id()
        self.run_dir = _build.harness_dir(self.root) / self.run_id
        self.pids: Dict[str, int] = {}
        self.url = ""

    # --- start ---------------------------------------------------------------------------------

    def start(self) -> None:
        t = self.topology
        self.run_dir.mkdir(parents=True)
        self.reaper = reaper.start(self.run_dir)
        self.started = True
        try:
            self._start()
        except BaseException as error:
            self.stop()
            if isinstance(error, SystemExit):
                raise HarnessError(f"{t.name} did not start: {error}") from None
            raise

    def _start(self) -> None:
        t = self.topology
        fuseki, amqp, dist, stream, service, web_mqtt, web_mqtts, *others = free_ports(6 + t.instances)
        cache = _build.cache_dir(self.root)
        _seed(cache, self.root / ".build" / "config-studio" / "infra")
        jars = _build.jars(self.root, ("service", "writer", "transforms") if t.run_workers else _build.DEFAULT_JARS)
        self.jars = jars
        assets = _build.assets(self.root, self.run_dir / "assets")
        stack = stack_module.Stack(self.root)
        stack.run, stack.infra, stack.data, stack.cache = self.run_dir / "run", self.run_dir / "infra", self.run_dir / "data", cache
        stack.fuseki_port, stack.rabbitmq_port, stack.rabbitmq_dist_port, stack.stream_port = fuseki, amqp, dist, stream
        stack.rabbitmq_node = f"{self.run_id}@localhost"
        # The broker asks the service who a browser is, and serves the browser's events over TLS (PM-Q20 (d)).
        stack.service_port, stack.web_mqtt_port = service, web_mqtt
        stack.web_mqtt_tls = (web_mqtts, *certificate(self.run_dir / "tls"))
        stack.memory = t.store == "memory"
        self.stack = stack

        stack.fuseki()
        self._track("fuseki")
        stack.rabbitmq()
        self._track("rabbitmq")
        stack.wait_for("fuseki", fuseki, READY_TIMEOUT)
        stack.wait_for("rabbitmq", amqp, READY_TIMEOUT)
        stack.wait_for("rabbitmq", stream, READY_TIMEOUT)
        # The broker has the run's own user and no guest, as the stack's does (PM-Q20 (d)).
        stack.ensure_broker_user()
        password, secret = stack.broker_credentials()

        env = {
            "LATTICE_FUSEKI_URL": f"http://127.0.0.1:{fuseki}", "LATTICE_FUSEKI_DATASET": "studio",
            "LATTICE_AMQP_URI": stack.amqp_uri(password), "LATTICE_STUDIO_ASSETS": str(assets),
            "LATTICE_ROOT": str(self.root),
        }
        self.env = env
        self.fuseki_url = env["LATTICE_FUSEKI_URL"]
        writer_env = {**env, "LATTICE_FUSEKI_WRITE_DATASET": "studio-write", "LATTICE_STREAM_URI": stack.stream_uri(password)}
        service_env = {**env, "LATTICE_STUDIO_PORT": str(service), "LATTICE_STUDIO_BIND": "127.0.0.1", "LATTICE_STUDIO_AUTH": t.auth,
                       "LATTICE_STUDIO_EVENTS_URL": f"wss://127.0.0.1:{web_mqtts}/ws", "LATTICE_STUDIO_BROKER_SECRET": secret}
        static = _build.web(self.root, self.run_dir / "web")
        if static is not None:
            service_env["LATTICE_STUDIO_STATIC"] = str(static)
        for i in range(1, t.writers + 1):
            name = f"writer-{i}"
            stack.spawn(name, ["java", "-jar", str(jars["writer"])], writer_env)
            self._track(name)
        for i in range(1, t.writers + 1):
            self._wait_log(f"writer-{i}", "store writer running")
        # Every instance takes the same broker, store and secret, and answers on a port of its own. The broker asks the first about a browser,
        # so a tab reads the events key from the first (`client(instance=0)`) and may submit its runs to any.
        self.service_ports = {"service": service, **{f"service-{i}": port for i, port in enumerate(others, start=2)}}
        self.service_env = service_env
        for name, port in self.service_ports.items():
            self.start_service(name)
        for name, port in self.service_ports.items():
            stack.wait_for(name, port, READY_TIMEOUT)
        for i in range(1, t.workers + 1):
            name = f"worker-{i}"
            stack.spawn(name, [sys.executable, "-m", "lattice_workers.config_studio_main"], self._worker_env(env))
            self._track(name)
        for i in range(1, t.long_workers + 1):
            name = f"worker-long-{i}"
            stack.spawn(name, [sys.executable, "-m", "lattice_workers.config_studio_main"], self._worker_env({**env, "LATTICE_WORKER_QUEUE": "lattice.studio.jobs.long"}))
            self._track(name)
        for i in range(1, t.run_workers + 1):
            self.start_run_worker(f"run-worker-{i}")
        self.url = f"http://127.0.0.1:{service}"
        self.urls = [f"http://127.0.0.1:{port}" for port in self.service_ports.values()]
        self._wait_health()
        self._wait_workers()

    def _worker_env(self, env: Dict[str, str]) -> Dict[str, str]:
        """The worker's environment. The shell's `LATTICE_PROPOSER_*` settings are blanked, so a developer's key never reaches a run and spends on a language model, and a test sets its own through `env` (STD-320). With `LATTICE_STUDIO_HARNESS_WORKER_ROOT` set, that checkout's worker and tool packages come first on `PYTHONPATH` and it is the worker's repository root."""
        env = {**{name: "" for name in os.environ if name.startswith("LATTICE_PROPOSER_")}, **env}
        other = _build.worker_root(self.root)
        if other is None:
            return env
        path = os.pathsep.join([*_build.python_paths(other), *filter(None, [os.environ.get("PYTHONPATH")])])
        return {**env, "PYTHONPATH": path, "LATTICE_ROOT": str(other)}

    def _track(self, name: str) -> None:
        pid = self.stack.pid(name)
        if pid is not None:
            self.pids[name] = pid

    def _wait_log(self, name: str, text: str) -> None:
        log = self.stack.run / f"{name}.log"
        deadline = time.monotonic() + READY_TIMEOUT
        while time.monotonic() < deadline:
            if log.exists() and text in log.read_text(encoding="utf-8", errors="replace"):
                return
            if self.stack.pid(name) is None:
                break
            time.sleep(0.3)
        tail = "\n".join(log.read_text(encoding="utf-8", errors="replace").splitlines()[-20:]) if log.exists() else ""
        raise HarnessError(f"{name} did not report '{text}'. Last lines of {log}:\n{tail}")

    def _wait_health(self) -> None:
        for url in self.urls:
            self._wait_url(url)

    def _wait_url(self, url: str) -> None:
        deadline = time.monotonic() + READY_TIMEOUT
        client = Client(url)
        while time.monotonic() < deadline:
            try:
                if client.health().status == 200:
                    return
            except OSError:
                pass
            time.sleep(0.3)
        raise HarnessError(f"the service did not answer {url}/api/health")

    def _wait_workers(self) -> None:
        """Waits until each jobs queue has a consumer for each of its workers, so the first job does not wait for a cold start."""
        # The Python worker of the short jobs also consumes the queue of RDF sample runs.
        wants = {"lattice.studio.jobs": self.topology.workers, "lattice.studio.jobs.long": self.topology.long_workers, RUNS_QUEUE: self.topology.run_workers,
                 RDF_RUNS_QUEUE: self.topology.workers}
        deadline = time.monotonic() + READY_TIMEOUT
        while any(wants.values()) and time.monotonic() < deadline:
            if all(self.consumers(queue) >= want for queue, want in wants.items()):
                return
            for name in [n for n in self.pids if n.startswith(("worker-", "run-worker-"))]:
                if self.stack.pid(name) is None:
                    log = self.stack.run / f"{name}.log"
                    raise HarnessError(f"{name} stopped. Last lines of {log}:\n" + "\n".join(log.read_text(encoding="utf-8", errors="replace").splitlines()[-20:]))
            time.sleep(0.5)
        if any(wants.values()):
            raise HarnessError(f"fewer workers than {wants} consume their queues")

    # --- workers of a test's own --------------------------------------------------------------

    WORKER_CODE = "from lattice_workers.config_studio_main import main; main()"

    def start_worker(self, name: str, env: Optional[Dict[str, str]] = None, code: Optional[str] = None) -> None:
        """Starts a worker the topology did not, as the process `name`. `env` is added to the workers' environment, for example
        `LATTICE_AMQP_URI` with `?heartbeat=2` to shorten the broker's timeout, and `code` replaces the worker's entry point with a
        program of the test's own, which a test uses to patch the worker before it runs (a slow job). Stopped with the run."""
        self.stack.spawn(name, [sys.executable, "-c", code or self.WORKER_CODE], self._worker_env({**self.env, **(env or {})}))
        self._track(name)

    def stop_worker(self, name: str, kill: bool = False) -> None:
        """Stops a worker started with `start_worker`, or any process of the run by its name, through its shutdown, or with `kill` at once, as a crash would.
        A process held with `signal(name, "STOP")` is continued first, since a stopped process cannot shut itself down."""
        pid = self.pids.pop(name, None)
        if pid is None:
            return
        if kill:
            os.kill(pid, signal.SIGKILL)
            self.stack._pid_file(name).unlink(missing_ok=True)
        else:
            self._continue(pid)
            self.stack.stop(name)

    @staticmethod
    def _continue(pid: int) -> None:
        try:
            os.kill(pid, signal.SIGCONT)
        except ProcessLookupError:
            pass

    def signal(self, name: str, which: str) -> None:
        """Sends a process of the run `STOP`, `CONT` or `KILL`, as a test freezes a worker or crashes it without the process's own shutdown. A `KILL`ed process stays a name of the run until `stop_worker` or a restart."""
        pid = self.pids.get(name)
        if pid is None:
            raise HarnessError(f"{name} is not a process of this run")
        os.kill(pid, {"STOP": signal.SIGSTOP, "CONT": signal.SIGCONT, "KILL": signal.SIGKILL}[which])

    def start_run_worker(self, name: str, env: Optional[Dict[str, str]] = None) -> None:
        """Starts a run worker (the transforms jar) as the process `name`. It needs a topology with `run_workers` of at least one, which is what builds the jar into the run. `env` is added to its settings."""
        if "transforms" not in self.jars:
            raise HarnessError("the run worker's jar is not in this run. Declare run_workers in the topology")
        self.stack.spawn(name, ["java", "-jar", str(self.jars["transforms"])], {**self.env, **(env or {})})
        self._track(name)

    def start_service(self, name: str = "service") -> None:
        """Starts the service instance `name` (`service`, `service-2`, ...) on its own port, or again after `stop_worker(name, kill=True)`, on the same port."""
        self.pids.pop(name, None)
        self.stack.spawn(name, ["java", "-jar", str(self.jars["service"])], {**self.service_env, "LATTICE_STUDIO_PORT": str(self.service_ports[name])})
        self._track(name)

    def wait_service(self, name: str = "service") -> None:
        """Waits until the instance `name` answers its health check."""
        self._wait_url(f"http://127.0.0.1:{self.service_ports[name]}")

    def client(self, principal: str = "developer", instance: int = 0) -> Client:
        """The client of service instance `instance`, 0 being the first. The events key is the first's, which the broker asks."""
        return Client(self.urls[instance], principal)

    def queue_counts(self, queue: str, *columns: str) -> Dict[str, int]:
        """The counts of a queue, from `messages`, `messages_ready`, `messages_unacknowledged` and `consumers`."""
        listed = self.ctl("list_queues", "name", *columns, "--formatter", "csv", "--silent")
        return queue_counts(listed, queue, columns)

    def worker_running(self, name: str) -> bool:
        return self.stack.pid(name) is not None

    def log(self, name: str) -> str:
        """The log of a process of the run, such as `worker-1`, `service` or `writer-1`."""
        path = self.stack.run / f"{name}.log"
        return path.read_text(encoding="utf-8", errors="replace") if path.exists() else ""

    def broker_log(self) -> str:
        """What the run's RabbitMQ node logged, which names a connection it closed for missed heartbeats."""
        folder = self.stack.infra / "rabbitmq" / "log"
        return "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in sorted(folder.glob("*.log"))) if folder.exists() else ""

    def amqp_uri(self, **parameters: str) -> str:
        """The broker's URI for a client of the run, with query `parameters` such as `heartbeat=2`."""
        base = self.env["LATTICE_AMQP_URI"]
        return base + ("?" + "&".join(f"{k}={v}" for k, v in parameters.items()) if parameters else "")

    def ctl(self, *args: str) -> str:
        """The output of `rabbitmqctl` against the run's node."""
        ctl = self.stack.rabbitmq_home() / "sbin" / ("rabbitmqctl.bat" if stack_module.WINDOWS else "rabbitmqctl")
        return subprocess.run(stack_module.command([str(ctl), "-n", self.stack.rabbitmq_node, *args]),
                              env={**os.environ, **self.stack.rabbitmq_env()}, capture_output=True, text=True, encoding="utf-8").stdout

    def consumers(self, queue: str) -> int:
        return queue_consumers(self.ctl("list_queues", "name", "consumers", "--formatter", "csv", "--silent"), queue)

    def close_connections(self, named: str, reason: str = "closed by the test") -> int:
        """Closes the broker's connections whose client-provided name contains `named`, as a network fault or a broker restart would, and
        returns how many."""
        listed = self.ctl("list_connections", "pid", "client_properties", "--silent")
        pids = [line.split("\t", 1)[0] for line in listed.splitlines() if named in line and line.startswith("<")]
        for pid in pids:
            self.ctl("close_connection", pid, reason)
        return len(pids)

    def purge(self, queue: str) -> None:
        """Drops every message of `queue`, so one test's leftovers do not reach the next."""
        self.ctl("purge_queue", queue)

    # --- stop ----------------------------------------------------------------------------------

    def stop(self) -> None:
        """Stops what this run started, in reverse order, each through its own shutdown, then removes the run's folder."""
        if not self.started:
            return
        self.started = False
        stack = getattr(self, "stack", None)
        if stack is not None:
            for pid in self.pids.values():
                self._continue(pid)
            for name in reversed(list(self.pids)):
                stack.stop(name)
        _build.remove(self.run_dir)
        self.reaper.stdin.close()
        self.reaper.wait()

    def leftovers(self) -> List[str]:
        """The names of the processes this run started that still run."""
        return [name for name, pid in self.pids.items() if stack_module.alive(pid)]
