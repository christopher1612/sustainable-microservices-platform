import sys
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno import campana as c
from entorno import campana2 as c2
from entorno import cola_atascada as q


class Cola(unittest.TestCase):
    def test_cierre_estimado_con_los_tiempos_de_la_ventana(self):
        self.assertEqual(q.estimar_cierre(100.0, {"reposo_s": 30, "rampa_s": 30, "medida_s": 180}), 346.0)


class LanzadorD1(unittest.TestCase):
    def test_sustituye_solo_el_lector_de_rapl(self):
        from entorno import campana3_e0

        previo = c2.read_rapl
        try:
            with unittest.mock.patch.object(campana3_e0.c3, "main", lambda argv: argv):
                self.assertEqual(campana3_e0.main(["retirar", "--state", "x"]), ["retirar", "--state", "x"])
            self.assertIs(c2.read_rapl, c.leer_rapl)
        finally:
            c2.read_rapl = previo


if __name__ == "__main__":
    import unittest.mock  # noqa: F401
    unittest.main()


class PodQueDesaparece(unittest.TestCase):
    """La ventana sobrevive a que un pod se retire o se sustituya durante el drenaje (prueba de cola atascada)."""

    def setUp(self):
        import tempfile

        self.dir = tempfile.TemporaryDirectory()
        self.raiz = Path(self.dir.name)

    def tearDown(self):
        self.dir.cleanup()

    def _cgroup(self, nombre, usec):
        ruta = self.raiz / nombre / "cpu.stat"
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text(f"usage_usec {usec}\nnr_throttled 0\nthrottled_usec 0\n")
        return ruta

    def _cluster(self, pods):
        cluster = c.Cluster.__new__(c.Cluster)
        cluster.paths = {"ss-x": {n: {"service": s, "path": self._cgroup(n, u)} for n, (s, u) in pods.items()}}
        cluster.info = {}
        return cluster

    def test_tasa_igual_que_antes_sin_cambios_y_sin_negativos_con_un_pod_menos(self):
        self.assertAlmostEqual(c.tasa_pods({"a": 0, "b": 1_000_000}, {"a": 500_000, "b": 1_500_000}, 1.0), 1.0)
        self.assertAlmostEqual(c.tasa_pods({"a": 0, "b": 9_000_000}, {"a": 500_000}, 1.0), 0.5)
        self.assertEqual(c.tasa_pods({"a": 0}, {"a": 1}, 0), 0.0)

    def test_usos_omite_el_cgroup_ausente(self):
        cluster = self._cluster({"qm-1": ("queue-master", 100), "rabbit-1": ("rabbitmq", 200)})
        cluster.paths["ss-x"]["qm-1"]["path"].unlink()
        self.assertEqual(cluster.usos("ss-x"), {"rabbit-1": 200})
        self.assertEqual(cluster.faltan("ss-x"), ["qm-1"])
        self.assertEqual(cluster.namespace_usage("ss-x"), 200)
        self.assertEqual(cluster.service_usage("ss-x", "queue-master"), 0)

    def test_drenaje_con_pod_retirado_y_sustituido(self):
        cluster = self._cluster({"qm-1": ("queue-master", 1_000_000), "rabbit-1": ("rabbitmq", 0)})
        reloj = {"t": 1000.0, "n": 0}
        sustituto = self._cgroup("qm-2", 0)

        def dormir(_):
            reloj["t"] += 1.0
            reloj["n"] += 1
            # rabbitmq consume 0,02 núcleos; el segundo 2 se retira queue-master; el sustituto aparece al refrescar
            ruta = cluster.paths["ss-x"]["rabbit-1"]["path"]
            usec = int(ruta.read_text().split()[1]) + 20_000
            ruta.write_text(f"usage_usec {usec}\nnr_throttled 0\nthrottled_usec 0\n")
            if reloj["n"] == 2 and "qm-1" in cluster.paths["ss-x"]:
                cluster.paths["ss-x"]["qm-1"]["path"].unlink()

        def refrescar():
            filas = {n: i for n, i in cluster.paths["ss-x"].items() if Path(i["path"]).exists()}
            filas["qm-2"] = {"service": "queue-master", "path": sustituto}
            cluster.paths = {"ss-x": filas}

        cluster.refresh = refrescar
        with unittest.mock.patch.object(c.time, "sleep", dormir), unittest.mock.patch.object(c.time, "time", lambda: reloj["t"]), \
                unittest.mock.patch.object(c.c2, "rabbit_api", lambda *a: {}), unittest.mock.patch.object(c.c2, "queue_messages", lambda api: 0):
            r = c.drenar(cluster, "ss-x", 1000.0, 60)
        self.assertTrue(r["ok"])
        self.assertTrue(all(nucleos >= 0 for _, nucleos, _ in r["history"]))
        self.assertIn((2.0, "desaparece", "qm-1"), r["pods_cambiados"])
        self.assertIn((2.0, "aparece", "qm-2"), r["pods_cambiados"])

    def test_drenaje_sin_cambios_no_anade_campos(self):
        cluster = self._cluster({"rabbit-1": ("rabbitmq", 0)})
        cluster.refresh = lambda: self.fail("no debe refrescar")
        reloj = {"t": 0.0}

        def dormir(_):
            reloj["t"] += 1.0

        with unittest.mock.patch.object(c.time, "sleep", dormir), unittest.mock.patch.object(c.time, "time", lambda: reloj["t"]), \
                unittest.mock.patch.object(c.c2, "rabbit_api", lambda *a: {}), unittest.mock.patch.object(c.c2, "queue_messages", lambda api: 0):
            r = c.drenar(cluster, "ss-x", 0.0, 60)
        self.assertTrue(r["ok"])
        self.assertNotIn("pods_cambiados", r)
