import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno import reglas_e0 as r


def utc(t):
    from datetime import datetime, timezone

    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def registro(filas, idle=(0.08,)):
    pasos = {f"reposo-{i}": {"type": "idle", "cores_por_copia": {"ss-x": v}} for i, v in enumerate(idle)}
    for i, f in enumerate(filas):
        pasos[f"w{i}"] = {"type": "window", "attempts": [f]}
    return {"meta": {"params": {"ventana": {"reposo_s": 30, "rampa_s": 30}}}, "steps": pasos}


def fila(abre, cierra, rabbit=0.02, drenaje=None, memoria=120 * 2**20, mensajes=0):
    historia = [[s, 0.05, mensajes] for s in range(1, 31)]
    return {"namespace": "ss-x", "level": "L40", "block": 1, "label": "abba", "utc_open": utc(abre), "utc_close": utc(cierra),
            "rabbit_idle_cores": rabbit, "drain": drenaje or {"ok": True, "drain_s": 11, "history": historia}, "reasons": [],
            "lecturas": {"pods": {"ss-x/rabbitmq-1": {"servicio": "rabbitmq", "memoria": {"inicio": {"current": memoria}}}}}}


def muestras(t0, t1, valor, picos=None):
    picos = picos or {}
    return [{"t": float(t), "extra": {"ss-x": picos.get(t, valor)}} for t in range(int(t0), int(t1))]


class Umbral(unittest.TestCase):
    def test_ref_y_suelo(self):
        self.assertAlmostEqual(r.umbral(0.10), 0.15)
        self.assertEqual(r.umbral(0.05), 0.13)
        self.assertAlmostEqual(r.referencia(registro([], idle=(0.08, 0.10))), 0.09)


class Reglas(unittest.TestCase):
    def test_reposo_tranquilo_pasa_la_propuesta_aunque_falle_la_vieja(self):
        f = fila(1000, 1180, rabbit=0.06)
        e = r.evaluar(registro([f]), muestras(900, 1400, 0.09))
        v = e["ventanas"][0]
        self.assertFalse(v["reposo_vieja"]["ok"])
        self.assertTrue(v["reposo_propuesta"]["ok"])
        self.assertTrue(v["drenaje_propuesta"]["ok"])
        self.assertEqual(v["drenaje_propuesta"]["drenaje_s"], 10)

    def test_reposo_contaminado_y_parche_ausente(self):
        f = fila(1000, 1180, memoria=1659 * 2**20)
        e = r.evaluar(registro([f]), muestras(900, 1400, 0.09, picos={950: 1.9}))
        razones = e["ventanas"][0]["reposo_propuesta"]["razones"]
        self.assertTrue(any("muestra" in x for x in razones))
        self.assertTrue(any("MiB" in x for x in razones))

    def test_cola_atascada_no_drena(self):
        f = fila(1000, 1180, drenaje={"ok": False, "drain_s": None, "history": [[s, 0.05, 120] for s in range(91, 121)]})
        e = r.evaluar(registro([f]), muestras(900, 1400, 0.05))
        # Las muestras no cubren la cola de los primeros segundos: sin mensajes registrados se acepta, pero la
        # historia muestra cola en los últimos 30 s, así que no puede drenar después del segundo 90.
        v = e["ventanas"][0]["drenaje_propuesta"]
        self.assertTrue(v["ok"] is False or v["drenaje_s"] < 91)

    def test_cola_atascada_con_historia_completa(self):
        f = fila(1000, 1180, drenaje={"ok": False, "drain_s": None, "history": [[s, 0.05, 50] for s in range(1, 121)]})
        e = r.evaluar(registro([f]), muestras(900, 1400, 0.05))
        self.assertFalse(e["ventanas"][0]["drenaje_propuesta"]["ok"])
        self.assertEqual(e["invalidas_por_fase"]["bloques"]["drenaje_propuesta"], 1)

    def test_pico_tras_el_cierre_retrasa_el_drenaje(self):
        f = fila(1000, 1180)
        v = r.evaluar(registro([f]), muestras(900, 1400, 0.05, picos={1185: 0.97}))["ventanas"][0]["drenaje_propuesta"]
        self.assertGreaterEqual(v["drenaje_s"], 15)


class Generador(unittest.TestCase):
    def test_las_dos_reglas_y_el_aborto_en_paralelo(self):
        filas = []
        for k, (vieja, propuesta) in enumerate([(False, True), (False, True), (True, True)]):
            f = fila(1000 + 300 * k, 1180 + 300 * k)
            f["generator"] = {"sustained": vieja, "aborted": None, "rate_ratio": 0.96, "start_delay_p99_s": 0.001,
                              "regla_emision": {"ok": propuesta, "programadas": 3480, "emitidas": 3480}}
            filas.append(f)
        e = r.evaluar(registro(filas), muestras(900, 2200, 0.05))
        self.assertEqual([v["generador_vieja"]["ok"] for v in e["ventanas"]], [False, False, True])
        self.assertEqual([v["generador_propuesta"]["ok"] for v in e["ventanas"]], [True, True, True])
        self.assertEqual(e["ventanas"][0]["generador_propuesta"]["origen"], "fila")
        self.assertEqual(e["aborto_vieja"], "w1")  # dos seguidas con la vigente
        self.assertIsNone(e["aborto_propuesta"])
        self.assertEqual((e["invalidas_por_fase"]["bloques"]["generador_vieja"], e["invalidas_por_fase"]["bloques"]["generador_propuesta"]), (2, 0))

    def test_recalculo_desde_el_registro_del_generador(self):
        import tempfile

        from entorno import generador_abierto as ga

        instantes = ga.programa(5.0, 40.0, 11, "poisson")
        inicio = 5000.0
        registros = [{"i": i, "t_prog": inicio + s, "t_ini": inicio + s + 0.001, "t_fin": inicio + s + 0.3, "retraso_s": 0.001,
                      "latencia_s": 0.3, "admitido": True} for i, s in enumerate(instantes)]
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "viajes.jsonl.gz"
            ga.escribir_registro(ruta, registros)
            f = fila(inicio + 10, inicio + 40)
            f.update(rate=5.0, generator={"sustained": True, "seed": 11, "process": "poisson"}, generator_log=str(ruta))
            regla = r.generador_propuesta(f, {"rampa_s": 10, "medida_s": 30})
        esperadas = sum(1 for s in instantes if 10 <= s < 40)
        self.assertEqual((regla["origen"], regla["programadas"], regla["emitidas"], regla["ok"]), ("registro_generador", esperadas, esperadas, True))
        self.assertTrue(regla["programa_conocido"])
        self.assertIsNone(r.generador_propuesta(dict(f, generator_log="/no/existe"), {"rampa_s": 10, "medida_s": 30}))


    def test_capacidad_con_cada_regla(self):
        filas = []
        for k, (tasa, vieja) in enumerate([(20, True), (30, False), (40, True)]):
            f = fila(1000 + 300 * k, 1060 + 300 * k)
            f.update(label="capacidad", block=None, rate=tasa, journeys={"errors_total": 0, "journey_latency_p95_s": 0.3})
            f["generator"] = {"sustained": vieja, "aborted": None, "rate_ratio": 1.0 if vieja else 0.95, "start_delay_p99_s": 0.001,
                              "regla_emision": {"ok": True}}
            filas.append(f)
        e = r.evaluar(registro(filas), muestras(900, 1800, 0.05))
        self.assertEqual(e["capacidad"], {"vieja": 20, "propuesta": 40})
        self.assertIsNone(r.evaluar(registro([]), [])["capacidad"])


if __name__ == "__main__":
    unittest.main()


class ReglaEnElArnes(unittest.TestCase):
    """La regla de E0 implementada en `campana` (parametros_e0, razones_reposo_e0, drenaje_e0_alcanzado)."""

    def setUp(self):
        from entorno import campana as c

        self.c = c
        self.p = c.parametros_e0({"reglas_e0": {"ref_nucleos": 0.0407}})

    def test_umbral_y_sin_reglas(self):
        self.assertAlmostEqual(self.c.umbral_e0(self.p), 0.13)
        self.assertAlmostEqual(self.c.umbral_e0(dict(self.p, ref_nucleos=0.1)), 0.15)
        self.assertIsNone(self.c.parametros_e0({}))

    def test_reposo(self):
        r = self.c.razones_reposo_e0
        self.assertEqual(r(0.04, 0.06, 0, {"rabbitmq": 145}, self.p), [])
        self.assertTrue(any("núcleos en los últimos" in x for x in r(0.2, 0.2, 0, {}, self.p)))
        self.assertTrue(any("un segundo" in x for x in r(0.05, 1.9, 0, {}, self.p)))
        self.assertTrue(any("mensajes" in x for x in r(0.05, 0.1, 12, {}, self.p)))
        self.assertTrue(any("cola" in x for x in r(0.05, 0.1, None, {}, self.p)))
        self.assertTrue(any("MiB" in x for x in r(0.05, 0.1, 0, {"rabbitmq": 1659}, self.p)))

    def test_drenaje(self):
        quieta = [(float(s), 0.05, 0) for s in range(1, 11)]
        self.assertTrue(self.c.drenaje_e0_alcanzado(quieta, self.p))
        self.assertFalse(self.c.drenaje_e0_alcanzado(quieta[:9], self.p))
        self.assertFalse(self.c.drenaje_e0_alcanzado(quieta[:-1] + [(10.0, 0.05, 466)], self.p))
        self.assertFalse(self.c.drenaje_e0_alcanzado(quieta[:-1] + [(10.0, 0.05, None)], self.p))
        self.assertFalse(self.c.drenaje_e0_alcanzado(quieta[:-1] + [(10.0, 0.97, 0)], self.p))
        self.assertFalse(self.c.drenaje_e0_alcanzado([(float(s), 0.14, 0) for s in range(1, 11)], self.p))

    def test_razones_ventana_usa_el_reposo_de_e0_en_lugar_del_de_rabbitmq(self):
        base = {"host": {"n": 60, "on_ac_throughout": True}, "drain": {"ok": True}, "rabbit_idle_cores": 0.07,
                "generator": {"sustained": True, "regla_decide": "razon"}, "journeys": {"errors_total": 0}}
        self.assertTrue(any(x.startswith("rabbitmq_reposo") for x in self.c.razones_ventana(dict(base))))
        con = dict(base, reposo_e0={"regla": "e0", "ok": True, "razones": []})
        self.assertFalse(any("reposo" in x for x in self.c.razones_ventana(con)))
        mal = dict(base, reposo_e0={"regla": "e0", "ok": False, "razones": ["reposo: 3 mensajes en cola al abrir"]})
        self.assertIn("reposo: 3 mensajes en cola al abrir", self.c.razones_ventana(mal))

    def test_drenar_con_la_regla_de_e0_guarda_toda_la_historia(self):
        from unittest import mock

        cluster = mock.Mock()
        cluster.faltan.return_value = []
        usos = iter({"p": 50_000 * k} for k in range(1000))
        cluster.usos.side_effect = lambda ns: next(usos)
        reloj = {"t": 0.0}
        mensajes = iter([30] * 25 + [0] * 1000)

        def dormir(_):
            reloj["t"] += 1.0

        with mock.patch.object(self.c.time, "sleep", dormir), mock.patch.object(self.c.time, "time", lambda: reloj["t"]), \
                mock.patch.object(self.c.c2, "rabbit_api", lambda *a: {}), \
                mock.patch.object(self.c.c2, "queue_messages", lambda api: next(mensajes)):
            r = self.c.drenar(cluster, "ss-x", 0.0, 120, colas=("shipping-task",), reglas_e0=self.p)
        self.assertTrue(r["ok"])
        self.assertEqual(r["regla"], "e0")
        self.assertEqual(r["drain_s"], 35.0)
        self.assertEqual(len(r["historia_completa"]), 35)
        self.assertEqual(len(r["history"]), 15)

    def test_validar_plan(self):
        plan = {"copias": {"ss-x": {"nodeport": 1}}, "brazos": {"A": {"copia": "ss-x"}}, "niveles": [{"nombre": "L40", "tasa": 18}],
                "pasos": [], "reglas_e0": {"ref_nucleos": 0.0407}}
        self.assertEqual(self.c.validar_plan(plan), [])
        self.assertTrue(any("ref_nucleos" in e for e in self.c.validar_plan(dict(plan, reglas_e0={"margen_nucleos": 0.05}))))
        self.assertTrue(any("desconocidas" in e for e in self.c.validar_plan(dict(plan, reglas_e0={"ref_nucleos": 0.04, "x": 1}))))
        self.assertTrue(any("media_reposo_s" in e for e in self.c.validar_plan(dict(plan, reglas_e0={"ref_nucleos": 0.04, "media_reposo_s": 40}))))


class MedirReposo(unittest.TestCase):
    def test_registro_del_reposo(self):
        import tempfile
        from unittest import mock
        from entorno import campana as c

        p = c.parametros_e0({"reglas_e0": {"ref_nucleos": 0.0407}})
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "memory.current").write_text(str(145 * 2**20))
            cluster = mock.Mock()
            cluster.usos.return_value = {"a": 1_000_000 + 25 * 40_000}
            cluster.info = {"ss-x/rabbitmq-1": {"servicio": "rabbitmq", "cgroup": d}, "ss-y/rabbitmq-2": {"servicio": "rabbitmq", "cgroup": d}}
            run = mock.Mock()
            run.sampler.window.return_value = [{"extra": {"ss-x": 0.03}}, {"extra": {"ss-x": 0.06}}, {"error": "x"}]
            with mock.patch.object(c.time, "time", lambda: 125.0), mock.patch.object(c, "mensajes_en_colas", lambda *a: 0):
                r = c.medir_reposo_e0(run, cluster, "ss-x", (100.0, {"a": 1_000_000}), ("shipping-task",), p)
        self.assertTrue(r["ok"])
        self.assertAlmostEqual(r["media_nucleos"], 0.04)
        self.assertEqual(r["maximo_segundo_nucleos"], 0.06)
        self.assertEqual(r["muestras"], 2)
        self.assertEqual(r["memoria_mib"], {"rabbitmq": 145.0})


class PasosSinRespuesta(unittest.TestCase):
    def setUp(self):
        from entorno import campana as c

        self.c = c

    def test_cuenta_solo_los_viajes_de_la_ventana(self):
        viajes = [
            {"i": 0, "t_prog": 5.0, "pasos": [["GET /", None, 0, 0, 0]]},
            {"i": 1, "t_prog": 10.0, "pasos": [["GET /catalogue", 200, 0, 0, 1], ["GET /", None, 0, 0, 0], ["GET /login", None, 0, 0, 0]]},
            {"i": 2, "t_prog": 12.0, "pasos": [["GET /", 200, 0, 0, 1]]},
            {"i": 3, "t_prog": 20.0, "pasos": [["GET /", None, 0, 0, 0]]},
        ]
        r = self.c.pasos_sin_respuesta(viajes, 10.0, 20.0)
        self.assertEqual((r["viajes"], r["pasos"]), (1, 2))
        self.assertEqual(r["ejemplos"], [{"i": 1, "pasos": ["GET /", "GET /login"]}])

    def test_razon_explicita_y_sin_cambios_en_filas_antiguas(self):
        base = {"host": {"n": 60, "on_ac_throughout": True}, "drain": {"ok": True}, "rabbit_idle_cores": 0.01, "orders_db": {"active_ok": True},
                "generator": {"sustained": True, "regla_decide": "razon"}, "journeys": {"errors_total": 0}}
        self.assertEqual(self.c.razones_ventana(dict(base)), [])
        self.assertEqual(self.c.razones_ventana(dict(base, pasos_sin_respuesta={"viajes": 0, "pasos": 0, "ejemplos": []})), [])
        r = self.c.razones_ventana(dict(base, pasos_sin_respuesta={"viajes": 2, "pasos": 3, "ejemplos": []}))
        self.assertEqual(r, ["pasos sin respuesta: 2 viajes con 3 pasos sin estado HTTP"])
        r = self.c.razones_ventana(dict(base, pasos_sin_respuesta={"error": "no existe"}))
        self.assertTrue(r[0].startswith("pasos sin respuesta: no se pudo leer"))


class CopiaEntrante(unittest.TestCase):
    """Enmienda 1 de E1: calentamiento de la copia que entra tras estar ociosa."""

    def setUp(self):
        from entorno import campana as c

        self.c = c

    def test_cuando_calienta(self):
        plan = {"calentar_copia_entrante": {"segundos": 120}}
        carga = {"nombre": "L75", "tasa": 34}
        self.assertTrue(self.c.debe_calentar(plan, "ss-b", "ss-a", carga))
        self.assertTrue(self.c.debe_calentar(plan, None, "ss-a", carga))
        self.assertFalse(self.c.debe_calentar(plan, "ss-a", "ss-a", carga))
        self.assertFalse(self.c.debe_calentar(plan, "ss-b", "ss-a", {"nombre": "S0", "sin_carga": True}))
        self.assertFalse(self.c.debe_calentar({}, "ss-b", "ss-a", carga))

    def test_sin_opcion_no_hace_nada(self):
        from unittest import mock

        run = mock.Mock()
        run.plan = {}
        run.copia_activa = "ss-b"
        self.assertIsNone(self.c.calentar_copia_entrante(run, "ss-a", {"tasa": 34}, "w", {}, {}))

    def test_calienta_drena_y_deja_la_copia_activa(self):
        import tempfile
        from unittest import mock

        with tempfile.TemporaryDirectory() as d:
            run = mock.Mock()
            run.plan = {"calentar_copia_entrante": {"segundos": 90}, "copias": {"ss-a": {"nodeport": 1}}}
            run.copia_activa = "ss-b"
            run.registros = Path(d)
            run.generador = ("plataforma/entorno/generador_abierto.py", {})
            (Path(d) / "w-calentar.json").write_text('{"journeys_total": 3000, "errors_total": 0, "journey_latency_p95_s": 0.4}')
            proceso = mock.Mock()
            with mock.patch.object(self.c, "lanzar_generador", return_value=proceso) as lanzar, \
                    mock.patch.object(self.c, "frente", lambda plan, ns: "http://n:1"), \
                    mock.patch.object(self.c, "drenar", return_value={"ok": True, "drain_s": 12.1}) as drenar:
                r = self.c.calentar_copia_entrante(run, "ss-a", {"tasa": 34}, "w", {"drenaje_max_s": 120}, {"colas_drenaje": ["shipping-task"]})
        self.assertEqual(lanzar.call_args.args[1:3], (34, 90.0))
        self.assertEqual(lanzar.call_args.kwargs["retraso_max"], 1e9)
        self.assertEqual(drenar.call_args.args[1], "ss-a")
        self.assertEqual((r["desde"], r["errores"], r["drenaje"]), ("ss-b", 0, {"ok": True, "drain_s": 12.1}))
        self.assertEqual(run.copia_activa, "ss-a")

    def test_validar_plan(self):
        base = {"copias": {"ss-x": {"nodeport": 1}}, "brazos": {"A": {"copia": "ss-x"}}, "niveles": [{"nombre": "L40", "tasa": 18}], "pasos": []}
        self.assertEqual(self.c.validar_plan(dict(base, calentar_copia_entrante={"segundos": 120})), [])
        self.assertTrue(self.c.validar_plan(dict(base, calentar_copia_entrante={"segundos": 0})))


class FrecuenciaSinCarga(unittest.TestCase):
    def test_exencion_solo_con_la_clave_y_sin_carga(self):
        from entorno import campana as c

        base = {"host": {"n": 60, "on_ac_throughout": True, "freq_mean_khz": 2_250_000}, "drain": {"ok": True}, "rabbit_idle_cores": 0.01,
                "orders_db": {"active_ok": True}, "generator": {"sustained": True, "regla_decide": "razon"}, "journeys": {"errors_total": 0}}
        ref = 2_507_475
        self.assertTrue(any(r.startswith("frecuencia") for r in c.razones_ventana(dict(base, idle_level=True), {}, ref)))
        self.assertFalse(any(r.startswith("frecuencia") for r in c.razones_ventana(dict(base, idle_level=True), {"frecuencia_sin_carga": False}, ref)))
        self.assertTrue(any(r.startswith("frecuencia") for r in c.razones_ventana(dict(base), {"frecuencia_sin_carga": False}, ref)))


class Arranque(unittest.TestCase):
    """Cada arranque prepara las copias y asegura las cuentas, también al reanudar."""

    def test_asegura_cuentas_aunque_el_registro_ya_las_tenga(self):
        from unittest import mock
        from entorno import campana as c

        run = mock.Mock()
        run.copias = ["ss-x"]
        run.perfil = {"cuentas": True, "preparar_copia": ["redis_escrituras"]}
        run.data = {"meta": {"accounts": "carga-01..40 en cada copia"}}
        plan = {"niveles": [{"nombre": "L40", "tasa": 18}]}
        with mock.patch.object(c, "asegurar_cuentas") as asegurar, mock.patch.object(c.c2, "redis_writes") as redis:
            self.assertEqual(c.preparar_arranque(run, plan), 40)
            c.preparar_arranque(run, plan)
        self.assertEqual(asegurar.call_count, 2)
        self.assertEqual(redis.call_count, 2)
        self.assertEqual(len(run.data["meta"]["cuentas_aseguradas"]), 2)

    def test_sin_cuentas_en_el_perfil_solo_prepara(self):
        from unittest import mock
        from entorno import campana as c

        run = mock.Mock()
        run.copias = ["ob-x"]
        run.perfil = {"preparar_copia": []}
        run.data = {"meta": {}}
        with mock.patch.object(c, "asegurar_cuentas") as asegurar:
            self.assertIsNone(c.preparar_arranque(run, {"niveles": []}))
        asegurar.assert_not_called()

    def test_numero_de_cuentas(self):
        from entorno import campana as c

        self.assertEqual(c.numero_cuentas({"niveles": [{"nombre": "L75", "tasa": 34}, {"nombre": "S0", "sin_carga": True}]}), 68)
        self.assertEqual(c.numero_cuentas({"cuentas": 12, "niveles": []}), 12)
