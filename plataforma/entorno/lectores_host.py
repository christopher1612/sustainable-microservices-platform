"""Host-side counters for Campaign 2: cgroup v2 cpu.stat, RAPL and host state.

Everything is read from the host file system, without sudo and without
`docker exec`, so a counter can be taken at the exact border of a window.
The kind nodes are Docker containers; each pod cgroup sits under the node's
`docker-<id>.scope/kubelet.slice/kubelet-kubepods.slice`.
RAPL package already contains core and uncore; zones are never summed.
"""

import gzip
import json
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

RAPL_PACKAGE = "sys/class/powercap/intel-rapl:0"
QOS_SLICES = ("", "burstable", "besteffort")
AC_STATES = {"Charging", "Full", "Not charging"}


def parse_cpu_stat(text):
    fields = {}
    for line in text.splitlines():
        parts = line.split()
        if len(parts) == 2:
            fields[parts[0]] = int(parts[1])
    return {
        "usage_usec": fields["usage_usec"],
        "nr_throttled": fields.get("nr_throttled", 0),
        "throttled_usec": fields.get("throttled_usec", 0),
    }


def read_cpu_stat(path):
    return parse_cpu_stat(Path(path).read_text())


def node_cgroup(node_id, root="/"):
    """cpu.stat of a whole kind node (the Docker scope of its container)."""
    return Path(root) / f"sys/fs/cgroup/system.slice/docker-{node_id}.scope/cpu.stat"


def find_pod_cgroup(node_id, pod_uid, root="/"):
    """cpu.stat of a pod under any QoS class, or None if it is not there."""
    kubepods = Path(root) / f"sys/fs/cgroup/system.slice/docker-{node_id}.scope/kubelet.slice/kubelet-kubepods.slice"
    uid = pod_uid.replace("-", "_")
    for qos in QOS_SLICES:
        if qos:
            path = kubepods / f"kubelet-kubepods-{qos}.slice" / f"kubelet-kubepods-{qos}-pod{uid}.slice" / "cpu.stat"
        else:
            path = kubepods / f"kubelet-kubepods-pod{uid}.slice" / "cpu.stat"
        if path.is_file():
            return path
    return None


def read_rapl(root="/"):
    """energy_uj of package and its subzones, keyed by zone name, with ranges."""
    base = Path(root) / RAPL_PACKAGE
    row = {"package": int((base / "energy_uj").read_text()), "range": {}}
    row["range"]["package"] = int((base / "max_energy_range_uj").read_text())
    for sub in sorted(base.parent.glob("intel-rapl:0:*")):
        name = (sub / "name").read_text().strip()
        row[name] = int((sub / "energy_uj").read_text())
        row["range"][name] = int((sub / "max_energy_range_uj").read_text())
    return row


def rapl_joules(start, end):
    """Joules per zone between two readings; one counter wrap is undone."""
    out = {}
    for zone, value in end.items():
        if zone == "range" or zone not in start:
            continue
        delta = value - start[zone]
        if delta < 0:
            delta += end["range"][zone]
        out[zone] = delta / 1_000_000
    return out


def parse_meminfo(text):
    for line in text.splitlines():
        if line.startswith("MemAvailable:"):
            return {"mem_available_bytes": int(line.split()[1]) * 1024}
    raise ValueError("MemAvailable missing")


def parse_vmstat(text):
    out = {}
    for line in text.splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[0] in ("pswpin", "pswpout"):
            out[parts[0]] = int(parts[1])
    return out


def parse_proc_stat(text):
    for line in text.splitlines():
        if line.startswith("cpu "):
            values = [int(v) for v in line.split()[1:]]
            values += [0] * (8 - len(values))
            user, nice, system, idle, iowait, irq, softirq, steal = values[:8]
            busy = user + nice + system + irq + softirq + steal
            return {"busy_ticks": busy, "total_ticks": busy + idle + iowait}
    raise ValueError("cpu line missing")


def read_host_state(root="/", nodes=None):
    base = Path(root)
    cpus = sorted((base / "sys/devices/system/cpu").glob("cpu[0-9]*"))
    freqs = [_int(cpu / "cpufreq/scaling_cur_freq") for cpu in cpus]
    freqs = [f for f in freqs if f is not None]
    row = {
        "t": time.time(),
        "power": _power(base),
        "governor": sorted({_text(cpu / "cpufreq/scaling_governor") for cpu in cpus} - {None}),
        "epp": sorted({_text(cpu / "cpufreq/energy_performance_preference") for cpu in cpus} - {None}),
        "no_turbo": _int(base / "sys/devices/system/cpu/intel_pstate/no_turbo"),
        "freq_khz": {"mean": sum(freqs) / len(freqs), "min": min(freqs), "max": max(freqs)} if freqs else None,
        "pkg_temp_c": _pkg_temp(base),
    }
    row.update(parse_meminfo((base / "proc/meminfo").read_text()))
    row.update(parse_vmstat((base / "proc/vmstat").read_text()))
    row.update(parse_proc_stat((base / "proc/stat").read_text()))
    row["kind_usage_usec"] = sum(read_cpu_stat(node_cgroup(node, root))["usage_usec"] for node in (nodes or {}).values())
    try:
        row["rapl"] = read_rapl(root)
    except (OSError, ValueError):
        row["rapl"] = None
    return row


def host_rates(prev, cur, hz=100):
    dt = cur["t"] - prev["t"]
    if dt <= 0:
        return {}
    host = (cur["busy_ticks"] - prev["busy_ticks"]) / hz / dt
    kind = (cur["kind_usage_usec"] - prev["kind_usage_usec"]) / 1_000_000 / dt
    rates = {"host_cores": host, "kind_cores": kind, "outside_kind_cores": host - kind}
    if prev.get("rapl") and cur.get("rapl"):
        for zone, joules in rapl_joules(prev["rapl"], cur["rapl"]).items():
            rates[f"{zone}_w"] = joules / dt
    return rates


def summarize_samples(samples, t0, t1):
    window = [s for s in samples if t0 <= s["t"] <= t1]
    rows = [s for s in window if "error" not in s]
    if not rows:
        return {"n": 0, "errors": len(window)}
    states = sorted({state for s in rows for state in (s.get("power") or {}).values()})
    freqs = [s["freq_khz"] for s in rows if s.get("freq_khz")]
    outside = [s["outside_kind_cores"] for s in rows if "outside_kind_cores" in s]
    temps = [s["pkg_temp_c"] for s in rows if s.get("pkg_temp_c") is not None]
    return {
        "n": len(rows),
        "errors": len(window) - len(rows),
        "power_states": states,
        "on_ac_throughout": all(state in AC_STATES or state == "online" for state in states),
        "no_turbo": sorted({s.get("no_turbo") for s in rows}),
        "epp": sorted({e for s in rows for e in s.get("epp") or []}),
        "governor": sorted({g for s in rows for g in s.get("governor") or []}),
        "freq_mean_khz": sum(f["mean"] for f in freqs) / len(freqs) if freqs else None,
        "freq_min_khz": min(f["min"] for f in freqs) if freqs else None,
        "freq_max_khz": max(f["max"] for f in freqs) if freqs else None,
        "pkg_temp_max_c": max(temps) if temps else None,
        "mem_available_min_bytes": min(s["mem_available_bytes"] for s in rows),
        "pswpin_delta": rows[-1]["pswpin"] - rows[0]["pswpin"],
        "pswpout_delta": rows[-1]["pswpout"] - rows[0]["pswpout"],
        "outside_kind_cores_mean": sum(outside) / len(outside) if outside else None,
    }


class HostSampler:
    """1 Hz host-state sampler. Lines go to a .jsonl.gz, appended in members."""

    def __init__(self, out, root="/", nodes=None, interval=1.0, extra=None, flush_every=30):
        self.out = Path(out)
        self.root = root
        self.nodes = dict(nodes or {})
        self.interval = interval
        self.extra = extra
        self.flush_every = flush_every
        self.samples = []
        self._pending = []
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)

    def start(self):
        self._thread.start()

    def stop(self):
        self._stop.set()
        self._thread.join()
        self.flush()

    def window(self, t0, t1):
        with self._lock:
            return [s for s in self.samples if t0 <= s["t"] <= t1]

    def flush(self):
        with self._lock:
            pending, self._pending = self._pending, []
        if not pending:
            return
        self.out.parent.mkdir(parents=True, exist_ok=True)
        with gzip.open(self.out, "at") as handle:
            for row in pending:
                handle.write(json.dumps(row, separators=(",", ":")) + "\n")

    def _run(self):
        prev = None
        next_tick = time.monotonic()
        while not self._stop.is_set():
            try:
                cur = read_host_state(self.root, self.nodes)
                row = {k: v for k, v in cur.items() if k != "rapl"}
                row["utc"] = datetime.fromtimestamp(cur["t"], timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
                row["rapl_uj"] = {k: v for k, v in cur["rapl"].items() if k != "range"} if cur["rapl"] else None
                if prev is not None:
                    row.update(host_rates(prev, cur))
                if self.extra is not None:
                    row["extra"] = self.extra()
                prev = cur
            except Exception as exc:  # a failed read is recorded, not fatal
                row = {"t": time.time(), "error": repr(exc)[:200]}
            with self._lock:
                self.samples.append(row)
                self._pending.append(row)
                due = len(self._pending) >= self.flush_every
            if due:
                self.flush()
            next_tick += self.interval
            self._stop.wait(max(0.0, next_tick - time.monotonic()))


def _power(base):
    out = {}
    for supply in sorted((base / "sys/class/power_supply").glob("*")):
        kind = _text(supply / "type")
        if kind == "Battery":
            out[supply.name] = _text(supply / "status")
        elif kind == "Mains":
            out[supply.name] = "online" if _int(supply / "online") == 1 else "offline"
    return out


def _pkg_temp(base):
    for zone in sorted((base / "sys/class/thermal").glob("thermal_zone*")):
        if _text(zone / "type") == "x86_pkg_temp":
            value = _int(zone / "temp")
            return None if value is None else value / 1000
    return None


def _text(path):
    try:
        return Path(path).read_text().strip()
    except OSError:
        return None


def _int(path):
    value = _text(path)
    try:
        return None if value is None else int(value)
    except ValueError:
        return None
