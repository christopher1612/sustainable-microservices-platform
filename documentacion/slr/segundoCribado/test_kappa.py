"""Pruebas de kappa.py con datos sintéticos (no lee los cribados reales).

Ejecutar desde la raíz del repositorio:
    python3 -W error::ResourceWarning -m unittest discover -s documentacion/slr/segundoCribado -p "test_*.py"
"""

import csv
import math
import os
import random
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kappa  # noqa: E402

CAMPOS = ["clave", "id_paquete", "paquete", "anio", "doi", "titulo", "decision", "decision_detalle",
          "criterio", "fuente_criterio", "clase", "lote", "fuente_decision", "correccion",
          "fuente_correccion", "nota"]


def clave(i):
    return f"K{i:07d}"


def escribir_caso(dir_, primero, segundo, ids_segundo=None, extra_filas=None, codigos1=None, codigos2=None,
                  paquetes=None):
    """primero y segundo: listas de booleanos (pasa). Devuelve rutas (csv, lista, [md])."""
    n = len(primero)
    paquetes = paquetes or ["ola1-A"] * n
    codigos1 = codigos1 or ["no registrado"] * n
    codigos2 = codigos2 or ["CE3"] * n
    ruta_csv = os.path.join(dir_, "registro.csv")
    with open(ruta_csv, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS)
        w.writeheader()
        for i in range(n):
            w.writerow({"clave": clave(i), "id_paquete": f"WA{i:02d}", "paquete": paquetes[i],
                        "titulo": f"Título {i}", "decision": "pasa" if primero[i] else "no pasa",
                        "decision_detalle": "incluir" if primero[i] else "excluir",
                        "criterio": "no aplica" if primero[i] else codigos1[i],
                        "clase": "medición" if primero[i] else "", "fuente_decision": "x"})
    ruta_lista = os.path.join(dir_, "lista.md")
    with open(ruta_lista, "w", encoding="utf-8") as f:
        for i in range(n):
            if primero[i]:
                f.write(f"| `{clave(i)}` | Medición |\n")
    ruta_md = os.path.join(dir_, "cribado2-ola1-A.md")
    with open(ruta_md, "w", encoding="utf-8") as f:
        f.write("# Segundo cribado\n\n| id | clave | decisión | criterio | clase | evidencia | nota |\n")
        f.write("|---|---|---|---|---|---|---|\n")
        for i in range(n):
            idp = ids_segundo[i] if ids_segundo else f"WA{i:02d}"
            dec = "incluir" if segundo[i] else "excluir"
            crit = "CI3+CI4" if segundo[i] else codigos2[i]
            f.write(f"| {idp} | `{clave(i)}` | {dec} | {crit} | medición | «frase {i}» | |\n")
        for fila in extra_filas or []:
            f.write(fila + "\n")
    return ruta_csv, ruta_lista, [ruta_md]


class PruebasEstadistica(unittest.TestCase):
    def test_kappa_caso_conocido(self):
        # a=20, b=5, c=10, d=15: Po=0,7; Pe=0,5; kappa=0,4.
        m = kappa.medidas(20, 5, 10, 15)
        self.assertAlmostEqual(m["acuerdo_observado"], 0.7)
        self.assertAlmostEqual(m["kappa"], 0.4)
        self.assertAlmostEqual(m["acuerdo_positivo"], 40 / 55)
        self.assertAlmostEqual(m["acuerdo_negativo"], 30 / 45)
        self.assertAlmostEqual(m["pabak"], 0.4)

    def test_kappa_perfecto_y_azar(self):
        self.assertAlmostEqual(kappa.kappa_2x2(10, 0, 0, 10), 1.0)
        self.assertAlmostEqual(kappa.kappa_2x2(5, 5, 5, 5), 0.0)
        self.assertTrue(math.isnan(kappa.kappa_2x2(10, 0, 0, 0)))

    def test_kappa_nominal(self):
        pares = [("CE3", "CE3")] * 6 + [("CE6", "CE6")] * 2 + [("CE3", "no-CI4")] * 2
        # Po = 0,8; Pe = 0,8·0,6 + 0,2·0,2 = 0,52; kappa = 0,28/0,48.
        self.assertAlmostEqual(kappa.kappa_nominal(pares), 0.28 / 0.48)

    def test_percentil(self):
        self.assertAlmostEqual(kappa.percentil([0, 1, 2, 3, 4], 0.5), 2)
        self.assertAlmostEqual(kappa.percentil([0, 10], 0.25), 2.5)

    def test_normalizar_codigo(self):
        self.assertEqual(kappa.normalizar_codigo("`no-CI4`"), "no-CI4")
        self.assertEqual(kappa.normalizar_codigo("no CI3"), "no-CI3")
        self.assertEqual(kappa.normalizar_codigo("ce3 (dominio)"), "CE3")
        self.assertEqual(kappa.normalizar_codigo("CE3; no-CI4"), "CE3")
        self.assertEqual(kappa.normalizar_codigo("no-CI4, CE6"), "no-CI4")

    def test_normalizar_decision(self):
        self.assertEqual(kappa.normalizar_decision("**Incluir**"), "incluir")
        self.assertEqual(kappa.normalizar_decision("frontera incluir|CE4"), "frontera")
        self.assertTrue(kappa.pasa_segundo("frontera"))
        with self.assertRaises(kappa.ErrorDatos):
            kappa.normalizar_decision("tal vez")


class PruebasFlujo(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def caso_base(self, **kw):
        primero = [True] * 20 + [True] * 5 + [False] * 10 + [False] * 15
        segundo = [True] * 20 + [False] * 5 + [True] * 10 + [False] * 15
        return primero, segundo, escribir_caso(self.dir, primero, segundo, **kw)

    def test_flujo_completo(self):
        _, _, (csv_, lista, mds) = self.caso_base()
        salida = os.path.join(self.dir, "salida")
        os.mkdir(salida)
        with open(os.devnull, "w") as nulo:
            stdout, sys.stdout = sys.stdout, nulo
            try:
                rc = kappa.main(mds + ["--registro", csv_, "--lista-maestra", lista, "--salida", salida])
            finally:
                sys.stdout = stdout
        self.assertEqual(rc, 0)
        with open(os.path.join(salida, "resultados.md"), encoding="utf-8") as f:
            res = f.read()
        self.assertIn("| **Primero: pasa** | 20 | 5 | 25 |", res)
        self.assertIn("| **Primero: no pasa** | 10 | 15 | 25 |", res)
        self.assertIn("| Kappa de Cohen | 0,400 |", res)
        self.assertIn("| PABAK, 2·Po − 1 | 0,400 |", res)
        with open(os.path.join(salida, "discrepancias.md"), encoding="utf-8") as f:
            disc = f.read()
        self.assertEqual(disc.count("\n## "), 15)
        self.assertEqual(disc.count("- **Resolución de los autores:** \n"), 15)
        self.assertIn("«frase 20»", disc)  # evidencia del segundo cribado de la primera discrepancia
        with open(os.path.join(salida, "muestraAcuerdos.md"), encoding="utf-8") as f:
            muestra = f.read()
        self.assertIn("4 de 35", muestra)  # ceil(0,10 · 35) = 4
        # No sobrescribe discrepancias.md sin --forzar.
        with open(os.devnull, "w") as nulo:
            stderr, sys.stderr = sys.stderr, nulo
            try:
                rc2 = kappa.main(mds + ["--registro", csv_, "--lista-maestra", lista, "--salida", salida])
            finally:
                sys.stderr = stderr
        self.assertEqual(rc2, 2)

    def test_ic_reproducible_y_contiene_kappa(self):
        primero, segundo, (csv_, lista, mds) = self.caso_base()
        pares, _ = kappa.emparejar(kappa.leer_registro(csv_), kappa.leer_segundo(mds),
                                   kappa.leer_lista_maestra(lista))
        r1 = kappa.ic_kappa(pares, replicas=500)
        r2 = kappa.ic_kappa(pares, replicas=500)
        self.assertEqual(r1, r2)
        self.assertLess(r1[0], 0.4)
        self.assertGreater(r1[1], 0.4)
        r3 = kappa.ic_kappa(pares, replicas=500, semilla=1)
        self.assertNotEqual(r1, r3)

    def test_ic_igual_a_implementacion_independiente(self):
        primero, segundo, (csv_, lista, mds) = self.caso_base()
        pares, _ = kappa.emparejar(kappa.leer_registro(csv_), kappa.leer_segundo(mds))
        lo, hi, _ = kappa.ic_kappa(pares, replicas=300, semilla=kappa.SEMILLA)
        rng = random.Random(kappa.SEMILLA)
        datos = [(x["p1"], x["p2"]) for x in pares]
        ks = []
        for _ in range(300):
            muestra = [datos[rng.randrange(len(datos))] for _ in datos]
            a = sum(1 for u, v in muestra if u and v)
            b = sum(1 for u, v in muestra if u and not v)
            c = sum(1 for u, v in muestra if not u and v)
            d = len(muestra) - a - b - c
            ks.append(kappa.kappa_2x2(a, b, c, d))
        ks.sort()
        self.assertAlmostEqual(lo, kappa.percentil(ks, 0.025))
        self.assertAlmostEqual(hi, kappa.percentil(ks, 0.975))

    def test_falta_o_sobra_clave(self):
        primero = [True, False, True]
        escribir_caso(self.dir, primero, primero)
        csv_ = os.path.join(self.dir, "registro.csv")
        # Registro con una fila más que el segundo cribado.
        with open(csv_, "a", encoding="utf-8", newline="") as f:
            csv.DictWriter(f, fieldnames=CAMPOS).writerow(
                {"clave": "ZZZZZZZZ", "id_paquete": "WA99", "paquete": "ola1-A", "decision": "no pasa"})
        with self.assertRaises(kappa.ErrorDatos):
            kappa.emparejar(kappa.leer_registro(csv_),
                            kappa.leer_segundo([os.path.join(self.dir, "cribado2-ola1-A.md")]))

    def test_clave_repetida(self):
        primero = [True, False]
        _, _, mds = escribir_caso(self.dir, primero, primero,
                                  extra_filas=[f"| WA01 | `{clave(1)}` | excluir | CE3 | — | x | |"])
        with self.assertRaises(kappa.ErrorDatos):
            kappa.leer_segundo(mds)

    def test_lista_maestra_incoherente(self):
        primero = [True, False]
        csv_, lista, mds = escribir_caso(self.dir, primero, primero)
        with open(lista, "a", encoding="utf-8") as f:
            f.write(f"| `{clave(1)}` | Medición |\n")
        with self.assertRaises(kappa.ErrorDatos):
            kappa.emparejar(kappa.leer_registro(csv_), kappa.leer_segundo(mds),
                            kappa.leer_lista_maestra(lista))

    def test_barras_en_evidencia_y_frontera(self):
        primero = [True]
        _, _, mds = escribir_caso(self.dir, [True], [True])
        with open(mds[0], "w", encoding="utf-8") as f:
            f.write("| id | clave | decisión | criterio | clase | evidencia | nota |\n|---|---|---|---|---|---|---|\n")
            f.write(f"| WA00 | `{clave(0)}` | frontera incluir\\|CE4 | CE4 | operacional | a | b | c | n |\n")
        filas = kappa.leer_tabla_cribado2(mds[0])
        self.assertEqual(filas[0]["decision"], "frontera")
        self.assertEqual(filas[0]["evidencia"], "a | b | c")
        self.assertEqual(filas[0]["nota"], "n")

    def test_id_distinto_genera_aviso(self):
        primero = [True, False]
        csv_, lista, mds = escribir_caso(self.dir, primero, primero, ids_segundo=["WA00", "WB01"])
        _, avisos = kappa.emparejar(kappa.leer_registro(csv_), kappa.leer_segundo(mds))
        self.assertEqual(len(avisos), 1)

    def test_acuerdo_codigos_solo_con_codigo_registrado(self):
        primero = [False] * 4
        segundo = [False] * 4
        csv_, lista, mds = escribir_caso(self.dir, primero, segundo,
                                         codigos1=["CE3", "CE6", "no registrado", "no-CI4"],
                                         codigos2=["CE3", "CE3", "CE3", "no CI4"])
        pares, _ = kappa.emparejar(kappa.leer_registro(csv_), kappa.leer_segundo(mds))
        cod = kappa.acuerdo_codigos(pares)
        self.assertEqual(cod["ambos_excluyen"], 4)
        self.assertEqual(cod["con_codigo_primero"], 3)
        self.assertEqual(cod["iguales"], 2)

    def test_kappa_por_paquete(self):
        primero = [True, False, True, False]
        segundo = [True, False, False, False]
        csv_, lista, mds = escribir_caso(self.dir, primero, segundo,
                                         paquetes=["ola1-A", "ola1-A", "ola2-B", "ola2-B"])
        pares, _ = kappa.emparejar(kappa.leer_registro(csv_), kappa.leer_segundo(mds))
        paq = kappa.por_paquete(pares)
        self.assertAlmostEqual(paq["ola1-A"][1]["kappa"], 1.0)
        self.assertEqual(paq["ola2-B"][0], (0, 1, 0, 1))

    def test_muestra_reproducible(self):
        primero = [True] * 30 + [False] * 30
        csv_, lista, mds = escribir_caso(self.dir, primero, primero)
        pares, _ = kappa.emparejar(kappa.leer_registro(csv_), kappa.leer_segundo(mds))
        m1, t1 = kappa.muestra_acuerdos(pares)
        m2, _ = kappa.muestra_acuerdos(pares)
        self.assertEqual(t1, 60)
        self.assertEqual(len(m1), 6)
        self.assertEqual([x["clave"] for x in m1], [x["clave"] for x in m2])


if __name__ == "__main__":
    unittest.main()
