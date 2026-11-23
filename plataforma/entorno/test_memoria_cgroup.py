import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno import memoria_cgroup as m

PSI = "some avg10=0.00 avg60=0.10 avg300=0.00 total={some}\nfull avg10=0.00 avg60=0.00 avg300=0.00 total={full}\n"
STAT = "anon 100\nfile 200\nkernel 5\npgfault {pgfault}\npgmajfault {maj}\nworkingset_refault_anon 0\nworkingset_refault_file 3\npswpin 0\npswpout {out}\n"


def cgroup_falso(d, current=1000, pgfault=10, maj=0, out=0, some=0, full=0, oom_kill=0, maxe=0):
    d.mkdir(parents=True, exist_ok=True)
    (d / "memory.current").write_text(f"{current}\n")
    (d / "memory.swap.current").write_text("0\n")
    (d / "memory.stat").write_text(STAT.format(pgfault=pgfault, maj=maj, out=out))
    (d / "memory.events").write_text(f"low 0\nhigh 0\nmax {maxe}\noom 0\noom_kill {oom_kill}\noom_group_kill 0\n")
    (d / "memory.pressure").write_text(PSI.format(some=some, full=full))


def host_falso(raiz, disponible_kb=6_000_000, pswpin=0, pswpout=0, full=0):
    base = Path(raiz)
    (base / "proc/pressure").mkdir(parents=True, exist_ok=True)
    (base / "proc/meminfo").write_text(f"MemTotal: 16000000 kB\nMemAvailable: {disponible_kb} kB\n")
    (base / "proc/vmstat").write_text(f"pswpin {pswpin}\npswpout {pswpout}\npgmajfault 7\npgscan_kswapd 0\npgscan_direct 0\n")
    (base / "proc/pressure/memory").write_text(PSI.format(some=full, full=full))


class Lectores(unittest.TestCase):
    def test_parse_pressure(self):
        p = m.parse_pressure(PSI.format(some=35, full=12))
        self.assertEqual(p["some"]["total"], 35)
        self.assertEqual(p["full"]["total"], 12)
        self.assertEqual(p["some"]["avg60"], 0.10)

    def test_parse_claves_filtra(self):
        self.assertEqual(m.parse_claves("a 1\nb 2\nc x\n", ("a", "c")), {"a": 1})

    def test_leer_cgroup_y_ausente(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "pod"
            cgroup_falso(d, current=4096, pgfault=12, some=5, full=2)
            fila = m.leer_cgroup(d)
            self.assertEqual(fila["current"], 4096)
            self.assertEqual(fila["stat"]["pgfault"], 12)
            self.assertNotIn("kernel", fila["stat"])
            self.assertEqual((fila["psi_some_us"], fila["psi_full_us"]), (5, 2))
            self.assertIsNone(m.leer_cgroup(Path(tmp) / "no"))


class Ventana(unittest.TestCase):
    def _lecturas(self, despues_pod=None, despues_host=None, duracion=180):
        with tempfile.TemporaryDirectory() as raiz:
            raiz = Path(raiz)
            pod_a, pod_b = raiz / "a", raiz / "b"
            nodo = raiz / "sys/fs/cgroup/system.slice/docker-n1.scope"
            cgroup_falso(pod_a)
            cgroup_falso(pod_b)
            cgroup_falso(nodo)
            host_falso(raiz)
            mem = m.MemoriaCluster({"orders-1": {"servicio": "orders", "ruta": pod_a}, "user-1": {"servicio": "user", "ruta": pod_b}},
                                   {"worker": "n1"}, root=str(raiz))
            antes = mem.leer()
            cgroup_falso(pod_a, **(despues_pod or {}))
            cgroup_falso(pod_b, current=2000, pgfault=30, maj=1)
            cgroup_falso(nodo)
            host_falso(raiz, **(despues_host or {}))
            despues = mem.leer()
            despues["t"] = antes["t"] + duracion
            return m.delta(antes, despues)

    def test_ventana_tranquila_es_valida_aunque_haya_intercambio_de_salida(self):
        d = self._lecturas(despues_host={"pswpout": 5000, "pswpin": 90})
        self.assertEqual(m.razones_memoria(d), [])
        self.assertEqual(d["host"]["pswpout"], 5000)
        self.assertEqual(m.descriptivos(d)["pswpout_host"], 5000)
        self.assertEqual(d["total"]["pgfault"], 20)
        self.assertEqual(d["por_servicio"]["user"]["current_fin"], 2000)

    def test_psi_full_del_anfitrion_y_de_un_pod(self):
        d = self._lecturas(despues_host={"full": 2_000_000}, despues_pod={"full": 1_900_000})
        razones = " ".join(m.razones_memoria(d))
        self.assertIn("PSI full del anfitrión", razones)
        self.assertIn("PSI full de orders-1", razones)

    def test_lectura_desde_el_intercambio(self):
        d = self._lecturas(despues_host={"pswpin": 300})
        self.assertIn("pswpin +300", " ".join(m.razones_memoria(d)))

    def test_poca_memoria_oom_y_fallos_mayores(self):
        d = self._lecturas(despues_host={"disponible_kb": 500_000}, despues_pod={"oom_kill": 1, "maj": 50})
        razones = " ".join(m.razones_memoria(d, umbral_majfault=10))
        self.assertIn("MemAvailable", razones)
        self.assertIn("oom_kill en orders-1", razones)
        self.assertIn("fallos mayores", razones)
        self.assertEqual(m.razones_memoria(d, mem_disponible_min=6 * 2**30, umbral_majfault=None), ["memoria: oom_kill en orders-1"])

    def test_pod_que_desaparece(self):
        with tempfile.TemporaryDirectory() as raiz:
            raiz = Path(raiz)
            cgroup_falso(raiz / "a")
            host_falso(raiz)
            mem = m.MemoriaCluster({"orders-1": {"servicio": "orders", "ruta": raiz / "a"}}, {}, root=str(raiz))
            antes = mem.leer()
            (raiz / "a" / "memory.current").unlink()
            d = m.delta(antes, mem.leer())
        self.assertEqual(d["faltan"], ["orders-1"])


if __name__ == "__main__":
    unittest.main()
