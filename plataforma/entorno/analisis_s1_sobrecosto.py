"""S1, paso 5: análisis descriptivo del sobrecosto del trazado del front-end (protocoloS1.md §8).

    python3 plataforma/entorno/analisis_s1_sobrecosto.py                 # escribe documentacion/solucion/s1SobrecostoResultados.json
    python3 plataforma/entorno/analisis_s1_sobrecosto.py --check         # comprueba que el archivo versionado coincide
    python3 plataforma/entorno/analisis_s1_sobrecosto.py --versionar DIR # copia el registro de DIR (anonimizado) a documentacion/solucion

Dos bloques a 10 viajes/s, el primero ABBA y el segundo BAAB (ventanas `b1-1`…`b1-4` y `b2-1`…`b2-4`), con los
brazos `sin_trazas` (A) y `con_trazas` (B). Por bloque, la media de las dos ventanas de cada brazo y, entre
brazos, la diferencia B − A y la razón B/A − 1, para el CPU del front-end por pedido, el del espacio de nombres
por pedido y la latencia mediana del viaje; después, la media de los dos bloques. Una ventana inválida se
informa y su bloque no entra en la media. Sin hipótesis ni contrastes.
"""

import argparse
import gzip
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno.analisis_e1 import anonimizar

RAIZ = Path(__file__).resolve().parents[2]
SOLUCION = RAIZ / "documentacion" / "solucion"
RESULTADOS = SOLUCION / "s1SobrecostoResultados.json"
REGISTRO = "s1SobrecostoRegistro.json.gz"
BRAZOS = {"A": "sin_trazas", "B": "con_trazas"}
BLOQUES = {"b1": "ABBA", "b2": "BAAB"}
PRUEBA_PREVIA_MS = (1.0, 2.2)  # protocoloS1.md §7: CPU del front-end por pedido, B − A


def versionar(origen, destino=SOLUCION):
    datos = gzip.compress(anonimizar((Path(origen) / "s1-sobrecosto.json").read_text()).encode(), compresslevel=9, mtime=0)
    (Path(destino) / REGISTRO).write_bytes(datos)
    return {REGISTRO: len(datos)}


def metricas(f):
    cpu = f["counters"]["cpu"][f["namespace"]]
    pedidos = f["journeys"]["orders_in_window"]
    return {"cpu_front_end_ms": 1000 * cpu["front-end"]["cpu_s"] / pedidos,
            "cpu_namespace_ms": 1000 * cpu["_total"]["cpu_s"] / pedidos,
            "latencia_viaje_p50_ms": 1000 * f["journeys"]["journey_latency_p50_s"]}


def _r(x, n=4):
    return None if x is None else round(x, n)


def analizar(directorio=SOLUCION):
    registro = json.loads(gzip.decompress((Path(directorio) / REGISTRO).read_bytes()))
    pasos = registro["steps"]
    ventanas, bloques = {}, {}
    for b, orden in BLOQUES.items():
        filas = []
        for i, letra in enumerate(orden, start=1):
            f = pasos[f"{b}-{i}"]["attempts"][-1]
            if f["arm"] != BRAZOS[letra]:
                raise ValueError(f"{b}-{i}: brazo {f['arm']}, se esperaba {BRAZOS[letra]}")
            m = metricas(f)
            ventanas[f"{b}-{i}"] = {"brazo": f["arm"], "valida": f["valid"], "razones": f["reasons"], "trazado": f["tracing"],
                                    "pedidos": f["journeys"]["orders_in_window"], **{k: _r(v) for k, v in m.items()}}
            filas.append((letra, f["valid"], m))
        completo = all(v for _, v, _ in filas)
        medias = {letra: {k: statistics.mean(m[k] for l, _, m in filas if l == letra) for k in filas[0][2]} for letra in BRAZOS}
        bloques[b] = {"orden": orden, "completo": completo,
                      "A": {k: _r(v) for k, v in medias["A"].items()}, "B": {k: _r(v) for k, v in medias["B"].items()},
                      "diferencia": {k: _r(medias["B"][k] - medias["A"][k]) for k in medias["A"]},
                      "razon_menos_1": {k: _r(medias["B"][k] / medias["A"][k] - 1, 5) for k in medias["A"]}}
    completos = [x for x in bloques.values() if x["completo"]]
    media = None
    if completos:
        media = {"bloques": len(completos),
                 "diferencia": {k: _r(statistics.mean(x["diferencia"][k] for x in completos)) for k in completos[0]["diferencia"]},
                 "razon_menos_1": {k: _r(statistics.mean(x["razon_menos_1"][k] for x in completos), 5) for k in completos[0]["razon_menos_1"]}}
    return {"esquema": "s1/sobrecosto", "version": 1, "protocolo": "documentacion/solucion/protocoloS1.md §8",
            "brazos": BRAZOS, "ventanas": ventanas, "bloques": bloques, "media": media,
            "prueba_previa_cpu_front_end_ms": list(PRUEBA_PREVIA_MS)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--versionar", metavar="DIR")
    parser.add_argument("--salida", default=str(RESULTADOS))
    args = parser.parse_args(argv)
    if args.versionar:
        print(json.dumps(versionar(args.versionar)))
    texto = json.dumps(analizar(), indent=1, ensure_ascii=False, sort_keys=True) + "\n"
    if args.check:
        iguales = Path(args.salida).read_text() == texto
        print(json.dumps({"iguales": iguales}))
        return 0 if iguales else 1
    Path(args.salida).write_text(texto)
    print(args.salida)
    return 0


if __name__ == "__main__":
    sys.exit(main())
