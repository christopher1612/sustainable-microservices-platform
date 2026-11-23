"""Prioridad: peso por exposición, empates, energía y carbono como columnas, hotspots (03)."""

import unittest

from .apoyo_pruebas import Llamada, Sintetica
from .diagnostico import diagnosticar

VENTANAS = [
    {"id": f"m{j}", "tramo": "meseta", "inicio_us": 1_000_000 + j * 100_000_000, "fin_us": 1_000_000 + (j + 1) * 100_000_000, "trazado": True}
    for j in range(3)
]


def observacion(cpu=None, alpha=None, factor=None, ventanas=VENTANAS):
    """30 transacciones con dos repeticiones (orders → user ×3, front → cat ×2) y CPU por servicio y ventana."""
    s = Sintetica(ventanas=ventanas)
    for i in range(30):
        inicio = ventanas[i % len(ventanas)]["inicio_us"] + 1000 + (i // len(ventanas)) * 100_000
        s.transaccion(
            "POST /orders",
            [Llamada("orders", "POST /orders", [Llamada("user", "GET /customers/{id}", veces=3), Llamada("carts", "GET /carts/1")]), Llamada("cat", "GET /cat/{id}", veces=2)],
            inicio=inicio,
        )
    cpu = cpu or {"front": 40_000, "orders": 6_000, "user": 5_000, "carts": 7_000, "cat": 1_000}
    for ventana in ventanas:
        for servicio, uso in cpu.items():
            s.metrica(ventana["id"], servicio, uso * 10)
    declaraciones = {}
    if alpha is not None:
        declaraciones["alpha"] = alpha
    if factor is not None:
        declaraciones["factor_emision"] = factor
    if declaraciones:
        s.declarar(**declaraciones)
    return s


class PrioridadTests(unittest.TestCase):
    def test_peso_por_exposicion_y_orden(self):
        informe = diagnosticar(observacion().leida(), commit=None)
        self.assertEqual(informe.prioridad.estado, "calculada")
        self.assertEqual(informe.prioridad.ventanas_diagnostico, ["m0", "m1", "m2"])
        orden = {f.resultado_id: f for f in informe.prioridad.orden}
        user = orden["R2|POST /orders|orders->user"]
        cat = orden["R2|POST /orders|front->cat"]
        # W = (γ_u·C_u + γ_v·C_v) / C_ns, con C por unidad funcional (10 unidades por ventana)
        # orders → user: γ_u = 3/4 (3 de 4 salientes de orders), γ_v = 1: (0,75·6000 + 5000) / 59000
        self.assertAlmostEqual(user.W.mediana, (0.75 * 6000 + 5000) / 59000, places=6)
        # front → cat: γ_u = 2/3 (2 de 3 salientes de front), γ_v = 1: (2/3·40000 + 1000) / 59000
        self.assertAlmostEqual(cat.W.mediana, (2 / 3 * 40000 + 1000) / 59000, places=6)
        self.assertEqual((cat.rango, user.rango), (1, 2))
        self.assertEqual(user.componentes["gamma_u"], {"orders": "3/4"})

    def test_peso_de_r1_biblioteca(self):
        """03 §3.2, E19: todos los consumidores de v en el término del consumidor, γ_x = c(x → v)/salientes(x), y γ_v = 1."""
        s = Sintetica(ventanas=VENTANAS)
        for i in range(30):
            inicio = VENTANAS[i % 3]["inicio_us"] + 1000 + (i // 3) * 100_000
            s.transaccion(
                "POST /orders",
                [Llamada("orders", "POST /orders", [Llamada("user", "GET /customers/{id}", veces=3), Llamada("carts", "GET /carts/1")]),
                 Llamada("cat", "GET /cat/{id}", veces=2, hijas=[Llamada("user", "GET /customers/{id}")])],
                inicio=inicio,
            )
        for ventana in VENTANAS:
            for servicio, uso in {"front": 40_000, "orders": 6_000, "user": 5_000, "carts": 7_000, "cat": 1_000}.items():
                s.metrica(ventana["id"], servicio, uso * 10)
        s.declarar(sin_estado=[{"servicio": "user", "declarado": True, "origen": "operador"}], operacional={"sin_politicas_operacionales": True, "origen": "operador"})
        informe = diagnosticar(s.leida(), commit=None)
        resultado = next(r for r in informe.resultados if r.id == "R1|orders->user")
        self.assertEqual((resultado.estado, resultado.calificadores["variante"]), ("emitida", "biblioteca"))
        fila = next(f for f in informe.prioridad.orden if f.resultado_id == "R1|orders->user")
        # cat llama a user en todas sus salientes (γ = 1); orders, en 3 de 4 (γ = 3/4); γ_v = 1.
        self.assertEqual((fila.componentes["gamma_u"], fila.componentes["gamma_v"]), ({"cat": "1", "orders": "3/4"}, "1"))
        self.assertAlmostEqual(fila.W.mediana, (1000 + 0.75 * 6000 + 5000) / 59000, places=6)

    def test_la_prioridad_no_cambia_lo_emitido(self):
        """P7 en la capa de prioridad: el conjunto emitido no depende del CPU."""
        uno = diagnosticar(observacion().leida(), commit=None)
        otro = diagnosticar(observacion(cpu={"front": 1, "orders": 90_000, "user": 1, "carts": 1, "cat": 1}).leida(), commit=None)
        estados = lambda i: {r.id: r.estado for r in i.resultados}  # noqa: E731
        self.assertEqual(estados(uno), estados(otro))
        self.assertNotEqual([f.resultado_id for f in uno.prioridad.orden], [f.resultado_id for f in otro.prioridad.orden])

    def test_empate_por_solape_y_desempate_lexicografico(self):
        """Intervalos [min, max] que se solapan forman un grupo; dentro, decide el margen relativo (m̃/m_min: 3/2 frente a 1)."""
        s = observacion(cpu={"front": 6_000, "orders": 6_000, "user": 5_000, "carts": 7_000, "cat": 5_000})
        for metrica in s.metricas:
            if metrica["servicio"] == "user":
                metrica["cpu"]["usage_usec"]["fin"] = {"m0": 20_000, "m1": 50_000, "m2": 90_000}[metrica["ventana"]]
        filas = diagnosticar(s.leida(), commit=None).prioridad.orden
        self.assertEqual({f.grupo_empate for f in filas}, {1})
        self.assertEqual([f.resultado_id for f in filas], ["R2|POST /orders|orders->user", "R2|POST /orders|front->cat"])
        self.assertEqual(filas[0].criterio_desempate, "margen_relativo")

    def test_energia_y_carbono_son_columnas_modeladas(self):
        alpha = {"w_por_nucleo": 3.08, "intervalo": [2.9, 3.2], "r2": 0.9, "ventanas_calibracion": ["otra"], "origen": "medida"}
        factor = {"valor_g_kwh": 161.6, "tipo": "medio", "fuente": "red", "anio": 2025, "url": "https://ejemplo", "origen": "operador"}
        informe = diagnosticar(observacion(alpha=alpha, factor=factor).leida(), commit=None)
        fila = next(f for f in informe.prioridad.orden if f.resultado_id == "R2|POST /orders|orders->user")
        energia = 3.08 * (0.75 * 6000 + 5000) / 1e6
        self.assertAlmostEqual(fila.energia_j_uf, energia, places=6)
        self.assertAlmostEqual(fila.carbono_ug_uf, energia * 161.6 / 3.6e6 * 1e6, places=4)

    def test_alpha_calibrado_en_las_mismas_ventanas(self):
        alpha = {"w_por_nucleo": 3.08, "intervalo": [2.9, 3.2], "r2": 0.9, "ventanas_calibracion": ["m1"], "origen": "medida"}
        informe = diagnosticar(observacion(alpha=alpha).leida(), commit=None)
        self.assertIn("energia_abstenida (calibracion_en_muestra)", informe.prioridad.motivos)
        self.assertTrue(all(f.energia_j_uf is None for f in informe.prioridad.orden))
        self.assertTrue(all(f.W is not None for f in informe.prioridad.orden))

    def test_sin_metricas_la_recomendacion_se_emite_sin_prioridad(self):
        s = observacion()
        s.metricas = []
        informe = diagnosticar(s.leida(), commit=None)
        self.assertEqual(informe.prioridad.estado, "abstenida")
        self.assertIn("sin_cpu_stat", informe.prioridad.motivos)
        self.assertEqual(sorted(f.resultado_id for f in informe.prioridad.orden), sorted(r.id for r in informe.resultados if r.estado == "emitida"))
        self.assertTrue(all(f.W is None for f in informe.prioridad.orden))

    def test_menos_de_tres_ventanas(self):
        informe = diagnosticar(observacion(ventanas=VENTANAS[:2]).leida(), commit=None)
        self.assertEqual(informe.prioridad.estado, "abstenida")
        self.assertTrue(informe.prioridad.motivos[0].startswith("menos_de_3_ventanas"))

    def test_peso_no_calculable_sin_cpu_de_un_servicio_afectado(self):
        s = observacion()
        s.metricas = [m for m in s.metricas if m["servicio"] != "cat"]
        informe = diagnosticar(s.leida(), commit=None)
        fila = next(f for f in informe.prioridad.orden if f.resultado_id == "R2|POST /orders|front->cat")
        self.assertIsNone(fila.W)
        self.assertEqual(fila.componentes["peso_no_calculable"], ["cat"])
        self.assertEqual(fila.rango, len(informe.prioridad.orden))

    def test_preferencia_declarada_en_la_observacion(self):
        """R1 y R2 emitidas sobre la misma arista empatan; la preferencia de la observación (05 §5.3) sustituye a la del catálogo."""

        def orden(preferencia=None):
            s = observacion()
            s.declarar(operacional={"sin_politicas_operacionales": True, "origen": "operador"})
            if preferencia:
                s.declarar(preferencia={"orden": preferencia, "origen": "operador"})
            informe = diagnosticar(s.leida(), commit=None)
            ids = [f.resultado_id for f in informe.prioridad.orden if "orders->user" in f.resultado_id]
            alternativas = next(r for r in informe.resultados if r.id == "R1|orders->user").calificadores["alternativas"]
            return ids, alternativas

        self.assertEqual(orden(), (["R2|POST /orders|orders->user", "R1|orders->user"], ["R2|POST /orders|orders->user"]))
        self.assertEqual(orden(["R1", "R2"])[0], ["R1|orders->user", "R2|POST /orders|orders->user"])

    def test_hotspots(self):
        informe = diagnosticar(observacion().leida(), commit=None)
        en_H = {h.servicio: h for h in informe.hotspots if h.en_H}
        self.assertEqual(set(en_H), {"front"})
        self.assertEqual(en_H["front"].etiqueta, "tocado")
        carts = next(h for h in informe.hotspots if h.servicio == "carts")
        self.assertEqual((carts.en_H, carts.etiqueta), (False, "sin_causa_comunicacional"))

    def test_las_ventanas_de_prioridad_son_las_de_trazado_apagado_si_las_hay(self):
        ventanas = VENTANAS + [
            {"id": f"d{j}", "tramo": "meseta", "inicio_us": 400_000_000 + j * 10_000_000, "fin_us": 410_000_000 + j * 10_000_000, "trazado": False}
            for j in range(3)
        ]
        s = observacion(ventanas=ventanas)
        s.documento["unidad_funcional"]["conteo_externo"] = [{"ventana": f"d{j}", "conteo": 10, "fuente": "locust"} for j in range(3)]
        informe = diagnosticar(s.leida(), commit=None)
        self.assertEqual(informe.prioridad.ventanas_diagnostico, ["d0", "d1", "d2"])
        self.assertNotIn("medido_con_trazado", informe.prioridad.motivos)


if __name__ == "__main__":
    unittest.main()
