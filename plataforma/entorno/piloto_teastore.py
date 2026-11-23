"""Piloto de V3 con las trazas de TeaStore no usadas al diseñar (07 §7.3, 06 §6.6).

Las 888 trazas de `documentacion/solucion/factibilidadTeaStoreTrazas.json.gz` (TeaStore v1.4.2, bucle curl
de ocho pasos, 247 s; `factibilidadSegundoSistema.md`) se diagnostican dos veces con el motor congelado:

- **literal**: el volcado tal cual. Cada servicio escribe un span por petición entrante, llamado `op` y
  etiquetado `span.kind=client`, sin URL, método, destino ni tamaños; la especificación exige que no haya
  candidatos y que el informe diga por qué (P9).
- **relectura**: la reinterpretación declarada en 06 §6.6, aplicada al volcado antes de recolectar y sin
  tocar el motor:
  1. cada span es el lado servidor de su proceso (`span.kind=server`, `GET /op`);
  2. cada par padre → hijo entre procesos es una llamada: se añade en el proceso del padre un span cliente
     (`GET http://HIJO/op`, `peer.service` = hijo) con el inicio y la duración del hijo, que pasa a ser su
     hijo servidor;
  3. la operación de entrada, que el volcado no nombra, se aproxima por la firma: el conjunto de servicios
     que llama `webui` en esa traza (`GET /auth+image+persistence`, etc.);
  4. las marcas de tiempo están truncadas a milisegundos: cada span declara `trazado.resolucion_us` = 1000.
  Como el punto de acceso del proveedor es desconocido, todas las llamadas a un servicio comparten `/op`:
  la variante de R2 que resulte (lote o composición) no es interpretable.

Escribe `documentacion/solucion/pilotoTeaStore.json` con el resumen de los dos diagnósticos; con `--check` no
escribe y falla si el resultado no coincide con el versionado.

    python3 plataforma/entorno/piloto_teastore.py [--check]
"""
import argparse
import gzip
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
VOLCADO = RAIZ / "documentacion/solucion/factibilidadTeaStoreTrazas.json.gz"
SALIDA = RAIZ / "documentacion/solucion/pilotoTeaStore.json"
PREFIJO = "tools.descartes.teastore."
ENTRADA = "webui"
RESOLUCION_US = 1000

DECLARACIONES = {
    "esquema": "plataforma/declaraciones",
    "version": "1.0.0",
    "sistema": "teastore",
    "descripcion": "TeaStore v1.4.2 de la sonda de factibilidad (factibilidadSegundoSistema.md): solo lo que consta en la receta; nada semántico se declara.",
    "clasificacion_servicios": {"clases": {}, "servicio_entrada": ENTRADA, "servicios_con_actividad_propia": [], "almacenes_de": {}},
    "evidencia_clasificacion": ["plataforma/entorno/segundo_sistema/teastore/loadgen.yaml: el bucle curl entra siempre por webui"],
    "puntos_de_acceso": {"plantillas_ruta": [], "rutas_salud": ["/health"], "metodos_lectura": []},
    "evidencia_puntos_de_acceso": ["Las trazas no nombran puntos de acceso: no hay nada que declarar"],
    "unidad_funcional": {
        "nombre": "pagina",
        "operacion": {"servicio_entrada": ENTRADA, "metodo": "GET", "ruta_plantilla": "/auth+image+persistence+recommender"},
        "criterio_exito": 200,
    },
    "trazado": {
        "muestreo": {"politica": "completo", "tasa": 1.0},
        "origen_muestreo": "operador",
        "evidencia_muestreo": ["Volcado: sampler.type = const y sampler.param = true en las raíces de webui (muestreo de todas las peticiones)"],
        "resolucion_us": {},
    },
    "pendientes": [
        "tamaños: los spans no llevan bytes; R4 se abstiene",
        "sin_estado, tolerancia_obsolescencia y operacional: no se declaran; R1 y R5 se abstienen",
        "silencio: la sonda no tiene un tramo sin carga; R3 no se evalúa",
    ],
}


def _corto(nombre):
    return nombre[len(PREFIJO):] if nombre.startswith(PREFIJO) else nombre


def _etiquetas(d):
    return [{"key": k, "type": "int64" if isinstance(v, int) else "string", "value": v} for k, v in d.items()]


def _id(*partes):
    return hashlib.sha256("/".join(partes).encode()).hexdigest()[:16]


def releer(volcado):
    """El volcado de la API de Jaeger con la relectura declarada de 06 §6.6 (puro; no modifica la entrada)."""
    trazas = []
    for t in volcado["data"]:
        servicio = {pid: _corto(p["serviceName"]) for pid, p in t["processes"].items()}
        por_id = {s["spanID"]: s for s in t["spans"]}

        def padre_de(s):
            refs = [r["spanID"] for r in s.get("references") or [] if r.get("refType") == "CHILD_OF"]
            return refs[0] if refs and refs[0] in por_id else None

        raices_entrada = {s["spanID"] for s in t["spans"] if padre_de(s) is None and servicio[s["processID"]] == ENTRADA}
        firma = "+".join(sorted({servicio[s["processID"]] for s in t["spans"] if padre_de(s) in raices_entrada}))
        spans = []
        for s in t["spans"]:
            destino = servicio[s["processID"]]
            padre = padre_de(s)
            comunes = {"trazado.resolucion_us": RESOLUCION_US}
            if padre is None:
                ruta = "/" + (firma or "sin-llamadas") if destino == ENTRADA else "/op"
                spans.append({**s, "operationName": f"GET {ruta}", "references": [],
                              "tags": _etiquetas({"span.kind": "server", "http.method": "GET", "http.path": ruta, **comunes})})
                continue
            p = por_id[padre]
            cliente = _id(t["traceID"], s["spanID"], "cliente")
            spans.append({"traceID": t["traceID"], "spanID": cliente, "operationName": f"GET {destino}",
                          "references": [{"refType": "CHILD_OF", "traceID": t["traceID"], "spanID": padre}],
                          "startTime": s["startTime"], "duration": s["duration"], "processID": p["processID"], "logs": [],
                          "tags": _etiquetas({"span.kind": "client", "http.method": "GET", "http.url": f"http://{destino}/op",
                                              "peer.service": destino, **comunes})})
            spans.append({**s, "operationName": "GET /op",
                          "references": [{"refType": "CHILD_OF", "traceID": t["traceID"], "spanID": cliente}],
                          "tags": _etiquetas({"span.kind": "server", "http.method": "GET", "http.path": "/op", **comunes})})
        procesos = {pid: {"serviceName": servicio[pid], "tags": []} for pid in t["processes"]}
        trazas.append({"traceID": t["traceID"], "spans": spans, "processes": procesos, "warnings": None})
    return {"data": trazas}


def _plataforma(*args):
    r = subprocess.run([sys.executable, "-m", "plataforma", *args], cwd=RAIZ, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"plataforma {' '.join(args[:2])} terminó con {r.returncode}:\n{r.stderr}")
    return r.stdout


def diagnosticar(volcado, directorio):
    """Recolecta el volcado con las declaraciones de TeaStore y devuelve el informe del motor (dict)."""
    directorio.mkdir(parents=True, exist_ok=True)
    jaeger = directorio / "jaeger.json"
    jaeger.write_text(json.dumps(volcado), encoding="utf-8")
    decl = directorio / "declaraciones.json"
    decl.write_text(json.dumps(DECLARACIONES, ensure_ascii=False, indent=1), encoding="utf-8")
    obs = directorio / "observacion"
    _plataforma("recolectar", "archivos", "--declaraciones", str(decl), "--salida", str(obs), "--jaeger", str(jaeger))
    return json.loads(_plataforma("diagnosticar", str(obs / "observacion.json"), "--json"))


def resumir(informe):
    """Lo que se versiona del informe: calidad, operaciones, aristas, líneas base y el estado de cada candidato.

    R1 y R2 van uno a uno con sus términos; R3, R4 y R5, que no pueden evaluarse con estas trazas (sin silencio,
    sin tamaños ni huellas, sin declaraciones), van como recuento por estado y requisito faltante."""
    calidad = informe["calidad"]
    resultados, resto = [], {}
    for r in informe["resultados"]:
        if r["regla"] in ("R1", "R2"):
            est = r.get("estadisticos") or {}
            resultados.append({
                "id": r["id"],
                "estado": r["estado"],
                "requisitos_faltantes": r.get("requisitos_faltantes") or [],
                "terminos": {t["nombre"]: t["valor"] for t in r.get("terminos") or []},
                "m_tilde": est.get("m_tilde", est.get("m_tilde_T")),
                "distribucion_M_t": est.get("distribucion_M_t"),
                "variante": (r.get("calificadores") or {}).get("variante"),
            })
        else:
            clave = f"{r['regla']}|{r['estado']}|{'+'.join(r.get('requisitos_faltantes') or []) or '-'}"
            resto[clave] = resto.get(clave, 0) + 1
    return {
        "evaluable": informe["evaluable"]["valor"],
        "trazas": calidad["trazas"],
        "spans_leidos": calidad["spans_leidos"],
        "descartes": calidad["descartes"],
        "advertencias": informe["advertencias"],
        "operaciones": [{"id": o["id"], "N_o": o["N_o"]} for o in informe["operaciones"]],
        "aristas": [{"u": a["u"], "v": a["v"], "llamadas": a["llamadas"]} for a in informe["aristas"]],
        "k_n": [{"u": k["u"], "v": k["v"], "p": k["p"], "k_superados": k["k_superados"]} for k in informe["linea_base"]["k_n"]],
        "ingenua": informe["linea_base"]["ingenua"],
        "r1_r2": sorted(resultados, key=lambda x: x["id"]),
        "r3_r4_r5": dict(sorted(resto.items())),
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="no escribe; falla si no coincide con el versionado")
    a = ap.parse_args(argv)
    volcado = json.load(gzip.open(VOLCADO, "rt", encoding="utf-8"))
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        resultado = {
            "fuente": VOLCADO.relative_to(RAIZ).as_posix(),
            "sha256_fuente": hashlib.sha256(VOLCADO.read_bytes()).hexdigest(),
            "trazas": len(volcado["data"]),
            "spans": sum(len(t["spans"]) for t in volcado["data"]),
            "literal": resumir(diagnosticar(volcado, tmp / "literal")),
            "relectura": resumir(diagnosticar(releer(volcado), tmp / "relectura")),
        }
    texto = json.dumps(resultado, ensure_ascii=False, indent=1, sort_keys=True) + "\n"
    if a.check:
        if SALIDA.read_text(encoding="utf-8") != texto:
            raise SystemExit(f"{SALIDA.relative_to(RAIZ)} no coincide con el recálculo")
        print("coincide")
        return
    SALIDA.write_text(texto, encoding="utf-8")
    print(f"escrito {SALIDA.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
