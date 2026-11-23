import gzip
import json
import tempfile
import time
import unittest
from pathlib import Path

if __package__:
    from .lectores_host import (
        HostSampler,
        find_pod_cgroup,
        host_rates,
        node_cgroup,
        parse_cpu_stat,
        parse_meminfo,
        parse_proc_stat,
        parse_vmstat,
        rapl_joules,
        read_host_state,
        read_rapl,
        summarize_samples,
    )
else:
    from lectores_host import (
        HostSampler,
        find_pod_cgroup,
        host_rates,
        node_cgroup,
        parse_cpu_stat,
        parse_meminfo,
        parse_proc_stat,
        parse_vmstat,
        rapl_joules,
        read_host_state,
        read_rapl,
        summarize_samples,
    )

NODE = "abc123"
CPU_STAT = """usage_usec 354685795
user_usec 216911582
system_usec 137774213
nr_periods 10
nr_throttled 3
throttled_usec 4500
nr_bursts 0
burst_usec 0
"""


def _write(root, relative, text):
    path = Path(root) / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


def _fake_host(root, energy=1000, temp=55000, no_turbo="1", status="Charging", busy=(100, 300)):
    _write(root, "sys/class/powercap/intel-rapl:0/energy_uj", f"{energy}\n")
    _write(root, "sys/class/powercap/intel-rapl:0/max_energy_range_uj", "262143328850\n")
    for zone, name in ((0, "core"), (1, "uncore"), (2, "dram")):
        _write(root, f"sys/class/powercap/intel-rapl:0:{zone}/energy_uj", f"{energy // 2}\n")
        _write(root, f"sys/class/powercap/intel-rapl:0:{zone}/max_energy_range_uj", "65532610987\n")
        _write(root, f"sys/class/powercap/intel-rapl:0:{zone}/name", f"{name}\n")
    _write(root, "sys/class/power_supply/BAT0/type", "Battery\n")
    _write(root, "sys/class/power_supply/BAT0/status", f"{status}\n")
    _write(root, "sys/devices/system/cpu/intel_pstate/no_turbo", f"{no_turbo}\n")
    for cpu, freq in ((0, 2600000), (1, 2400000)):
        _write(root, f"sys/devices/system/cpu/cpu{cpu}/cpufreq/scaling_cur_freq", f"{freq}\n")
        _write(root, f"sys/devices/system/cpu/cpu{cpu}/cpufreq/scaling_governor", "performance\n")
        _write(root, f"sys/devices/system/cpu/cpu{cpu}/cpufreq/energy_performance_preference", "performance\n")
    _write(root, "sys/class/thermal/thermal_zone0/type", "acpitz\n")
    _write(root, "sys/class/thermal/thermal_zone0/temp", "27000\n")
    _write(root, "sys/class/thermal/thermal_zone5/type", "x86_pkg_temp\n")
    _write(root, "sys/class/thermal/thermal_zone5/temp", f"{temp}\n")
    _write(root, "proc/meminfo", "MemTotal:       16208956 kB\nMemAvailable:    4818956 kB\n")
    _write(root, "proc/vmstat", "nr_free_pages 1\npswpin 171332\npswpout 493920\n")
    user, idle = busy
    _write(root, "proc/stat", f"cpu  {user} 0 0 {idle} 0 0 0 0 0 0\ncpu0 1 0 0 1 0 0 0 0 0 0\n")
    _write(root, f"sys/fs/cgroup/system.slice/docker-{NODE}.scope/cpu.stat", CPU_STAT)


class CgroupTests(unittest.TestCase):
    def test_parse_cpu_stat_keeps_usage_and_throttling(self):
        row = parse_cpu_stat(CPU_STAT)
        self.assertEqual(row, {"usage_usec": 354685795, "nr_throttled": 3, "throttled_usec": 4500})

    def test_parse_cpu_stat_without_throttling_fields_is_zero_throttle(self):
        row = parse_cpu_stat("usage_usec 10\nuser_usec 5\nsystem_usec 5\n")
        self.assertEqual(row, {"usage_usec": 10, "nr_throttled": 0, "throttled_usec": 0})

    def test_find_pod_cgroup_for_every_qos_class(self):
        with tempfile.TemporaryDirectory() as root:
            kubepods = f"sys/fs/cgroup/system.slice/docker-{NODE}.scope/kubelet.slice/kubelet-kubepods.slice"
            burst = _write(root, f"{kubepods}/kubelet-kubepods-burstable.slice/kubelet-kubepods-burstable-poda_b_c.slice/cpu.stat", CPU_STAT)
            best = _write(root, f"{kubepods}/kubelet-kubepods-besteffort.slice/kubelet-kubepods-besteffort-podd_e.slice/cpu.stat", CPU_STAT)
            guaranteed = _write(root, f"{kubepods}/kubelet-kubepods-podf_g.slice/cpu.stat", CPU_STAT)
            self.assertEqual(find_pod_cgroup(NODE, "a-b-c", root), burst)
            self.assertEqual(find_pod_cgroup(NODE, "d-e", root), best)
            self.assertEqual(find_pod_cgroup(NODE, "f-g", root), guaranteed)
            self.assertIsNone(find_pod_cgroup(NODE, "zz", root))

    def test_node_cgroup_is_the_docker_scope(self):
        with tempfile.TemporaryDirectory() as root:
            _fake_host(root)
            self.assertEqual(parse_cpu_stat(node_cgroup(NODE, root).read_text())["usage_usec"], 354685795)


class RaplTests(unittest.TestCase):
    def test_read_rapl_zones_and_ranges(self):
        with tempfile.TemporaryDirectory() as root:
            _fake_host(root, energy=5000)
            row = read_rapl(root)
            self.assertEqual(row["package"], 5000)
            self.assertEqual(row["core"], 2500)
            self.assertEqual(row["uncore"], 2500)
            self.assertEqual(row["dram"], 2500)
            self.assertEqual(row["range"]["package"], 262143328850)

    def test_rapl_joules_plain_delta(self):
        start = {"package": 1_000_000, "dram": 10, "range": {"package": 10**9, "dram": 10**9}}
        end = {"package": 4_000_000, "dram": 2_000_010, "range": start["range"]}
        self.assertEqual(rapl_joules(start, end), {"package": 3.0, "dram": 2.0})

    def test_rapl_joules_handles_one_wraparound(self):
        start = {"package": 999_000_000, "range": {"package": 1_000_000_000}}
        end = {"package": 1_000_000, "range": start["range"]}
        self.assertEqual(rapl_joules(start, end), {"package": 2.0})


class HostStateTests(unittest.TestCase):
    def test_parsers(self):
        self.assertEqual(parse_meminfo("MemTotal: 10 kB\nMemAvailable:  4 kB\n"), {"mem_available_bytes": 4096})
        self.assertEqual(parse_vmstat("pswpin 7\npswpout 9\nx 1\n"), {"pswpin": 7, "pswpout": 9})
        # busy = user + nice + system + irq + softirq + steal; idle and iowait are not busy.
        self.assertEqual(parse_proc_stat("cpu  10 1 2 50 3 4 5 6 0 0\n"), {"busy_ticks": 28, "total_ticks": 81})

    def test_read_host_state_snapshot(self):
        with tempfile.TemporaryDirectory() as root:
            _fake_host(root, temp=61000)
            row = read_host_state(root, nodes={"tesis-worker": NODE})
            self.assertEqual(row["power"], {"BAT0": "Charging"})
            self.assertEqual(row["governor"], ["performance"])
            self.assertEqual(row["epp"], ["performance"])
            self.assertEqual(row["no_turbo"], 1)
            self.assertEqual(row["freq_khz"], {"mean": 2500000.0, "min": 2400000, "max": 2600000})
            self.assertEqual(row["pkg_temp_c"], 61.0)
            self.assertEqual(row["mem_available_bytes"], 4818956 * 1024)
            self.assertEqual(row["pswpin"], 171332)
            self.assertEqual(row["pswpout"], 493920)
            self.assertEqual(row["kind_usage_usec"], 354685795)
            self.assertEqual(row["busy_ticks"], 100)

    def test_host_rates_split_kind_from_the_rest(self):
        # 2 s apart; host busy 400 ticks at 100 Hz = 2 cores; kind used 3 s = 1.5 cores.
        prev = {"t": 10.0, "busy_ticks": 1000, "kind_usage_usec": 5_000_000, "rapl": {"package": 0, "range": {"package": 10**12}}}
        cur = {"t": 12.0, "busy_ticks": 1400, "kind_usage_usec": 8_000_000, "rapl": {"package": 30_000_000, "range": {"package": 10**12}}}
        rates = host_rates(prev, cur, hz=100)
        self.assertAlmostEqual(rates["host_cores"], 2.0)
        self.assertAlmostEqual(rates["kind_cores"], 1.5)
        self.assertAlmostEqual(rates["outside_kind_cores"], 0.5)
        self.assertAlmostEqual(rates["package_w"], 15.0)

    def test_summarize_samples_audits_the_window(self):
        samples = [
            {"t": 1.0, "power": {"BAT0": "Charging"}, "no_turbo": 1, "epp": ["performance"], "governor": ["performance"],
             "freq_khz": {"mean": 2600000.0, "min": 2500000, "max": 2600000}, "pkg_temp_c": 60.0,
             "mem_available_bytes": 3 * 2**30, "pswpin": 5, "pswpout": 9, "outside_kind_cores": 0.2},
            {"t": 2.0, "power": {"BAT0": "Discharging"}, "no_turbo": 1, "epp": ["performance"], "governor": ["performance"],
             "freq_khz": {"mean": 2400000.0, "min": 2300000, "max": 2600000}, "pkg_temp_c": 70.0,
             "mem_available_bytes": 2 * 2**30, "pswpin": 6, "pswpout": 9, "outside_kind_cores": 0.4},
            {"t": 9.0, "power": {"BAT0": "Charging"}, "no_turbo": 0, "epp": ["balance_power"], "governor": ["powersave"],
             "freq_khz": {"mean": 1.0, "min": 1, "max": 1}, "pkg_temp_c": 99.0,
             "mem_available_bytes": 1, "pswpin": 99, "pswpout": 99, "outside_kind_cores": 9.0},
        ]
        row = summarize_samples(samples, 0.5, 2.5)
        self.assertEqual(row["n"], 2)
        self.assertEqual(row["power_states"], ["Charging", "Discharging"])
        self.assertFalse(row["on_ac_throughout"])
        self.assertEqual(row["no_turbo"], [1])
        self.assertEqual(row["epp"], ["performance"])
        self.assertAlmostEqual(row["freq_mean_khz"], 2500000.0)
        self.assertEqual(row["freq_min_khz"], 2300000)
        self.assertEqual(row["freq_max_khz"], 2600000)
        self.assertEqual(row["pkg_temp_max_c"], 70.0)
        self.assertEqual(row["mem_available_min_bytes"], 2 * 2**30)
        self.assertEqual(row["pswpin_delta"], 1)
        self.assertEqual(row["pswpout_delta"], 0)
        self.assertAlmostEqual(row["outside_kind_cores_mean"], 0.3)


class SamplerTests(unittest.TestCase):
    def test_sampler_writes_gzip_lines_with_rates(self):
        with tempfile.TemporaryDirectory() as root:
            _fake_host(root)
            out = Path(root) / "samples.jsonl.gz"
            sampler = HostSampler(out, root=root, nodes={"tesis-worker": NODE}, interval=0.05, extra=lambda: {"copy": 1})
            sampler.start()
            deadline = time.time() + 5
            while len(sampler.samples) < 3 and time.time() < deadline:
                time.sleep(0.02)
            sampler.stop()
            with gzip.open(out, "rt") as handle:
                rows = [json.loads(line) for line in handle]
            self.assertGreaterEqual(len(rows), 3)
            self.assertIn("utc", rows[0])
            self.assertEqual(rows[0]["extra"], {"copy": 1})
            self.assertIn("host_cores", rows[1])
            self.assertEqual(len(rows), len(sampler.samples))


if __name__ == "__main__":
    unittest.main()
