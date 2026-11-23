import itertools
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno import analisis_campana3 as a3
from entorno import campana as c

AQUI = Path(__file__).resolve().parent


def plan_minimo(**cambios):
    plan = {
        "nombre": "prueba",
        "out": "x.json",
        "copias": {"ss-x": {"nodeport": 30103}},
        "brazos": {"A": {"copia": "ss-x", "banderas": []}, "B": {"copia": "ss-x", "banderas": []}},
        "niveles": [{"nombre": "L40", "tasa": 20}, {"nombre": "L75", "tasa": 37}],
        "pasos": [{"id": "blq", "tipo": "bloques", "bloques": 4, "semilla": 7, "niveles": ["L40", "L75"]}],
    }
    plan.update(cambios)
    return plan


def fila_valida(**cambios):
    fila = {
        "host": {"n": 60, "on_ac_throughout": True, "no_turbo": [1], "epp": ["performance"], "pkg_temp_max_c": 60.0,
                 "freq_mean_khz": 2_600_000},
        "memory": {"reasons": []},
        "rabbit_idle_cores": 0.02,
        "standby_ratio": None,
        "drain": {"ok": True},
        "restart_problems": [],
        "missing_pods": [],
        "orders_db": {"active_ok": True},
        "generator": {"sustained": True, "aborted": None, "rate_ratio": 1.0},
        "journeys": {"errors_total": 0},
        "confinement": {"ok": True, "fallos": []},
        "flags": {"ok": True},
    }
    fila.update(cambios)
    return fila


class Williams(unittest.TestCase):
    def _equilibrio(self, k):
        filas = c.secuencias_williams(k)
        self.assertEqual(len(filas), k if k % 2 == 0 else 2 * k)
        for fila in filas:
            self.assertEqual(sorted(fila), list(range(k)))
        for posicion in range(k):
            cuenta = {}
            for fila in filas:
                cuenta[fila[posicion]] = cuenta.get(fila[posicion], 0) + 1
            self.assertEqual(len(set(cuenta.values())), 1, f"posición {posicion} desequilibrada")
        precede = {}
        for fila in filas:
            for a, b in zip(fila, fila[1:]):
                precede[(a, b)] = precede.get((a, b), 0) + 1
        pares = [(a, b) for a, b in itertools.permutations(range(k), 2)]
        self.assertEqual({precede.get(p, 0) for p in pares}, {len(filas) // k})

    def test_equilibrio_de_primer_orden(self):
        for k in (2, 3, 4, 5, 6):
            self._equilibrio(k)

    def test_un_brazo_no_es_un_diseno(self):
        with self.assertRaises(ValueError):
            c.secuencias_williams(1)


class PlanDeBloques(unittest.TestCase):
    def test_abba_reproduce_el_sorteo_de_la_campana_2(self):
        from entorno import campana2 as c2
        filas = c.plan_bloques(["ref", "r2"], [10, 20], 3, 20261112, "abba")
        previas = c2.plan_blocks([10, 20], 3, 20261112)
        self.assertEqual([f["arm"] for f in filas], ["ref" if p["copy"] == "A" else "r2" for p in previas])
        self.assertEqual([f["block"] for f in filas], [p["block"] for p in previas])
        self.assertTrue(all(f["design"] == "abba" for f in filas))

    def test_williams_una_ventana_por_brazo_y_bloque(self):
        filas = c.plan_bloques(["A", "B", "C"], ["L40"], 6, 3, "williams")
        self.assertEqual(len(filas), 18)
        for bloque in range(1, 7):
            self.assertEqual(sorted(f["arm"] for f in filas if f["block"] == bloque), ["A", "B", "C"])
        usadas = {f["sequence"] for f in filas}
        self.assertEqual(usadas, set(range(6)), "los primeros 2k bloques usan las 2k secuencias")

    def test_prefijo_estable_al_ampliar(self):
        for diseno, brazos in (("abba", ["A", "B"]), ("williams", ["A", "B", "C", "D"])):
            corto = c.plan_bloques(brazos, ["L40", "L75"], 5, 11, diseno)
            largo = c.plan_bloques(brazos, ["L40", "L75"], 9, 11, diseno)
            self.assertEqual(largo[:len(corto)], corto, diseno)

    def test_la_semilla_cambia_el_orden(self):
        a = [f["arm"] for f in c.plan_bloques(["A", "B", "C"], ["L40"], 6, 1, "williams")]
        b = [f["arm"] for f in c.plan_bloques(["A", "B", "C"], ["L40"], 6, 2, "williams")]
        self.assertNotEqual(a, b)

    def test_abba_con_tres_brazos_falla(self):
        with self.assertRaises(ValueError):
            c.plan_bloques(["A", "B", "C"], ["L40"], 2, 1, "abba")


class Huella(unittest.TestCase):
    def test_no_depende_de_las_rutas_ni_del_orden_de_claves(self):
        p = plan_minimo()
        q = json.loads(json.dumps(p))
        q["out"] = "otro.json"
        q = dict(reversed(list(q.items())))
        self.assertEqual(c.huella_plan(p), c.huella_plan(q))
        q["pasos"][0]["semilla"] = 8
        self.assertNotEqual(c.huella_plan(p), c.huella_plan(q))


class Validacion(unittest.TestCase):
    def test_plan_correcto(self):
        self.assertEqual(c.validar_plan(plan_minimo()), [])

    def test_errores_de_forma(self):
        p = plan_minimo()
        p["brazos"]["C"] = {"copia": "ss-z", "banderas": [{"servicio": "orders"}]}
        p["pasos"].append({"id": "blq", "tipo": "bloques", "bloques": 2, "semilla": 1, "niveles": ["L99"], "diseno": "abba"})
        p["pasos"].append({"id": "v", "tipo": "ventana", "brazo": "Z", "nivel": "L40"})
        p["pasos"].append({"id": "q", "tipo": "magia"})
        errores = " | ".join(c.validar_plan(p))
        for texto in ("copia ss-z no declarada", "bandera sin puerto", "paso repetido: blq", "nivel L99 no declarado",
                      "ABBA exige dos brazos", "brazo Z no declarado", "tipo magia desconocido"):
            self.assertIn(texto, errores)

    def test_los_planes_versionados_son_validos(self):
        for ruta in sorted((AQUI / "campana").glob("*.json")):
            plan = json.loads(ruta.read_text())
            if "pasos" not in plan:
                continue  # parámetros de campana3.py, otro formato
            self.assertEqual(c.validar_plan(plan), [], ruta.name)


class BrazosPorImagen(unittest.TestCase):
    def test_resuelve_la_copia_por_las_imagenes(self):
        imagenes = {"ss-a": {"orders": "ref", "user": "ref"}, "ss-b": {"orders": "x", "user": "x"}}
        self.assertEqual(c.copia_por_imagenes(imagenes, {"orders": "x", "user": "x"}), "ss-b")
        with self.assertRaises(RuntimeError):
            c.copia_por_imagenes(imagenes, {"orders": "x", "user": "ref"})
        with self.assertRaises(RuntimeError):
            c.copia_por_imagenes({"ss-a": {"orders": "x"}, "ss-b": {"orders": "x"}}, {"orders": "x"})

    def test_plan_con_brazos_por_imagen_y_periodos(self):
        p = plan_minimo(copias={"ss-a": {"nodeport": 30101}, "ss-b": {"nodeport": 30102}},
                        brazos={"A": {"imagenes": {"orders": "ref"}}, "B": {"imagenes": {"orders": "x"}}})
        p["pasos"] = [{"id": "rot", "tipo": "aplicar", "overlays": ["a", "b"]},
                      {"id": "p1", "tipo": "bloques", "bloques": 8, "primero": 1, "ultimo": 3, "semilla": 1, "niveles": ["L40"]},
                      {"id": "p2", "tipo": "bloques", "bloques": 8, "primero": 7, "ultimo": 9, "semilla": 1, "niveles": ["L40"]}]
        self.assertEqual(c.validar_plan(p), ["paso p2: primero/último fuera de 1..8"])


class Validez(unittest.TestCase):
    def test_ventana_valida(self):
        self.assertEqual(c.razones_ventana(fila_valida(), {"no_turbo": 1, "epp": ["performance"]}, 2_600_000), [])

    def test_copia_en_espera_sin_carga_con_tope_absoluto(self):
        esperado = {"no_turbo": 1, "espera_sin_carga_nucleos": 0.1}
        reposo = fila_valida(idle_level=True, standby_ratio=1.04, standby_cores=0.008)
        self.assertEqual(c.razones_ventana(reposo, esperado, 2_600_000), [])
        self.assertTrue(any(r.startswith("copia en espera") for r in c.razones_ventana(dict(reposo, standby_cores=0.3), esperado, 2_600_000)))
        # Sin la clave, o con carga, rige la proporción.
        self.assertTrue(any(r.startswith("copia en espera") for r in c.razones_ventana(reposo, {"no_turbo": 1}, 2_600_000)))
        self.assertTrue(any(r.startswith("copia en espera") for r in c.razones_ventana(dict(reposo, idle_level=False), esperado, 2_600_000)))

    def test_cada_regla(self):
        casos = {
            "cargador": fila_valida(host=dict(fila_valida()["host"], on_ac_throughout=False)),
            "no_turbo": fila_valida(host=dict(fila_valida()["host"], no_turbo=[0])),
            "temperatura": fila_valida(host=dict(fila_valida()["host"], pkg_temp_max_c=95.0)),
            "frecuencia": fila_valida(host=dict(fila_valida()["host"], freq_mean_khz=3_200_000)),
            "memoria: PSI": fila_valida(memory={"reasons": ["memoria: PSI full del anfitrión 3.00 s en 180 s"]}),
            "rabbitmq_reposo": fila_valida(rabbit_idle_cores=0.9),
            "copia en espera": fila_valida(standby_ratio=0.2),
            "drenaje": fila_valida(drain={"ok": False}),
            "reinicio": fila_valida(restart_problems=["ss-x/orders: OOMKilled"]),
            "orders_db": fila_valida(orders_db={"active_ok": False}),
            "generador: no sostuvo": fila_valida(generator={"sustained": False, "aborted": None, "rate_ratio": 0.9}),
            "generador: abortado": fila_valida(generator={"sustained": False, "aborted": "atraso"}),
            "errores": fila_valida(journeys={"errors_total": 3}),
            "confinamiento": fila_valida(confinement={"ok": False, "fallos": ["x"]}),
            "banderas": fila_valida(flags={"ok": False}),
        }
        for texto, fila in casos.items():
            razones = c.razones_ventana(fila, {"no_turbo": 1}, 2_600_000)
            self.assertTrue(any(r.startswith(texto) for r in razones), (texto, razones))

    def test_umbral_de_temperatura_declarado_en_el_plan(self):
        fila = fila_valida(host=dict(fila_valida()["host"], pkg_temp_max_c=95.0))
        self.assertEqual(c.razones_ventana(fila, {"temp_max_c": 99}), [])

    def test_tolerancia_de_frecuencia_declarada_en_el_plan(self):
        fila = fila_valida(host=dict(fila_valida()["host"], freq_mean_khz=2_431_000))  # 6,5 % por debajo
        self.assertTrue(any(r.startswith("frecuencia") for r in c.razones_ventana(fila, {}, 2_600_000)))
        self.assertEqual(c.razones_ventana(fila, {"tolerancia_frecuencia": 0.10}, 2_600_000), [])
        fila = fila_valida(host=dict(fila_valida()["host"], freq_mean_khz=2_314_000))  # 11 % por debajo
        self.assertTrue(any(r.startswith("frecuencia") for r in c.razones_ventana(fila, {"tolerancia_frecuencia": 0.10}, 2_600_000)))

    def test_sin_muestras(self):
        self.assertEqual(c.razones_ventana({"host": {"n": 0}}), ["host: sin muestras"])

    def test_sin_estado_esperado_no_exige_turbo(self):
        fila = fila_valida(host=dict(fila_valida()["host"], no_turbo=[0], epp=["balance_performance"]))
        self.assertEqual(c.razones_ventana(fila), [])


class BloquesYAborto(unittest.TestCase):
    def test_bloque_completo(self):
        abba = [{"arm": "A", "valid": True}, {"arm": "B", "valid": True}, {"arm": "B", "valid": True}, {"arm": "A", "valid": True}]
        self.assertTrue(c.bloque_completo(abba, ["A", "B"], "abba"))
        abba[2]["valid"] = False
        self.assertFalse(c.bloque_completo(abba, ["A", "B"], "abba"))
        w = [{"arm": x, "valid": True} for x in "ABC"]
        self.assertTrue(c.bloque_completo(w, list("ABC"), "williams"))
        self.assertFalse(c.bloque_completo(w[:2], list("ABC"), "williams"))

    def test_numeros_de_reintento_unicos(self):
        numeros = {c.numero_reintento(12, 24, i, r) for i in range(24) for r in range(3)}
        self.assertEqual(len(numeros), 72)
        self.assertEqual(min(numeros), 13)

    def test_aborto_por_generador_invalidas_y_mitad(self):
        ok = {"block": 1, "valid": True, "generator": {"sustained": True}}
        mal_gen = {"block": 1, "valid": False, "generator": {"sustained": False}}
        invalida = {"block": 1, "valid": False, "generator": {"sustained": True}}
        self.assertIn("generador", c.motivo_aborto([ok, mal_gen, mal_gen], 1, 10, 1))
        self.assertIsNone(c.motivo_aborto([ok, mal_gen, ok], 1, 10, 1))
        self.assertIn("inválidas", c.motivo_aborto([ok] * 6 + [invalida] * 3, 2, 10, 2))
        self.assertIn("mitad", c.motivo_aborto([ok] * 20, 5, 10, 3))
        self.assertIsNone(c.motivo_aborto([ok] * 20, 5, 10, 4))
        self.assertIsNone(c.motivo_aborto([ok, invalida], 1, 1, 0), "un plan de un bloque no tiene mitad")

    def test_historial_de_fases_previas(self):
        """Con los bloques repartidos en fases, el aborto se juzga sobre la campaña: las fases anteriores
        aportan sus ventanas y bloques inscritos; los reintentos no cuentan."""
        import types
        fases = [{"id": "p1", "tipo": "bloques", "bloques": 3, "bloques_totales": 3, "primero": 1, "ultimo": 1,
                  "semilla": 5, "niveles": ["L40"], "diseno": "abba"},
                 {"id": "p2", "tipo": "bloques", "bloques": 3, "bloques_totales": 3, "primero": 2, "ultimo": 3,
                  "semilla": 5, "niveles": ["L40"], "diseno": "abba"}]
        plan = {"brazos": {"A": {}, "B": {}}, "pasos": fases}
        run = types.SimpleNamespace(plan=plan, data={"steps": {}})
        _, _, por_bloque, originales = c.bloques_del_paso(plan, fases[0])
        self.assertEqual(originales, [("L40", 1)])
        for f in por_bloque[("L40", 1)]:
            fila = {"arm": f["arm"], "block": 1, "valid": f["position"] != 2}
            run.data["steps"][f"p1-{c.ident_ventana('L40', 1, f['position'])}"] = {"final": True, "attempts": [fila]}
        run.data["steps"]["p1-L40-b4-1"] = {"final": True, "attempts": [{"arm": "A", "block": 4, "valid": False}]}
        filas, hechos, completos = c.historial_previo(run, "p2")
        self.assertEqual((len(filas), hechos, completos), (4, 1, 0))
        self.assertEqual(c.historial_previo(run, "p1"), ([], 0, 0))

    def test_enmiendas_del_aborto(self):
        plan = plan_minimo()
        huella = c.huella_plan(plan)
        enmendado = dict(plan, enmiendas=[{"fecha": "2026-11-18", "motivo": "x", "aborto": {"completos_min_frac_mitad": 0.5}}])
        self.assertEqual(c.huella_plan(enmendado), huella, "la enmienda no cambia la huella")
        self.assertEqual(c.umbrales_aborto(enmendado), {"completos_min_frac_mitad": 0.5})
        self.assertIsNone(c.umbrales_aborto(plan))
        self.assertEqual(c.validar_plan(enmendado), c.validar_plan(plan))
        regla = dict(plan, enmiendas=[{"fecha": "2026-11-18", "motivo": "x", "estado_esperado": {}}])
        self.assertTrue(any("enmienda" in e for e in c.validar_plan(regla)), "no se enmiendan reglas de validez")
        umbral = dict(plan, enmiendas=[{"fecha": "2026-11-18", "motivo": "x", "aborto": {"otro": 1}}])
        self.assertTrue(any("desconocidos" in e for e in c.validar_plan(umbral)))


class ReglaDelGenerador(unittest.TestCase):
    """`"regla_generador"` del plan: `"razon"` por omisión (registros y planes anteriores) o `"emision"`."""

    @staticmethod
    def sorteo_bajo(**cambios):
        # El sorteo dio menos llegadas que la media: la razón lograda/pedida cae, pero el generador emitió
        # todas las programadas a tiempo y se atendieron (regla-generador.md §2).
        gen = {"sustained": False, "aborted": None, "rate_ratio": 0.95, "start_delay_p99_s": 0.001,
               "regla_emision": {"ok": True, "programadas": 3420, "emitidas": 3420, "completadas": 3420, "retraso_p99_s": 0.001}}
        gen.update(cambios)
        return fila_valida(generator=gen, block=1, valid=True)

    def test_validacion_del_plan(self):
        self.assertEqual(c.validar_plan(plan_minimo(regla_generador="emision")), [])
        self.assertEqual(c.validar_plan(plan_minimo(regla_generador="razon")), [])
        self.assertTrue(any("regla_generador" in e for e in c.validar_plan(plan_minimo(regla_generador="sorteo"))))

    def test_por_omision_decide_la_razon(self):
        fila = self.sorteo_bajo()
        self.assertTrue(any(r.startswith("generador: no sostuvo") for r in c.razones_ventana(fila)))
        self.assertEqual(c.razones_ventana(fila), c.razones_ventana(fila, regla_generador="razon"))

    def test_con_emision_el_sorteo_no_invalida(self):
        fila = self.sorteo_bajo()
        self.assertEqual(c.razones_ventana(fila, regla_generador="emision"), [])
        # la fila registra la regla que decidió y, sin regla explícita, se usa esa
        fila["generator"]["regla_decide"] = "emision"
        self.assertEqual(c.razones_ventana(fila), [])

    def test_con_emision_falla_lo_que_falla_el_generador(self):
        mal = self.sorteo_bajo(regla_emision={"ok": False, "programadas": 3420, "emitidas": 3400, "completadas": 3400, "retraso_p99_s": 0.001})
        razones = c.razones_ventana(mal, regla_generador="emision")
        self.assertTrue(any(r.startswith("generador: no cumplió la regla de emisión") for r in razones), razones)
        self.assertTrue(any("razón lograda/pedida 0.95" in r for r in razones), "la razón se sigue informando")
        abortado = self.sorteo_bajo(aborted="atraso")
        self.assertTrue(any(r.startswith("generador: abortado") for r in c.razones_ventana(abortado, regla_generador="emision")))
        sin_regla = fila_valida(generator={"sustained": True, "aborted": None, "rate_ratio": 1.0})
        self.assertTrue(any("no trae la regla de emisión" in r for r in c.razones_ventana(sin_regla, regla_generador="emision")))
        # una ventana sin carga no tiene llegadas: cumple la regla de emisión
        reposo = fila_valida(generator={"sustained": True, "aborted": None, "rate_ratio": None}, idle_level=True)
        self.assertEqual(c.razones_ventana(reposo, regla_generador="emision"), [])

    def test_aborto_con_cada_regla(self):
        dos = [self.sorteo_bajo(), self.sorteo_bajo()]
        self.assertIn("no sostuvo la tasa", c.motivo_aborto(dos, 1, 10, 1))
        self.assertIsNone(c.motivo_aborto(dos, 1, 10, 1, regla_generador="emision"))
        for f in dos:
            f["generator"]["regla_decide"] = "emision"
        self.assertIsNone(c.motivo_aborto(dos, 1, 10, 1), "sin regla explícita, la que registra cada fila")
        malas = [self.sorteo_bajo(regla_emision={"ok": False}) for _ in range(2)]
        self.assertIn("regla de emisión en 2 ventanas seguidas", c.motivo_aborto(malas, 1, 10, 1, regla_generador="emision"))

    def test_escalera_de_capacidad(self):
        def peldano(tasa, emision_ok=True, sostenida=True, p95=0.4, errores=0):
            gen = {"sustained": sostenida, "aborted": None, "rate_ratio": 1.0 if sostenida else 0.95, "start_delay_p99_s": 0.001,
                   "regla_emision": {"ok": emision_ok}}
            return {"rate": tasa, "generator": gen, "journeys": {"errors_total": errores, "journey_latency_p95_s": p95}}

        # a 30 viajes/s el sorteo dio pocas llegadas: la razón detiene la escalera ahí; la emisión, no
        escalera = [peldano(20), peldano(30, sostenida=False), peldano(40), peldano(50), peldano(60, p95=1.5), peldano(55)]
        self.assertEqual(c.capacidad_escalera(escalera, "razon"), 20)
        self.assertEqual(c.capacidad_escalera(escalera, "emision"), 55)
        self.assertFalse(c.pasa_capacidad(peldano(40, errores=1), "emision"))
        self.assertFalse(c.pasa_capacidad(peldano(40, emision_ok=False), "emision"))
        self.assertTrue(c.pasa_capacidad(peldano(40, emision_ok=False), "razon"))
        self.assertIsNone(c.capacidad_escalera([peldano(20, p95=2.0)], "emision"))
        self.assertEqual(c.capacidad_escalera(escalera), 20, "por omisión, la razón")

    def test_planes_con_poisson_deciden_con_la_emision(self):
        for nombre in ("e0.json", "e0-capacidad.json", "e0-replica-c3.json", "e1.json", "s1.json", "s2.json", "s3.json", "s4.json",
                       "s5.json", "b0.json", "b1.json", "b2.json", "b3.json", "b-e1.json"):
            self.assertEqual(json.loads((AQUI / "campana" / nombre).read_text()).get("regla_generador"), "emision", nombre)


class Rapl(unittest.TestCase):
    @unittest.skipIf(os.geteuid() == 0, "root lee aunque no haya permiso")
    def test_salta_subzonas_ilegibles(self):
        with tempfile.TemporaryDirectory() as raiz:
            base = Path(raiz) / "sys/class/powercap"
            for nombre, zona, valor in (("intel-rapl:0", "package-0", 100), ("intel-rapl:0:0", "core", 40), ("intel-rapl:0:2", "dram", 9)):
                d = base / nombre
                d.mkdir(parents=True)
                (d / "name").write_text(zona + "\n")
                (d / "energy_uj").write_text(f"{valor}\n")
                (d / "max_energy_range_uj").write_text("1000\n")
            (base / "intel-rapl:0:2" / "energy_uj").chmod(0)
            fila = c.leer_rapl(raiz)
        self.assertEqual((fila["package"], fila["core"]), (100, 40))
        self.assertNotIn("dram", fila)
        self.assertEqual(fila["range"]["_ilegibles"], ["dram"])


class FormaDelRegistro(unittest.TestCase):
    def _fila(self, brazo, cpu):
        return {
            "copy": brazo, "arm": brazo, "namespace": "ss-x", "level": "L40", "block": 1, "valid": True,
            "journeys": {"orders_in_window": 100, "order_latency_p50_s": 0.06, "order_latency_p95_s": 0.1,
                         "journey_latency_p50_s": 0.15, "throughput_per_s": 20.0},
            "counters": {"duration_s": 180.0, "host_cpu_s": 500.0, "rapl_j": {"package": 3000.0, "dram": 200.0},
                         "cpu": {"ss-x": {"orders": {"cpu_s": cpu}, "user": {"cpu_s": 1.0}, "front-end": {"cpu_s": 5.0},
                                          "_total": {"cpu_s": 20.0, "throttled_s": 0.0}}, "_missing": []}},
        }

    def test_los_analisis_existentes_leen_las_ventanas(self):
        filas = [self._fila("A", 2.0), self._fila("B", 1.0), self._fila("B", 1.0), self._fila("A", 2.0)]
        m = a3.window_metrics(filas[0])
        self.assertAlmostEqual(m["cpu_pair"], 0.03)
        self.assertAlmostEqual(m["rapl_package"], 30.0)
        dif = a3.block_differences(filas, "cpu_pair")
        self.assertAlmostEqual(dif["L40"][0]["diff"], -0.01)


METRICAS_USER = """# HELP request_duration_seconds Time (in seconds) spent serving HTTP requests.
# TYPE request_duration_seconds histogram
request_duration_seconds_bucket{method="get",route="/customers/{id}",service="user",status_code="200",le="0.005"} 3
request_duration_seconds_count{method="get",route="/customers/{id}",service="user",status_code="200"} 10
request_duration_seconds_count{method="get",route="/customers/{id}",service="user",status_code="404"} 2
request_duration_seconds_count{method="get",route="/health",service="user",status_code="200"} 99
request_duration_seconds_count{method="get",route="/cards/{id}",service="user",status_code="200"} 4
request_duration_seconds_sum{method="get",route="/cards/{id}",service="user",status_code="200"} 0.5
request_duration_seconds_count_extra 7
"""


class ContadoresEstructurales(unittest.TestCase):
    def test_prometheus_agrupa_suma_y_excluye(self):
        r = c.parse_prometheus(METRICAS_USER, "request_duration_seconds_count", ["method", "route"], ["health", "metrics"])
        self.assertEqual(r, {"get /customers/{id}": 12.0, "get /cards/{id}": 4.0})
        self.assertEqual(c.parse_prometheus(METRICAS_USER, "request_duration_seconds_count"), {"total": 115.0})

    def test_prometheus_etiquetas_con_comas_y_escapes(self):
        texto = 'm{a="x,y",b="c\\"d"} 2\nm{a="x,y",b="e"} 3\n'
        self.assertEqual(c.parse_prometheus(texto, "m", ["a"]), {"x,y": 5.0})

    def test_json_por_claves_y_aplanado(self):
        texto = json.dumps({"cache": True, "aciertos": 7, "por_clave": {"a": 1, "b": 2}, "tau_s": 60})
        self.assertEqual(c.extraer_json(texto, ["aciertos", "por_clave"]), {"aciertos": 7, "por_clave.a": 1, "por_clave.b": 2})
        with self.assertRaises(KeyError):
            c.extraer_json(texto, ["falta"])

    def test_orden_lee_la_ultima_linea_json(self):
        salida = 'MongoDB shell version\n{"customers": 5, "addresses": {"n": 6}}\n'
        self.assertEqual(c.ultima_linea_json(salida), {"customers": 5, "addresses.n": 6})
        self.assertEqual(c.ultima_linea_json("1234\n"), {"valor": 1234})
        with self.assertRaises(ValueError):
            c.ultima_linea_json("nada")

    def test_diferencias_por_pedido_y_por_segundo(self):
        d = c.diferencias_contadores({"u": {"a": 10, "b": 1}}, {"u": {"a": 40, "b": 1, "n": 6}}, pedidos=10, segundos=180)
        self.assertEqual(d["u"]["delta"], {"a": 30, "b": 0, "n": 6})
        self.assertEqual(d["u"]["por_pedido"], {"a": 3.0, "b": 0.0, "n": 0.6})
        self.assertAlmostEqual(d["u"]["por_segundo"]["a"], 30 / 180, places=6)
        self.assertIsNone(c.diferencias_contadores({"u": {"a": 1}}, {"u": {"a": 1}}, 0, 180)["u"]["por_pedido"])

    def test_esperados_y_lecturas_fallidas_invalidan(self):
        decl = [{"nombre": "u", "tipo": "json", "servicio": "s", "puerto": 1, "ruta": "/", "claves": ["a"]},
                {"nombre": "v", "tipo": "json", "servicio": "s", "puerto": 1, "ruta": "/", "claves": ["a"], "obligatorio": False}]
        antes = {"t_inicio": 0, "t_fin": 1, "valores": {"u": {"a": 0}}, "errores": {"v": "sin pods"}}
        despues = {"t_inicio": 2, "t_fin": 3, "valores": {"u": {"a": 31}}, "errores": {}}
        bien = [{"clave": "u.a", "por": "pedido", "valor": 3.0, "tolerancia": 0.2}]
        r = c.contadores_ventana(antes, despues, decl, bien, pedidos=10)
        self.assertEqual(r["razones"], [])  # v falló pero no es obligatorio
        self.assertEqual(r["errores"], {"v": "antes: sin pods"})
        mal = [{"clave": "u.a", "por": "total", "valor": 0}]
        self.assertIn("manipulación: u.a = 31 por total", c.contadores_ventana(antes, despues, decl, mal, 10)["razones"][0])
        cotas = [{"clave": "u.a", "por": "pedido", "minimo": 4}, {"clave": "u.a", "por": "pedido", "maximo": 3.0}]
        r = c.contadores_ventana(antes, despues, decl, cotas, 10)["razones"]
        self.assertEqual(len(r), 2)
        self.assertIn("al menos 4", r[0])
        self.assertIn("a lo sumo 3.0", r[1])
        decl[1]["obligatorio"] = True
        self.assertIn("no se pudo leer", c.contadores_ventana(antes, despues, decl, bien, 10)["razones"][0])
        fila = fila_valida(structural=c.contadores_ventana(antes, despues, decl, mal, 10))
        self.assertTrue(any(x.startswith("manipulación") for x in c.razones_ventana(fila)))

    def test_normalizacion_al_intervalo_entre_lecturas(self):
        antes = {"t_inicio": 96.0, "t_fin": 98.0}       # punto medio 97: 3 s antes de abrir
        despues = {"t_inicio": 280.0, "t_fin": 282.0}   # punto medio 281: 1 s después de cerrar
        n = c.normalizacion(antes, despues, pedidos=1800, t_abre=100.0, t_cierre=280.0)
        self.assertEqual(n["segundos"], 184.0)
        self.assertEqual(n["pedidos_equivalentes"], 1830.0)   # 1800 x 183 / 180
        self.assertEqual(c.normalizacion(antes, despues, 0, 100.0, 280.0)["pedidos_equivalentes"], 0)
        self.assertEqual(c.normalizacion(antes, despues, 10)["pedidos_equivalentes"], 10)

    def test_validacion_de_declaraciones(self):
        p = plan_minimo(contadores=[{"nombre": "u", "tipo": "prometheus", "servicio": "user", "puerto": 80, "ruta": "/metrics"},
                                    {"nombre": "u", "tipo": "raro"}, {"nombre": "a.b", "tipo": "orden", "orden": ["x"]}])
        p["brazos"]["A"]["contadores_esperados"] = [{"clave": "z.k", "por": "hora", "valor": 1}]
        errores = " | ".join(c.validar_plan(p))
        for texto in ("contador u: sin metrica", "contador repetido: u", "tipo raro desconocido", "no puede llevar puntos",
                      "contador z no declarado", "esperado por hora desconocido"):
            self.assertIn(texto, errores)

    def test_esperados_por_nivel(self):
        brazo = {"contadores_esperados": [{"clave": "u.a", "valor": 1}, {"clave": "u.b", "valor": 2, "niveles": ["L40"]}]}
        self.assertEqual([e["clave"] for e in c.esperados_del_nivel(brazo, "reposo")], ["u.a"])
        self.assertEqual([e["clave"] for e in c.esperados_del_nivel(brazo, "L40")], ["u.a", "u.b"])
        p = plan_minimo(contadores=[{"nombre": "u", "tipo": "orden", "orden": ["x"]}])
        p["brazos"]["A"]["contadores_esperados"] = [{"clave": "u.a", "valor": 1, "niveles": ["L99"]}]
        self.assertIn("brazo A: esperado en un nivel no declarado", c.validar_plan(p))

    def test_nivel_sin_carga(self):
        p = plan_minimo(niveles=[{"nombre": "reposo", "sin_carga": True}, {"nombre": "L40", "tasa": 20}])
        p["pasos"][0]["niveles"] = ["reposo", "L40"]
        self.assertEqual(c.validar_plan(p), [])
        p["niveles"][0]["tasa"] = 5
        self.assertIn("nivel reposo: sin_carga con tasa 5", c.validar_plan(p))

    def test_lectura_con_curl_simulado(self):
        class Falso:
            paths = {"ss-x": {"user-1": {"service": "user", "node": "n", "ip": "1"}, "user-2": {"service": "user", "node": "n", "ip": "2"}}}
        previo = c._curl
        c._curl = lambda cluster, ns, servicio, puerto, ruta, *a: {p: METRICAS_USER for p, i in cluster.paths[ns].items() if i["service"] == servicio}
        try:
            decl = [{"nombre": "u", "tipo": "prometheus", "servicio": "user", "puerto": 80, "ruta": "/metrics",
                     "metrica": "request_duration_seconds_count", "agrupar": ["route"], "excluir": ["health"]},
                    {"nombre": "f", "tipo": "json", "servicio": "front-end", "puerto": 8090, "ruta": "/admin/estado", "claves": ["a"]}]
            r = c.leer_contadores(Falso(), "ss-x", decl)
        finally:
            c._curl = previo
        self.assertEqual(r["valores"]["u"], {"/customers/{id}": 24.0, "/cards/{id}": 8.0})  # dos pods sumados
        self.assertIn("sin pods de front-end", r["errores"]["f"])


class EsperaDePrecondiciones(unittest.TestCase):
    def correr(self, fallos, espera):
        llamadas, dormido, t = [], [], [0.0]
        original = c._exigir_precondiciones

        def falsa(run, perfil):
            llamadas.append(perfil)
            if len(llamadas) <= fallos:
                raise c.pre.PrecondicionFallida("pswpin_por_s")

        class Run:
            plan = {"espera_precondiciones_s": espera}
        c._exigir_precondiciones = falsa
        try:
            def dormir(s):
                dormido.append(s); t[0] += s
            c.exigir_precondiciones(Run(), "campana", dormir=dormir, reloj=lambda: t[0])
        finally:
            c._exigir_precondiciones = original
        return len(llamadas), dormido

    def test_fallo_pasajero_espera_y_sigue(self):
        self.assertEqual(self.correr(2, 1800), (3, [60, 60]))

    def test_fallo_persistente_aborta_al_agotar_la_espera(self):
        with self.assertRaises(c.pre.PrecondicionFallida):
            self.correr(100, 150)


class ServiciosActivos(unittest.TestCase):
    def test_excluye_escalados_a_cero_y_ausentes(self):
        replicas = {"carts": 1, "queue-master": 0, "envios": 1}
        self.assertEqual(c.filtrar_activos(["carts", "queue-master", "orders", "envios"], replicas), ["carts", "envios"])


if __name__ == "__main__":
    unittest.main()
