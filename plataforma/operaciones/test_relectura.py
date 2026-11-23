"""Reproducción de la relectura exploratoria (06) con el motor por operación.

El oráculo es ``documentacion/mejora/analisis/especificacion/resultados/relectura.json``, un cálculo
exploratorio de referencia. Sobre las observaciones que produce el adaptador heredado desde
``documentacion/solucion`` (con las declaraciones de la relectura, ``operaciones.relectura``), el
motor debe dar las mismas magnitudes y los mismos estados. Las diferencias que sí existen están
explicadas en ``documentacion/mejora/plataforma/f2f3-cierre.md`` y se comprueban aquí tal como
son, para que no cambien sin que se note:

- R3: la especificación hace candidato a todo (u, v, ep) con llamadas en la meseta (01 §1.5); la
  relectura solo listaba los alcances con llamadas en el silencio. Con cero llamadas en el silencio
  el motor da ``no_emitida`` por ``n_s`` (la relectura: «sin candidatos»).
- R5 en Online Boutique: con los métodos de lectura declarados, ``GetCart`` y ``GetQuote`` tienen
  escrituras observadas al mismo servicio (``EmptyCart``, ``AddItem``, ``ShipOrder``) y el motor da
  ``no_emitida`` por ``W > 0`` aunque falten clave y huella (E2); la relectura no calculó ``W``.
- R2 de la celda 1/1 de Online Boutique, pago: el motor nombra ``pocas_trazas`` y además
  ``calidad_de_trazas`` (``inc_o = 1/2``); la relectura solo comprobaba la calidad en factibilidad.
"""

import json
import unittest
from fractions import Fraction
from pathlib import Path

if __package__ and "." in __package__:
    from ..catalogo import cargar_catalogo
    from ..modelo.observacion import ObservacionLeida
else:
    from catalogo import cargar_catalogo
    from modelo.observacion import ObservacionLeida

from . import relectura
from .diagnostico import diagnosticar
from .magnitudes import Medidas, presentacion, simular_cache
from .trazas import admitir

ORACULO = Path(__file__).resolve().parents[2] / "documentacion/mejora/analisis/especificacion/resultados/relectura.json"


def _leida(documento, spans):
    return ObservacionLeida(documento, tuple(spans), (), (), None)


def _decision(resultado):
    if resultado.estado == "abstenida":
        return "abstenida:" + ";".join(r.split(" ")[0] for r in resultado.requisitos_faltantes)
    return resultado.estado


def _coincide_decision(oraculo, motor):
    """La decisión del oráculo coincide si el estado es el mismo y sus motivos están entre los del motor."""
    estado, _, motivos = oraculo.partition(":")
    estado_m, _, motivos_m = motor.partition(":")
    return estado == estado_m and set(filter(None, motivos.split(";"))) <= set(motivos_m.split(";"))


class _Base(unittest.TestCase):
    maxDiff = None
    oraculo = json.loads(ORACULO.read_text(encoding="utf-8"))
    catalogo = cargar_catalogo()

    @classmethod
    def preparar(cls, celdas):
        cls.informes, cls.medidas = {}, {}
        for clave, documento, spans in celdas:
            leida = _leida(documento, spans)
            cls.informes[clave] = diagnosticar(leida, cls.catalogo, commit=None)
            cls.medidas[clave] = Medidas(documento, admitir(leida), presentacion(cls.catalogo))

    def resultados(self, clave):
        return {r.id: r for r in self.informes[clave].resultados}

    def comparar_linea_base(self, clave, oraculo, diferencias):
        informe = self.informes[clave]
        kn = {(f.u, f.v): f for f in informe.linea_base.k_n if f.magnitud == "llamadas"}
        for fila in oraculo["aristas"]:
            u, v = fila["arista"].split("->")
            motor = kn.get((u, v))
            if motor is None or motor.p != fila["p"]["exacto"].replace("/1", "") and Fraction(motor.p) != Fraction(fila["p"]["exacto"]):
                diferencias.append((clave, "k/n p", fila["arista"], fila["p"]["exacto"], motor and motor.p))
                continue
            if [Fraction(k) for k in motor.k_superados] != [Fraction(k) for k in fila["k_superados"]]:
                diferencias.append((clave, "k/n k", fila["arista"], fila["k_superados"], motor.k_superados))
        elige = sorted(f"{e.u}->{e.v}" for e in informe.linea_base.ingenua.elige)
        if elige != oraculo["ingenua"]["elige"] or informe.linea_base.ingenua.eleccion_unica != oraculo["ingenua"]["eleccion_unica"]:
            diferencias.append((clave, "ingenua", oraculo["ingenua"], elige))

    def comparar_multiplicidad(self, clave, ident, oraculo, resultado, diferencias):
        e = resultado.estadisticos
        c = resultado.calificadores
        pares = [
            ("distribucion", oraculo["distribucion"], e["distribucion_M_t"]),
            ("m_tilde", oraculo["m_tilde"], e["m_tilde"]),
            ("margen_m", oraculo["margen_m"], e["margen_m"]),
            ("variante", oraculo["variante"], c["variante"]),
            ("frontera_incierta", oraculo["frontera_incierta"], e["frontera_incierta"]),
            ("clase", (oraculo["clase_temporal"] or {}).get("por_clase"), (c["clase_temporal"] or {}).get("por_clase")),
            ("predominante", (oraculo["clase_temporal"] or {}).get("predominante"), (c["clase_temporal"] or {}).get("predominante")),
        ]
        termino = resultado.terminos[0]
        if oraculo["f_rep_m2"] is not None and termino.valor is not None:
            pares.append(("f_rep", Fraction(oraculo["f_rep_m2"]["exacto"]), Fraction(termino.valor)))
        if resultado.estado != "abstenida" and oraculo["margen_f"] is not None:
            pares.append(("margen_f", Fraction(oraculo["margen_f"]["exacto"]), Fraction(termino.margen)))
        for nombre, esperado, obtenido in pares:
            if esperado != obtenido:
                diferencias.append((clave, ident, nombre, esperado, obtenido))
        w_o, w_m = oraculo["wilson_f_rep"], e["wilson_f_rep"]
        if w_o and (abs(w_o[0] - w_m[0]) > 0.001 or abs(w_o[1] - w_m[1]) > 0.001):
            diferencias.append((clave, ident, "wilson", w_o, w_m))
        if not _coincide_decision(oraculo["decision"], _decision(resultado)):
            diferencias.append((clave, ident, "decision", oraculo["decision"], _decision(resultado)))


class SockShopTests(_Base):
    @classmethod
    def setUpClass(cls):
        cls.preparar(relectura.sock_shop())
        cls.celdas = {f"{c['condicion']}/{c['usuarios']}": c for c in cls.oraculo["sockshop"]["celdas"]}

    def test_punto_de_control(self):
        """3 llamadas orders → user por pedido en 450 de 450 trazas originales y 1 tras R2; R2 con márgenes 1 y 1/2."""
        for clave in self.informes:
            condicion = clave.split("/")[0]
            r2 = self.resultados(clave)["R2|POST /orders|orders->user"]
            with self.subTest(celda=clave):
                if condicion == "r2":
                    self.assertEqual(r2.estadisticos["distribucion_M_t"], {"1": 150})
                    self.assertEqual(r2.estado, "no_emitida")
                    self.assertEqual(r2.terminos[0].margen, "-1/2")
                else:
                    self.assertEqual(r2.estadisticos["distribucion_M_t"], {"3": 150})
                    self.assertEqual(r2.estado, "emitida")
                    self.assertEqual((r2.estadisticos["margen_m"], r2.terminos[0].margen), (1, "1/2"))
                    self.assertEqual(r2.calificadores["variante"], "composicion")
                    self.assertTrue(r2.calificadores["por_declaracion"])

    def test_magnitudes_y_estados(self):
        diferencias = []
        for clave, celda in self.celdas.items():
            resultados = self.resultados(clave)
            for arista, bloque in celda["aristas"].items():
                u, v = arista.split("->")
                self.comparar_multiplicidad(clave, arista, bloque, resultados[f"R2|POST /orders|{u}->{v}"], diferencias)
                self._bytes(clave, u, v, bloque["bytes"], resultados, diferencias)
            self.comparar_linea_base(clave, celda["linea_base"], diferencias)
        self.assertEqual(diferencias, [])

    def _bytes(self, clave, u, v, bloques, resultados, diferencias):
        for nombre, bloque in bloques.items():
            metodo, ruta, direccion = nombre.split(" ")
            resultado = resultados.get(f"R4|{u}->{v}|{metodo} {ruta}|{direccion}")
            if bloque["estado"].startswith("no_candidato"):
                if resultado is not None:
                    diferencias.append((clave, nombre, "debería no ser candidato", resultado.estado))
                continue
            if resultado is None or resultado.estadisticos["beta"] != bloque["beta"] or not _coincide_decision(bloque["estado"].split(":")[0], resultado.estado):
                diferencias.append((clave, nombre, bloque["beta"], bloque["estado"], resultado and (resultado.estadisticos["beta"], resultado.estado)))

    def test_r4_no_emitida_por_el_tamano_sin_necesitar_la_proyeccion(self):
        """Evaluación trivalente (E2): β < β_min decide no_emitida aunque falte la proyección."""
        r4 = self.resultados("original/10")["R4|orders->user|GET /customers/{id}|respuesta"]
        self.assertEqual(r4.estado, "no_emitida")
        beta, u_frac = r4.terminos
        self.assertEqual((beta.valor, beta.margen, beta.verdad), ("389", "-1059", False))
        self.assertIsNone(u_frac.verdad)

    def test_r5_tasa_de_acierto_con_las_tolerancias_de_la_relectura(self):
        """h, h_inter, δ y aciertos de la simulación de caché coinciden por punto de acceso y τ."""
        diferencias = []
        for clave, celda in self.celdas.items():
            alcances = self.medidas[clave].alcances_punto()
            for arista, bloque in celda["aristas"].items():
                u, v = arista.split("->")
                for ep, r5 in bloque["r5"].items():
                    lecturas = [ll for ll in alcances[(u, v, ep)] if ll.lectura]
                    for tau, esperado in r5["por_tau"].items():
                        if tau == "sin_caducidad":
                            continue
                        obtenido = simular_cache(lecturas, int(tau[:-1]) * 10**6)
                        for campo in ("h", "h_inter", "delta"):
                            e = None if esperado[campo] is None else Fraction(esperado[campo]["exacto"])
                            if e != obtenido[campo]:
                                diferencias.append((clave, ep, tau, campo, e, obtenido[campo]))
                        for campo in ("aciertos_intra", "claves_distintas", "lecturas"):
                            if esperado[campo] != obtenido[campo]:
                                diferencias.append((clave, ep, tau, campo, esperado[campo], obtenido[campo]))
        self.assertEqual(diferencias, [])

    def test_r5_abstenida_por_g5_y_cobertura(self):
        for clave in self.informes:
            for id_, resultado in self.resultados(clave).items():
                if resultado.regla == "R5":
                    motivos = [r.split(" ")[0] for r in resultado.requisitos_faltantes]
                    with self.subTest(celda=clave, alcance=id_):
                        self.assertEqual(resultado.estado, "abstenida")
                        self.assertIn("tolerancia_no_declarada", motivos)
                        self.assertIn("cobertura_de_llamadores", motivos)

    def test_r1_abstenida_por_cobertura_de_llamadores(self):
        for clave in self.informes:
            r1 = self.resultados(clave)["R1|orders->user"]
            with self.subTest(celda=clave):
                if clave.startswith("r2"):
                    self.assertEqual(r1.estado, "no_emitida")
                else:
                    self.assertEqual(r1.estado, "abstenida")
                    self.assertIn("cobertura_de_llamadores", r1.requisitos_faltantes)

    def test_r3_sin_llamadas_en_el_silencio(self):
        """Diferencia declarada: la relectura decía «sin candidatos»; el motor da no_emitida por n_s = 0."""
        for clave in self.informes:
            for resultado in self.resultados(clave).values():
                if resultado.regla == "R3":
                    with self.subTest(celda=clave, alcance=resultado.id):
                        self.assertEqual(resultado.estado, "no_emitida")
                        self.assertEqual((resultado.terminos[0].valor, resultado.terminos[0].margen), ("0", "-2"))


class OnlineBoutiqueTests(_Base):
    @classmethod
    def setUpClass(cls):
        cls.preparar(relectura.online_boutique())
        cls.celdas = {f"{c['nivel']}/{c['repeticion']}": c for c in cls.oraculo["boutique_campana"]["celdas"]}

    def test_operaciones_huerfanas_y_no_nominales(self):
        diferencias = []
        for clave, celda in self.celdas.items():
            informe = self.informes[clave]
            medidas = self.medidas[clave]
            por_tipo = {op: len(o.raiz) for op, o in medidas.operaciones.items()}
            por_tipo["huerfana"] = sum(1 for t in medidas.trazas_meseta if t.estado == "huerfana")
            if por_tipo != celda["por_tipo"]:
                diferencias.append((clave, "por_tipo", celda["por_tipo"], por_tipo))
            if informe.calidad.trazas.no_nominales != celda["no_nominales"]:
                diferencias.append((clave, "no_nominales", celda["no_nominales"], informe.calidad.trazas.no_nominales))
            orf = {f"{f.u}->{f.v}": f.valor for f in informe.calidad.orf}
            esperado = {a: x["exacto"].replace("/1", "") for a, x in celda["orf"].items()}
            if orf != esperado:
                diferencias.append((clave, "orf", esperado, orf))
            operaciones = {o.id: o for o in informe.operaciones}
            for op, bloque in celda["operaciones"].items():
                if operaciones[op].N_o != bloque["N_o"] or Fraction(operaciones[op].inc_o) != Fraction(bloque["inc_o"]["exacto"]):
                    diferencias.append((clave, op, "N_o/inc_o", bloque["N_o"], operaciones[op].N_o))
        self.assertEqual(diferencias, [])

    def test_magnitudes_y_estados(self):
        diferencias = []
        for clave, celda in self.celdas.items():
            resultados = self.resultados(clave)
            for op, bloque in celda["operaciones"].items():
                for arista, b in bloque["aristas"].items():
                    resultado = resultados.get(f"R2|{op}|{arista}")
                    if resultado is None:
                        diferencias.append((clave, op, arista, "sin resultado"))
                        continue
                    self.comparar_multiplicidad(clave, f"{op} {arista}", b, resultado, diferencias)
            self.comparar_linea_base(clave, celda["linea_base"], diferencias)
        self.assertEqual(diferencias, [])

    def test_emisiones_de_06_4(self):
        """Celdas 1/x: 2 emisiones; 5/x y 10/2: 5; 10/1: 9 (06 §6.4)."""
        esperadas = {"1/1": 2, "1/2": 2, "5/1": 5, "5/2": 5, "10/1": 9, "10/2": 5}
        for clave, n in esperadas.items():
            emitidas = [r.id for r in self.informes[clave].resultados if r.estado == "emitida"]
            with self.subTest(celda=clave):
                self.assertEqual(len(emitidas), n, emitidas)
                self.assertTrue(all(i.startswith("R2|") for i in emitidas))

    def test_checkout_catalogo_en_la_frontera(self):
        """checkoutservice → productcatalogservice en 10/1: f_rep = 17/33, emitida con frontera_incierta (H7)."""
        r2 = self.resultados("10/1")["R2|POST /cart/checkout|checkoutservice->productcatalogservice"]
        self.assertEqual((r2.estado, r2.terminos[0].valor, r2.terminos[0].margen), ("emitida", "17/33", "1/66"))
        self.assertTrue(r2.estadisticos["frontera_incierta"])
        self.assertEqual(r2.calificadores["variante"], "lote")

    def test_incluye_escritura_en_checkout(self):
        """E3: las composiciones de checkout con EmptyCart y ShipOrder llevan incluye_escritura; los lotes de lectura no."""
        resultados = self.resultados("10/1")
        self.assertTrue(resultados["R2|POST /cart/checkout|checkoutservice->cartservice"].calificadores["incluye_escritura"])
        self.assertTrue(resultados["R2|POST /cart/checkout|checkoutservice->shippingservice"].calificadores["incluye_escritura"])
        self.assertFalse(resultados["R2|GET /product/{id}|frontend->productcatalogservice"].calificadores["incluye_escritura"])

    def test_propagacion_rota_local_a_la_arista(self):
        """checkoutservice → currencyservice solo en huérfanas: abstenida por propagacion_rota sin abstener lo demás."""
        for clave in self.informes:
            resultados = self.resultados(clave)
            with self.subTest(celda=clave):
                for id_ in ("R2|-|checkoutservice->currencyservice", "R1|checkoutservice->currencyservice"):
                    self.assertEqual(resultados[id_].estado, "abstenida")
                    self.assertTrue(resultados[id_].requisitos_faltantes[0].startswith("propagacion_rota"))
                self.assertIn("emitida", {r.estado for r in resultados.values()})

    def test_r3_r4_r5_como_en_06_4(self):
        """R3: nada en el silencio salvo telemetría; R4: sin tamaños; R5: sin clave ni huella."""
        for clave in self.informes:
            for resultado in self.informes[clave].resultados:
                with self.subTest(celda=clave, alcance=resultado.id):
                    motivos = [r.split(" ")[0] for r in resultado.requisitos_faltantes]
                    if resultado.regla == "R3":
                        self.assertEqual(resultado.estado, "no_emitida")
                    elif resultado.regla == "R4":
                        self.assertEqual(resultado.estado, "abstenida")
                        self.assertIn("tamanos_incompletos", motivos)
                    elif resultado.regla == "R5" and resultado.estado == "no_emitida":
                        # Escrituras observadas al mismo servicio gRPC (EmptyCart, AddItem, ShipOrder): W > 0
                        # falsea el predicado aunque falten la clave y la huella (E2). La relectura no miró W.
                        w = next(t for t in resultado.terminos if t.nombre == "W = 0")
                        self.assertIs(w.verdad, False)
                        self.assertGreater(Fraction(w.valor), 0)
                    elif resultado.regla == "R5":
                        self.assertEqual(resultado.estado, "abstenida")
                        self.assertIn("clave_de_lectura", motivos)
                        self.assertIn("huella_de_respuesta", motivos)


class FactibilidadTests(_Base):
    """Las 985 trazas con árbol de Online Boutique (06 §6.5): admisión, activaciones, cobertura y exclusividad."""

    @classmethod
    def setUpClass(cls):
        documento, spans = relectura.boutique_factibilidad()
        cls.preparar([("factibilidad", documento, spans)])
        cls.f = cls.oraculo["boutique_factibilidad"]

    def test_admision(self):
        calidad = self.informes["factibilidad"].calidad
        self.assertEqual(calidad.trazas.leidas, self.f["trazas_leidas"])
        self.assertEqual((calidad.trazas.admitidas - calidad.trazas.huerfanas, calidad.trazas.huerfanas, calidad.trazas.ambiguas), (164, 8, 0))
        self.assertEqual((calidad.trazas.incompletas, calidad.trazas.no_nominales, calidad.inc_W), (0, 0, "0"))
        self.assertEqual([(o.u, o.v, o.valor) for o in calidad.orf], [("checkoutservice", "currencyservice", "1")])
        # Diferencias declaradas (f2f3-cierre §4): las raíces extra de hoja se cuentan solo en trazas con raíz
        # (la relectura sumaba también una por cada huérfana) y las sondas gRPC de salud descartan su traza
        # entera (la relectura las contaba como trazas vacías); el total de trazas descartadas es el mismo.
        self.assertEqual(calidad.raices_extra_hoja, self.f["raices_extra_hoja"] - 8)
        descartadas = calidad.descartes["trazas_salud"] + calidad.descartes["trazas_vacias"]
        self.assertEqual(descartadas, self.f["descartes"]["trazas_salud"] + self.f["descartes"]["trazas_vacias_tras_descartes"])

    def test_operaciones_multiplicidad_y_estados(self):
        diferencias = []
        operaciones = {o.id: o for o in self.informes["factibilidad"].operaciones}
        resultados = self.resultados("factibilidad")
        for op, bloque in self.f["operaciones"].items():
            if operaciones[op].N_o != bloque["N_o"]:
                diferencias.append((op, "N_o", bloque["N_o"], operaciones[op].N_o))
            for arista, b in bloque["aristas"].items():
                resultado = resultados[f"R2|{op}|{arista}"]
                self.comparar_multiplicidad("factibilidad", f"{op} {arista}", b, resultado, diferencias)
                if b["R_t"]["distribucion"] != resultado.estadisticos["distribucion_R_t"]:
                    diferencias.append((op, arista, "R_t", b["R_t"]["distribucion"], resultado.estadisticos["distribucion_R_t"]))
        self.assertEqual(diferencias, [])

    def test_cobertura_y_exclusividad(self):
        aristas = {(a.u, a.v): a for a in self.informes["factibilidad"].aristas}
        for v, x in self.f["exclusividad"].items():
            for u, llamadas in x["llamadas_entrantes"].items():
                with self.subTest(arista=f"{u}->{v}"):
                    arista = aristas[(u, v)]
                    self.assertEqual(arista.llamadas, llamadas)
                    self.assertEqual(arista.consumidores_v, x["consumidores"])
                    cob = None if arista.cob_v is None else Fraction(arista.cob_v)
                    self.assertEqual(cob, None if x["cob"] is None else Fraction(x["cob"]["exacto"]))
                    if x["cobertura_verificada"]:
                        self.assertEqual(Fraction(arista.ex), Fraction(x["ex"][u]["exacto"]))
                    else:
                        self.assertIsNone(arista.ex)

    def test_r1(self):
        """Mismos estados que la relectura salvo donde decide la lectura conservadora de existe_operacion.

        La relectura daba no_emitida a frontend → adservice, cartservice y recommendationservice y a
        recommendationservice → productcatalogservice porque ignoraba las operaciones con pocas trazas; con
        Kleene, {falso, desconocido} es desconocido y el motor se abstiene (pocas_trazas).
        """
        conservadoras = {"frontend->adservice", "frontend->cartservice", "frontend->recommendationservice", "recommendationservice->productcatalogservice"}
        resultados = self.resultados("factibilidad")
        for arista, x in self.f["r1"].items():
            r1 = resultados[f"R1|{arista}"]
            with self.subTest(arista=arista):
                if arista in conservadoras:
                    self.assertEqual(x["estado"].split(":")[0], "no_emitida")
                    self.assertEqual(r1.estado, "abstenida")
                    self.assertTrue(any(m.startswith("pocas_trazas") for m in r1.requisitos_faltantes))
                else:
                    self.assertEqual(r1.estado, x["estado"].split(":")[0])
        self.assertEqual(resultados["R1|frontend->currencyservice"].requisitos_faltantes, ["declaracion_sin_estado"])


if __name__ == "__main__":
    unittest.main()
