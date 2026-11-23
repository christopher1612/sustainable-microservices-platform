"""Construye el caso sintético mínimo del visor (``plataforma/visor/casos/minimo.json``).

    python3 plataforma/visor/casos/minimo/construir.py

Es un caso pequeño y estable para las pruebas y para la instantánea del HTML en ``verificar.sh``:

- informes «antes» y «después», una comparación y una sensibilidad: copias de documentos reales de la
  plataforma con los nombres de los servicios sustituidos por ``srv-a``, ``srv-b``…, de modo que siguen
  siendo documentos válidos del modelo pero no se confunden con un caso real;
- un registro de campaña sintético de dos niveles con tres bloques de cuatro ventanas, con una ventana
  inválida y su motivo, generado con valores fijos (no medidos);
- una copia congelada del catálogo, para que el caso no cambie cuando el catálogo de la plataforma cambie.

Las cifras del caso no significan nada: sirven para comprobar que cada vista se dibuja.
"""

import hashlib
import json
import re
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[3]
INST = RAIZ / "plataforma" / "instantaneas"
NOMBRES = ["orders", "user", "carts", "payment", "shipping", "front-end", "catalogue", "queue-master", "rabbitmq",
           "carts-db", "catalogue-db", "orders-db", "session-db", "user-db"]
SUSTITUTO = {n: f"srv-{chr(ord('a') + i)}" for i, n in enumerate(NOMBRES)}
PATRON = re.compile(r"(?<![\w-])(" + "|".join(sorted(map(re.escape, NOMBRES), key=len, reverse=True)) + r")(?![\w-])")


def anonimo(texto):
    texto = PATRON.sub(lambda m: SUSTITUTO[m.group(1)], texto)
    return texto.replace("Sock Shop", "Sistema sintético").replace("sock-shop", "sistema-sintetico")


def copia(origen, destino):
    datos = anonimo((INST / origen).read_text(encoding="utf-8"))
    (AQUI / destino).write_text(datos, encoding="utf-8")


def registro():
    pasos = {}
    for nivel in (10, 20):
        for bloque in (1, 2, 3):
            orden = "ABBA" if bloque % 2 else "BAAB"
            for posicion, brazo in enumerate(orden, start=1):
                b = brazo == "B"
                pedidos = 1000 * nivel // 10
                cpu = {"srv-a": {"cpu_s": (40.0 if b else 50.0) + bloque}, "srv-b": {"cpu_s": 30.0 + bloque}, "_total": {"cpu_s": (100.0 if b else 112.0) + 2 * bloque}}
                valida = not (nivel == 20 and bloque == 3 and posicion == 4)
                fila = {
                    "copy": brazo, "namespace": f"ns-{brazo.lower()}", "level": nivel, "block": bloque, "position": posicion,
                    "order": orden, "phase": "inicial" if bloque < 3 else "intercambio", "valid": valida,
                    "reasons": [] if valida else ["swap: pswpout +500 over 90 pages allowed"],
                    "utc_open": f"2026-01-01T0{bloque}:{nivel:02d}:0{posicion}Z", "utc_close": f"2026-01-01T0{bloque}:{nivel:02d}:3{posicion}Z",
                    "counters": {"duration_s": 180.0, "cpu": {"_missing": [], f"ns-{brazo.lower()}": cpu},
                                 "rapl_j": {"package": (3000.0 if b else 3100.0) + 10 * bloque, "dram": 300.0}, "host_cpu_s": 900.0},
                    "journeys": {"orders_in_window": pedidos, "throughput_per_s": pedidos / 180.0, "order_latency_p50_s": 0.05,
                                 "order_latency_p95_s": 0.2, "journey_latency_p50_s": 0.4},
                }
                intentos = [fila] if valida else [dict(fila, reasons=["swap: pswpout +700 over 90 pages allowed"]), fila]
                pasos[f"blocks-L{nivel}-b{bloque}-{posicion}"] = {"type": "window", "attempts": intentos, "final": True, "valid": valida}
    datos = {"meta": {"params": {"name": "sintetico"}, "arms": {"A": {}, "B": {}}}, "steps": pasos}
    (AQUI / "registro.json").write_text(json.dumps(datos, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def sha(nombre):
    return hashlib.sha256((AQUI / nombre).read_bytes()).hexdigest()


def main():
    copia("diagnostico/sock-shop-original-10.json", "antes.json")
    copia("diagnostico/sock-shop-r2-10.json", "despues.json")
    copia("comparacion/lazo-r2-campana3.json", "comparacion.json")
    copia("comparacion/sensibilidad-sock-shop-original-10.json", "sensibilidad.json")
    (AQUI / "catalogo.json").write_bytes((RAIZ / "plataforma" / "catalogo" / "catalogo.json").read_bytes())
    registro()

    def doc(id_, tipo, ruta, etiqueta, **extra):
        return {"id": id_, "tipo": tipo, "ruta": f"minimo/{ruta}", "sha256": sha(ruta), "etiqueta": etiqueta, **extra}

    manifiesto = {
        "esquema": "plataforma/visor-caso", "version": "1.0.0", "id": "minimo", "nombre": "Caso sintético mínimo",
        "descripcion": "Caso de prueba del visor: documentos reales con los servicios renombrados y un registro de campaña sintético. Sus cifras no significan nada.",
        "sistema": {"aplicacion": "Sistema sintético", "espacio_de_nombres": None, "nota": None},
        "raiz": ".", "principal": "antes",
        "documentos": [
            doc("catalogo", "catalogo", "catalogo.json", "Catálogo (copia congelada)"),
            doc("antes", "informe", "antes.json", "Antes", condicion="antes", nivel="10"),
            doc("despues", "informe", "despues.json", "Después", condicion="después", nivel="10"),
            doc("registro", "registro_campana", "registro.json", "Campaña sintética", brazos={"A": "Referencia", "B": "Intervenida"},
                metricas_bloque=[{"clave": "cpu_namespace", "etiqueta": "CPU del espacio de nombres por UF", "unidad": "ms·núcleo/UF", "escala": 1000, "metrica": "cpu_namespace"}],
                metricas_ventana=[{"clave": "package_w", "etiqueta": "Potencia del paquete", "unidad": "W", "rol": "potencia"},
                                  {"clave": "throughput_per_s", "etiqueta": "Productividad", "unidad": "UF/s", "rol": "productividad"},
                                  {"clave": "rapl_package", "etiqueta": "Energía del paquete por UF", "unidad": "J/UF", "rol": "energia_uf"}]),
            doc("comparacion", "comparacion", "comparacion.json", "Comparación", registro="registro", antes="antes", despues="despues"),
            doc("sensibilidad", "sensibilidad", "sensibilidad.json", "Sensibilidad", informe="antes"),
        ],
        "pares": [{"antes": "antes", "despues": "despues", "etiqueta": "Intervención"}],
    }
    (AQUI.parent / "minimo.json").write_text(json.dumps(manifiesto, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
