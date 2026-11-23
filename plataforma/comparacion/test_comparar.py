"""``comparar`` con observaciones y registros sintéticos: postcondiciones, comparabilidad, guardas y veredicto."""

import copy
import os
import tempfile
import unittest
from types import SimpleNamespace

if __package__ and "." in __package__:
    from ..catalogo import cargar_catalogo
    from ..modelo.apoyo_pruebas import observacion_minima
    from ..modelo.comparacion import comparacion_desde_json
    from ..modelo.observacion import Observacion
    from ..modelo.tipos import ErrorDeValidacion, a_json, desde_json
    from ..operaciones.apoyo_pruebas import MESETA, Llamada
    from ..operaciones import carbono as carbono_operacional
    from ..operaciones.diagnostico import diagnosticar
else:
    from catalogo import cargar_catalogo
    from modelo.apoyo_pruebas import observacion_minima
    from modelo.comparacion import comparacion_desde_json
    from modelo.observacion import Observacion
    from modelo.tipos import ErrorDeValidacion, a_json, desde_json
    from operaciones.apoyo_pruebas import MESETA, Llamada
    from operaciones import carbono as carbono_operacional
    from operaciones.diagnostico import diagnosticar

from . import controles
from .apoyo_pruebas import DESPLAZAMIENTO, R2_ID, SIN_POLITICAS, lado, pedidos, preparado, registro, resultado
from .comparar import comparar
from .efecto import clasificar
from .postcondiciones import comprobar
from .texto import comparacion_legible
from .registro import Registro

SIN_INFORME = SimpleNamespace(resultados=[])


def _comparar(a, b, **opciones):
    comparacion = comparar(a.leida(), b.leida(), commit=None, **opciones)
    comparacion_desde_json(a_json(comparacion))  # el documento es válido para el modelo
    return comparacion


def _post(regla_resultado, a, b, parametros=None, intervencion=None, informe=SIN_INFORME):
    catalogo = cargar_catalogo()
    return comprobar(regla_resultado, preparado(a), preparado(b), parametros or catalogo.parametros_efectivos(), intervencion or {}, informe)


class R2PostcondicionTests(unittest.TestCase):
    def setUp(self):
        self.antes = lado()
        pedidos(self.antes, user=3)

    def _despues(self, **opciones):
        b = lado(posterior=True)
        pedidos(b, **opciones)
        return b

    def test_cumplida_de_tres_llamadas_por_activacion_a_una(self):
        c = _comparar(self.antes, self._despues(user=1))
        p = c.postcondiciones[0]
        self.assertTrue(p.cumplida)
        self.assertEqual((p.terminos[0].valor, p.terminos[0].umbral, p.terminos[0].margen), ("1", "1", "0"))
        self.assertIn("{3: 30}", p.terminos[0].detalle)
        self.assertEqual(c.lazo.deja_de_emitirse, [R2_ID])
        self.assertEqual(c.veredictos[0].transformacion, "verificada")

    def test_incumplida_con_dos_llamadas_y_su_margen(self):
        c = _comparar(self.antes, self._despues(user=2))
        p = c.postcondiciones[0]
        self.assertFalse(p.cumplida)
        self.assertEqual(p.terminos[0].margen, "-1")
        self.assertEqual(c.lazo.sigue, [R2_ID])
        self.assertEqual(c.veredictos[0].transformacion, "no_verificada")

    def test_varias_tratadas_son_laterales_entre_si(self):
        """Dos R2 tratadas a la vez: cada una cumple sin declarar la otra con --lateral."""
        antes = lado()
        pedidos(antes, user=3, payment=3)
        despues = lado(posterior=True)
        pedidos(despues, user=1, payment=1)
        pago = "R2|POST /orders|orders->payment"
        c = _comparar(antes, despues, tratadas=[R2_ID, pago])
        self.assertEqual([p.cumplida for p in c.postcondiciones], [True, True])
        self.assertTrue(any("efecto lateral de las demás" in a for a in c.advertencias))
        # Tratada sola, la otra arista cambia y la postcondición de user queda incumplida (sin --lateral).
        sola = _comparar(antes, despues, tratadas=[R2_ID])
        self.assertFalse(sola.postcondiciones[0].cumplida)
        self.assertIn("orders->payment", sola.postcondiciones[0].terminos[1].detalle)
        # Con R1 tratada a la vez, las aristas de su v quedan fuera de las ajenas de la otra.
        r1 = resultado("R1", u="orders", v="payment", variante="fusion")
        r2 = resultado("R2", operacion="POST /orders", valor="1", id_=R2_ID)
        post = _post(r2, antes, despues, intervencion={"otras_tratadas": {R2_ID: [r1]}})
        self.assertTrue(post["cumplida"])
        self.assertFalse(_post(r2, antes, despues)["cumplida"])

    def test_m_desp_declarada(self):
        c = _comparar(self.antes, self._despues(user=2), intervencion={"m_desp": {R2_ID: "2"}})
        self.assertTrue(c.postcondiciones[0].cumplida)

    def test_no_evaluable_con_pocas_transacciones(self):
        c = _comparar(self.antes, self._despues(n=10, user=1))
        p = c.postcondiciones[0]
        self.assertIsNone(p.cumplida)
        self.assertIn("pocas_trazas", p.terminos[0].detalle)
        self.assertEqual(c.veredictos[0].transformacion, "no_evaluable")

    def test_arista_ajena_cambiada_y_efecto_lateral_declarado(self):
        b = self._despues(user=1, payment=2)
        p = _comparar(self.antes, b).postcondiciones[0]
        self.assertFalse(p.cumplida)
        self.assertIn("orders->payment 1 -> 2", p.terminos[1].detalle)
        lateral = _comparar(self.antes, b, intervencion={"laterales": {R2_ID: ["orders->payment"]}})
        self.assertTrue(lateral.postcondiciones[0].cumplida)


class R1PostcondicionTests(unittest.TestCase):
    def _despliegues(self, servicios):
        return [{"nombre": s, "servicio": s, "replicas_declaradas": 1, "replicas_por_ventana": {}, "limites": {}, "volumenes_persistentes": False} for s in servicios]

    def test_cumplida_incumplida_y_no_evaluable(self):
        a = lado()
        pedidos(a, user=2)
        r = resultado("R1", variante="fusion", valor="0")
        retirado = lado(posterior=True)
        pedidos(retirado, user=0)
        retirado.manifiestos(self._despliegues(["orders", "payment"]))
        self.assertTrue(_post(r, a, retirado)["cumplida"])
        desplegado = lado(posterior=True)
        pedidos(desplegado, user=0)
        desplegado.manifiestos(self._despliegues(["orders", "payment", "user"]))
        post = _post(r, a, desplegado)
        self.assertFalse(post["cumplida"])
        self.assertEqual([t["cumple"] for t in post["terminos"]][:3], [True, True, False])
        sin_manifiestos = lado(posterior=True)
        pedidos(sin_manifiestos, user=0)
        self.assertIsNone(_post(r, a, sin_manifiestos)["cumplida"])
        quedan = lado(posterior=True)
        pedidos(quedan, user=1)
        quedan.manifiestos(self._despliegues(["orders", "payment"]))
        post = _post(r, a, quedan)
        self.assertFalse(post["cumplida"])
        self.assertEqual(post["terminos"][0]["valor"], "30")


class R3PostcondicionTests(unittest.TestCase):
    EP = "GET /estado"

    def _con_sondeo(self, posterior):
        s = lado(posterior=posterior)
        pedidos(s, user=1)
        d = DESPLAZAMIENTO if posterior else 0
        return s, d

    def test_cumplida_incumplida_y_no_evaluable(self):
        r = resultado("R3", u="orders", v="shipping", ep=self.EP, valor="0")
        a, d = self._con_sondeo(False)
        a.sondeo("orders", "shipping", self.EP, 10_000_000, MESETA[0] + 500_000_000, 670_000_000)
        aviso, d = self._con_sondeo(True)
        aviso.sondeo("shipping", "orders", "POST /aviso", 100_000_000, MESETA[0] + d + 500_000_000, MESETA[1] + d - 1)
        self.assertTrue(_post(r, a, aviso)["cumplida"])
        sigue, d = self._con_sondeo(True)
        sigue.sondeo("orders", "shipping", self.EP, 10_000_000, MESETA[0] + d + 500_000_000, 670_000_000 + d)
        post = _post(r, a, sigue)
        self.assertFalse(post["cumplida"])
        self.assertEqual(post["terminos"][0]["cumple"], False)
        sin_silencio = lado(posterior=True, silencio=False)
        pedidos(sin_silencio, user=1)
        post = _post(r, a, sin_silencio, intervencion={"aviso_no_visible": [r.id]})
        self.assertIsNone(post["cumplida"])
        self.assertIn("sin_silencio", post["terminos"][0]["detalle"])


class R4PostcondicionTests(unittest.TestCase):
    def test_cumplida_incumplida_y_no_evaluable(self):
        a = lado()
        pedidos(a, user=1, respuesta=2000)
        r = resultado("R4", ep="GET /customers/{id}", direccion="respuesta", valor="1100", estadisticos={"beta": 2000})
        for respuesta, esperado in ((900, True), (1500, False), (None, None)):
            b = lado(posterior=True)
            pedidos(b, user=1, respuesta=respuesta)
            self.assertEqual(_post(r, a, b)["cumplida"], esperado, respuesta)


class R5PostcondicionTests(unittest.TestCase):
    def test_cumplida_incumplida_y_no_evaluable(self):
        a = lado()
        pedidos(a, user=1)
        r = resultado("R5", ep="GET /customers/{id}", valor="11/20")
        cacheada = lado(posterior=True)
        pedidos(cacheada, n=10, user=1)
        pedidos(cacheada, n=20, user=0)
        post = _post(r, a, cacheada)
        self.assertTrue(post["cumplida"])
        self.assertEqual(post["terminos"][0]["valor"], "1/3")
        sin_cache = lado(posterior=True)
        pedidos(sin_cache, user=1)
        self.assertFalse(_post(r, a, sin_cache)["cumplida"])
        abstenida = SimpleNamespace(resultados=[SimpleNamespace(regla="R5", alcance=SimpleNamespace(u="orders", v="user", punto_de_acceso="GET /customers/{id}"), estado="abstenida")])
        self.assertIsNone(_post(r, a, cacheada, informe=abstenida)["cumplida"])

    def test_tratamiento_fuera_del_motor_no_se_verifica(self):
        a = lado()
        pedidos(a, user=1)
        r = resultado("R5", ep="GET /customers/{id}")
        r.postcondicion, r.estado = None, "abstenida"
        post = _post(r, a, a)
        self.assertIsNone(post["cumplida"])
        self.assertIn("fuera del motor", post["detalle"][0])


class ComparabilidadTests(unittest.TestCase):
    def setUp(self):
        self.antes = lado()
        pedidos(self.antes, user=3)
        self.despues = lado(posterior=True)
        pedidos(self.despues, user=1)

    def _motivos(self, **opciones):
        c = _comparar(self.antes, self.despues, **opciones)
        self.assertFalse(c.comparable.valor)
        self.assertEqual(c.postcondiciones, [])
        self.assertIsNone(c.veredictos)
        return [m.split(" ")[0] for m in c.comparable.motivos]

    def test_sistema_unidad_funcional_y_carga_distintos(self):
        self.despues.documento["sistema"]["nombre"] = "otro"
        self.despues.documento["unidad_funcional"]["criterio_exito"] = 200
        self.despues.documento["carga"]["usuarios"] = 20
        self.assertEqual(self._motivos(), ["sistema_distinto", "unidad_funcional_distinta", "carga_distinta"])

    def test_parametros_y_catalogo_distintos_del_informe_de_antes(self):
        informe = diagnosticar(self.antes.leida(), sustituciones={"m_min": "3"}, commit=None)
        self.assertEqual(self._motivos(informe_antes=informe), ["parametros_distintos"])
        datos = a_json(diagnosticar(self.antes.leida(), commit=None))
        datos["entradas"]["catalogo"]["sha256"] = "1" * 64
        if __package__ and "." in __package__:
            from ..modelo.informe import informe_desde_json
        else:
            from modelo.informe import informe_desde_json
        self.assertEqual(self._motivos(informe_antes=informe_desde_json(datos)), ["catalogo_distinto"])

    def test_informe_de_otra_observacion_es_error_de_identidad(self):
        informe = diagnosticar(self.despues.leida(), commit=None)
        with self.assertRaises(ErrorDeValidacion) as ctx:
            _comparar(self.antes, self.despues, informe_antes=informe)
        self.assertEqual(ctx.exception.categoria, "identidad")

    def test_ventanas_solapadas_y_misma_observacion(self):
        solapada = lado()
        pedidos(solapada, user=1)
        c = _comparar(self.antes, solapada)
        self.assertEqual([m.split(" ")[0] for m in c.comparable.motivos], ["ventanas_solapadas"])
        c = _comparar(self.antes, self.antes)
        self.assertIn("misma_observacion", [m.split(" ")[0] for m in c.comparable.motivos])

    def test_ventanas_usadas_para_priorizar_no_miden_el_efecto(self):
        ventanas = [{"id": f"m{i}", "tramo": "meseta", "inicio_us": MESETA[0] + i * 100_000_000, "fin_us": MESETA[0] + (i + 1) * 100_000_000, "trazado": False} for i in range(3)]
        antes = lado(ventanas=ventanas)
        pedidos(antes, user=3)
        antes.documento["unidad_funcional"]["conteo_externo"] = [{"ventana": v["id"], "conteo": 100, "fuente": "generador"} for v in ventanas]
        for v in ventanas:
            for servicio in ("front", "orders", "user", "payment"):
                antes.metrica(v["id"], servicio, 1_000_000)
        c = _comparar(antes, self.despues)
        self.assertIn("ventanas_reutilizadas", [m.split(" ")[0] for m in c.comparable.motivos])

    def _declaraciones(self, s, sha, archivo="sock-shop.json"):
        s.documento["version"] = "1.2.0"
        s.documento["archivo_declaraciones"] = {"archivo": archivo, "sha256": sha * 64, "version": "1.1.0"}

    def test_mismo_archivo_de_declaraciones_es_comparable(self):
        self._declaraciones(self.antes, "a")
        self._declaraciones(self.despues, "a")
        c = _comparar(self.antes, self.despues)
        self.assertTrue(c.comparable.valor)
        self.assertFalse(any("archivo de declaraciones" in a for a in c.advertencias))

    def test_archivo_de_declaraciones_distinto_rechaza_la_entrada(self):
        self._declaraciones(self.antes, "a")
        self._declaraciones(self.despues, "b")
        self.assertEqual(self._motivos(), ["declaraciones_distintas"])

    def test_archivo_de_declaraciones_en_un_solo_lado_rechaza_la_entrada(self):
        self._declaraciones(self.despues, "b")
        self.assertEqual(self._motivos(), ["declaraciones_sin_huella"])

    def test_sin_archivo_de_declaraciones_en_ningun_lado_se_advierte(self):
        c = _comparar(self.antes, self.despues)
        self.assertTrue(c.comparable.valor)
        self.assertTrue(any("archivo_declaraciones" in a for a in c.advertencias))

    def test_tratada_obligatoria_con_varias_emitidas_y_desconocida(self):
        with self.assertRaises(ErrorDeValidacion):
            _comparar(self.antes, self.despues, tratadas=["R9|x"])
        sin_emitidas = lado()
        pedidos(sin_emitidas, user=1)
        otra = lado(posterior=True)
        pedidos(otra, user=1)
        with self.assertRaises(ErrorDeValidacion) as ctx:
            _comparar(sin_emitidas, otra)
        self.assertIn("--tratada", str(ctx.exception))


def _doc(**cambios):
    datos = observacion_minima()
    for clave, valor in cambios.items():
        datos[clave] = valor
    return desde_json(Observacion, datos)


def _manifiestos(replicas=1, nodo="n1", objetos=(), variable=False, region=None):
    intervalo = [replicas, replicas + (1 if variable else 0)]
    return {
        "archivo": "m.json",
        "sha256": "0" * 64,
        "objetos_autoescalado": list(objetos),
        "despliegues": [{"nombre": "orders", "servicio": "orders", "replicas_declaradas": replicas, "replicas_por_ventana": {"meseta": intervalo}, "limites": {}, "volumenes_persistentes": False}],
        "nodos": [{"nombre": nodo, "region": region, "zona": None}],
        "asignaciones": [{"pod": "orders-0", "servicio": "orders", "nodo": nodo, "ventanas": ["meseta"]}],
    }


def _estados(lista):
    return {c["aspecto"]: c["estado"] for c in lista}


class GuardasTests(unittest.TestCase):
    FACTOR = {"valor_g_kwh": 161.6, "tipo": "medio", "fuente": "CENACE 2024", "anio": 2024, "url": "u", "origen": "operador"}

    def test_g3_factor_y_region(self):
        igual = controles.g3(_doc(declaraciones={"factor_emision": self.FACTOR}), _doc(declaraciones={"factor_emision": self.FACTOR}))
        self.assertEqual(_estados(igual), {"factor_emision": "inactiva", "region": "inactiva"})
        otro = dict(self.FACTOR, anio=2023)
        distinto = controles.g3(_doc(declaraciones={"factor_emision": self.FACTOR}), _doc(declaraciones={"factor_emision": otro}))
        self.assertEqual(_estados(distinto)["factor_emision"], "activa")
        self.assertEqual(controles.impedimentos(distinto, "carbono"), ["G3:factor_emision (activa)", "G3:region (activa)"])
        self.assertEqual(controles.impedimentos(distinto, "efecto"), [])
        region = controles.g3(
            _doc(declaraciones={"factor_emision": self.FACTOR}, manifiestos=_manifiestos(region="ec")),
            _doc(declaraciones={"factor_emision": self.FACTOR}, manifiestos=_manifiestos(region="us")),
        )
        self.assertEqual(_estados(region)["region"], "activa")
        ausente = controles.g3(_doc(), _doc())
        self.assertEqual(_estados(ausente)["factor_emision"], "no_evaluada")

    def _g4(self, a, b, declaraciones=None):
        return _estados(controles.g4_observaciones(_doc(manifiestos=a) if a else _doc(), _doc(manifiestos=b) if b else _doc(), ["meseta"], ["meseta"], declaraciones or {}))

    def test_g4_autoescalado_replicas_y_asignacion(self):
        self.assertEqual(self._g4(_manifiestos(), _manifiestos()), {"autoescalado": "inactiva", "replicas": "inactiva", "asignacion": "inactiva"})
        hpa = {"tipo": "HorizontalPodAutoscaler", "nombre": "orders", "objetivo": "orders"}
        self.assertEqual(self._g4(_manifiestos(objetos=[hpa]), _manifiestos())["autoescalado"], "activa")
        self.assertEqual(self._g4(_manifiestos(), _manifiestos(replicas=2))["replicas"], "activa")
        self.assertEqual(self._g4(_manifiestos(), _manifiestos(variable=True))["replicas"], "activa")
        self.assertEqual(self._g4(_manifiestos(), _manifiestos(nodo="n2"))["asignacion"], "activa")

    def test_g4_sin_evidencia_declaracion_y_conflicto(self):
        self.assertEqual(set(self._g4(None, None).values()), {"no_evaluada"})
        declarado = controles.g4_observaciones(_doc(), _doc(), [], [], {"sin_politicas_operacionales": "sin HPA", "asignacion_fija": "nodeSelector"})
        self.assertEqual({(c["estado"], c["origen"]) for c in declarado}, {("inactiva", "declarada")})
        de_la_observacion = controles.g4_observaciones(
            _doc(declaraciones={"operacional": SIN_POLITICAS}), _doc(declaraciones={"operacional": SIN_POLITICAS}), [], [], {}
        )
        self.assertEqual(_estados(de_la_observacion), {"autoescalado": "inactiva", "replicas": "inactiva", "asignacion": "no_evaluada"})
        conflicto = controles.g4_observaciones(_doc(manifiestos=_manifiestos()), _doc(manifiestos=_manifiestos(nodo="n2")), ["meseta"], ["meseta"], {"asignacion_fija": "nodeSelector"})
        fila = next(c for c in conflicto if c["aspecto"] == "asignacion")
        self.assertEqual((fila["estado"], fila["origen"]), ("activa", "ambas"))

    def test_anfitrion_turbo_gobernador_y_cpuset(self):
        def anfitrion(**cambios):
            base = observacion_minima()["anfitrion"]
            base.update({"no_turbo": True, "gobernador": "powersave", "cpuset_generador": "5,11"})
            base.update(cambios)
            return _doc(anfitrion=base)

        self.assertEqual(_estados(controles.anfitrion_observaciones(anfitrion(), anfitrion(), {})), {"turbo": "inactiva", "gobernador": "inactiva", "cpuset": "inactiva"})
        distinto = controles.anfitrion_observaciones(anfitrion(), anfitrion(no_turbo=False, gobernador="performance", cpuset_generador="4"), {})
        self.assertEqual(set(_estados(distinto).values()), {"activa"})
        sin_cpuset = controles.anfitrion_observaciones(anfitrion(cpuset_generador=None), anfitrion(), {})
        fila = next(c for c in sin_cpuset if c["aspecto"] == "cpuset")
        self.assertEqual((fila["estado"], fila["bloquea"]), ("no_evaluada", []))
        self.assertEqual(controles.impedimentos(sin_cpuset, "efecto"), [])


class BalanceTests(unittest.TestCase):
    def test_clasificaciones(self):
        self.assertEqual(clasificar({"u": -0.2, "v": 0.0}, -0.05, -0.1, 0.0, "u", "v", 0.01)[0], "optimizacion_neta")
        clase, detalle = clasificar({"u": -0.2, "v": 0.5}, 0.05, 0.16, 0.02, "u", "v", 0.01)
        self.assertEqual(clase, "desplazamiento")
        self.assertIn("hacia el proveedor", detalle)
        clase, detalle = clasificar({"u": -0.2, "v": -0.1, "w": 0.3}, 0.0, -0.15, 0.3, "u", "v", 0.01)
        self.assertIn("hacia terceros", detalle)
        self.assertEqual(clasificar({"u": 0.02}, 0.02, 0.02, 0.0, "u", "v", 0.01)[0], "empeoramiento_neto")
        self.assertEqual(clasificar({"u": 0.001}, 0.0, 0.0, 0.0, "u", "v", 0.01)[0], "sin_efecto")
        self.assertEqual(clasificar({}, None, None, None, "u", "v", 0.01)[0], "indeterminado")


class EfectoTests(unittest.TestCase):
    """Veredicto de efecto con una sola pareja de observaciones y con un registro de bloques pareados."""

    DECLARADAS = {"sin_politicas_operacionales": "sin HPA", "asignacion_fija": "nodeSelector", "anfitrion_fijo": "perfil fijo"}

    def setUp(self):
        self.antes = lado()
        pedidos(self.antes, user=3)
        self.despues = lado(posterior=True)
        pedidos(self.despues, user=1)
        for s in (self.antes, self.despues):
            # La unidad funcional del registro del arnés es la de Sock Shop (pedido, POST /orders en front-end).
            s.documento["unidad_funcional"]["operacion"]["servicio_entrada"] = "front-end"
        self.carpeta = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.carpeta.cleanup()

    def _registro(self, **opciones):
        return Registro(registro(os.path.join(self.carpeta.name, "registro.json"), **opciones))

    def test_sin_metricas_no_hay_datos_de_efecto(self):
        c = _comparar(self.antes, self.despues, declaraciones=self.DECLARADAS)
        self.assertEqual(c.efecto.fuente, "ninguna")
        self.assertEqual(c.veredictos[0].efecto, "sin_datos")

    def test_una_sola_pareja_es_descriptiva(self):
        for s, cpu in ((self.antes, 3_000_000), (self.despues, 2_000_000)):
            for servicio, valor in (("front", 5_000_000), ("orders", cpu), ("user", 1_000_000), ("payment", 500_000)):
                s.metrica("meseta", servicio, valor)
        c = _comparar(self.antes, self.despues, declaraciones=self.DECLARADAS)
        self.assertEqual((c.efecto.fuente, c.efecto.marcas), ("observaciones", ["sin_replicas"]))
        self.assertEqual(c.veredictos[0].efecto, "descriptivo")
        principal = next(m for m in c.efecto.metricas if m.id == "cpu_namespace")
        self.assertAlmostEqual(principal.relativo, 8.5 / 9.5 - 1)
        self.assertEqual(principal.sentido, "descriptivo")
        self.assertEqual(c.efecto.balance[0].clasificacion, "optimizacion_neta")
        sin_declarar = _comparar(self.antes, self.despues)
        self.assertEqual(sin_declarar.veredictos[0].efecto, "no_atribuible")
        self.assertTrue(any(i.startswith("G4:") for i in sin_declarar.veredictos[0].impedido_por))

    def test_registro_corroborado_contrario_y_no_detectado(self):
        corroborado = _comparar(self.antes, self.despues, registro=self._registro(factores=[0.9] * 6), declaraciones=self.DECLARADAS)
        self.assertEqual(corroborado.veredictos[0].efecto, "corroborado")
        principal = [m for m in corroborado.efecto.metricas if m.id == "cpu_namespace"][0]
        self.assertEqual((principal.n, principal.p, principal.p_holm, principal.sentido), (6, 0.03125, 0.03125, "baja"))
        contrario = _comparar(self.antes, self.despues, registro=self._registro(factores=[1.1] * 6), declaraciones=self.DECLARADAS)
        self.assertEqual(contrario.veredictos[0].efecto, "contrario")
        ruido = [0.999, 1.001, 0.998, 1.002, 1.0005, 0.9995]
        nulo = _comparar(self.antes, self.despues, registro=self._registro(factores=ruido), declaraciones=self.DECLARADAS, margen_equivalencia=0.05)
        self.assertEqual(nulo.veredictos[0].efecto, "no_detectado")
        principal = [m for m in nulo.efecto.metricas if m.id == "cpu_namespace"][0]
        self.assertEqual((principal.sentido, principal.equivalencia), ("sin_cambio_detectado", "equivalente"))
        self.assertEqual(nulo.efecto.balance[0].clasificacion, "sin_efecto")

    def test_estimador_diferencia_y_razon_logaritmica(self):
        r = self._registro(factores=[0.9] * 6)
        log = [m for m in _comparar(self.antes, self.despues, registro=r, declaraciones=self.DECLARADAS).efecto.metricas if m.id == "cpu_par"][0]
        dif = [m for m in _comparar(self.antes, self.despues, registro=r, estimador="diferencia", declaraciones=self.DECLARADAS).efecto.metricas if m.id == "cpu_par"][0]
        self.assertLess(log.relativo, 0)
        self.assertLess(dif.relativo, 0)
        self.assertNotEqual(log.relativo, dif.relativo)

    def test_anfitrion_distinto_en_el_registro_impide_atribuir(self):
        r = self._registro(factores=[0.9] * 6, host_despues={"no_turbo": [0]})
        c = _comparar(self.antes, self.despues, registro=r, declaraciones={"sin_politicas_operacionales": "x", "asignacion_fija": "y"})
        self.assertEqual(c.veredictos[0].efecto, "no_atribuible")
        self.assertIn("anfitrion:turbo (activa)", c.veredictos[0].impedido_por)

    def test_transformacion_no_verificada_impide_atribuir(self):
        despues = lado(posterior=True)
        pedidos(despues, user=2)
        despues.documento["unidad_funcional"]["operacion"]["servicio_entrada"] = "front-end"
        c = _comparar(self.antes, despues, registro=self._registro(), declaraciones=self.DECLARADAS)
        self.assertEqual(c.veredictos[0].efecto, "no_atribuible")
        self.assertEqual(c.veredictos[0].impedido_por[0], "transformacion_no_verificada")

    def test_registro_invalido(self):
        ruta = registro(os.path.join(self.carpeta.name, "r.json"))
        with self.assertRaises(ErrorDeValidacion):
            Registro(ruta, "A", "C")
        with self.assertRaises(ErrorDeValidacion):
            Registro(ruta, "A", "A")

    def test_carbono_con_factor_y_g3(self):
        factor = {"valor_g_kwh": 161.6, "tipo": "medio", "fuente": "CENACE 2024", "anio": 2024, "url": "u", "origen": "operador"}
        for s in (self.antes, self.despues):
            s.declarar(factor_emision=copy.deepcopy(factor))
        c = _comparar(self.antes, self.despues, registro=self._registro(), declaraciones=self.DECLARADAS)
        carbono = c.efecto.carbono
        self.assertEqual(carbono["estado"], "calculado")
        self.assertTrue(carbono["atribuible_al_diseno"])
        fila = carbono["niveles"]["10"]
        self.assertAlmostEqual(fila["delta_operacional_ug_uf"], fila["delta_energia_j_uf"] * 161.6 / 3.6)
        self.assertEqual(len(fila["sensibilidad_delta_ug_uf"]), 5)
        self.despues.documento["declaraciones"]["factor_emision"]["anio"] = 2023
        g3 = _comparar(self.antes, self.despues, registro=self._registro(), declaraciones=self.DECLARADAS)
        self.assertFalse(g3.efecto.carbono["atribuible_al_diseno"])
        self.assertIn("G3:factor_emision (activa)", g3.efecto.carbono["impedido_por"])
        self.assertEqual(g3.veredictos[0].efecto, "corroborado")  # G3 no bloquea el efecto en recursos

    def test_carbono_incorporado_declarado_en_la_comparacion(self):
        """El término M declarado en los dos lados aparece por nivel y lado; sin él, ausente con su motivo."""
        factor = {"valor_g_kwh": 161.6, "tipo": "medio", "fuente": "CENACE 2024", "anio": 2024, "url": "u", "origen": "operador"}
        m = {"te_kgco2e": 300.0, "vida_util_anios": 4.0, "fraccion_reservada": 0.5, "fuente": "ficha del equipo", "origen": "operador"}
        for s in (self.antes, self.despues):
            s.declarar(factor_emision=copy.deepcopy(factor))
        sin_m = _comparar(self.antes, self.despues, registro=self._registro(), declaraciones=self.DECLARADAS).efecto.carbono
        self.assertNotIn("incorporado_ug_uf_antes", sin_m["niveles"]["10"])
        self.assertIn(carbono_operacional.INCORPORADO_AUSENTE, sin_m["motivos"])
        self.assertNotIn("incorporado", sin_m)
        for s in (self.antes, self.despues):
            s.declarar(carbono_incorporado=copy.deepcopy(m))
        c = _comparar(self.antes, self.despues, registro=self._registro(), declaraciones=self.DECLARADAS)
        carbono = c.efecto.carbono
        fila = carbono["niveles"]["10"]
        x = {(p.nivel, p.id): (p.antes, p.despues) for p in c.efecto.metricas}[("10", "throughput_per_s")]
        k = 300.0 * 1000 / (4.0 * 365.25 * 86400) * 0.5 * 1e6  # µgCO2e por segundo
        self.assertAlmostEqual(fila["incorporado_ug_uf_antes"], k / x[0])
        self.assertAlmostEqual(fila["incorporado_ug_uf_despues"], k / x[1])
        self.assertAlmostEqual(fila["delta_incorporado_ug_uf"], k / x[1] - k / x[0])
        self.assertAlmostEqual(fila["sci_ug_uf_antes"], fila["operacional_ug_uf_antes"] + fila["incorporado_ug_uf_antes"])
        self.assertAlmostEqual(fila["delta_sci_ug_uf"], fila["delta_operacional_ug_uf"] + fila["delta_incorporado_ug_uf"])
        self.assertEqual(carbono["incorporado"]["te_kgco2e"], 300.0)
        self.assertTrue(any(x.startswith("carbono_incorporado_declarado") for x in carbono["motivos"]))
        self.assertNotIn(carbono_operacional.INCORPORADO_AUSENTE, carbono["motivos"])
        self.assertIn("M/R", comparacion_legible(c))
        # Declarado solo en un lado: M ausente con su motivo.
        self.despues.documento["declaraciones"].pop("carbono_incorporado")
        uno = _comparar(self.antes, self.despues, registro=self._registro(), declaraciones=self.DECLARADAS).efecto.carbono
        self.assertNotIn("incorporado_ug_uf_antes", uno["niveles"]["10"])
        self.assertTrue(any("solo se declara antes" in x for x in uno["motivos"]))


if __name__ == "__main__":
    unittest.main()
