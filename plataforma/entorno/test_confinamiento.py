import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno import confinamiento as c

I7 = [(0, 6), (1, 7), (2, 8), (3, 9), (4, 10), (5, 11)]


def sysfs_falso(raiz, pares, ids=None, cpuset_nodo="1-4,7-10", cpuset_pod="1-4,7-10"):
    base = Path(raiz) / "sys/devices/system/cpu"
    for par in pares:
        for cpu in par:
            d = base / f"cpu{cpu}" / "topology"
            d.mkdir(parents=True, exist_ok=True)
            (d / "thread_siblings_list").write_text(",".join(map(str, par)) + "\n")
    for ident in (ids or {}).values():
        scope = Path(raiz) / f"sys/fs/cgroup/system.slice/docker-{ident}.scope"
        pod = scope / "kubelet.slice/kubelet-kubepods.slice/kubelet-kubepods-burstable.slice/kubelet-kubepods-burstable-podabc.slice"
        pod.mkdir(parents=True)
        (scope / "cpuset.cpus.effective").write_text(cpuset_nodo + "\n")
        (pod / "cpuset.cpus.effective").write_text(cpuset_pod + "\n")


class Listas(unittest.TestCase):
    def test_ida_y_vuelta(self):
        self.assertEqual(c.parse_lista("1-4,7-10"), [1, 2, 3, 4, 7, 8, 9, 10])
        self.assertEqual(c.formato_lista([10, 1, 2, 3, 4, 7, 8, 9]), "1-4,7-10")
        self.assertEqual(c.formato_lista([5, 11]), "5,11")
        self.assertEqual(c.parse_lista(""), [])
        self.assertEqual(c.parse_lista("0-11\n"), list(range(12)))


class Plan(unittest.TestCase):
    def test_lee_los_pares_de_sysfs(self):
        with tempfile.TemporaryDirectory() as raiz:
            sysfs_falso(raiz, I7)
            self.assertEqual(c.nucleos(raiz), I7)

    def test_plan_por_omision_del_i7(self):
        p = c.plan(I7)
        self.assertEqual(p["arnes"], [0, 6])
        self.assertEqual(p["generador"], [5, 11])
        self.assertEqual(p["nodos"], [1, 2, 3, 4, 7, 8, 9, 10])
        self.assertEqual(c.comprobar_plan(p), [])

    def test_plan_con_mas_nucleos_para_el_generador(self):
        p = c.plan(I7, generador=2)
        self.assertEqual(p["generador"], [4, 5, 10, 11])
        self.assertEqual(p["nodos"], [1, 2, 3, 7, 8, 9])

    def test_sin_nucleos_para_el_cluster_falla(self):
        with self.assertRaises(ValueError):
            c.plan(I7[:2])

    def test_detecta_pares_partidos_y_solapes(self):
        p = c.plan(I7)
        p["generador"] = [5]
        p["arnes"] = [0, 6, 1]
        errores = " ".join(c.comprobar_plan(p))
        self.assertIn("generador parte un par", errores)
        self.assertIn("arnes y nodos comparten", errores.replace("nodos y arnes", "arnes y nodos"))


class Aplicar(unittest.TestCase):
    def test_aplica_guarda_el_previo_y_revierte(self):
        llamadas = []

        def run(cmd):
            llamadas.append(cmd)
            return "\n" if cmd[1] == "inspect" else ""

        p = c.plan(I7)
        with tempfile.TemporaryDirectory() as tmp:
            estado = Path(tmp) / "e.json"
            previo = c.aplicar(p, estado, nodos=("n1", "n2"), run=run)
            self.assertEqual(previo, {"n1": "", "n2": ""})
            self.assertIn(["docker", "update", "--cpuset-cpus", "1-4,7-10", "n1"], llamadas)
            # Una segunda aplicación conserva el previo original, no el confinado.
            c.aplicar(p, estado, nodos=("n1", "n2"), run=lambda cmd: "1-4,7-10")
            self.assertEqual(json.loads(estado.read_text())["previo"], {"n1": "", "n2": ""})
            llamadas.clear()
            hecho = c.revertir(estado, run=run)
        self.assertEqual(hecho, {"n1": "0-11", "n2": "0-11"})
        self.assertIn(["docker", "update", "--cpuset-cpus", "0-11", "n2"], llamadas)

    def test_no_aplica_un_plan_invalido(self):
        p = c.plan(I7)
        p["generador"] = [5]
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(ValueError):
            c.aplicar(p, Path(tmp) / "e.json", run=lambda cmd: "")


class Verificar(unittest.TestCase):
    def test_reparto_cumplido(self):
        with tempfile.TemporaryDirectory() as raiz:
            ids = {"n1": "aaa", "n2": "bbb"}
            sysfs_falso(raiz, I7, ids)
            r = c.verificar(c.plan(I7), ids, root=raiz)
            self.assertTrue(r["ok"], r["fallos"])
            self.assertEqual(r["nodos"]["n1"]["pods"], 1)

    def test_nodo_sin_confinar_y_proceso_fuera(self):
        with tempfile.TemporaryDirectory() as raiz:
            ids = {"n1": "aaa"}
            sysfs_falso(raiz, I7, ids, cpuset_nodo="0-11", cpuset_pod="0-11")
            r = c.verificar(c.plan(I7), ids, pids_generador=[os.getpid()], root=raiz)
        texto = " ".join(r["fallos"])
        self.assertFalse(r["ok"])
        self.assertIn("cpuset 0-11", texto)
        self.assertIn("pods fuera", texto)
        if set(os.sched_getaffinity(0)) - {5, 11}:
            self.assertIn("generador", texto)


class Uso(unittest.TestCase):
    def test_uso_por_cpu_y_por_grupo(self):
        antes = c.parse_stat_por_cpu("cpu  1 2 3 4\ncpu0 0 0 0 100 0 0 0 0\ncpu5 0 0 0 100 0 0 0 0\n")
        despues = c.parse_stat_por_cpu("cpu0 50 0 0 150 0 0 0 0\ncpu5 100 0 0 100 0 0 0 0\n")
        uso = c.uso_por_cpu(antes, despues)
        self.assertEqual(uso, {0: 0.5, 5: 1.0})
        self.assertEqual(c.uso_por_grupo(uso, c.plan(I7)), {"nodos": 0.0, "generador": 1.0, "arnes": 0.5})


if __name__ == "__main__":
    unittest.main()
