import gzip
import json
import math
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno import analisis_be1 as b

PERIODOS = (("p1", "AB", (1,)), ("p2", "BA", (2, 3)), ("p3", "AB", (4, 5)), ("p4", "BA", (6,)))


def fila(ns, brazo, nivel, bloque, posicion, cpu, valida=True, retry_of=None, fase="AB"):
    servicios = {s: {"cpu_s": cpu * 0.15} for s in b.CON_BANDERA}
    return {"namespace": ns, "arm": brazo, "level": nivel, "block": bloque, "position": posicion, "valid": valida, "retry_of": retry_of,
            "phase": fase, "reasons": [] if valida else ["frecuencia"],
            "journeys": {"orders_in_window": 1000, "journey_latency_p95_s": 0.1 * cpu / 50},
            "generator": {"rate_achieved_per_s": 12.5},
            "counters": {"cpu": {ns: {"_total": {"cpu_s": cpu}, **servicios}}, "rapl_j": {"package": cpu * 10}},
            "perf": {"por_pedido": {"_total": {"instructions": cpu * 1e6}}, "por_servicio": {s: {"instructions": cpu * 1e8} for s in b.CON_BANDERA}}}


def registro(efecto=0.0, copia=0.0, ruido=0.0005, invalida=None):
    """Registro sintético con los cuatro periodos de B-E1; `invalida` = (paso, nivel, bloque) con una ventana inválida y su repetición."""
    pasos, k = {}, 0
    for paso, fase, numeros in PERIODOS:
        copia_de = {"A": "ob-a", "B": "ob-b"} if fase == "AB" else {"A": "ob-b", "B": "ob-a"}
        bloques = [(n, None) for n in numeros]
        if invalida and invalida[0] == paso:
            bloques.append((7, invalida[2]))
        for nivel in ("L40", "L75"):
            for bloque, original in bloques:
                if original is not None and nivel != invalida[1]:
                    continue
                orden = "ABBA" if (bloque + len(nivel)) % 2 else "BAAB"
                for pos, br in enumerate(orden, 1):
                    k += 1
                    ns = copia_de[br]
                    cpu = 50.0 * (1 + ruido * ((k * 7) % 5 - 2) + (efecto if br == "B" else 0) + (copia if ns == "ob-b" else 0))
                    valida = not (invalida and original is None and (paso, nivel, bloque) == invalida and pos == 2)
                    pasos[f"{paso}-{nivel}-b{bloque}-{pos}"] = {"type": "window", "attempts": [fila(ns, br, nivel, bloque, pos, cpu, valida, original, fase)]}
        pasos[f"equiv-{paso[1]}"] = {"type": "check", "final": True, "ok": True, "codigo": 0}
    return {"meta": {"precondiciones": [{"valores": {"kernel": "7.2.11-arch1-1"}}]}, "steps": pasos}


class Analisis(unittest.TestCase):
    def analizar(self, reg):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / b.REGISTRO).write_bytes(gzip.compress(json.dumps(reg).encode()))
            return b.analizar(d)

    def test_equivalencia_con_efecto_de_copia(self):
        res = self.analizar(registro(copia=0.004))
        self.assertEqual(res["bloques"]["completos"], 12)
        self.assertEqual(res["bloques"]["estratos"], {"L40-AB": 3, "L40-BA": 3, "L75-AB": 3, "L75-BA": 3})
        self.assertEqual(res["bloques"]["primer_bloque_de_cada_periodo"], {"p1": 1, "p2": 2, "p3": 4, "p4": 6})
        self.assertTrue(res["principal"]["equivalente"])
        self.assertTrue(res["veredicto"].startswith("equivalencia"))
        # Con A en ob-a, d ≈ +copia; con A en ob-b, d ≈ −copia.
        self.assertAlmostEqual(res["efecto_copia"]["diferencia"], 2 * math.log(1.004), places=3)
        self.assertAlmostEqual(res["sensibilidad"]["modelo"]["efecto_copia_obb_relativo"], 0.004, places=3)
        self.assertEqual(res["sensibilidad"]["sin_primer_bloque_de_cada_periodo"]["n_bloques"], 4)
        self.assertEqual(set(res["equivalencia_funcional"]), {"equiv-1", "equiv-2", "equiv-3", "equiv-4"})
        self.assertIn("cpu_frontend", res["secundarias"])

    def test_diferencia_fuera_del_margen(self):
        res = self.analizar(registro(efecto=0.03))
        self.assertFalse(res["principal"]["equivalente"])
        self.assertTrue(res["veredicto"].startswith("diferencia"))
        self.assertAlmostEqual(res["principal"]["hl_relativo"], 0.03, places=2)

    def test_repeticion_sustituye_al_bloque_invalido(self):
        res = self.analizar(registro(invalida=("p2", "L75", 3)))
        self.assertEqual(res["bloques"]["completos"], 12)
        self.assertEqual(res["ventanas"]["validas"], res["ventanas"]["total"] - 1)
        self.assertEqual(res["bloques"]["sustituidos_por_repeticion"], [{"nivel": "L75", "original": 3, "repeticion": 7, "paso": "p2"}])


@unittest.skipUnless((b.SOLUCION / b.REGISTRO).is_file(), "falta el registro versionado de B-E1")
class Recalculo(unittest.TestCase):
    def test_reproduce_los_resultados_versionados(self):
        self.assertEqual(b.main(["--check"]), 0)


if __name__ == "__main__":
    unittest.main()
