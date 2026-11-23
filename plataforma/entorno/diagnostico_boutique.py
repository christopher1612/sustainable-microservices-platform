"""Diagnosis on Online Boutique v0.10.7. Inscription: protocoloSegundoSistema.md.

    python plataforma/entorno/diagnostico_boutique.py [medir | rehacer NIVEL REPETICION]

`medir` deploys the recipe (the release manifest is downloaded from the tag
and checked against its SHA-256; a mismatch stops the run) and captures every
cell not yet recorded. `rehacer` drops one recorded cell and captures it
again; it is meant only for an operational failure written down as a
deviation, never to obtain a different result.

Per cell: the tag's own loadgenerator runs with USERS = level and RATE = 1,
60 s warm-up, 300 s plateau, then the generator is scaled to zero, 10 s drain
after its pod is gone, 60 s silence. One Jaeger read covers plateau, drain and
silence and is split by span start time. No energy, no CPU signal. Every
client span is kept as a raw row so the diagnosis can be recomputed without
the cluster (recalcular_boutique.py). The record is written after every cell.
"""

import gzip
import hashlib
import json
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

if __package__ and "." in __package__:
    from ..dependencias.aristas import edges_from_jaeger
    from ..dependencias.ventanas import filas_cliente, partir_por_tramos
    from .puerta_seca import _wait_http
    from .recalcular_cobertura import tabla
    from ..informe import informe_de_fuentes
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from dependencias.aristas import edges_from_jaeger
    from dependencias.ventanas import filas_cliente, partir_por_tramos
    from entorno.puerta_seca import _wait_http
    from entorno.recalcular_cobertura import tabla
    from informe import informe_de_fuentes

ROOT = Path(__file__).resolve().parents[2]
RECETA = ROOT / "plataforma" / "entorno" / "segundo_sistema" / "boutique"
MANIFIESTO = RECETA / "src" / "kubernetes-manifests.yaml"
MANIFIESTO_URL = (
    "https://raw.githubusercontent.com/GoogleCloudPlatform/microservices-demo/"
    "v0.10.7/release/kubernetes-manifests.yaml"
)
MANIFIESTO_SHA256 = "ae3c20181c051048e6a5cae51fa530681affa4043ba60ae95d4f39e1262f2744"
OUT = ROOT / "documentacion" / "solucion" / "segundoSistema.json"
SPANS = ROOT / "documentacion" / "solucion" / "segundoSistemaSpans.jsonl.gz"
VERSION = 1
NS = "boutique"
GENERADOR = "loadgenerator"
JAEGER = "http://127.0.0.1:16687"
# Services that emit spans in v0.10.7; cart, ad and shipping do not trace themselves.
SERVICIOS = (
    "frontend",
    "checkoutservice",
    "productcatalogservice",
    "currencyservice",
    "paymentservice",
    "emailservice",
    "recommendationservice",
)
TRACE_LIMIT = 20000
NIVELES = (1, 5, 10)
REPETICIONES = (1, 2)
RATE = 1
ARRANQUE_S = 60
MESETA_S = 300
DRENAJE_S = 10
SILENCIO_S = 60
FLUSH_S = 15  # SDK batch (5 s) plus collector batch before the read
SONDEO_S = 10


# Pure helpers ---------------------------------------------------------------


def verificar_sha256(path, esperado):
    """Return the file digest; raise if it is not the inscribed one."""
    digest = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    if digest != esperado:
        raise RuntimeError(f"SHA-256 del manifiesto {digest} != {esperado}; la ejecución se detiene")
    return digest


def no_disponibles(items):
    """Deployments with fewer available replicas than declared, or declared at zero."""
    out = []
    for item in items:
        replicas = (item.get("spec") or {}).get("replicas") or 0
        disponibles = (item.get("status") or {}).get("availableReplicas") or 0
        if replicas < 1 or disponibles < replicas:
            out.append(item["metadata"]["name"])
    return sorted(out)


def reinicios(antes, despues):
    """Pods whose restart count changed, or that appeared or disappeared."""
    return sorted(pod for pod in set(antes) | set(despues) if antes.get(pod) != despues.get(pod))


def _codigo_http(tags):
    for key in ("http.response.status_code", "http.status_code"):
        value = tags.get(key)
        if value not in (None, ""):
            try:
                return int(value)
            except (TypeError, ValueError):
                return None
    return None


def frontend_server_spans(payload):
    """Status codes of the frontend server spans in a payload."""
    codigos = []
    for trace in payload.get("data") or []:
        processes = trace.get("processes") or {}
        for span in trace.get("spans") or []:
            process = processes.get(span.get("processID")) or {}
            if process.get("serviceName") != "frontend":
                continue
            tags = {tag.get("key"): tag.get("value") for tag in span.get("tags") or []}
            if tags.get("span.kind") == "server":
                codigos.append(_codigo_http(tags))
    return codigos


def frontend_5xx(payload):
    return sum(1 for codigo in frontend_server_spans(payload) if codigo is not None and codigo >= 500)


def completitud(no_disponibles, reinicios, n_5xx, truncados):
    """The three inscribed conditions, each with its own reason."""
    motivos = []
    disponibles = not no_disponibles and not reinicios
    if no_disponibles:
        motivos.append("despliegue no disponible en la meseta: " + ", ".join(no_disponibles))
    if reinicios:
        motivos.append("pod reiniciado o reemplazado en la meseta: " + ", ".join(reinicios))
    if n_5xx:
        motivos.append(f"{n_5xx} spans servidor del frontend con HTTP >= 500 en la meseta")
    if truncados:
        motivos.append("lectura de Jaeger truncada en: " + ", ".join(truncados))
    condiciones = {
        "despliegues_disponibles": disponibles,
        "frontend_sin_5xx": n_5xx == 0,
        "jaeger_sin_truncar": not truncados,
    }
    return {"completo": all(condiciones.values()), "condiciones": condiciones, "motivos": motivos}


# Cluster --------------------------------------------------------------------


def _kubectl(*args, timeout=900):
    return subprocess.check_output(["kubectl", *args], text=True, stderr=subprocess.STDOUT, timeout=timeout)


def _despliegues():
    return json.loads(_kubectl("-n", NS, "get", "deploy", "-o", "json"))["items"]


def _pods(namespace=NS):
    pods = json.loads(_kubectl("-n", namespace, "get", "pods", "-o", "json"))["items"]
    out = {}
    for pod in pods:
        if pod["metadata"].get("deletionTimestamp"):
            continue
        estados = (pod.get("status") or {}).get("containerStatuses") or []
        out[pod["metadata"]["name"]] = sum(estado.get("restartCount", 0) for estado in estados)
    return out


def desplegar():
    MANIFIESTO.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(MANIFIESTO_URL, timeout=120) as resp:
        MANIFIESTO.write_bytes(resp.read())
    digest = verificar_sha256(MANIFIESTO, MANIFIESTO_SHA256)
    print(f"manifiesto {digest}", flush=True)
    print(_kubectl("apply", "-k", str(RECETA)), flush=True)
    # apply keeps a live replica count that the manifest does not declare.
    for item in _despliegues():
        name = item["metadata"]["name"]
        _kubectl("-n", NS, "scale", "deploy", name, f"--replicas={0 if name == GENERADOR else 1}")
    for item in _despliegues():
        name = item["metadata"]["name"]
        if name != GENERADOR:
            _kubectl("-n", NS, "rollout", "status", f"deploy/{name}", "--timeout=600s")
    return digest


def _iniciar_carga(users):
    _kubectl("-n", NS, "set", "env", f"deploy/{GENERADOR}", f"USERS={users}", f"RATE={RATE}")
    _kubectl("-n", NS, "scale", "deploy", GENERADOR, "--replicas=1")
    _kubectl("-n", NS, "rollout", "status", f"deploy/{GENERADOR}", "--timeout=300s")


def _detener_carga():
    _kubectl("-n", NS, "scale", "deploy", GENERADOR, "--replicas=0")
    deadline = time.time() + 120
    while time.time() < deadline:
        pods = json.loads(_kubectl("-n", NS, "get", "pods", "-l", f"app={GENERADOR}", "-o", "json"))["items"]
        if not pods:
            return
        time.sleep(1)
    raise RuntimeError("el generador no terminó en 120 s")


def _jaeger_pod():
    return _pods("jaeger")


def _errores_colector(desde_us):
    since = datetime.fromtimestamp(desde_us / 1_000_000, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    logs = _kubectl("-n", NS, "logs", "deploy/opentelemetrycollector", f"--since-time={since}")
    return sum(1 for line in logs.splitlines() if "\terror\t" in line or "Exporting failed" in line)


def _ahora_us():
    return int(time.time() * 1_000_000)


def _meseta():
    """Hold the plateau, polling deployment availability. Return (start, end, unavailable, restarts, polls)."""
    inicio_us = _ahora_us()
    antes = _pods()
    fallidos = set()
    sondeos = 0
    deadline = inicio_us + MESETA_S * 1_000_000
    while True:
        fallidos.update(no_disponibles(_despliegues()))
        sondeos += 1
        restante = (deadline - _ahora_us()) / 1_000_000
        if restante <= 0:
            break
        time.sleep(min(SONDEO_S, restante))
    fin_us = _ahora_us()
    return inicio_us, fin_us, sorted(fallidos), reinicios(antes, _pods()), sondeos


def _traces(start_us, end_us):
    seen = {}
    por_servicio = {}
    truncados = []
    for service in SERVICIOS:
        url = f"{JAEGER}/api/traces?service={service}&start={start_us}&end={end_us}&limit={TRACE_LIMIT}"
        with urllib.request.urlopen(url, timeout=600) as resp:
            payload = json.loads(resp.read().decode())
        data = payload.get("data") or []
        por_servicio[service] = len(data)
        if len(data) >= TRACE_LIMIT:
            truncados.append(service)
        for trace in data:
            seen[trace.get("traceID")] = trace
    return {"data": list(seen.values())}, por_servicio, truncados


def _celda(nivel, repeticion):
    jaeger_antes = _jaeger_pod()
    _iniciar_carga(nivel)
    arranque_us = _ahora_us()
    time.sleep(ARRANQUE_S)
    inicio_us, fin_meseta_us, fallidos, reiniciados, sondeos = _meseta()
    _detener_carga()
    generador_fuera_us = _ahora_us()
    time.sleep(DRENAJE_S)
    inicio_silencio_us = _ahora_us()
    time.sleep(SILENCIO_S)
    fin_silencio_us = _ahora_us()
    time.sleep(FLUSH_S)
    tramos = {
        "meseta": (inicio_us, fin_meseta_us),
        "drenaje": (fin_meseta_us, inicio_silencio_us),
        "silencio": (inicio_silencio_us, fin_silencio_us),
    }
    payload, por_servicio, truncados = _traces(inicio_us, fin_silencio_us + FLUSH_S * 1_000_000)
    if _jaeger_pod() != jaeger_antes:
        raise RuntimeError("Jaeger se reinició durante la celda: falla operacional, la celda no se registra")
    partes = partir_por_tramos(payload, tramos)
    codigos = frontend_server_spans(partes["meseta"])
    n_5xx = frontend_5xx(partes["meseta"])
    estado = completitud(fallidos, reiniciados, n_5xx, truncados)
    meseta_s = round((fin_meseta_us - inicio_us) / 1_000_000, 3)
    silencio_s = round((fin_silencio_us - inicio_silencio_us) / 1_000_000, 3)
    report = informe_de_fuentes(
        partes["meseta"],
        "",
        None,
        None,
        None,
        completo=estado["completo"],
        jaeger_silencio=partes["silencio"],
        duracion_meseta_s=meseta_s,
        duracion_silencio_s=silencio_s,
    )
    aristas = edges_from_jaeger(partes["meseta"])
    filas = tabla(aristas, report["silencio_por_arista"] or [])
    _anexar_filas(filas_cliente(payload, tramos, nivel=nivel, repeticion=repeticion))
    estados_http = {}
    for codigo in codigos:
        estados_http[str(codigo)] = estados_http.get(str(codigo), 0) + 1
    return {
        "nivel": nivel,
        "repeticion": repeticion,
        "usuarios": nivel,
        "rate": RATE,
        "arranque_inicio_us": arranque_us,
        "tramos_us": tramos,
        "duracion_arranque_s": round((inicio_us - arranque_us) / 1_000_000, 3),
        "duracion_meseta_s": meseta_s,
        "duracion_drenaje_s": round((inicio_silencio_us - fin_meseta_us) / 1_000_000, 3),
        "generador_fuera_tras_s": round((generador_fuera_us - fin_meseta_us) / 1_000_000, 3),
        "duracion_silencio_s": silencio_s,
        "completitud": estado,
        "despliegues_no_disponibles": fallidos,
        "pods_reiniciados": reiniciados,
        "sondeos_disponibilidad": sondeos,
        "frontend_peticiones_meseta": len(codigos),
        "frontend_estados_http": dict(sorted(estados_http.items())),
        "jaeger_limite": TRACE_LIMIT,
        "jaeger_trazas_por_servicio": por_servicio,
        "jaeger_trazas": len(payload["data"]),
        "jaeger_truncado": truncados,
        "errores_colector": _errores_colector(arranque_us),
        "n": len(aristas),
        "llamadas_totales": sum(row["calls"] for row in aristas),
        "aristas": filas,
        "drenaje": edges_from_jaeger(partes["drenaje"]),
        "silencio_por_arista": report["silencio_por_arista"] or [],
        "recomendacion": report["recomendacion"],
    }


# Records --------------------------------------------------------------------


def _leer_filas():
    if not SPANS.is_file():
        return []
    with gzip.open(SPANS, "rt") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def _escribir_filas(filas):
    with gzip.GzipFile(SPANS, "wb", mtime=0) as handle:
        for fila in filas:
            handle.write((json.dumps(fila, sort_keys=True) + "\n").encode())


def _anexar_filas(filas):
    _escribir_filas(_leer_filas() + filas)


def _quitar_filas(nivel, repeticion):
    filas = _leer_filas()
    keep = [f for f in filas if (f.get("nivel"), f.get("repeticion")) != (nivel, repeticion)]
    if len(keep) != len(filas):
        _escribir_filas(keep)


def _cargar():
    """Resume only a run of the current format. An older file starts over."""
    if not OUT.is_file():
        return {}
    try:
        payload = json.loads(OUT.read_text())
    except json.JSONDecodeError:
        return {}
    if payload.get("version") != VERSION:
        SPANS.unlink(missing_ok=True)
        return {}
    return payload


def _guardar(payload):
    OUT.write_text(json.dumps({"version": VERSION, **payload}, indent=2, ensure_ascii=False) + "\n")


def _orden(celda):
    return (NIVELES.index(celda["nivel"]), celda["repeticion"])


def main():
    args = sys.argv[1:] or ["medir"]
    if args[0] == "medir" and len(args) == 1:
        rehacer = None
    elif args[0] == "rehacer" and len(args) == 3 and int(args[1]) in NIVELES and int(args[2]) in REPETICIONES:
        rehacer = (int(args[1]), int(args[2]))
    else:
        raise SystemExit("usage: diagnostico_boutique.py [medir | rehacer NIVEL REPETICION]")
    forward = subprocess.Popen(
        ["kubectl", "-n", "jaeger", "port-forward", "svc/jaeger-query", "16687:80"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        _wait_http(f"{JAEGER}/api/services")
        digest = desplegar()
        payload = _cargar()
        celdas = payload.get("celdas") or []
        meta = {
            "sistema": {
                "aplicacion": "Google Online Boutique v0.10.7",
                "manifiesto": MANIFIESTO_URL,
                "manifiesto_sha256": digest,
                "colector": "otelcol-contrib 0.160.0",
                "jaeger": "all-in-one 1.22.0",
                "namespace": NS,
            },
            "parametros": {
                "niveles_usuarios": list(NIVELES),
                "repeticiones": list(REPETICIONES),
                "rate": RATE,
                "arranque_s": ARRANQUE_S,
                "meseta_s": MESETA_S,
                "drenaje_s": DRENAJE_S,
                "silencio_s": SILENCIO_S,
                "jaeger_limite": TRACE_LIMIT,
                "servicios_consultados": list(SERVICIOS),
            },
        }
        if rehacer:
            celdas = [c for c in celdas if (c["nivel"], c["repeticion"]) != rehacer]
            _quitar_filas(*rehacer)
            _guardar({**meta, "celdas": celdas})
        for nivel in NIVELES:
            for repeticion in REPETICIONES:
                if any((c["nivel"], c["repeticion"]) == (nivel, repeticion) for c in celdas):
                    print(f"omitida u={nivel} rep={repeticion}", flush=True)
                    continue
                print(f"celda u={nivel} rep={repeticion} {datetime.now(timezone.utc).isoformat()}", flush=True)
                _quitar_filas(nivel, repeticion)
                celda = _celda(nivel, repeticion)
                celdas = sorted([*celdas, celda], key=_orden)
                _guardar({**meta, "celdas": celdas})
                print(
                    json.dumps(
                        {
                            "u": nivel,
                            "rep": repeticion,
                            "n": celda["n"],
                            "llamadas": celda["llamadas_totales"],
                            "completo": celda["completitud"]["completo"],
                            "motivos": celda["completitud"]["motivos"],
                        },
                        ensure_ascii=False,
                    ),
                    flush=True,
                )
        print(json.dumps({"celdas": len(celdas)}), flush=True)
    finally:
        try:
            _kubectl("-n", NS, "scale", "deploy", GENERADOR, "--replicas=0")
        except Exception as exc:  # the generator must never keep loading after an abort
            print(f"no se pudo detener el generador: {exc}", flush=True)
        forward.terminate()
        forward.wait()


if __name__ == "__main__":
    main()
