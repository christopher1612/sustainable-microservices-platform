"""Propiedades P1–P9 de la especificación (01 §1.6) sobre observaciones sintéticas generadas.

Las observaciones salen de un generador con semilla fija: unas pocas operaciones de entrada, cada
una con un árbol de llamadas cuya multiplicidad varía por transacción. Cada propiedad se comprueba
sobre varias semillas.
"""

import random
import unittest
from fractions import Fraction

if __package__ and "." in __package__:
    from ..modelo.tipos import a_json
else:
    from modelo.tipos import a_json

from .apoyo_pruebas import Llamada, Sintetica
from .diagnostico import diagnosticar

SEMILLAS = range(6)
SIN_POLITICAS = {"sin_politicas_operacionales": True, "origen": "operador"}
SERVICIOS = ("orders", "user", "carts", "cat", "pay")


def plan(semilla, n=40):
    """Especificación de datos de una observación: [(operación, [(u, v, ep, veces)])] por transacción."""
    rnd = random.Random(semilla)
    operaciones = {}
    for op in ("POST /orders", "GET /cart", "GET /"):
        aristas = []
        for v in rnd.sample(SERVICIOS, 3):
            aristas.append(("front", v, f"GET /{v}/{{id}}"))
        aristas.append((aristas[0][1], "db-proxy", "GET /q/{id}"))
        operaciones[op] = aristas
    transacciones = []
    for _ in range(n):
        op = rnd.choice(sorted(operaciones))
        transacciones.append((op, [(u, v, ep, rnd.choice((1, 1, 2, 3))) for u, v, ep in operaciones[op]]))
    return transacciones


def construir(transacciones, s=None, inicio=None):
    s = s or Sintetica()
    for op, aristas in transacciones:
        raiz = {}
        primeras = [Llamada(v, ep, veces=veces) for u, v, ep, veces in aristas if u == "front"]
        for llamada in primeras:
            raiz[llamada.v] = llamada
        for u, v, ep, veces in aristas:
            if u != "front":
                raiz[u].hijas.append(Llamada(v, ep, veces=veces))
        s.transaccion(op, primeras, inicio=inicio)
        inicio = None
    return s


def estados(informe):
    return {r.id: (r.estado, tuple((t.nombre, t.valor, t.verdad) for t in r.terminos), tuple(r.requisitos_faltantes)) for r in informe.resultados}


def diag(s):
    return diagnosticar(s.leida(), commit=None)


class LocalidadTests(unittest.TestCase):
    def test_p1_anadir_un_subgrafo_disjunto_no_cambia_los_candidatos_originales(self):
        for semilla in SEMILLAS:
            with self.subTest(semilla=semilla):
                transacciones = plan(semilla)
                original = estados(diag(construir(transacciones)))
                ajeno = [("GET /ajeno", [("front", "x1", "GET /x1/{id}", 4), ("x1", "x2", "GET /x2", 2)])] * 50
                ampliada = estados(diag(construir(transacciones + ajeno)))
                self.assertEqual({k: ampliada[k] for k in original}, original)

    def test_p1_contraste_con_k_n(self):
        """El mismo subgrafo cambia la línea base k/n de la arista original (01 §1.6, P1)."""
        aristas = [("front", "orders", "GET /o", 1), ("orders", "user", "GET /u/{id}", 3), ("orders", "carts", "GET /c", 1), ("orders", "pay", "POST /p", 1)]
        transacciones = [("POST /orders", aristas)] * 30
        antes = diag(construir(transacciones))
        despues = diag(construir(transacciones + [("GET /x", [("front", "x1", "GET /x1", 6)])] * 30))
        kn = lambda i: {(f.u, f.v): f.k_superados for f in i.linea_base.k_n}  # noqa: E731
        self.assertEqual(kn(antes)[("orders", "user")], ["2"])
        self.assertEqual(kn(despues)[("orders", "user")], [])
        r2 = lambda i: {r.id: r.estado for r in i.resultados}["R2|POST /orders|orders->user"]  # noqa: E731
        self.assertEqual((r2(antes), r2(despues)), ("emitida", "emitida"))

    def test_p2_satisfacible_en_todas_las_aristas_para_cualquier_n(self):
        for n in (1, 2, 4, 14):
            with self.subTest(n=n):
                aristas = [("front", f"s{i}", f"GET /s{i}/{{id}}", 2) for i in range(n)]
                informe = diag(construir([("GET /a", aristas)] * 30))
                emitidas = [r.id for r in informe.resultados if r.estado == "emitida" and r.regla == "R2"]
                self.assertEqual(len(emitidas), n)
                self.assertFalse(any(f.k_superados for f in informe.linea_base.k_n))


class MonotoniaTests(unittest.TestCase):
    def test_p3_anadir_una_llamada_nunca_apaga_r2_ni_baja_f_rep(self):
        for semilla in SEMILLAS:
            rnd = random.Random(100 + semilla)
            transacciones = plan(semilla)
            antes = diag(construir(transacciones))
            i = rnd.randrange(len(transacciones))
            op, aristas = transacciones[i]
            j = rnd.randrange(len(aristas))
            u, v, ep, veces = aristas[j]
            perturbadas = list(transacciones)
            perturbadas[i] = (op, aristas[:j] + [(u, v, ep, veces + 1)] + aristas[j + 1 :])
            despues = diag(construir(perturbadas))
            ident = f"R2|{op}|{u}->{v}"
            a = next(r for r in antes.resultados if r.id == ident)
            d = next(r for r in despues.resultados if r.id == ident)
            with self.subTest(semilla=semilla, candidato=ident):
                self.assertFalse(a.estado == "emitida" and d.estado == "no_emitida")
                if a.terminos[0].valor is not None and d.terminos[0].valor is not None:
                    self.assertGreaterEqual(Fraction(d.terminos[0].valor), Fraction(a.terminos[0].valor))

    def test_p3_ex_crece_con_c_u_v_y_decrece_con_otros_consumidores(self):
        base = [("GET /a", [("front", "u", "GET /u", 1), ("u", "v", "GET /v", 1)])] * 10 + [("GET /b", [("front", "w", "GET /w", 1), ("w", "v", "GET /v", 1)])] * 5
        ex = lambda t: next(a.ex for a in diag(construir(t)).aristas if (a.u, a.v) == ("u", "v"))  # noqa: E731
        self.assertEqual(ex(base), "2/3")
        self.assertGreater(Fraction(ex(base + base[:1])), Fraction(2, 3))
        self.assertLess(Fraction(ex(base + base[-1:])), Fraction(2, 3))

    def test_p3_q_hat_crece_con_n_s_y_decrece_con_n_m(self):
        def q(n_meseta, n_silencio):
            s = Sintetica()
            if n_meseta:
                s.sondeo("t", "e", "GET /e", 600_000_000 // n_meseta, 2_000_000, 600_000_000)
            s.sondeo("t", "e", "GET /e", 60_000_000 // n_silencio, 611_000_000, 671_000_000)
            r3 = next(r for r in diag(s).resultados if r.id == "R3|t->e|GET /e")
            valor = r3.terminos[1].valor
            return float("inf") if valor == "+inf" else Fraction(valor)

        self.assertLess(q(60, 10), q(60, 20))
        self.assertGreater(q(30, 10), q(60, 10))
        self.assertEqual(q(0, 10), float("inf"))

    def test_p3_beta_crece_con_cada_tamano(self):
        def beta(tamanos):
            s = Sintetica()
            for t in tamanos:
                s.transaccion("GET /a", [Llamada("user", "GET /c", respuesta=t, peticion=0)])
            return next(r for r in diag(s).resultados if r.id == "R4|front->user|GET /c|respuesta").estadisticos["beta"]

        tamanos = [100, 200, 300, 400, 500]
        self.assertLessEqual(beta(tamanos), beta([100, 200, 900, 400, 500]))


class InvarianciaTests(unittest.TestCase):
    def test_p4_replicar_las_transacciones_no_cambia_f_rep_m_tilde_ni_ex(self):
        for semilla in SEMILLAS:
            with self.subTest(semilla=semilla):
                transacciones = plan(semilla)
                uno = diag(construir(transacciones))
                tres = diag(construir(transacciones * 3))
                for r in uno.resultados:
                    if r.regla != "R2" or r.estado == "abstenida":
                        continue
                    otro = next(x for x in tres.resultados if x.id == r.id)
                    self.assertEqual((r.terminos[0].valor, r.estadisticos["m_tilde"]), (otro.terminos[0].valor, otro.estadisticos["m_tilde"]))
                self.assertEqual([(a.u, a.v, a.ex) for a in uno.aristas], [(a.u, a.v, a.ex) for a in tres.aristas])

    def test_p5_el_orden_de_los_registros_no_cambia_el_informe(self):
        for semilla in SEMILLAS:
            with self.subTest(semilla=semilla):
                s = construir(plan(semilla))
                primero = a_json(diagnosticar(s.leida(), commit=None))
                barajados = list(s.spans)
                random.Random(semilla).shuffle(barajados)
                self.assertEqual(a_json(diagnosticar(s.leida(barajados), commit=None)), primero)

    def test_p6_los_duplicados_identicos_no_cambian_ninguna_magnitud(self):
        if __package__ and "." in __package__:
            from ..modelo.observacion import ObservacionLeida, Span
            from ..modelo.tipos import desde_json
        else:
            from modelo.observacion import ObservacionLeida, Span
            from modelo.tipos import desde_json
        s = construir(plan(1))
        leida = s.leida()
        duplicada = ObservacionLeida(leida.documento, leida.spans + tuple(desde_json(Span, x) for x in s.spans[:50]), (), (), None)
        uno, dos = diagnosticar(leida, commit=None), diagnosticar(duplicada, commit=None)
        self.assertEqual(a_json(uno)["resultados"], a_json(dos)["resultados"])
        self.assertEqual(dos.calidad.descartes["duplicados"], 50)


class NoCircularidadTests(unittest.TestCase):
    def observacion(self, perturbar=None):
        s = Sintetica()
        for _ in range(30):
            s.transaccion("GET /a", [Llamada("u", "GET /u", [Llamada("v", "GET /v/{id}", veces=2)]), Llamada("w", "GET /w/{id}", veces=3)])
        for servicio, uso in (("front", 40_000), ("u", 6_000), ("v", 5_000), ("w", 2_000)):
            s.metrica("meseta", servicio, uso, limite=1000)
        s.declarar(operacional=SIN_POLITICAS)
        if perturbar:
            perturbar(s)
        return diag(s)

    def test_p7_cpu_memoria_y_contadores_no_cambian_lo_emitido_salvo_g1(self):
        base = self.observacion()
        emitidas = {r.id for r in base.resultados if r.estado == "emitida"}
        self.assertIn("R1|u->v", emitidas)

        def escalar(s):
            for m in s.metricas:
                m["cpu"]["usage_usec"]["fin"] *= 7

        def permutar(s):
            usos = [m["cpu"]["usage_usec"]["fin"] for m in s.metricas]
            for m, uso in zip(s.metricas, reversed(usos)):
                m["cpu"]["usage_usec"]["fin"] = uso

        def anular(s):
            for m in s.metricas:
                m["cpu"]["usage_usec"]["fin"] = 0

        def saturar(s):
            for m in s.metricas:
                m["cpu"]["nr_throttled"]["fin"] = 50

        for nombre, perturbacion in (("escalar", escalar), ("permutar", permutar), ("anular", anular), ("saturar", saturar)):
            with self.subTest(perturbacion=nombre):
                otro = self.observacion(perturbacion)
                emitidas_o = {r.id for r in otro.resultados if r.estado == "emitida"}
                visibles = lambda i: {r.id for r in i.resultados if r.estado in ("emitida", "bloqueada")}  # noqa: E731
                self.assertEqual(visibles(otro), visibles(base))
                self.assertTrue(emitidas_o <= emitidas)
                self.assertTrue(all(x.startswith("R1|") for x in emitidas - emitidas_o))


    def test_p7_la_latencia_no_cambia_lo_emitido_en_r1_a_r4(self):
        """P7 con la latencia (enmienda E9): escalar las duraciones no cambia R1–R4; h y h_inter quedan fuera."""
        base = self.observacion()

        def lentas(s):
            for span in s.spans:
                span["duracion_us"] = span["duracion_us"] * 3 // 2

        otro = self.observacion(lentas)
        visibles = lambda i: {r.id: r.estado for r in i.resultados if r.regla in ("R1", "R2", "R3", "R4")}  # noqa: E731
        self.assertEqual(visibles(otro), visibles(base))


class FronteraTests(unittest.TestCase):
    """P8: valor = umbral satisface el predicado con margen exactamente 0."""

    def test_r2_y_r1_en_la_frontera(self):
        s = Sintetica()
        for i in range(30):
            s.transaccion("GET /a", [Llamada("u", "GET /u", [Llamada("v", "GET /v/{id}", veces=2 if i % 2 else 1)])])
        resultados = {r.id: r for r in diag(s).resultados}
        r2 = resultados["R2|GET /a|u->v"]
        self.assertEqual((r2.estado, r2.terminos[0].valor, r2.terminos[0].margen), ("emitida", "1/2", "0"))
        r1 = resultados["R1|u->v"]
        self.assertEqual((r1.terminos[0].valor, r1.terminos[0].margen, r1.terminos[0].verdad), ("1/2", "0", True))

    def test_r3_en_la_frontera(self):
        s = Sintetica()
        s.sondeo("t", "e", "GET /e", 15_000_000, 2_000_000, 600_000_000)  # 40 en 600 s
        s.sondeo("t", "e", "GET /e", 30_000_000, 612_000_000, 671_000_000)  # 2 en 60 s
        s.declarar(operacional=SIN_POLITICAS)
        r3 = next(r for r in diag(s).resultados if r.id == "R3|t->e|GET /e")
        self.assertEqual([(t.valor, t.margen) for t in r3.terminos], [("2", "0"), ("1/2", "0")])
        self.assertEqual(r3.estado, "emitida")

    def test_r5_en_la_frontera(self):
        s = Sintetica()
        for i in range(40):
            s.transaccion("GET /a", [Llamada("cat", "GET /c", clave=f"k{i % 20}", huella="h")], inicio=2_000_000 + i * 1_000_000, instancia="f")
        s.declarar(
            tolerancia_obsolescencia=[{"proveedor": "cat", "punto_de_acceso": "GET /c", "tolerancia_s": 600.0, "clave_completa": True, "origen": "operador"}],
            operacional=SIN_POLITICAS,
        )
        r5 = next(r for r in diag(s).resultados if r.id == "R5|front->cat|GET /c")
        self.assertEqual((r5.estado, r5.terminos[0].valor, r5.terminos[0].margen), ("emitida", "1/2", "0"))


class AbstencionNoSilenciosaTests(unittest.TestCase):
    def test_p9_todo_candidato_tiene_estado_y_sin_candidatos_se_declara(self):
        s = Sintetica()
        s.transaccion("GET /health", [Llamada("orders", "GET /x")])
        informe = diag(s)
        self.assertTrue(informe.evaluable.valor)
        self.assertEqual(informe.resultados, [])
        self.assertTrue(any(a.startswith("sin candidatos: ") and "trazas_salud" in a for a in informe.advertencias))

    def test_p9_fuente_truncada_no_es_una_abstencion(self):
        s = construir(plan(0))
        s.documento["fuentes"][0]["truncada"] = True
        informe = diag(s)
        self.assertFalse(informe.evaluable.valor)
        self.assertIsNone(informe.resultados)

    def test_p9_estados_completos(self):
        for semilla in SEMILLAS:
            informe = diag(construir(plan(semilla)))
            for r in informe.resultados:
                with self.subTest(semilla=semilla, candidato=r.id):
                    self.assertIn(r.estado, ("emitida", "no_emitida", "abstenida", "bloqueada"))
                    if r.estado == "no_emitida":
                        self.assertTrue(any(t.verdad is False and t.margen is not None and Fraction(t.margen) < 0 for t in r.terminos))


if __name__ == "__main__":
    unittest.main()
