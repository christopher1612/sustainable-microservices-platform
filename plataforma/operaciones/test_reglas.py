"""Evaluación de R1–R5: términos, márgenes, requisitos, guardas, relaciones y calificadores (01 §1.5, 02)."""

import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

if __package__ and "." in __package__:
    from ..modelo import archivos
else:
    from modelo import archivos

from .apoyo_pruebas import Llamada, Sintetica
from .aritmetica import INF, margen, med_sup, satisface
from .diagnostico import diagnosticar

SIN_POLITICAS = {"sin_politicas_operacionales": True, "origen": "operador"}


def diag(s, plana=False, **sustituciones):
    return diagnosticar(s.plana() if plana else s.leida(), sustituciones=sustituciones or None, commit=None)


def por_id(informe):
    return {r.id: r for r in informe.resultados}


def pedidos(s, n=30, veces=3, **opciones):
    for _ in range(n):
        s.transaccion("POST /orders", [Llamada("orders", "POST /orders", [Llamada("user", "GET /customers/{id}", veces=veces, **opciones)])])


class AritmeticaTests(unittest.TestCase):
    def test_margen_de_los_tres_comparadores(self):
        """E6: el margen es no negativo si y solo si el término se cumple."""
        for valor, comparador, umbral, esperado in [
            (3, ">=", 2, 1),
            (1, ">=", 2, -1),
            (Fraction(1, 20), "<=", Fraction(1, 20), 0),
            (Fraction(1, 10), "<=", Fraction(1, 20), Fraction(-1, 20)),
            (0, "=", 0, 0),
            (3, "=", 0, -3),
            (Fraction(1, 2), "=", 1, Fraction(-1, 2)),
        ]:
            with self.subTest(valor=valor, comparador=comparador):
                self.assertEqual(margen(valor, comparador, umbral), esperado)
                self.assertEqual(satisface(valor, comparador, umbral), esperado >= 0)

    def test_infinito(self):
        self.assertEqual(margen(INF, ">=", Fraction(1, 2)), INF)
        self.assertTrue(satisface(INF, ">=", 5))
        self.assertFalse(satisface(INF, "<=", 5))

    def test_mediana_superior(self):
        self.assertEqual(med_sup([1, 2, 3, 4]), 3)
        self.assertEqual(med_sup([1, 1, 3]), 1)
        self.assertIsNone(med_sup([]))


class R2Tests(unittest.TestCase):
    def test_emitida_con_margenes_y_calificadores(self):
        s = Sintetica()
        pedidos(s)
        r2 = por_id(diag(s))["R2|POST /orders|orders->user"]
        self.assertEqual((r2.estado, r2.terminos[0].valor, r2.terminos[0].margen), ("emitida", "1", "1/2"))
        self.assertEqual((r2.estadisticos["m_tilde"], r2.estadisticos["margen_m"]), (3, 1))
        self.assertEqual(r2.calificadores["variante"], "lote")
        self.assertEqual(r2.calificadores["clase_temporal"]["predominante"], "secuencial")
        self.assertFalse(r2.calificadores["incluye_escritura"])
        self.assertEqual(r2.postcondicion.comparador, "<=")

    def test_pocas_trazas_es_requisito_no_termino(self):
        """E5: con N_o < N_min el resultado es abstenida (pocas_trazas), no no_emitida."""
        s = Sintetica()
        pedidos(s, n=29, veces=1)
        r2 = por_id(diag(s))["R2|POST /orders|orders->user"]
        self.assertEqual(r2.estado, "abstenida")
        self.assertEqual(r2.requisitos_faltantes, ["pocas_trazas (N_o = 29 < 30)"])
        self.assertNotIn("N_o", [t.nombre.split(" ")[0] for t in r2.terminos])
        self.assertEqual(r2.estadisticos["requisitos"][0]["id"], "pocas_trazas")

    def test_calidad_de_trazas(self):
        s = Sintetica()
        pedidos(s, n=30)
        for _ in range(2):
            s.transaccion("POST /orders", [Llamada("orders", "POST /orders", [Llamada("user", "GET /customers/{id}", error=True)])])
        r2 = por_id(diag(s))["R2|POST /orders|orders->user"]
        self.assertEqual(r2.estado, "abstenida")
        self.assertTrue(r2.requisitos_faltantes[0].startswith("calidad_de_trazas (inc_o = 1/16"))

    def test_variantes_e_incluye_escritura(self):
        s = Sintetica()
        for _ in range(30):
            s.transaccion("POST /orders", [Llamada("orders", "POST /orders", [Llamada("user", "GET /customers/{id}"), Llamada("user", "GET /addresses/{id}"), Llamada("user", "POST /log")])])
        r2 = por_id(diag(s))["R2|POST /orders|orders->user"]
        self.assertEqual(r2.calificadores["variante"], "composicion")
        self.assertTrue(r2.calificadores["incluye_escritura"])

    def test_lecturas_identicas_intra(self):
        s = Sintetica()
        for _ in range(30):
            s.transaccion("POST /orders", [Llamada("orders", "POST /orders", [Llamada("user", "GET /customers/7", veces=2)])])
        r2 = por_id(diag(s))["R2|POST /orders|orders->user"]
        self.assertEqual(r2.calificadores["lecturas_identicas_intra"], 30)

    def test_parametro_inyectado_queda_desviado(self):
        s = Sintetica()
        pedidos(s)
        informe = diag(s, m_min=4)
        self.assertTrue(informe.entradas.parametros["m_min"].desviado)
        self.assertEqual(por_id(informe)["R2|POST /orders|orders->user"].terminos[0].margen, "-1/2")

    def test_muestreo_no_declarado_y_no_admisible(self):
        s = Sintetica()
        pedidos(s)
        s.documento["trazado"]["muestreo"] = None
        self.assertEqual(por_id(diag(s))["R2|POST /orders|orders->user"].requisitos_faltantes, ["muestreo_no_declarado"])
        s.documento["trazado"]["muestreo"] = {"politica": "otra", "tasa": 0.1}
        self.assertEqual(por_id(diag(s))["R2|POST /orders|orders->user"].requisitos_faltantes, ["muestreo_no_admisible"])

    def test_plana_por_declaracion(self):
        s = Sintetica()
        pedidos(s)
        firmas = {"firmas": [{"secuencia": ["orders: GET /customers/{id}"], "operacion": "POST /orders"}], "origen": "operador"}
        s.declarar(operacion_por_firma=firmas)
        r2 = por_id(diag(s, plana=True))["R2|POST /orders|orders->user"]
        self.assertEqual(r2.estado, "abstenida")
        self.assertEqual(r2.requisitos_faltantes, ["referencia_al_padre"])
        s.declarar(activacion_unica=[{"operacion": "POST /orders", "servicios": ["orders"], "origen": "operador"}])
        r2 = por_id(diag(s, plana=True))["R2|POST /orders|orders->user"]
        self.assertEqual((r2.estado, r2.calificadores["por_declaracion"]), ("emitida", True))

    def test_plana_sin_firma_no_es_silenciosa(self):
        s = Sintetica()
        pedidos(s, n=3)
        informe = diag(s, plana=True)
        r2 = por_id(informe)["R2|-|orders->user"]
        self.assertEqual((r2.estado, r2.requisitos_faltantes[0].split(" ")[0]), ("abstenida", "referencia_al_padre"))


def _r1(s, n=30, metricas=True, limite=1000, estrangulados=(0, 0), **declaraciones):
    for _ in range(n):
        s.transaccion("GET /a", [Llamada("u", "GET /u", [Llamada("v", "GET /v/{id}", veces=2)])])
    if metricas:
        for servicio in ("u", "v"):
            s.metrica("meseta", servicio, 10_000, limite=limite, estrangulados=estrangulados if servicio == "v" else (0, 0))
    s.declarar(**declaraciones)


class R1Tests(unittest.TestCase):
    def test_fusion_emitida_con_cpu_y_evidencia_operacional(self):
        s = Sintetica()
        _r1(s, operacional=SIN_POLITICAS)
        r1 = por_id(diag(s))["R1|u->v"]
        self.assertEqual((r1.estado, r1.calificadores["variante"]), ("emitida", "fusion"))

    def test_g1b_bloquea_con_el_proveedor_estrangulado(self):
        s = Sintetica()
        _r1(s, estrangulados=(0, 5), operacional=SIN_POLITICAS)
        r1 = por_id(diag(s))["R1|u->v"]
        self.assertEqual((r1.estado, r1.guarda.id, r1.guarda.origen), ("bloqueada", "G1b", "evidenciada"))
        self.assertIn("θ(v) = 1/20 ≥ 1/20", r1.guarda.evidencia)

    def test_g1b_sin_limite_no_aplica(self):
        s = Sintetica()
        _r1(s, limite=None, operacional=SIN_POLITICAS)
        informe = diag(s)
        self.assertEqual(por_id(informe)["R1|u->v"].estado, "emitida")
        self.assertEqual(next(g for g in informe.guardas if g.id == "G1b").estado, "no_aplicable")

    def test_g1b_con_periodos_no_registrados_se_abstiene(self):
        """Lectura 1.1.0: un contador que la fuente no registró es desconocido, nunca cero."""
        s = Sintetica()
        _r1(s, estrangulados=(0, 5), operacional=SIN_POLITICAS)
        for m in s.metricas:
            m["lectura"] = {"nivel": "servicio", "bordes": "diferencia", "no_registrados": ["cpu.nr_periods"]}
        r1 = por_id(diag(s))["R1|u->v"]
        self.assertEqual(r1.estado, "abstenida")
        self.assertIn("saturacion_no_observada", r1.requisitos_faltantes)

    def test_g1b_con_limite_no_registrado_no_es_sin_limite(self):
        s = Sintetica()
        _r1(s, limite=None, operacional=SIN_POLITICAS)
        for m in s.metricas:
            m["lectura"] = {"nivel": "servicio", "bordes": "diferencia", "no_registrados": ["limite_cpu_milinucleos"]}
        informe = diag(s)
        self.assertEqual(por_id(informe)["R1|u->v"].estado, "abstenida")
        self.assertNotEqual(next(g for g in informe.guardas if g.id == "G1b").estado, "no_aplicable")

    def test_sin_cpu_stat_ni_manifiestos_se_abstiene(self):
        s = Sintetica()
        _r1(s, metricas=False)
        r1 = por_id(diag(s))["R1|u->v"]
        self.assertEqual(r1.requisitos_faltantes, ["saturacion_no_observada", "evidencia_operacional"])

    def test_g4_evidenciada_declarada_y_conflicto(self):
        """El origen nombra las fuentes que activan la guarda; «no» declarado frente a «sí» evidenciado es conflicto."""
        despliegues = [{"nombre": n, "servicio": n, "replicas_declaradas": 1, "replicas_por_ventana": {"meseta": [1, 1]}, "limites": {}, "volumenes_persistentes": False} for n in ("u", "v")]
        hpa = [{"tipo": "HorizontalPodAutoscaler", "nombre": "v-hpa", "objetivo": "v"}]
        casos = [
            ({}, hpa, "evidenciada", False),
            ({"operacional": [{"alcance": "u->v", "etiqueta": "keda", "origen": "operador"}]}, [], "declarada", False),
            ({"operacional": [{"alcance": "v", "etiqueta": "keda", "origen": "operador"}]}, hpa, "ambas", False),
            ({"operacional": SIN_POLITICAS}, hpa, "evidenciada", True),
        ]
        for declaraciones, objetos, origen, conflicto in casos:
            with self.subTest(origen=origen, conflicto=conflicto):
                s = Sintetica()
                _r1(s, **declaraciones)
                s.manifiestos(despliegues, objetos)
                informe = diag(s)
                r1 = por_id(informe)["R1|u->v"]
                self.assertEqual((r1.estado, r1.guarda.id, r1.guarda.origen), ("bloqueada", "G4", origen))
                self.assertEqual(next(g for g in informe.guardas if g.id == "G4").conflicto, conflicto)

    def test_g4_con_volcado_y_serie_sin_declaracion_es_inactiva(self):
        """E22 (02 §2.8): volcado y serie de réplicas sin autoescalado ni variación y sin declaración operacional:
        el patrón no está declarado, (iii) es falsa y G4 queda inactiva con origen evidenciada. Si falta la
        serie de réplicas de alguna ventana de meseta, o el volcado, sigue no_evaluada salvo declaración."""

        def despliegues(serie=True):
            return [{"nombre": n, "servicio": n, "replicas_declaradas": 1, "replicas_por_ventana": {"meseta": [1, 1]} if serie else {},
                     "limites": {}, "volumenes_persistentes": False} for n in ("u", "v")]

        s = Sintetica()
        _r1(s)
        s.manifiestos(despliegues())
        informe = diag(s)
        r1 = por_id(informe)["R1|u->v"]
        self.assertEqual(r1.estado, "emitida")
        g4 = next(g for g in informe.guardas if g.id == "G4")
        self.assertEqual((g4.estado, g4.origen, g4.conflicto), ("inactiva", "evidenciada", False))
        self.assertIn("sin declaración operacional: el patrón no se declara operacional", g4.evidencia)
        # sin la serie de réplicas (volcado sin ventanas): sigue sin evaluarse
        s = Sintetica()
        _r1(s)
        s.manifiestos(despliegues(serie=False))
        r1 = por_id(diag(s))["R1|u->v"]
        self.assertEqual(r1.estado, "abstenida")
        self.assertIn("evidencia_operacional", r1.requisitos_faltantes)
        # un servicio del alcance sin despliegue en el volcado: tampoco
        s = Sintetica()
        _r1(s)
        s.manifiestos(despliegues()[:1])
        self.assertIn("evidencia_operacional", por_id(diag(s))["R1|u->v"].requisitos_faltantes)
        # con la serie incompleta, la declaración sigue bastando
        s = Sintetica()
        _r1(s, operacional=SIN_POLITICAS)
        s.manifiestos(despliegues(serie=False))
        self.assertEqual(por_id(diag(s))["R1|u->v"].estado, "emitida")

    def test_replicas_variables_activan_g4(self):
        s = Sintetica()
        _r1(s)
        s.manifiestos([{"nombre": n, "servicio": n, "replicas_declaradas": 1, "replicas_por_ventana": {"meseta": [1, 3 if n == "u" else 1]}, "limites": {}, "volumenes_persistentes": False} for n in ("u", "v")])
        self.assertEqual(por_id(diag(s))["R1|u->v"].guarda.id, "G4")

    def test_otro_consumidor_observado_falsea_la_fusion_aunque_falte_cobertura(self):
        s = Sintetica()
        _r1(s, operacional=SIN_POLITICAS)
        for _ in range(3):
            s.transaccion("GET /b", [Llamada("w", "GET /w", [Llamada("v", "GET /v/{id}")])])
        r1 = por_id(diag(s))["R1|u->v"]
        ex = next(t for t in r1.terminos if t.nombre == "ex = 1")
        self.assertEqual((ex.verdad, ex.valor), (False, "20/21"))
        self.assertEqual(r1.estado, "abstenida")  # la variante biblioteca sigue desconocida
        self.assertIn("declaracion_sin_estado", r1.requisitos_faltantes)

    def test_biblioteca_refutada_por_almacenes(self):
        s = Sintetica()
        for _ in range(30):
            s.transaccion("GET /a", [Llamada("u", "GET /u", [Llamada("v", "GET /v/{id}", veces=2, hijas=[Llamada("v-db", "GET /q")])])])
        s.transaccion("GET /b", [Llamada("w", "GET /w", [Llamada("v", "GET /v/1")])])
        s.documento["clasificacion_servicios"]["clases"]["v-db"] = "almacen"
        s.declarar(sin_estado=[{"servicio": "v", "declarado": True, "origen": "operador"}])
        r1 = por_id(diag(s))["R1|u->v"]
        self.assertEqual(r1.estado, "no_emitida")
        self.assertIn(("n_almacenes = 0", False), [(t.nombre, t.verdad) for t in r1.terminos])

    def test_existe_operacion_con_una_operacion_con_pocas_trazas_es_desconocida(self):
        """Lectura conservadora: {falso, desconocido} → desconocido (abstenida, no no_emitida)."""
        s = Sintetica()
        for _ in range(30):
            s.transaccion("GET /a", [Llamada("u", "GET /u", [Llamada("v", "GET /v")])])
        for _ in range(5):
            s.transaccion("GET /b", [Llamada("u", "GET /u", [Llamada("v", "GET /v")])])
        r1 = por_id(diag(s))["R1|u->v"]
        self.assertEqual(r1.estado, "abstenida")
        self.assertIn("pocas_trazas ([GET /b] N_o = 5 < 30)", r1.requisitos_faltantes)


def _lecturas(s, n=40, intervalo=1_000_000, clave="k", huella="h1", traza_propia=True, ep="GET /catalogue", instancia="front-0"):
    for i in range(n):
        s.transaccion("GET /a", [Llamada("cat", ep, clave=clave, huella=huella)], inicio=2_000_000 + i * intervalo, instancia=instancia)


class R5Tests(unittest.TestCase):
    def tolerancia(self, **extra):
        return [{"proveedor": "cat", "punto_de_acceso": "GET /catalogue", "tolerancia_s": 60.0, "clave_completa": True, "origen": "operador", **extra}]

    def test_emitida_con_g5_g4_clave_huella_e_instancia(self):
        s = Sintetica()
        _lecturas(s)
        s.declarar(tolerancia_obsolescencia=self.tolerancia(), operacional=SIN_POLITICAS)
        r5 = por_id(diag(s))["R5|front->cat|GET /catalogue"]
        self.assertEqual(r5.estado, "emitida")
        h, delta, w = r5.terminos
        self.assertEqual((h.valor, delta.valor, w.valor), ("39/40", "0", "0"))
        self.assertEqual(r5.calificadores["estabilidad"], "verificada")

    def test_escrituras_al_recurso_falsean(self):
        s = Sintetica()
        _lecturas(s)
        s.transaccion("POST /a", [Llamada("cat", "POST /catalogue/{id}")], inicio=200_000_000)
        s.declarar(tolerancia_obsolescencia=self.tolerancia(), operacional=SIN_POLITICAS)
        r5 = por_id(diag(s))["R5|front->cat|GET /catalogue"]
        self.assertEqual((r5.estado, r5.terminos[2].valor, r5.terminos[2].margen), ("no_emitida", "1", "-1"))

    def test_g5_no_tolera_y_clave_incompleta_bloquean(self):
        for declaracion in (
            [{"proveedor": "cat", "punto_de_acceso": "GET /catalogue", "no_tolera": True, "origen": "operador"}],
            self.tolerancia(clave_completa=False),
        ):
            with self.subTest(declaracion=declaracion):
                s = Sintetica()
                _lecturas(s)
                s.declarar(tolerancia_obsolescencia=declaracion, operacional=SIN_POLITICAS)
                r5 = por_id(diag(s))["R5|front->cat|GET /catalogue"]
                self.assertEqual((r5.estado, r5.guarda.id, r5.guarda.origen), ("bloqueada", "G5", "declarada"))

    def test_e8_no_tolera_bloquea_sin_evaluar_el_predicado(self):
        """Enmienda E8: con «no_tolera» el resultado es bloqueada aunque otro término falsee el predicado."""
        no_tolera = [{"proveedor": "cat", "punto_de_acceso": "GET /catalogue", "no_tolera": True, "origen": "operador"}]
        s = Sintetica()
        _lecturas(s)
        s.transaccion("POST /a", [Llamada("cat", "POST /catalogue/{id}")], inicio=200_000_000)
        s.declarar(tolerancia_obsolescencia=no_tolera, operacional=SIN_POLITICAS)
        r5 = por_id(diag(s))["R5|front->cat|GET /catalogue"]
        self.assertEqual((r5.estado, r5.guarda.id, r5.estadisticos["predicado"]), ("bloqueada", "G5", "no_evaluado"))
        self.assertEqual(r5.requisitos_faltantes, [])

    def test_bloqueada_con_predicado_satisfecho_lo_dice(self):
        s = Sintetica()
        _lecturas(s)
        s.declarar(tolerancia_obsolescencia=self.tolerancia(clave_completa=False), operacional=SIN_POLITICAS)
        r5 = por_id(diag(s))["R5|front->cat|GET /catalogue"]
        self.assertEqual((r5.estado, r5.estadisticos["predicado"]), ("bloqueada", "satisfecho"))

    def test_sin_declaracion_se_abstiene(self):
        s = Sintetica()
        _lecturas(s)
        r5 = por_id(diag(s))["R5|front->cat|GET /catalogue"]
        self.assertEqual(r5.estado, "abstenida")
        self.assertIn("tolerancia_no_declarada", r5.requisitos_faltantes)

    def test_aciertos_dentro_de_la_traza_no_cuentan(self):
        s = Sintetica()
        for i in range(40):
            s.transaccion("GET /a", [Llamada("cat", "GET /catalogue", clave=f"k{i}", huella="h", veces=2)], inicio=2_000_000 + i * 1_000_000, instancia="f")
        s.declarar(tolerancia_obsolescencia=self.tolerancia(), operacional=SIN_POLITICAS)
        r5 = por_id(diag(s))["R5|front->cat|GET /catalogue"]
        self.assertEqual((r5.estado, r5.terminos[0].valor, r5.calificadores["aciertos_intra"]), ("no_emitida", "0", 40))

    def test_huella_distinta_es_variacion(self):
        s = Sintetica()
        for i in range(40):
            s.transaccion("GET /a", [Llamada("cat", "GET /catalogue", clave="k", huella=f"h{i % 2}")], inicio=2_000_000 + i * 1_000_000, instancia="f")
        s.declarar(tolerancia_obsolescencia=self.tolerancia(), operacional=SIN_POLITICAS)
        r5 = por_id(diag(s))["R5|front->cat|GET /catalogue"]
        self.assertEqual(r5.estado, "no_emitida")
        self.assertEqual(r5.terminos[1].verdad, False)

    def test_instancia_desconocida_con_varias_replicas(self):
        s = Sintetica()
        _lecturas(s, instancia=None)
        s.declarar(tolerancia_obsolescencia=self.tolerancia(), operacional=SIN_POLITICAS)
        self.assertIn("instancia_del_consumidor", por_id(diag(s))["R5|front->cat|GET /catalogue"].requisitos_faltantes)
        s.manifiestos([{"nombre": "front", "servicio": "front", "replicas_declaradas": 1, "replicas_por_ventana": {}, "limites": {}, "volumenes_persistentes": False}])
        self.assertEqual(por_id(diag(s))["R5|front->cat|GET /catalogue"].estado, "emitida")


class R3Tests(unittest.TestCase):
    def sondeo(self, periodo_s, declarar=True, meseta=True):
        s = Sintetica()
        if meseta:
            s.sondeo("tablero", "estado", "GET /estado", periodo_s * 1_000_000, 2_000_000, 600_000_000)
        s.sondeo("tablero", "estado", "GET /estado", periodo_s * 1_000_000, 611_000_000, 671_000_000)
        if declarar:
            s.declarar(operacional=SIN_POLITICAS)
        return por_id(diag(s))["R3|tablero->estado|GET /estado"]

    def test_sondeo_a_un_hercio(self):
        r3 = self.sondeo(1)
        self.assertEqual(r3.estado, "emitida")
        self.assertEqual(r3.estadisticos["n_s"], 60)
        self.assertEqual(r3.calificadores["tasa_silencio"], 1.0)

    def test_sin_evidencia_operacional_se_abstiene(self):
        self.assertEqual(self.sondeo(1, declarar=False).requisitos_faltantes, ["evidencia_operacional"])

    def test_meseta_vacia_da_infinito(self):
        r3 = self.sondeo(5, meseta=False)
        self.assertEqual((r3.estado, r3.terminos[1].valor, r3.terminos[1].margen), ("emitida", "+inf", "+inf"))

    def test_sondeo_lento_no_alcanza_n_s_min(self):
        r3 = self.sondeo(60)
        self.assertEqual((r3.estado, r3.terminos[0].valor), ("no_emitida", "1"))

    def test_silencio_corto(self):
        s = Sintetica(ventanas=[
            {"id": "meseta", "tramo": "meseta", "inicio_us": 1_000_000, "fin_us": 601_000_000, "trazado": True},
            {"id": "silencio", "tramo": "silencio", "inicio_us": 601_000_000, "fin_us": 631_000_000, "trazado": True},
        ])
        s.sondeo("tablero", "estado", "GET /estado", 1_000_000, 602_000_000, 630_000_000)
        r3 = por_id(diag(s))["R3|tablero->estado|GET /estado"]
        self.assertEqual(r3.requisitos_faltantes, ["silencio_corto (D_s = 30 < 60)"])

    def test_r3_excluye_r5_en_el_mismo_alcance(self):
        s = Sintetica()
        s.sondeo("tablero", "estado", "GET /estado", 1_000_000, 2_000_000, 600_000_000)
        s.sondeo("tablero", "estado", "GET /estado", 1_000_000, 611_000_000, 671_000_000)
        s.declarar(operacional=SIN_POLITICAS)
        r5 = por_id(diag(s))["R5|tablero->estado|GET /estado"]
        self.assertEqual(r5.estado, "no_emitida")
        self.assertEqual(r5.calificadores["excluida_por"], "alcance_de_R3")


class R4Tests(unittest.TestCase):
    def test_proyeccion_medida(self):
        s = Sintetica()
        for _ in range(30):
            s.transaccion("GET /a", [Llamada("user", "GET /customers/{id}", respuesta=4096, peticion=0)])
        s.declarar(proyecciones=[{"consumidor": "front", "proveedor": "user", "punto_de_acceso": "GET /customers/{id}", "direccion": "respuesta", "bytes_usados": 300, "metodo": "llamada con proyección", "origen": "medida"}])
        resultados = por_id(diag(s))
        r4 = resultados["R4|front->user|GET /customers/{id}|respuesta"]
        self.assertEqual((r4.estado, r4.terminos[1].valor), ("emitida", "949/1024"))
        self.assertNotIn("R4|front->user|GET /customers/{id}|peticion", resultados)  # β = 0: no es candidato

    def test_frontera_exacta(self):
        s = Sintetica()
        for _ in range(30):
            s.transaccion("GET /a", [Llamada("user", "GET /customers/{id}", respuesta=1448, peticion=0)])
        s.declarar(proyecciones=[{"consumidor": "front", "proveedor": "user", "punto_de_acceso": "GET /customers/{id}", "direccion": "respuesta", "bytes_usados": 724, "metodo": "m", "origen": "medida"}])
        r4 = por_id(diag(s))["R4|front->user|GET /customers/{id}|respuesta"]
        self.assertEqual((r4.estado, r4.terminos[0].margen, r4.terminos[1].margen), ("emitida", "0", "0"))

    def test_muestra_de_cuerpos(self):
        with tempfile.TemporaryDirectory() as carpeta:
            cuerpos = [{"id": i, "nombre": "x" * 50, "relleno": "y" * 3000} for i in range(30)]
            sha, _ = archivos.escribir_jsonl(Path(carpeta) / "muestra.jsonl", cuerpos)
            s = Sintetica()
            for _ in range(30):
                s.transaccion("GET /a", [Llamada("user", "GET /customers/{id}", respuesta=3100, peticion=0)])
            s.declarar(proyecciones=[{"consumidor": "front", "proveedor": "user", "punto_de_acceso": "GET /customers/{id}", "direccion": "respuesta", "campos": ["id", "nombre"], "muestra": "muestra.jsonl", "sha256": sha, "origen": "medida"}])
            informe = diagnosticar(s.leida(), commit=None, base=carpeta)
        r4 = por_id(informe)["R4|front->user|GET /customers/{id}|respuesta"]
        self.assertEqual(r4.estado, "emitida")
        self.assertEqual(r4.estadisticos["requisitos"][0]["valor"], "30")

    def test_muestra_con_tamanos_medidos_y_varios_puntos_de_acceso(self):
        """Forma de la muestra de la campaña S3: filas {bytes, bytes_proyectado, punto_de_acceso} de varios alcances."""
        with tempfile.TemporaryDirectory() as carpeta:
            filas = [{"punto_de_acceso": "GET /customers/{id}", "bytes": 4389, "bytes_proyectado": 136, "cuerpo": "{}"} for _ in range(30)]
            filas += [{"punto_de_acceso": "GET /cards/{id}", "bytes": 226, "bytes_proyectado": 133} for _ in range(30)]
            sha, _ = archivos.escribir_jsonl(Path(carpeta) / "muestra.jsonl", filas)
            s = Sintetica()
            for _ in range(30):
                s.transaccion("GET /a", [Llamada("user", "GET /customers/{id}", respuesta=4389, peticion=0)])
            s.declarar(proyecciones=[{"consumidor": "front", "proveedor": "user", "punto_de_acceso": "GET /customers/{id}", "direccion": "respuesta", "campos": ["firstName"], "muestra": "muestra.jsonl", "sha256": sha, "origen": "medida"}])
            informe = diagnosticar(s.leida(), commit=None, base=carpeta)
        r4 = por_id(informe)["R4|front->user|GET /customers/{id}|respuesta"]
        self.assertEqual((r4.estado, r4.terminos[1].valor), ("emitida", "4253/4389"))
        self.assertEqual(r4.estadisticos["requisitos"][0]["valor"], "30")

    def test_tamanos_incompletos_solo_cuentan_en_su_alcance(self):
        s = Sintetica()
        for i in range(30):
            s.transaccion("GET /a", [Llamada("user", "GET /customers/{id}", respuesta=100 if i else None, peticion=0 if i else None), Llamada("cart", "GET /cart", respuesta=50, peticion=0)])
        resultados = por_id(diag(s))
        self.assertEqual(resultados["R4|front->user|GET /customers/{id}|respuesta"].requisitos_faltantes, ["tamanos_incompletos (1 de 30)", "proyeccion_no_declarada"])
        self.assertEqual(resultados["R4|front->cart|GET /cart|respuesta"].estado, "no_emitida")


if __name__ == "__main__":
    unittest.main()
