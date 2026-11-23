"""R3 mechanism check on a real polling edge. Inscription: protocoloCoberturaR1R4.md.

    python plataforma/entorno/verificacion_r3.py [sondeo|aviso|ambos]

Deploys plataforma/refactor/r3 (namespace tesis-r3, image tesis-sondeo:1.0,
built with plataforma/refactor/construir.sh --cargar sondeo). For each mode:

1. Start-up: 15 s.
2. Plateau: 60 s of useful work, one POST /cambios to estado every 0.5 s.
3. Drain: 10 s.
4. Silence: 60 s without work.

One Jaeger read covers the cell and is split by span start time, as in
diagnostico_cobertura.py. E is every client edge of tablero and estado. The
engine runs on the plateau edges with the silence window. The cell is
complete when every POST /cambios returned 201 and E is not empty. This is a
mechanism check, not the case study, and it reads no energy.
"""

import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

if __package__ and "." in __package__:
    from ..dependencias.aristas import edges_from_jaeger
    from ..dependencias.ventanas import filas_cliente, partir_por_tramos
    from ..informe import informe_de_fuentes
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from dependencias.aristas import edges_from_jaeger
    from dependencias.ventanas import filas_cliente, partir_por_tramos
    from informe import informe_de_fuentes

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "plataforma" / "refactor" / "r3" / "despliegue.yaml"
OUT = ROOT / "documentacion" / "solucion" / "verificacionR3.json"
SPANS = ROOT / "documentacion" / "solucion" / "verificacionR3Spans.jsonl"
NS = "tesis-r3"
JAEGER = "http://127.0.0.1:16687"
ESTADO = "http://127.0.0.1:18090"
SERVICIOS = ("tablero", "estado")
ARRANQUE_S = 15
MESETA_S = 60
INTERVALO_CAMBIOS_S = 0.5
DRENAJE_S = 10
SILENCIO_S = 60


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else "ambos"
    if modo not in ("sondeo", "aviso", "ambos"):
        raise SystemExit("uso: verificacion_r3.py sondeo|aviso|ambos")
    modos = ("sondeo", "aviso") if modo == "ambos" else (modo,)
    _run(["kubectl", "apply", "-f", str(MANIFEST)])
    celdas = _cargar()
    for actual in modos:
        _quitar_filas(actual)
    for actual in modos:
        _modo(actual)
        forwards = _forwards()
        try:
            _wait_http(f"{ESTADO}/salud")
            _wait_http(f"{JAEGER}/api/services")
            time.sleep(ARRANQUE_S)
            print(f"celda {actual}", flush=True)
            celdas = [c for c in celdas if c["modo"] != actual]
            celdas.append(_celda(actual))
            OUT.write_text(json.dumps({"celdas": celdas}, indent=2, ensure_ascii=False) + "\n")
        finally:
            for proc in forwards:
                proc.terminate()
    print(json.dumps({"celdas": [(c["modo"], _r3(c)) for c in celdas]}), flush=True)


def _celda(modo):
    inicio_us = _ahora_us()
    estados = []
    siguiente = time.time()
    while time.time() - inicio_us / 1_000_000 < MESETA_S:
        estados.append(_post(f"{ESTADO}/cambios"))
        siguiente += INTERVALO_CAMBIOS_S
        time.sleep(max(0.0, siguiente - time.time()))
    fin_meseta_us = _ahora_us()
    time.sleep(DRENAJE_S)
    inicio_silencio_us = _ahora_us()
    time.sleep(SILENCIO_S)
    fin_silencio_us = _ahora_us()
    time.sleep(5)  # let the reporter flush its last batch
    tramos = {
        "meseta": (inicio_us, fin_meseta_us),
        "drenaje": (fin_meseta_us, inicio_silencio_us),
        "silencio": (inicio_silencio_us, fin_silencio_us),
    }
    payload = _traces(inicio_us, fin_silencio_us + 5_000_000)
    partes = partir_por_tramos(payload, tramos)
    meseta_s = round((fin_meseta_us - inicio_us) / 1_000_000, 3)
    silencio_s = round((fin_silencio_us - inicio_silencio_us) / 1_000_000, 3)
    aristas = edges_from_jaeger(partes["meseta"])
    completo = bool(aristas) and all(status == 201 for status in estados)
    report = informe_de_fuentes(
        partes["meseta"],
        "",
        None,
        None,
        None,
        completo=completo,
        jaeger_silencio=partes["silencio"],
        duracion_meseta_s=meseta_s,
        duracion_silencio_s=silencio_s,
    )
    with SPANS.open("a") as handle:
        for fila in filas_cliente(payload, tramos, modo=modo):
            handle.write(json.dumps(fila, sort_keys=True) + "\n")
    return {
        "modo": modo,
        "etiqueta": "verificacion_de_mecanismo",
        "cambios": len(estados),
        "cambios_201": sum(1 for status in estados if status == 201),
        "completo": completo,
        "tramos_us": tramos,
        "duracion_meseta_s": meseta_s,
        "duracion_silencio_s": silencio_s,
        "aristas": aristas,
        "drenaje": edges_from_jaeger(partes["drenaje"]),
        "silencio_por_arista": report.get("silencio_por_arista") or [],
        "recomendacion": report["recomendacion"],
    }


def _r3(celda):
    return [
        (item["source"], item["target"], item.get("q_superados"))
        for item in celda["recomendacion"]["recomendaciones"]
        if item["regla"] == "R3"
    ]


def _modo(modo):
    for deploy in ("estado", "tablero"):
        _run(["kubectl", "-n", NS, "set", "env", f"deploy/{deploy}", f"MODO={modo}"])
    for deploy in ("estado", "tablero"):
        _run(["kubectl", "-n", NS, "rollout", "status", f"deploy/{deploy}", "--timeout=180s"])
    _sin_pods_saliendo()
    print(f"modo {modo}", flush=True)


def _sin_pods_saliendo():
    """A terminating pod of the previous mode would still poll; wait until it is gone."""
    deadline = time.time() + 120
    while time.time() < deadline:
        pods = json.loads(_run(["kubectl", "-n", NS, "get", "pods", "-o", "json"]))["items"]
        por_app = {}
        for pod in pods:
            por_app.setdefault(pod["metadata"]["labels"].get("app"), []).append(pod)
        if all(len(items) == 1 and not items[0]["metadata"].get("deletionTimestamp") for items in por_app.values()):
            return
        time.sleep(2)
    raise RuntimeError("quedan pods del modo anterior")


def _forwards():
    specs = ((NS, "svc/estado", "18090:8080"), ("jaeger", "svc/jaeger-query", "16687:80"))
    return [
        subprocess.Popen(["kubectl", "-n", ns, "port-forward", target, ports], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for ns, target, ports in specs
    ]


def _post(url):
    request = urllib.request.Request(url, data=b"{}", method="POST", headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=5) as resp:
            return resp.status
    except Exception as exc:
        print(f"POST {url}: {exc}", flush=True)
        return None


def _traces(start_us, end_us):
    seen = {}
    for service in SERVICIOS:
        url = f"{JAEGER}/api/traces?service={service}&start={start_us}&end={end_us}&limit=5000"
        with urllib.request.urlopen(url, timeout=60) as resp:
            for trace in json.loads(resp.read().decode()).get("data") or []:
                seen[trace.get("traceID")] = trace
    return {"data": list(seen.values())}


def _wait_http(url):
    for _ in range(60):
        try:
            with urllib.request.urlopen(url, timeout=2) as resp:
                if resp.status == 200:
                    return
        except Exception:
            time.sleep(1)
    raise RuntimeError(f"sin respuesta de {url}")


def _cargar():
    if not OUT.is_file():
        return []
    try:
        return json.loads(OUT.read_text()).get("celdas") or []
    except json.JSONDecodeError:
        return []


def _quitar_filas(modo):
    """Drop the raw rows of a mode that is about to be captured again."""
    if not SPANS.is_file():
        return
    keep = [line for line in SPANS.read_text().splitlines() if line and json.loads(line).get("modo") != modo]
    SPANS.write_text("".join(line + "\n" for line in keep))


def _ahora_us():
    return int(time.time() * 1_000_000)


def _run(cmd):
    return subprocess.check_output(cmd, text=True, stderr=subprocess.STDOUT)


if __name__ == "__main__":
    main()
