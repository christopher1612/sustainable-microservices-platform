"""Ahorro estático de R1 en reposo en ``comparar`` (04 §4.6, enmienda E19): se informa y no decide."""

import tempfile
import unittest
from pathlib import Path

if __package__ and "." in __package__:
    from ..modelo.comparacion import comparacion_desde_json
    from ..modelo.tipos import a_json
else:
    from modelo.comparacion import comparacion_desde_json
    from modelo.tipos import a_json

from .apoyo_pruebas import lado, pedidos, registro_plan
from .comparar import comparar
from .registro import Registro

R1_ID = "R1|orders->user"
# Núcleos y MiB en la ventana de silencio (60 s): después de R1, user ya no está desplegado.
REPOSO = {"front": (0.002, 100), "orders": (0.004, 300), "user": (0.003, 200), "payment": (0.001, 50)}


def _lado(posterior, servicios, muestras=True):
    s = lado(posterior=posterior)
    pedidos(s, user=0 if posterior else 3)
    for servicio in servicios:
        nucleos, mib = REPOSO[servicio]
        s.metrica("silencio", servicio, int(round(nucleos * 60 * 1e6)))
        if muestras:
            s.metricas[-1]["memoria"]["current_muestras"] = [mib * 2**20, mib * 2**20]
    return s


def _comparar(a, b, **opciones):
    c = comparar(a.leida(), b.leida(), commit=None, tratadas=[R1_ID], **opciones)
    comparacion_desde_json(a_json(c))
    return c


def _metrica(c, id_):
    return next((m for m in c.efecto.metricas if m.id == id_), None)


class ReposoR1ParejaTests(unittest.TestCase):
    def test_cpu_y_memoria_en_reposo_del_espacio_de_nombres(self):
        c = _comparar(_lado(False, REPOSO), _lado(True, ["front", "orders", "payment"]))
        cpu, mem = _metrica(c, "cpu_reposo_namespace"), _metrica(c, "memoria_reposo_namespace")
        self.assertAlmostEqual(cpu.antes, 0.010, places=9)
        self.assertAlmostEqual(cpu.despues, 0.007, places=9)
        self.assertAlmostEqual(cpu.relativo, -0.3, places=6)
        self.assertEqual(mem.antes, 650 * 2**20)
        self.assertEqual(mem.despues, 450 * 2**20)
        self.assertEqual((cpu.nivel, cpu.rol, cpu.sentido, mem.unidad), ("reposo", "efecto", "descriptivo", "B"))
        self.assertTrue(any(m.startswith("R1 (04 §4.6, E19)") for m in c.efecto.motivos))
        # No decide: la métrica principal sigue siendo la de carga y no hay balance de reposo.
        self.assertEqual(c.efecto.metrica_principal, "cpu_namespace")
        self.assertTrue(all(b.nivel != "reposo" for b in c.efecto.balance))

    def test_memoria_sin_muestras_no_es_cero(self):
        c = _comparar(_lado(False, REPOSO), _lado(True, ["front", "orders", "payment"], muestras=False))
        self.assertIsNotNone(_metrica(c, "cpu_reposo_namespace"))
        self.assertIsNone(_metrica(c, "memoria_reposo_namespace"))
        self.assertIn("memoria_reposo_namespace: no calculable en algún lado (memory.current sin muestras)", c.efecto.motivos)

    def test_sin_ventanas_de_reposo(self):
        a, b = lado(), lado(posterior=True)
        pedidos(a, user=3)
        pedidos(b, user=0)
        c = _comparar(a, b)
        self.assertIsNone(_metrica(c, "cpu_reposo_namespace"))
        self.assertTrue(any(m.startswith("R1: sin ventanas de reposo") for m in c.efecto.motivos))

    def test_otras_reglas_no_lo_informan(self):
        a, b = _lado(False, REPOSO), _lado(True, REPOSO)
        c = comparar(a.leida(), b.leida(), commit=None, tratadas=["R2|POST /orders|orders->user"])
        self.assertIsNone(_metrica(c, "cpu_reposo_namespace"))


class ControlesEnReposoTests(unittest.TestCase):
    """Las ventanas sin carga del ahorro estático de R1 entran en G4 y en el control del anfitrión."""

    @staticmethod
    def _manifiestos(s, silencio):
        s.manifiestos([{"nombre": "orders", "servicio": "orders", "replicas_declaradas": 1, "replicas_por_ventana": {"meseta": [1, 1], "silencio": silencio}, "limites": {}, "volumenes_persistentes": False}])

    def test_replicas_variables_en_la_ventana_de_reposo_bloquean_r1(self):
        a, b = _lado(False, REPOSO), _lado(True, ["front", "orders", "payment"])
        self._manifiestos(a, [1, 2])
        self._manifiestos(b, [1, 1])
        c = _comparar(a, b, declaraciones={"asignacion_fija": "x"})
        replicas = next(x for x in c.controles if x.aspecto == "replicas")
        self.assertEqual(replicas.estado, "activa")
        self.assertIn("orders", replicas.evidencia[-1])
        # R2 no usa las ventanas de reposo: el mismo cambio no entra en su G4.
        r2 = comparar(a.leida(), b.leida(), commit=None, tratadas=["R2|POST /orders|orders->user"], declaraciones={"asignacion_fija": "x"})
        self.assertEqual(next(x for x in r2.controles if x.aspecto == "replicas").estado, "inactiva")

    def test_el_registro_incluye_los_niveles_sin_carga_en_los_controles(self):
        import json

        plan = {"nombre": "r1", "brazos": ["A", "B"], "niveles": [{"nombre": "reposo", "sin_carga": True}, {"nombre": "L10", "tasa": 10}], "pasos": [{"tipo": "bloques", "bloques": 6, "niveles": ["reposo", "L10"]}]}
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = registro_plan(Path(carpeta) / "r.json", plan, "A", "B")
            datos = json.loads(Path(ruta).read_text(encoding="utf-8"))
            for paso in datos["steps"].values():
                fila = paso["attempts"][-1]
                if fila.get("idle_level") and fila["arm"] == "B":
                    fila["host"]["no_turbo"] = [0]
                    fila["missing_pods"] = ["ss-x/orders"]
            Path(ruta).write_text(json.dumps(datos), encoding="utf-8")
            reg = Registro(ruta, "A", "B")
            a, b = _lado(False, REPOSO), _lado(True, ["front", "orders", "payment"])
            for s in (a, b):
                s.documento["unidad_funcional"]["operacion"]["servicio_entrada"] = "front-end"
            c = _comparar(a, b, registro=reg)
        estados = {(x.id, x.aspecto): x.estado for x in c.controles}
        self.assertEqual(estados[("anfitrion", "turbo")], "activa")
        self.assertEqual(estados[("G4", "replicas")], "activa")


class ReposoR1RegistroTests(unittest.TestCase):
    def test_niveles_sin_carga_del_registro(self):
        plan = {"nombre": "r1", "brazos": ["A", "B"], "niveles": [{"nombre": "reposo", "sin_carga": True}, {"nombre": "L10", "tasa": 10}], "pasos": [{"tipo": "bloques", "bloques": 6, "niveles": ["reposo", "L10"]}]}
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = registro_plan(Path(carpeta) / "r.json", plan, "A", "B", reposo_despues={"envios": 0.0001})
            reg = Registro(ruta, "A", "B")
            a, b = _lado(False, REPOSO), _lado(True, ["front", "orders", "payment"])
            for s in (a, b):
                # La unidad funcional del registro del arnés es la de Sock Shop (POST /orders en front-end).
                s.documento["unidad_funcional"]["operacion"]["servicio_entrada"] = "front-end"
            c = _comparar(a, b, registro=reg)
        cpu = _metrica(c, "cpu_reposo_namespace")
        self.assertIsNotNone(cpu)
        self.assertEqual(cpu.nivel, "reposo")
        self.assertIsNone(cpu.p_holm)
        self.assertLess(cpu.relativo, 0)
        self.assertIn("memoria_reposo_namespace: el registro no guarda memory.current por ventana", c.efecto.motivos)

    def test_memoria_en_reposo_desde_las_lecturas_del_arnes(self):
        """Con ``lecturas.pods[…].memoria.muestras_current`` (captura completa) sale la memoria en reposo del registro."""
        import json

        plan = {"nombre": "r1", "brazos": ["A", "B"], "niveles": [{"nombre": "reposo", "sin_carga": True}, {"nombre": "L10", "tasa": 10}], "pasos": [{"tipo": "bloques", "bloques": 6, "niveles": ["reposo", "L10"]}]}
        mib = 2**20
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = registro_plan(Path(carpeta) / "r.json", plan, "A", "B")
            datos = json.loads(Path(ruta).read_text(encoding="utf-8"))
            for paso in datos["steps"].values():
                fila = paso["attempts"][-1]
                pods = {"ss-x/orders-1": [300, 302], "ss-x/front-1": [100, 100], "otra/user-1": [999, 999]}
                if fila["arm"] == "A":
                    pods["ss-x/user-1"] = [200, 198]  # después de R1, user no está desplegado
                fila["lecturas"] = {"pods": {k: {"memoria": {"muestras_current": [[i * 5.0, b * mib] for i, b in enumerate(v)]}} for k, v in pods.items()}}
            Path(ruta).write_text(json.dumps(datos), encoding="utf-8")
            reg = Registro(ruta, "A", "B")
            self.assertEqual(reg.memoria_reposo()(next(f for _, f in reg.usadas("A") if f.get("idle_level"))), (301 + 100 + 199) * mib)
            a, b = _lado(False, REPOSO), _lado(True, ["front", "orders", "payment"])
            for s in (a, b):
                s.documento["unidad_funcional"]["operacion"]["servicio_entrada"] = "front-end"
            c = _comparar(a, b, registro=reg)
            mem = _metrica(c, "memoria_reposo_namespace")
            self.assertEqual((mem.nivel, mem.unidad, mem.n), ("reposo", "B", 6))
            self.assertAlmostEqual(mem.relativo, 401 / 600 - 1, places=6)
            self.assertNotIn("memoria_reposo_namespace: el registro no guarda memory.current por ventana", c.efecto.motivos)
            # Un pod sin muestras deja la ventana sin valor (no cuenta como cero).
            fila = next(f for _, f in reg.usadas("A") if f.get("idle_level"))
            fila["lecturas"]["pods"]["ss-x/orders-1"]["memoria"]["muestras_current"] = []
            self.assertIsNone(reg.memoria_reposo()(fila))


if __name__ == "__main__":
    unittest.main()
