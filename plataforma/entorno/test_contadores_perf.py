import ctypes
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno import contadores_perf as cp


def _paranoid():
    try:
        return int(Path("/proc/sys/kernel/perf_event_paranoid").read_text())
    except (OSError, ValueError):
        return 99


def _cgroup_propio():
    for linea in Path("/proc/self/cgroup").read_text().splitlines():
        if linea.startswith("0::"):
            return Path("/sys/fs/cgroup") / linea[3:].lstrip("/")
    return None


class Estructura(unittest.TestCase):
    def test_tamano_y_campos(self):
        self.assertEqual(ctypes.sizeof(cp.PerfEventAttr), cp.PERF_ATTR_SIZE_VER1)
        attr = cp.atributo("instructions")
        self.assertEqual((attr.type, attr.config, attr.size), (0, 1, 72))
        self.assertEqual(attr.read_format, 1 | 2 | 8)
        self.assertEqual(cp.atributo("ref_cycles").config, 9)


class Lectura(unittest.TestCase):
    def test_parse_grupo(self):
        buf = struct.pack("5Q", 2, 1000, 1000, 7, 9)
        self.assertEqual(cp.parse_grupo(buf, 2), (1000, 1000, [7, 9]))
        with self.assertRaises(ValueError):
            cp.parse_grupo(buf, 3)

    def test_escalado_por_multiplexado(self):
        self.assertEqual(cp.escalar(100, 1000, 1000), 100)
        self.assertEqual(cp.escalar(100, 1000, 500), 200)
        self.assertEqual(cp.escalar(100, 1000, 0), 0)


class Diferencias(unittest.TestCase):
    def _lectura(self, t, pods):
        return {"t": t, "pods": {n: {"servicio": s, "cycles": c, "instructions": i, "razon_programado_min": r}
                                 for n, (s, c, i, r) in pods.items()}}

    def test_delta_por_servicio_total_y_cpi(self):
        a = self._lectura(0, {"o-1": ("orders", 100, 50, 1.0), "u-1": ("user", 10, 10, 1.0), "u-2": ("user", 0, 0, 1.0)})
        b = self._lectura(10, {"o-1": ("orders", 400, 200, 1.0), "u-1": ("user", 30, 20, 0.9), "x": ("x", 5, 5, 1.0)})
        d = cp.delta(a, b)
        self.assertEqual(d["por_servicio"]["orders"]["instructions"], 150)
        self.assertEqual(d["por_servicio"]["orders"]["cpi"], 2.0)
        self.assertEqual(d["total"], {"cycles": 320, "instructions": 160, "cpi": 2.0})
        self.assertEqual(d["faltan"], ["u-2"])
        self.assertEqual(d["razon_programado_min"], 0.9)
        self.assertEqual(d["duracion_s"], 10)
        pp = cp.por_pedido(d, 10)
        self.assertEqual(pp["_total"], {"cycles": 32.0, "instructions": 16.0})
        self.assertIsNone(cp.por_pedido(d, 0))


class Falso:
    def __init__(self, ruta, cpus, eventos):
        self.ruta, self.cerrado = str(ruta), False

    def abrir(self):
        return self

    def leer(self):
        return {"cycles": 1, "instructions": 1, "razon_programado_min": 1.0}

    def cerrar(self):
        self.cerrado = True


class Pods(unittest.TestCase):
    def test_reabre_un_pod_que_cambia_de_cgroup_y_cierra_el_que_se_va(self):
        original = cp.ContadoresCgroup
        cp.ContadoresCgroup = Falso
        try:
            cont = cp.ContadoresPods({"a": {"servicio": "orders", "ruta": "/x/a"}, "b": {"servicio": "user", "ruta": "/x/b"}})
            viejo_a, viejo_b = cont.abiertos["a"], cont.abiertos["b"]
            cont.actualizar({"a": {"servicio": "orders", "ruta": "/x/a2"}})
            self.assertTrue(viejo_a.cerrado and viejo_b.cerrado)
            self.assertEqual(cont.abiertos["a"].ruta, "/x/a2")
            self.assertEqual(set(cont.leer()["pods"]), {"a"})
            cont.cerrar()
        finally:
            cp.ContadoresCgroup = original


@unittest.skipUnless(_paranoid() <= 0 and _cgroup_propio() is not None, "hace falta perf_event_paranoid <= 0")
class EnElAnfitrion(unittest.TestCase):
    def test_cuenta_instrucciones_del_cgroup_propio(self):
        try:
            cont = cp.ContadoresCgroup(_cgroup_propio()).abrir()
        except OSError as exc:
            self.skipTest(f"perf_event_open no disponible: {exc}")
        try:
            a = cont.leer()
            sum(i * i for i in range(200_000))
            b = cont.leer()
        finally:
            cont.cerrar()
        self.assertGreater(b["instructions"] - a["instructions"], 1_000_000)
        self.assertGreater(b["cycles"] - a["cycles"], 0)


if __name__ == "__main__":
    unittest.main()
