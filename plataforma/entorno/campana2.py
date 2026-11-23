"""Campaign 2 harness: two full Sock Shop copies, ABBA blocks, host counters.

ss-a runs the original orders and user; ss-b runs R2. Both copies share one
manifest (campana2/base) and differ only in those two images and the orders
port. The matrix runs with tracing off; the census pass with tracing on is
separate and never enters the matrix. CPU and RAPL are read from the host at
the exact window borders; Kepler is a secondary reading. The order count in
orders-db and the drain run only after the counters are closed.

    campana2.py exportar                 export sock-shop into campana2/base
    campana2.py desplegar                scale sock-shop to 0, deploy ss-a and ss-b
    campana2.py retirar                  delete ss-a and ss-b, restore sock-shop
    campana2.py estado-host              set and print the host state (D3)
    campana2.py censo --out F.json       census pass with tracing on, then off
    campana2.py piloto --out F.json      run the built-in pilot plan
    campana2.py capturar --params P.json run the plan of a parameter file
    campana2.py reanudar --params P.json resume it (done steps are skipped)
"""

import argparse
import json
import os
import random
import subprocess
import sys
import threading
import time
import urllib.parse
from datetime import datetime, timezone
from pathlib import Path

if __package__ and "." in __package__:
    from . import carga_aislada
    from .admision import viaje_admitido
    from .cuentas import cuentas
    from .lectores_host import (
        HostSampler,
        find_pod_cgroup,
        node_cgroup,
        parse_proc_stat,
        rapl_joules,
        read_cpu_stat,
        read_rapl,
        summarize_samples,
    )
    from .recorrido import viaje_registrado
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from entorno import carga_aislada
    from entorno.admision import viaje_admitido
    from entorno.cuentas import cuentas
    from entorno.lectores_host import (
        HostSampler,
        find_pod_cgroup,
        node_cgroup,
        parse_proc_stat,
        rapl_joules,
        read_cpu_stat,
        read_rapl,
        summarize_samples,
    )
    from entorno.recorrido import viaje_registrado

HERE = Path(__file__).resolve().parent
MANIFESTS = HERE / "campana2"
COPIES = {"A": "ss-a", "B": "ss-b"}
NODEPORTS = {"A": 30101, "B": 30102}
NODES = ("tesis-control-plane", "tesis-worker", "tesis-worker2")
FRONT_NODE = "tesis-worker"
WATCHED = ("ss-a", "ss-b", "kepler", "monitoring", "jaeger")
KEPLER_IMAGE = (
    "quay.io/sustainable_computing_io/kepler@sha256:"
    "3dd1ba0b6ae824d13c4ae12aa43f1165af702741111c0209d17f9fcf5a24be43"
)
RAPL_FILES = (
    "/sys/class/powercap/intel-rapl:0/energy_uj",
    "/sys/class/powercap/intel-rapl:0:0/energy_uj",
    "/sys/class/powercap/intel-rapl:0:1/energy_uj",
    "/sys/class/powercap/intel-rapl:0:2/energy_uj",
)
NO_TURBO = "/sys/devices/system/cpu/intel_pstate/no_turbo"
JAVA = ("carts", "orders", "queue-master", "shipping")

RAMP_S = 30
MEASURE_S = 180
DRAIN_MAX_S = 120
DRAIN_QUIET_S = 10
DRAIN_CORES = 0.1
RABBIT_IDLE_CORES = 0.05
RABBIT_IDLE_S = 5
STANDBY_MAX = 0.05
MEM_MIN_BYTES = 2**30
# Memory rule reformulated after the pilot (2026-11-08, approved by the user):
# swap I/O in the window must not exceed the idle rate measured just before it
# (with a tolerance and a floor for the kernel's background reclaim) nor a cap.
SWAP_IDLE_S = 60
SWAP_RATIO = 3
SWAP_FLOOR_PAGES = 90
SWAP_CAP_PAGES = 25600
TEMP_MAX_C = 90.0
FREQ_TOLERANCE = 0.05
ACCOUNTS = 40
CENSUS_ORDERS = 150
KEPLER_DELAY_S = 5
STAGGER_S = 10

# Manifest export -----------------------------------------------------------

_DROP_META = ("namespace", "uid", "resourceVersion", "generation", "creationTimestamp", "managedFields", "selfLink")
_DROP_ANNOTATIONS = (
    "deployment.kubernetes.io/revision",
    "kubectl.kubernetes.io/last-applied-configuration",
    "kubectl.kubernetes.io/restartedAt",
)


def sanitize_manifest(obj):
    """Strip cluster-assigned state so the object can be applied elsewhere."""
    clean = json.loads(json.dumps(obj))
    clean.pop("status", None)
    _clean_meta(clean.get("metadata") or {})
    spec = clean.get("spec") or {}
    if clean.get("kind") == "Service":
        for key in ("clusterIP", "clusterIPs", "ipFamilies", "ipFamilyPolicy", "internalTrafficPolicy", "sessionAffinity", "externalTrafficPolicy"):
            spec.pop(key, None)
        for port in spec.get("ports") or []:
            port.pop("nodePort", None)
    template = spec.get("template")
    if template:
        _clean_meta(template.get("metadata") or {})
    return clean


def _clean_meta(meta):
    for key in _DROP_META:
        meta.pop(key, None)
    annotations = meta.get("annotations")
    if annotations is not None:
        for key in _DROP_ANNOTATIONS:
            annotations.pop(key, None)
        if not annotations:
            meta.pop("annotations")


def exportar():
    raw = _kubectl_json("-n", "sock-shop", "get", "deploy,svc,configmap")
    items = [
        sanitize_manifest(item)
        for item in raw["items"]
        if not (item["kind"] == "ConfigMap" and item["metadata"]["name"] == "kube-root-ca.crt")
    ]
    items.sort(key=lambda o: (o["kind"], o["metadata"]["name"]))
    payload = json.dumps({"apiVersion": "v1", "kind": "List", "items": items})
    yaml = _run(["kubectl", "create", "--dry-run=client", "-o", "yaml", "-f", "-"], stdin=payload)
    out = MANIFESTS / "base" / "sock-shop.yaml"
    header = "# Exported from namespace sock-shop by campana2.py exportar; cluster state removed.\n"
    out.write_text(header + yaml)
    print(f"wrote {out} ({len(items)} objects)")


# Plan -----------------------------------------------------------------------


def plan_blocks(levels, blocks, seed):
    """ABBA or BAAB per block, drawn with `seed`; levels shuffled per round."""
    rng = random.Random(seed)
    plan = []
    for block in range(1, blocks + 1):
        round_levels = list(levels)
        rng.shuffle(round_levels)
        for level in round_levels:
            order = rng.choice(("ABBA", "BAAB"))
            for position, copy in enumerate(order, start=1):
                plan.append(
                    {
                        "id": f"L{level}-b{block}-{position}",
                        "level": level,
                        "block": block,
                        "order": order,
                        "position": position,
                        "copy": copy,
                    }
                )
    return plan


# Pure window arithmetic ----------------------------------------------------------


def cpu_seconds(start, end):
    """CPU seconds and throttling per namespace and service between two reads."""
    out = {"_missing": []}
    for ns, pods in start.items():
        rows = {}
        total = {"cpu_s": 0.0, "nr_throttled": 0, "throttled_s": 0.0}
        for pod, first in pods.items():
            last = (end.get(ns) or {}).get(pod)
            if last is None:
                out["_missing"].append(f"{ns}/{pod}")
                continue
            row = rows.setdefault(first["service"], {"cpu_s": 0.0, "nr_throttled": 0, "throttled_s": 0.0})
            cpu = (last["usage_usec"] - first["usage_usec"]) / 1_000_000
            throttled = (last["throttled_usec"] - first["throttled_usec"]) / 1_000_000
            periods = last["nr_throttled"] - first["nr_throttled"]
            row["cpu_s"] += cpu
            row["nr_throttled"] += periods
            row["throttled_s"] += throttled
            total["cpu_s"] += cpu
            total["nr_throttled"] += periods
            total["throttled_s"] += throttled
        rows["_total"] = total
        out[ns] = rows
    return out


def percentile(values, q):
    if not values:
        return None
    ordered = sorted(values)
    position = q * (len(ordered) - 1)
    low = int(position)
    high = min(low + 1, len(ordered) - 1)
    weight = position - low
    return ordered[low] * (1 - weight) + ordered[high] * weight


def journey_stats(records, t_open, t_close):
    inside = [r for r in records if t_open <= r["t_end"] <= t_close and r["admitted"]]
    order_lat = [r["order_latency_s"] for r in inside if r.get("order_latency_s") is not None]
    journey_lat = [r["t_end"] - r["t_start"] for r in inside]
    span = t_close - t_open
    return {
        "orders_in_window": len(inside),
        "journeys_total": len(records),
        "orders_201_total": sum(1 for r in records if r.get("order_status") == 201),
        "errors_total": sum(1 for r in records if not r["admitted"]),
        "throughput_per_s": len(inside) / span if span > 0 else None,
        "order_latency_p50_s": percentile(order_lat, 0.5),
        "order_latency_p95_s": percentile(order_lat, 0.95),
        "journey_latency_p50_s": percentile(journey_lat, 0.5),
        "journey_latency_p95_s": percentile(journey_lat, 0.95),
    }


def drain_reached(history, threshold, quiet_s):
    """True when the trailing run of (t, cores, queue) points with an empty
    queue and cores below `threshold` spans at least `quiet_s` seconds."""
    start = None
    for t, cores, messages in history:
        if messages == 0 and cores is not None and cores < threshold:
            if start is None:
                start = t
        else:
            start = None
    return start is not None and history[-1][0] - start >= quiet_s


def queue_messages(api):
    value = api.get("messages") if isinstance(api, dict) else None
    return value if isinstance(value, int) else None


def restart_problems(before, after):
    problems = []
    for key, first in sorted(before.items()):
        last = after.get(key)
        if last is None:
            problems.append(f"{key}: gone")
            continue
        if last["restarts"] > first["restarts"]:
            problems.append(f"{key}: restarts {first['restarts']}->{last['restarts']}")
        if last["oom"] and not first["oom"]:
            problems.append(f"{key}: OOMKilled")
    for key, last in sorted(after.items()):
        if key not in before and (last["restarts"] or last["oom"]):
            problems.append(f"{key}: new pod with restarts")
    return problems


def swap_allowance(idle_ref, measure_s=MEASURE_S):
    """Swap pages a window may move: max(ratio x idle rate, floor), never above the cap."""
    allowed = SWAP_FLOOR_PAGES
    if idle_ref and idle_ref.get("seconds"):
        rate = idle_ref["swap_pages"] / idle_ref["seconds"]
        allowed = max(allowed, SWAP_RATIO * rate * measure_s)
    return min(allowed, SWAP_CAP_PAGES)


def window_reasons(window, reference_freq_khz):
    """Inscribed validity rules (D1, D2, D3, D4). An empty list is valid."""
    reasons = []
    host = window["host"]
    if host.get("n", 0) == 0:
        return ["host: no samples"]
    if not host["on_ac_throughout"]:
        reasons.append("charger: disconnected during the window")
    if host["no_turbo"] != [1]:
        reasons.append(f"no_turbo: {host['no_turbo']}")
    if host["epp"] != ["performance"]:
        reasons.append(f"epp: {host['epp']}")
    if host["pkg_temp_max_c"] is not None and host["pkg_temp_max_c"] > TEMP_MAX_C:
        reasons.append(f"temperature: {host['pkg_temp_max_c']} C")
    if reference_freq_khz and host["freq_mean_khz"] is not None:
        drift = abs(host["freq_mean_khz"] - reference_freq_khz) / reference_freq_khz
        if drift > FREQ_TOLERANCE:
            reasons.append(f"frequency: {drift:.1%} from the reference")
    swap_pages = host["pswpin_delta"] + host["pswpout_delta"]
    allowed = swap_allowance(window.get("idle_ref"))
    if swap_pages > allowed:
        reasons.append(f"swap: pswpin +{host['pswpin_delta']} pswpout +{host['pswpout_delta']} "
                       f"over {allowed:.0f} pages allowed")
    if host["mem_available_min_bytes"] < MEM_MIN_BYTES:
        reasons.append(f"mem_available: {host['mem_available_min_bytes']} bytes")
    for copy, cores in sorted((window.get("rabbit_idle_cores") or {}).items()):
        if cores is None or cores >= RABBIT_IDLE_CORES:
            reasons.append(f"rabbitmq_idle: copy {copy} at {cores} cores before opening")
    ratio = window.get("standby_ratio")
    if ratio is not None and ratio > STANDBY_MAX:
        reasons.append(f"standby: {ratio:.1%} of the active copy")
    if not window["drain"]["ok"]:
        reasons.append("drain: not reached within 120 s")
    for problem in window.get("restart_problems") or []:
        reasons.append(f"restart: {problem}")
    for pod in window.get("missing_pods") or []:
        reasons.append(f"restart: pod {pod} vanished")
    db = window.get("orders_db") or {}
    if not (db.get("active_ok") and db.get("standby_ok")):
        reasons.append(f"orders_db: {db}")
    if window["journeys"]["errors_total"]:
        reasons.append(f"errors: {window['journeys']['errors_total']} journeys not admitted")
    return reasons


# Cluster access ----------------------------------------------------------------


def _run(cmd, stdin=None, timeout=600):
    return subprocess.run(cmd, input=stdin, capture_output=True, text=True, check=True, timeout=timeout).stdout


def _kubectl_json(*args):
    return json.loads(_run(["kubectl", *args, "-o", "json"]))


def node_ids():
    return {node: _run(["docker", "inspect", "-f", "{{.Id}}", node]).strip() for node in NODES}


def node_ip(node=FRONT_NODE):
    return _run(["docker", "inspect", "-f", "{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}", node]).strip()


class Cluster:
    """Pod cgroups of both copies, resolved once per window from the API."""

    def __init__(self):
        self.ids = node_ids()
        self.paths = {}

    def refresh(self):
        paths = {}
        for ns in COPIES.values():
            rows = {}
            for pod in _kubectl_json("-n", ns, "get", "pods")["items"]:
                if pod["status"].get("phase") != "Running":
                    continue
                node = pod["spec"].get("nodeName")
                path = find_pod_cgroup(self.ids[node], pod["metadata"]["uid"])
                if path is None:
                    raise RuntimeError(f"no cgroup for {ns}/{pod['metadata']['name']}")
                rows[pod["metadata"]["name"]] = {"service": pod["metadata"]["labels"].get("name"), "path": path, "node": node, "ip": pod["status"].get("podIP")}
            paths[ns] = rows
        self.paths = paths

    def pods(self):
        out = {}
        for ns, rows in self.paths.items():
            out[ns] = {}
            for pod, info in rows.items():
                try:
                    stat = read_cpu_stat(info["path"])
                except OSError:
                    continue
                out[ns][pod] = {"service": info["service"], **stat}
        return out

    def snapshot(self):
        t = time.time()
        pods = self.pods()
        nodes = {node: read_cpu_stat(node_cgroup(node_id))["usage_usec"] for node, node_id in self.ids.items()}
        rapl = read_rapl()
        proc = parse_proc_stat(Path("/proc/stat").read_text())
        return {"t": t, "t_end_read": time.time(), "pods": pods, "nodes": nodes, "rapl": rapl, "proc": proc}

    def namespace_usage(self, ns):
        return sum(read_cpu_stat(info["path"])["usage_usec"] for info in self.paths[ns].values())

    def service_usage(self, ns, service):
        return sum(read_cpu_stat(info["path"])["usage_usec"] for info in self.paths[ns].values() if info["service"] == service)

    def pod_of(self, ns, service):
        for info in self.paths[ns].values():
            if info["service"] == service:
                return info
        raise RuntimeError(f"{service} missing in {ns}")


def delta(s0, s1):
    span = s1["t"] - s0["t"]
    return {
        "duration_s": span,
        "cpu": cpu_seconds(s0["pods"], s1["pods"]),
        "nodes_cpu_s": {n: (s1["nodes"][n] - s0["nodes"][n]) / 1_000_000 for n in s0["nodes"]},
        "host_cpu_s": (s1["proc"]["busy_ticks"] - s0["proc"]["busy_ticks"]) / os.sysconf("SC_CLK_TCK"),
        "rapl_j": rapl_joules(s0["rapl"], s1["rapl"]),
    }


def pod_status():
    out = {}
    for ns in WATCHED:
        for pod in _kubectl_json("-n", ns, "get", "pods")["items"]:
            statuses = pod["status"].get("containerStatuses") or []
            restarts = sum(s.get("restartCount", 0) for s in statuses)
            oom = any(
                ((s.get("lastState") or {}).get("terminated") or {}).get("reason") == "OOMKilled"
                or ((s.get("state") or {}).get("terminated") or {}).get("reason") == "OOMKilled"
                for s in statuses
            )
            out[f"{ns}/{pod['metadata']['name']}"] = {"restarts": restarts, "oom": oom}
    return out


def rabbit_api(cluster, ns, path):
    info = cluster.pod_of(ns, "rabbitmq")
    url = f"http://{info['ip']}:15672/api/{path}"
    raw = _run(["docker", "exec", info["node"], "curl", "-s", "-m", "5", "-u", "guest:guest", url], timeout=20)
    return json.loads(raw) if raw.strip() else {}


def orders_count(ns):
    raw = _run(["kubectl", "-n", ns, "exec", "deploy/orders-db", "--", "mongo", "data", "--quiet", "--eval", "db.customerOrder.count()"], timeout=60)
    return int(raw.strip().splitlines()[-1])


def prometheus(query, at=None):
    params = {"query": query}
    if at is not None:
        params["time"] = f"{at:.3f}"
    path = "/api/v1/namespaces/monitoring/services/prometheus-k8s:9090/proxy/api/v1/query?" + urllib.parse.urlencode(params)
    return json.loads(_run(["kubectl", "get", "--raw", path], timeout=60))


def kepler_increase(at, seconds=MEASURE_S):
    query = (
        "sum by (pod_namespace, pod_name, zone) "
        f'(increase(kepler_pod_cpu_joules_total{{pod_namespace=~"ss-a|ss-b"}}[{seconds}s]))'
    )
    try:
        payload = prometheus(query, at)
    except (subprocess.SubprocessError, ValueError) as exc:
        return {"error": repr(exc)[:200]}
    out = {}
    for sample in payload.get("data", {}).get("result", []):
        metric = sample["metric"]
        ns = metric.get("pod_namespace")
        service = _service(metric.get("pod_name") or "")
        zone = metric.get("zone")
        bucket = out.setdefault(ns, {}).setdefault(service, {})
        bucket[zone] = bucket.get(zone, 0.0) + float(sample["value"][1])
    return out


def _service(pod):
    parts = pod.split("-")
    return "-".join(parts[:-2]) if len(parts) > 2 else pod


# Load ---------------------------------------------------------------------------


def front(copy):
    return f"http://{node_ip()}:{NODEPORTS[copy]}"


def ensure_accounts(copy, n=ACCOUNTS):
    """Register carga-01..n in this copy, reusing carga_aislada.asegurar."""
    previous = carga_aislada.FRONT
    carga_aislada.FRONT = front(copy)
    try:
        for row in cuentas(n):
            carga_aislada.asegurar(row)
    finally:
        carga_aislada.FRONT = previous


def run_load(base, users, pause, ramp_s, measure_s, on_open=None, on_close=None, accounts=None):
    """Closed-loop users, one isolated account each, counters at exact borders."""
    accounts = accounts or cuentas(max(users, 1))
    stop = threading.Event()
    records = []
    lock = threading.Lock()
    started = time.time()

    def worker(index):
        stop.wait(STAGGER_S * index / max(users, 1))
        account = accounts[index]
        while not stop.is_set():
            t_start = time.time()
            try:
                steps = viaje_registrado(base, pause, account["username"], account["password"])
            except Exception as exc:  # a broken journey is an error, not a crash
                steps = [{"paso": "recorrido", "estado": None, "recorte": repr(exc)[:240], "latencia_s": None}]
            t_end = time.time()
            verdict = viaje_admitido(steps)
            order = next((s for s in steps if s["paso"] == "POST /orders"), {})
            row = {
                "t_start": t_start,
                "t_end": t_end,
                "admitted": verdict["admitido"],
                "order_status": order.get("estado"),
                "order_latency_s": order.get("latencia_s"),
            }
            if not verdict["admitido"]:
                row["failure"] = [{k: f.get(k) for k in ("paso", "estado", "recorte")} for f in verdict["fallos"]][:2]
            with lock:
                records.append(row)

    threads = [threading.Thread(target=worker, args=(i,), daemon=True) for i in range(users)]
    for thread in threads:
        thread.start()
    _wait_until(started + ramp_s)
    opened = on_open() if on_open else {"t": time.time()}
    _wait_until(opened["t"] + measure_s)
    closed = on_close() if on_close else {"t": time.time()}
    stop.set()
    for thread in threads:
        thread.join(timeout=60)
    with lock:
        return opened, closed, list(records)


def _wait_until(deadline):
    while True:
        left = deadline - time.time()
        if left <= 0:
            return
        time.sleep(min(left, 0.5))


# Window -------------------------------------------------------------------------


class Run:
    """One harness invocation: sampler, cluster handle, incremental JSON."""

    def __init__(self, out, samples, params):
        self.out = Path(out)
        self.params = params
        self.cluster = Cluster()
        self.cluster.refresh()
        self.data = self._load()
        self.data.setdefault("meta", {}).update({"params": params})
        self.data.setdefault("steps", {})
        self.sampler = HostSampler(samples, nodes=self.cluster.ids, extra=self._copy_cores)
        self._last_usage = None

    def _load(self):
        if self.out.is_file():
            return json.loads(self.out.read_text())
        return {}

    def save(self):
        tmp = self.out.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.data, indent=1, default=str) + "\n")
        tmp.replace(self.out)

    def _copy_cores(self):
        now = time.time()
        try:
            usage = {copy: self.cluster.namespace_usage(ns) for copy, ns in COPIES.items()}
        except (OSError, KeyError):
            return None
        last, self._last_usage = self._last_usage, (now, usage)
        if last is None:
            return None
        dt = now - last[0]
        return {copy: round((usage[copy] - last[1][copy]) / 1e6 / dt, 4) for copy in usage}

    def done(self, step_id):
        row = self.data["steps"].get(step_id)
        return row is not None and row.get("final")

    def record(self, step_id, row):
        self.data["steps"][step_id] = row
        self.save()


def rabbit_idle(cluster, seconds=RABBIT_IDLE_S):
    first = {copy: cluster.service_usage(ns, "rabbitmq") for copy, ns in COPIES.items()}
    t0 = time.time()
    time.sleep(seconds)
    dt = time.time() - t0
    return {copy: (cluster.service_usage(ns, "rabbitmq") - first[copy]) / 1e6 / dt for copy, ns in COPIES.items()}


def drain(cluster, copy, t_close):
    ns = COPIES[copy]
    history = []
    previous = (time.time(), cluster.namespace_usage(ns))
    while time.time() - t_close <= DRAIN_MAX_S:
        time.sleep(1.0)
        now = time.time()
        usage = cluster.namespace_usage(ns)
        cores = (usage - previous[1]) / 1e6 / (now - previous[0])
        previous = (now, usage)
        try:
            messages = queue_messages(rabbit_api(cluster, ns, "queues/%2F/shipping-task"))
        except (subprocess.SubprocessError, ValueError):
            messages = None
        history.append((round(now - t_close, 2), round(cores, 4), messages))
        if drain_reached(history, DRAIN_CORES, DRAIN_QUIET_S):
            return {"ok": True, "drain_s": history[-1][0], "history": history[-15:]}
    return {"ok": False, "drain_s": None, "history": history[-30:]}


def window(run, copy, users, pause, label, tracing=False, simultaneous=False):
    """One measured window: 30 s ramp, 180 s measured, then drain and audit."""
    cluster = run.cluster
    cluster.refresh()
    active = COPIES[copy]
    standby = COPIES["B" if copy == "A" else "A"]
    t_idle = time.time()
    time.sleep(SWAP_IDLE_S - RABBIT_IDLE_S)
    idle = rabbit_idle(cluster)
    idle_host = summarize_samples(run.sampler.window(t_idle, time.time()), t_idle, time.time())
    idle_ref = None
    if idle_host.get("n", 0) > 1:
        idle_ref = {"seconds": round(time.time() - t_idle, 2),
                    "swap_pages": idle_host["pswpin_delta"] + idle_host["pswpout_delta"],
                    "mem_available_min_bytes": idle_host["mem_available_min_bytes"]}
    before_status = pod_status()
    counts0 = {ns: orders_count(ns) for ns in COPIES.values()}
    loads = [(copy, front(copy))]
    if simultaneous:
        other = "B" if copy == "A" else "A"
        loads.append((other, front(other)))
    utc_open = {}

    def on_open():
        snap = cluster.snapshot()
        utc_open["utc"] = _utc(snap["t"])
        return snap

    side = {}
    if simultaneous:
        def other_load():
            side["result"] = run_load(loads[1][1], users, pause, RAMP_S, MEASURE_S)
        side_thread = threading.Thread(target=other_load, daemon=True)
        side_thread.start()
    opened, closed, records = run_load(loads[0][1], users, pause, RAMP_S, MEASURE_S, on_open, cluster.snapshot)
    t_close = closed["t"]
    if simultaneous:
        side_thread.join()
    _wait_until(t_close + KEPLER_DELAY_S + 5)
    kepler = kepler_increase(t_close + KEPLER_DELAY_S)
    drained = drain(cluster, copy, t_close)
    if simultaneous:
        drained_other = drain(cluster, loads[1][0], time.time())
    counts1 = {ns: orders_count(ns) for ns in COPIES.values()}
    after_status = pod_status()
    host = summarize_samples(run.sampler.window(opened["t"], t_close), opened["t"], t_close)
    counters = delta(opened, closed)
    stats = journey_stats(records, opened["t"], t_close)
    active_cpu = counters["cpu"][active]["_total"]["cpu_s"]
    standby_cpu = counters["cpu"][standby]["_total"]["cpu_s"]
    expected_standby = 0
    if simultaneous:
        other_records = side["result"][2]
        expected_standby = sum(1 for r in other_records if r.get("order_status") == 201)
    row = {
        "label": label,
        "copy": copy,
        "namespace": active,
        "users": users,
        "pause_after_login": pause,
        "tracing": tracing,
        "simultaneous": simultaneous,
        "utc_open": utc_open.get("utc"),
        "utc_close": _utc(t_close),
        "counters": counters,
        "journeys": stats,
        "failures": [r["failure"] for r in records if not r["admitted"]][:5],
        "kepler_j": kepler,
        "rabbit_idle_cores": idle,
        "idle_ref": idle_ref,
        "standby_ratio": None if simultaneous else (standby_cpu / active_cpu if active_cpu > 0 else None),
        "drain": drained,
        "orders_db": {
            "before": counts0,
            "after": counts1,
            "active_delta": counts1[active] - counts0[active],
            "standby_delta": counts1[standby] - counts0[standby],
            "generator_201": stats["orders_201_total"],
            "active_ok": counts1[active] - counts0[active] == stats["orders_201_total"],
            "standby_ok": counts1[standby] - counts0[standby] == expected_standby,
        },
        "restart_problems": restart_problems(before_status, after_status),
        "missing_pods": counters["cpu"]["_missing"],
        "host": host,
    }
    if simultaneous:
        row["other_journeys"] = journey_stats(side["result"][2], side["result"][0]["t"], side["result"][1]["t"])
        row["drain_other"] = drained_other
    row["reasons"] = window_reasons(row, run.data["meta"].get("freq_ref_khz"))
    row["valid"] = not row["reasons"]
    return row


def _utc(t):
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def measured_step(run, step_id, copy, users, pause, label, tracing=False, simultaneous=False, extra=None):
    if run.done(step_id):
        return run.data["steps"][step_id]
    attempts = (run.data["steps"].get(step_id) or {}).get("attempts", [])
    while len(attempts) < 2:
        print(f"[{_utc(time.time())}] {step_id}: copy {copy} users {users} pause {pause} ({label})", flush=True)
        row = window(run, copy, users, pause, label, tracing, simultaneous)
        row.update(extra or {})
        attempts.append(row)
        final = row["valid"] or len(attempts) == 2
        run.record(step_id, {"type": "window", "attempts": attempts, "final": final, "valid": row["valid"]})
        run.sampler.flush()
        print(f"   valid={row['valid']} orders={row['journeys']['orders_in_window']} "
              f"cpu_active={row['counters']['cpu'][row['namespace']]['_total']['cpu_s']:.1f}s "
              f"drain={row['drain']['drain_s']} reasons={row['reasons']}", flush=True)
        if row["valid"]:
            break
    return run.data["steps"][step_id]


def warm(run, step_id, users=10, seconds=120, pause=0):
    if run.done(step_id):
        return
    for copy in COPIES:
        print(f"[{_utc(time.time())}] warm-up copy {copy}: {users} users for {seconds} s", flush=True)
        _, _, records = run_load(front(copy), users, pause, 0, seconds)
        print(f"   journeys={len(records)} errors={sum(1 for r in records if not r['admitted'])}", flush=True)
    run.record(step_id, {"type": "warm", "final": True, "utc": _utc(time.time())})


def calibration(run, step_id, cores_list, seconds=60, settle_s=20):
    """Package power against total host CPU at rest and under a busy loop."""
    if run.done(step_id):
        return
    points = (run.data["steps"].get(step_id) or {}).get("points", [])
    done_cores = {p["synthetic_cores"] for p in points}
    for cores in cores_list:
        if cores in done_cores:
            continue
        print(f"[{_utc(time.time())}] calibration: {cores} synthetic cores", flush=True)
        if cores:
            _synthetic(cores)
        try:
            time.sleep(settle_s)
            s0 = run.cluster.snapshot()
            time.sleep(seconds)
            s1 = run.cluster.snapshot()
        finally:
            if cores:
                _synthetic(0)
        d = delta(s0, s1)
        host = summarize_samples(run.sampler.window(s0["t"], s1["t"]), s0["t"], s1["t"])
        points.append({
            "synthetic_cores": cores,
            "utc_open": _utc(s0["t"]),
            "duration_s": d["duration_s"],
            "host_cores": d["host_cpu_s"] / d["duration_s"],
            "kind_cores": sum(d["nodes_cpu_s"].values()) / d["duration_s"],
            "package_w": d["rapl_j"]["package"] / d["duration_s"],
            "dram_w": d["rapl_j"].get("dram", 0.0) / d["duration_s"],
            "host": host,
        })
        run.record(step_id, {"type": "calibration", "points": points, "final": False})
        print(f"   host_cores={points[-1]['host_cores']:.2f} package_w={points[-1]['package_w']:.2f}", flush=True)
        time.sleep(15)
    run.record(step_id, {"type": "calibration", "points": points, "final": True})


def _synthetic(cores):
    _run(["kubectl", "-n", "default", "delete", "pod", "campana2-carga", "--ignore-not-found", "--wait=true", "--grace-period=0", "--force"])
    if not cores:
        return
    loops = " ".join(["yes > /dev/null &"] * cores)
    pod = {
        "apiVersion": "v1",
        "kind": "Pod",
        "metadata": {"name": "campana2-carga", "namespace": "default"},
        "spec": {
            "nodeSelector": {"kubernetes.io/hostname": "tesis-worker2"},
            "restartPolicy": "Never",
            "terminationGracePeriodSeconds": 0,
            "containers": [{
                "name": "carga",
                "image": "busybox:latest",
                "imagePullPolicy": "IfNotPresent",
                "command": ["sh", "-c", f"{loops} wait"],
            }],
        },
    }
    _run(["kubectl", "apply", "-f", "-"], stdin=json.dumps(pod))
    _run(["kubectl", "-n", "default", "wait", "--for=condition=Ready", "pod/campana2-carga", "--timeout=120s"])


# Census -------------------------------------------------------------------------


def set_tracing(enabled):
    """Same switch as control_observacion.py: JAVA_OPTS flag and payment ZIPKIN.

    Off must match the overlays again, which `kubectl diff -k` confirms.
    """
    flag = "true" if enabled else "false"
    for ns in COPIES.values():
        for name in JAVA:
            opts = _run(["kubectl", "-n", ns, "get", f"deploy/{name}", "-o", "jsonpath={.spec.template.spec.containers[0].env[?(@.name=='JAVA_OPTS')].value}"]).strip()
            opts = opts.replace("-Dspring.zipkin.enabled=true", f"-Dspring.zipkin.enabled={flag}")
            opts = opts.replace("-Dspring.zipkin.enabled=false", f"-Dspring.zipkin.enabled={flag}")
            _run(["kubectl", "-n", ns, "set", "env", f"deploy/{name}", f"JAVA_OPTS={opts}"])
        if enabled:
            _run(["kubectl", "-n", ns, "set", "env", "deploy/payment", "ZIPKIN=http://zipkin.jaeger.svc.cluster.local:9411/api/v1/spans"])
        else:
            _run(["kubectl", "-n", ns, "set", "env", "deploy/payment", "ZIPKIN-"])
    wait_ready()
    if not enabled:
        for ns in COPIES.values():
            check = subprocess.run(["kubectl", "diff", "-k", str(MANIFESTS / ns)], capture_output=True, text=True)
            if check.returncode != 0:
                raise RuntimeError(f"{ns} differs from its overlay after tracing off:\n{check.stdout[-2000:]}")


def census(run, step_id, copy):
    """150 orders with tracing on; expects 450/150/150/150 (A) or 150 x 4 (B)."""
    if run.done(step_id):
        return
    if __package__ and "." in __package__:
        from ..dependencias.aristas import edges_from_jaeger
        from .admision import grafo_java
        from .medicion_r2 import _censo_ok, _leer_trazas
    else:
        from dependencias.aristas import edges_from_jaeger
        from entorno.admision import grafo_java
        from entorno.medicion_r2 import _censo_ok, _leer_trazas

    forward = subprocess.Popen(["kubectl", "-n", "jaeger", "port-forward", "svc/jaeger-query", "16686:80"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        time.sleep(3)
        start_us = int(time.time() * 1_000_000)
        base = front(copy)
        accounts = cuentas(5)
        lock = threading.Lock()
        verdicts = []
        remaining = [CENSUS_ORDERS]

        def worker(index):
            while True:
                with lock:
                    if remaining[0] == 0:
                        return
                    remaining[0] -= 1
                steps = viaje_registrado(base, 0, accounts[index]["username"], accounts[index]["password"])
                with lock:
                    verdicts.append(viaje_admitido(steps)["admitido"])

        threads = [threading.Thread(target=worker, args=(i,)) for i in range(5)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        time.sleep(5)
        traces, truncated = _leer_trazas(start_us)
        grafo = grafo_java(edges_from_jaeger(traces), [])
        calls = {row["target"]: row["calls"] for row in grafo["aristas"] if row["source"] == "orders"}
        admitted = sum(verdicts)
        ok = _censo_ok(admitted, calls, "original" if copy == "A" else "r2", CENSUS_ORDERS)
    finally:
        forward.terminate()
        forward.wait()
    row = {"type": "census", "copy": copy, "admitted": admitted, "calls_from_orders": calls, "truncated": truncated, "ok": ok, "utc": _utc(time.time()), "final": True}
    run.record(step_id, row)
    print(f"   census {copy}: admitted={admitted} calls={calls} ok={ok}", flush=True)


# Deployment ---------------------------------------------------------------------


def apply_overlays():
    for ns in COPIES.values():
        _run(["kubectl", "apply", "-k", str(MANIFESTS / ns)])
    wait_ready()


def wait_ready():
    for ns in COPIES.values():
        for name in _run(["kubectl", "-n", ns, "get", "deploy", "-o", "name"]).split():
            _run(["kubectl", "-n", ns, "rollout", "status", name, "--timeout=900s"], timeout=960)


def redis_writes(ns):
    _run(["kubectl", "-n", ns, "exec", "deploy/session-db", "--", "redis-cli", "config", "set", "stop-writes-on-bgsave-error", "no"])


def pin_kepler():
    current = _run(["kubectl", "-n", "kepler", "get", "ds", "kepler", "-o", "jsonpath={.spec.template.spec.containers[0].image} {.spec.template.spec.containers[0].imagePullPolicy}"]).split()
    if current == [KEPLER_IMAGE, "IfNotPresent"]:
        return False
    patch = [
        {"op": "replace", "path": "/spec/template/spec/containers/0/image", "value": KEPLER_IMAGE},
        {"op": "replace", "path": "/spec/template/spec/containers/0/imagePullPolicy", "value": "IfNotPresent"},
    ]
    _run(["kubectl", "-n", "kepler", "patch", "ds", "kepler", "--type=json", "-p", json.dumps(patch)])
    _run(["kubectl", "-n", "kepler", "rollout", "status", "ds/kepler", "--timeout=600s"], timeout=660)
    return True


def desplegar(state_file):
    state_file = Path(state_file)
    if not state_file.is_file():
        replicas = {
            item["metadata"]["name"]: item["spec"]["replicas"]
            for item in _kubectl_json("-n", "sock-shop", "get", "deploy")["items"]
        }
        state_file.parent.mkdir(parents=True, exist_ok=True)
        state_file.write_text(json.dumps({"sock_shop_replicas": replicas, "utc": _utc(time.time())}, indent=1) + "\n")
    _run(["kubectl", "-n", "sock-shop", "scale", "deploy", "--all", "--replicas=0"])
    pinned = pin_kepler()
    apply_overlays()
    for ns in COPIES.values():
        redis_writes(ns)
    print(json.dumps({"state": str(state_file), "kepler_patched": pinned}))


def retirar(state_file):
    saved = json.loads(Path(state_file).read_text())
    for ns in COPIES.values():
        _run(["kubectl", "delete", "namespace", ns, "--ignore-not-found", "--wait=true"], timeout=900)
    for name, count in saved["sock_shop_replicas"].items():
        _run(["kubectl", "-n", "sock-shop", "scale", f"deploy/{name}", f"--replicas={count}"])
    print("ss-a and ss-b removed; sock-shop restored")


def estado_host():
    """D3 host state with the exact sudoers signatures, then a readback."""
    _run(["powerprofilesctl", "set", "performance"])
    subprocess.run(["sudo", "-n", "/usr/bin/tee", NO_TURBO], input="1\n", text=True, check=True, stdout=subprocess.DEVNULL)
    subprocess.run(["sudo", "-n", "/usr/bin/chmod", "a+r", *RAPL_FILES], check=True)
    if __package__ and "." in __package__:
        from .lectores_host import read_host_state
    else:
        from entorno.lectores_host import read_host_state

    state = read_host_state(nodes=node_ids())
    state["profile"] = _run(["powerprofilesctl", "get"]).strip()
    print(json.dumps({k: v for k, v in state.items() if k != "rapl"}, indent=1))
    return state


# Plans --------------------------------------------------------------------------


def execute(plan, out, samples):
    run = Run(out, samples, plan)
    run.sampler.start()
    try:
        for ns in COPIES.values():
            redis_writes(ns)
        if "freq_ref_khz" in plan:
            run.data["meta"]["freq_ref_khz"] = plan["freq_ref_khz"]
        if not run.data["meta"].get("accounts"):
            for copy in COPIES:
                ensure_accounts(copy)
            run.data["meta"]["accounts"] = f"carga-01..{ACCOUNTS:02d} in each copy"
            run.save()
        run.data["meta"].setdefault("utc_start", _utc(time.time()))
        for index, step in enumerate(plan["steps"]):
            sid = step.get("id") or f"s{index}"
            kind = step["type"]
            if kind == "warm":
                warm(run, sid, step.get("users", 10), step.get("seconds", 120), step.get("pause", 0))
            elif kind == "window":
                measured_step(run, sid, step["copy"], step["users"], step.get("pause", 0), step.get("label", ""),
                              tracing=step.get("tracing", False), simultaneous=step.get("simultaneous", False))
            elif kind == "blocks":
                for row in plan_blocks(step["levels"], step["blocks"], step["seed"]):
                    measured_step(run, f"{sid}-{row['id']}", row["copy"], row["level"], step.get("pause", 0), "abba",
                                  extra={"block": row["block"], "level": row["level"], "order": row["order"], "position": row["position"], "seed": step["seed"]})
            elif kind == "calibration":
                calibration(run, sid, step.get("cores", [0, 1, 2, 4, 6]), step.get("seconds", 60))
            elif kind == "census":
                census(run, sid, step["copy"])
            elif kind == "tracing":
                if not run.done(sid):
                    set_tracing(step["enabled"])
                    run.cluster.refresh()
                    run.record(sid, {"type": "tracing", "enabled": step["enabled"], "final": True, "utc": _utc(time.time())})
            elif kind == "set_freq_ref":
                windows = [a for s in run.data["steps"].values() if s.get("type") == "window" for a in s["attempts"]]
                freqs = sorted(w["host"]["freq_mean_khz"] for w in windows if w["host"].get("freq_mean_khz") and not w["tracing"])
                if freqs:
                    run.data["meta"]["freq_ref_khz"] = freqs[len(freqs) // 2]
                    run.save()
            else:
                raise ValueError(kind)
        run.data["meta"]["utc_end"] = _utc(time.time())
        run.save()
    finally:
        run.sampler.stop()


PILOT = {
    "name": "piloto",
    "steps": [
        {"id": "tracing-on", "type": "tracing", "enabled": True},
        {"id": "warm-tracing", "type": "warm", "users": 10, "seconds": 120},
        {"id": "census-A", "type": "census", "copy": "A"},
        {"id": "census-B", "type": "census", "copy": "B"},
        {"id": "tracing-A-10", "type": "window", "copy": "A", "users": 10, "pause": 0, "label": "tracing", "tracing": True},
        {"id": "tracing-B-10", "type": "window", "copy": "B", "users": 10, "pause": 0, "label": "tracing", "tracing": True},
        {"id": "tracing-off", "type": "tracing", "enabled": False},
        {"id": "warm", "type": "warm", "users": 10, "seconds": 120},
        {"id": "pause1-A-20", "type": "window", "copy": "A", "users": 20, "pause": 1, "label": "pause"},
        {"id": "pause1-B-20", "type": "window", "copy": "B", "users": 20, "pause": 1, "label": "pause"},
        {"id": "pause0-B-20", "type": "window", "copy": "B", "users": 20, "pause": 0, "label": "pause"},
        {"id": "pause0-A-20", "type": "window", "copy": "A", "users": 20, "pause": 0, "label": "pause"},
        {"id": "level-A-10", "type": "window", "copy": "A", "users": 10, "pause": 0, "label": "level"},
        {"id": "level-B-10", "type": "window", "copy": "B", "users": 10, "pause": 0, "label": "level"},
        {"id": "level-B-40", "type": "window", "copy": "B", "users": 40, "pause": 0, "label": "level"},
        {"id": "level-A-40", "type": "window", "copy": "A", "users": 40, "pause": 0, "label": "level"},
        {"id": "freq-ref", "type": "set_freq_ref"},
        {"id": "simultaneous-40", "type": "window", "copy": "A", "users": 40, "pause": 0, "label": "memory", "simultaneous": True},
        {"id": "calibration", "type": "calibration", "cores": [0, 1, 2, 4, 6], "seconds": 60},
    ],
}
# The ABBA blocks of the pilot (variance) run from a parameter file once the
# saturation knee is known: {"steps": [{"type": "blocks", "levels": [...],
# "blocks": n, "seed": s, "pause": p}]} with the same --out.


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("exportar", "desplegar", "retirar", "estado-host", "censo", "piloto", "capturar", "reanudar"))
    parser.add_argument("--out")
    parser.add_argument("--samples")
    parser.add_argument("--params")
    parser.add_argument("--state", default=str(Path(os.environ.get("CAMPANA2_STATE", "/tmp")) / "campana2-sock-shop.json"))
    args = parser.parse_args(argv)
    if args.command == "exportar":
        exportar()
    elif args.command == "desplegar":
        desplegar(args.state)
    elif args.command == "retirar":
        retirar(args.state)
    elif args.command == "estado-host":
        estado_host()
    else:
        _inhibited(argv)
        if args.command == "censo":
            plan = {"name": "censo", "steps": [
                {"id": "tracing-on", "type": "tracing", "enabled": True},
                {"id": "census-A", "type": "census", "copy": "A"},
                {"id": "census-B", "type": "census", "copy": "B"},
                {"id": "tracing-off", "type": "tracing", "enabled": False},
            ]}
        elif args.command == "piloto" and not args.params:
            plan = PILOT
        else:
            plan = json.loads(Path(args.params).read_text())
        out = args.out or plan.get("out")
        samples = args.samples or plan.get("samples") or str(Path(out).with_suffix("")) + "Muestras.jsonl.gz"
        execute(plan, out, samples)


def _inhibited(argv):
    """Re-exec under systemd-inhibit so the laptop cannot sleep mid-run."""
    if os.environ.get("CAMPANA2_INHIBITED") == "1":
        return
    env = dict(os.environ, CAMPANA2_INHIBITED="1")
    cmd = ["systemd-inhibit", "--what=sleep:idle:handle-lid-switch", "--who=campana2", "--why=Campaign 2 measurement", "--mode=block",
           sys.executable, str(Path(__file__).resolve()), *(argv if argv is not None else sys.argv[1:])]
    raise SystemExit(subprocess.call(cmd, env=env))


if __name__ == "__main__":
    main()
