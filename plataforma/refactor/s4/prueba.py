"""Pruebas del caso construido «estado del envío» (R3, campaña S4) en una copia de Sock Shop.

    python3 plataforma/refactor/s4/prueba.py equivalencia --pedidos 30 --salida Q.json
    python3 plataforma/refactor/s4/prueba.py silencio     --segundos 30 --salida S.json
    python3 plataforma/refactor/s4/prueba.py censo        --meseta 30 --silencio 60 --salida C.json
    python3 plataforma/refactor/s4/prueba.py reposo       --segundos 45 --salida R.json
    python3 plataforma/refactor/s4/prueba.py comprobar    --plan plataforma/entorno/campana/s4.json --salida K.json

Todas aceptan `--ns` (ss-x) y `--periodos` (milisegundos de sondeo, por omisión 1000 y 200). Las
banderas se fijan y se comprueban con `campana.fijar_banderas`, la función del arnés.

- `equivalencia`: para cada modo (aviso y sondeo con cada periodo), una carga corta de viajes por el
  front-end y, tras el drenaje, si cada pedido llegó al consumidor exactamente una vez (cambios de
  envios = cambios aplicados por seguimiento = pedidos 201, cursor = último) y con qué retraso
  (media del histograma acumulado y p50/p95 de los retrasos recientes).
- `silencio`: sin carga, llamadas del consumidor al punto de consulta en una ventana; en sondeo
  deben persistir a 1000/periodo por segundo y en aviso ser cero (contadores de los dos lados).
- `censo`: con las trazas encendidas, meseta con carga y silencio posterior; lee de Jaeger los spans
  CLIENT de seguimiento hacia GET /envios/estado y evalúa el predicado de R3 por punto de acceso
  (n_m, n_s, q̂ con `operaciones.magnitudes.cociente_sondeo`, φ_nc con la huella http.response.hash en
  meseta y en silencio, regularidad) y los spans PRODUCER/CONSUMER de los avisos.
- `reposo`: CPU por segundo de la copia, de envios, de seguimiento y de rabbitmq en reposo para cada
  modo (cgroups de los pods leídos desde el anfitrión). Solo dimensiona: con el turbo activo y una
  ventana corta, no es una medición de la campaña.
- `comprobar`: paso de comprobación de s4.json: banderas de cada brazo fijadas y leídas, y para cada
  brazo la equivalencia y el silencio con los valores declarados en `manipulacion`.
"""

import argparse
import json
import subprocess
import sys
import time
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace

PLATAFORMA = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PLATAFORMA))
from entorno import campana  # noqa: E402
from entorno.lectores_host import find_pod_cgroup, read_cpu_stat  # noqa: E402

NS = "ss-x"
NODEPORT = {"ss-x": 30103}
PUERTO = 8080
RUTA_ESTADO = "/envios/estado"
JAEGER_LOCAL = "http://127.0.0.1:16686"


def _run(cmd, timeout=120):
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0:
        raise RuntimeError(f"{' '.join(cmd[:6])}…: {r.stderr.strip()[-400:]}")
    return r.stdout


# Puras ------------------------------------------------------------------------------------------

def brazo(modo, periodo_ms=1000, trazas=False):
    """Brazo en el formato del plan del arnés: banderas de envios y de seguimiento."""
    return {"banderas": [
        {"servicio": "envios", "puerto": PUERTO, "ruta": "/admin/brazo", "estado": "/admin/estado",
         "cuerpo": {"modo": modo, "trazas": trazas}},
        {"servicio": "seguimiento", "puerto": PUERTO, "ruta": "/admin/brazo", "estado": "/admin/estado",
         "cuerpo": {"modo": modo, "periodo_ms": periodo_ms, "trazas": trazas}},
    ]}


def modos(periodos):
    return [("aviso", None)] + [("sondeo", p) for p in periodos]


def nombre_modo(modo, periodo):
    return "aviso" if modo == "aviso" else f"sondeo-{periodo}ms"


def delta(a, b, claves):
    return {k: b.get(k, 0) - a.get(k, 0) for k in claves}


CLAVES_ENVIOS = ("mensajes_consumidos", "cambios", "avisos_publicados", "consultas", "consultas_sin_cambio")
CLAVES_SEGUIMIENTO = ("sondeos", "sondeos_sin_cambio", "sondeos_atrasados", "reconciliaciones", "avisos_recibidos",
                      "cambios_aplicados", "duplicados", "consultas_error", "retraso_suma_ms")


def retraso_medio(a, b):
    n = b["cambios_aplicados"] - a["cambios_aplicados"]
    return (b["retraso_suma_ms"] - a["retraso_suma_ms"]) / n if n else None


def hist_delta(a, b):
    return {k: b["retraso_hist"][k] - a["retraso_hist"].get(k, 0) for k in b["retraso_hist"]}


def percentil_hist(hist, q):
    """Cota superior de la cubeta que contiene el cuantil q de un histograma {límite: cuenta}."""
    total = sum(hist.values())
    if not total:
        return None
    acumulado = 0
    for limite in sorted(hist, key=lambda k: float("inf") if k == "inf" else float(k)):
        acumulado += hist[limite]
        if acumulado >= q * total:
            return limite
    return "inf"


def llamadas_de_jaeger(payload, origen="seguimiento", ruta=RUTA_ESTADO):
    """Llamadas del alcance (origen → envios, GET ruta) como objetos con inicio, clave y huella."""
    out = []
    for traza in payload.get("data") or []:
        servicios = {pid: p.get("serviceName") for pid, p in (traza.get("processes") or {}).items()}
        for span in traza["spans"]:
            tags = {t["key"]: t["value"] for t in span.get("tags") or []}
            if servicios.get(span.get("processID")) != origen or tags.get("span.kind") != "client":
                continue
            url = tags.get("http.url") or ""
            if ruta not in url:
                continue
            out.append(SimpleNamespace(id=span["spanID"], inicio=span["startTime"], clave=f"GET {url}",
                                       huella=tags.get("http.response.hash"), cuerpo_vacio=None))
    return sorted(out, key=lambda c: (c.inicio, c.id))


def mensajeria_de_jaeger(payload):
    """Spans de los avisos: PRODUCER («publish …») y CONSUMER («consume …») y cuántos CONSUMER son hijos
    de un PRODUCER. Jaeger no conserva span.kind de esos dos tipos al traducir de Zipkin; se reconocen
    por la operación."""
    cuenta = {"producer": 0, "consumer": 0, "enlazados": 0}
    productores, padres = set(), []
    for traza in payload.get("data") or []:
        for span in traza["spans"]:
            nombre = span.get("operationName") or ""
            if nombre.startswith("publish "):
                cuenta["producer"] += 1
                productores.add(span["spanID"])
            elif nombre.startswith("consume "):
                cuenta["consumer"] += 1
                padres.append(next((r["spanID"] for r in span.get("references") or [] if r.get("refType") == "CHILD_OF"), None))
    cuenta["enlazados"] = sum(1 for x in padres if x in productores)
    return cuenta


def predicado_r3(llamadas, meseta, silencio):
    """Magnitudes de 01 §1.4.5 para un alcance: meseta y silencio como (inicio_us, fin_us)."""
    from operaciones.magnitudes import cociente_sondeo, regularidad, sin_cambio

    def dentro(v):
        return [c for c in llamadas if v[0] <= c.inicio < v[1]]

    m, s = dentro(meseta), dentro(silencio)
    D_m, D_s = meseta[1] - meseta[0], silencio[1] - silencio[0]
    # La clave del sondeo de un feed cambia con el cursor; la «misma lectura» de φ_nc es la misma
    # consulta del alcance, así que se compara cada respuesta con la anterior del alcance.
    def phi(serie):
        if any(c.huella is None for c in serie):
            return None
        mismas = [SimpleNamespace(id=c.id, inicio=c.inicio, clave="alcance", huella=c.huella) for c in serie]
        r = sin_cambio(mismas)
        return float(r) if r is not None else None

    q = cociente_sondeo(len(m), len(s), D_m, D_s)
    return {"n_m": len(m), "n_s": len(s), "D_m_s": D_m / 1e6, "D_s_s": D_s / 1e6,
            "lambda_m": len(m) / (D_m / 1e6) if D_m else None, "lambda_s": len(s) / (D_s / 1e6) if D_s else None,
            "q": None if q is None else ("inf" if not isinstance(q, Fraction) else float(q)),
            "phi_nc_meseta": phi(m), "phi_nc_silencio": phi(s), "regularidad_silencio": regularidad(s),
            "claves_distintas_silencio": len({c.clave for c in s})}


def satisface_r3(p, D_s_min=60.0, n_s_min=2, q_min=Fraction(1, 2)):
    if p["D_s_s"] < D_s_min:
        return "silencio_corto"
    if p["n_m"] == 0 and p["n_s"] == 0:
        return "no_candidato"
    if p["n_s"] < n_s_min:
        return "no"
    return "si" if p["q"] == "inf" or Fraction(p["q"]).limit_denominator(10 ** 6) >= q_min else "no"


# Clúster ----------------------------------------------------------------------------------------

class Copia:
    def __init__(self, ns):
        self.ns = ns
        self.ids = campana.c2.node_ids()
        self.refrescar()

    def refrescar(self):
        datos = json.loads(_run(["kubectl", "-n", self.ns, "get", "pods", "-o", "json"]))
        self.paths = {self.ns: {}}
        self.uids = {}
        for p in datos["items"]:
            if p["status"].get("phase") != "Running" or p["metadata"].get("deletionTimestamp"):
                continue
            nombre = p["metadata"]["name"]
            self.paths[self.ns][nombre] = {"service": p["metadata"]["labels"].get("name"), "node": p["spec"]["nodeName"],
                                           "ip": p["status"]["podIP"]}
            self.uids[nombre] = (p["spec"]["nodeName"], p["metadata"]["uid"])

    def estado(self, servicio):
        r = campana._curl(self, self.ns, servicio, PUERTO, "/admin/estado")
        return json.loads(next(iter(r.values())))

    def fijar(self, modo, periodo_ms=1000, trazas=False):
        r = campana.fijar_banderas(self, brazo(modo, periodo_ms or 1000, trazas), self.ns)
        if not r["ok"]:
            raise RuntimeError(f"banderas no fijadas: {json.dumps(r)[:600]}")
        return r

    def frente(self):
        return f"http://{campana.c2.node_ip(campana.NODO_FRONTAL)}:{NODEPORT[self.ns]}"

    def cpu(self):
        """{servicio: usage_usec} de los pods de la copia y el total."""
        out = {"_total": 0}
        for nombre, (nodo, uid) in self.uids.items():
            ruta = find_pod_cgroup(self.ids[nodo], uid)
            if ruta is None:
                continue
            uso = read_cpu_stat(ruta)["usage_usec"]
            servicio = self.paths[self.ns][nombre]["service"]
            out[servicio] = out.get(servicio, 0) + uso
            out["_total"] += uso
        return out

    def mensajes_cola(self, cola):
        info = next(i for i in self.paths[self.ns].values() if i["service"] == "rabbitmq")
        raw = _run(["docker", "exec", info["node"], "curl", "-s", "-m", "5", "-u", "guest:guest",
                    f"http://{info['ip']}:15672/api/queues/%2F/{cola}"], timeout=20)
        datos = json.loads(raw) if raw.strip() else {}
        return datos.get("messages"), datos.get("consumers")


def _carga(copia, tasa, duracion, semilla=20261121):
    from entorno.generador_abierto import Generador

    gen = Generador(copia.frente(), tasa, duracion, semilla, inicio=time.time() + 1, retraso_max_s=1e9)
    registros = gen.ejecutar()
    return {"viajes": len(registros), "admitidos": sum(1 for r in registros if r.get("admitido"))}


def esperar_drenaje(copia, maximo_s):
    t0 = time.time()
    while time.time() - t0 < maximo_s:
        e, s = copia.estado("envios"), copia.estado("seguimiento")
        if s["cursor"] == e["ultimo"]:
            return round(time.time() - t0, 2), e, s
        time.sleep(0.2)
    return None, copia.estado("envios"), copia.estado("seguimiento")


def equivalencia_modo(copia, modo, periodo, tasa, duracion):
    copia.fijar(modo, periodo)
    time.sleep(2)
    e0, s0 = copia.estado("envios"), copia.estado("seguimiento")
    carga = _carga(copia, tasa, duracion)
    drenaje_s, e1, s1 = esperar_drenaje(copia, 30 + 2 * (periodo or 0) / 1000)
    de, ds = delta(e0, e1, CLAVES_ENVIOS), delta(s0, s1, CLAVES_SEGUIMIENTO)
    hist = hist_delta(s0, s1)
    fila = {"modo": nombre_modo(modo, periodo), "carga": carga, "envios": de, "seguimiento": ds, "drenaje_s": drenaje_s,
            "retraso_medio_ms": retraso_medio(s0, s1), "retraso_p50_cubeta_ms": percentil_hist(hist, 0.5),
            "retraso_p95_cubeta_ms": percentil_hist(hist, 0.95), "retraso_recientes": s1["retraso_recientes"],
            "cursor": s1["cursor"], "ultimo": e1["ultimo"]}
    fallos = []
    if drenaje_s is None:
        fallos.append("el consumidor no alcanzó el último cambio")
    if not (de["mensajes_consumidos"] == de["cambios"] == ds["cambios_aplicados"] == carga["admitidos"]):
        fallos.append(f"pedidos {carga['admitidos']}, consumidos {de['mensajes_consumidos']}, cambios {de['cambios']}, "
                      f"aplicados {ds['cambios_aplicados']}")
    if modo == "aviso" and (ds["sondeos"] or ds["avisos_recibidos"] != de["cambios"]):
        fallos.append(f"aviso: sondeos {ds['sondeos']}, avisos {ds['avisos_recibidos']} de {de['cambios']}")
    fila["fallos"] = fallos
    return fila


def silencio_modo(copia, modo, periodo, segundos):
    copia.fijar(modo, periodo)
    time.sleep(3)
    e0, s0, t0 = copia.estado("envios"), copia.estado("seguimiento"), time.time()
    time.sleep(segundos)
    e1, s1, t1 = copia.estado("envios"), copia.estado("seguimiento"), time.time()
    de, ds = delta(e0, e1, CLAVES_ENVIOS), delta(s0, s1, CLAVES_SEGUIMIENTO)
    dt = t1 - t0
    esperado = 0.0 if modo == "aviso" else 1000.0 / periodo
    tasa = ds["sondeos"] / dt
    fallos = []
    if modo == "aviso" and (ds["sondeos"] or de["consultas"]):
        fallos.append(f"aviso con {ds['sondeos']} sondeos y {de['consultas']} consultas en silencio")
    if modo == "sondeo" and abs(tasa - esperado) > 0.05 * esperado + 1.0 / dt:
        fallos.append(f"sondeo a {tasa:.3f}/s, esperado {esperado:.3f}/s")
    if abs(de["consultas"] - ds["sondeos"] - ds["reconciliaciones"]) > 1:  # lecturas no simultáneas de los dos lados
        fallos.append(f"consultas servidas {de['consultas']} frente a {ds['sondeos']} sondeos")
    return {"modo": nombre_modo(modo, periodo), "segundos": round(dt, 2), "envios": de, "seguimiento": ds,
            "sondeos_por_s": round(tasa, 4), "esperado_por_s": esperado,
            "sin_cambio": (ds["sondeos_sin_cambio"] / ds["sondeos"]) if ds["sondeos"] else None, "fallos": fallos}


def jaeger_trazas(servicio, inicio_us, fin_us, limite=20000):
    import urllib.parse
    import urllib.request

    q = urllib.parse.urlencode({"service": servicio, "start": inicio_us, "end": fin_us, "limit": limite})
    with urllib.request.urlopen(f"{JAEGER_LOCAL}/api/traces?{q}", timeout=120) as r:
        return json.loads(r.read())


def censo_modo(copia, modo, periodo, tasa, meseta_s, silencio_s):
    copia.fijar(modo, periodo, trazas=True)
    time.sleep(3)
    t_m0 = time.time()
    carga = _carga(copia, tasa, meseta_s)
    t_m1 = time.time()
    time.sleep(silencio_s)
    t_s1 = time.time()
    time.sleep(4)  # ingesta
    # Los avisos comparten traza (cabeceras B3 en el mensaje): la consulta por seguimiento trae
    # también el span PRODUCER de envios.
    payload = jaeger_trazas("seguimiento", int(t_m0 * 1e6), int(t_s1 * 1e6))
    copia.fijar(modo, periodo, trazas=False)
    llamadas = llamadas_de_jaeger(payload)
    p = predicado_r3(llamadas, (int(t_m0 * 1e6), int(t_m1 * 1e6)), (int(t_m1 * 1e6), int(t_s1 * 1e6)))
    return {"modo": nombre_modo(modo, periodo), "carga": carga, "predicado": p, "satisface": satisface_r3(p),
            "mensajeria": mensajeria_de_jaeger(payload), "trazas": len(payload.get("data") or []),
            "meseta_utc": [t_m0, t_m1], "silencio_utc": [t_m1, t_s1]}


# Órdenes ---------------------------------------------------------------------------------------

def orden_equivalencia(args):
    copia = Copia(args.ns)
    filas = []
    try:
        for modo, periodo in modos(args.periodos):
            filas.append(equivalencia_modo(copia, modo, periodo, args.tasa, args.duracion))
            print(json.dumps({k: filas[-1][k] for k in ("modo", "drenaje_s", "retraso_medio_ms", "fallos")}), flush=True)
    finally:
        copia.fijar("sondeo", 1000)
    ok = not any(f["fallos"] for f in filas)
    return {"ns": args.ns, "modos": filas, "ok": ok, "_codigo": 0 if ok else 1}


def orden_silencio(args):
    copia = Copia(args.ns)
    filas = []
    try:
        for modo, periodo in modos(args.periodos):
            filas.append(silencio_modo(copia, modo, periodo, args.segundos))
            print(json.dumps({k: filas[-1][k] for k in ("modo", "sondeos_por_s", "esperado_por_s", "fallos")}), flush=True)
    finally:
        copia.fijar("sondeo", 1000)
    ok = not any(f["fallos"] for f in filas)
    return {"ns": args.ns, "modos": filas, "ok": ok, "_codigo": 0 if ok else 1}


def orden_censo(args):
    copia = Copia(args.ns)
    reenvio = subprocess.Popen(["kubectl", "-n", "jaeger", "port-forward", "svc/jaeger-query", "16686:80"],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    filas = []
    try:
        time.sleep(3)
        for modo, periodo in modos(args.periodos[:1]):
            filas.append(censo_modo(copia, modo, periodo, args.tasa, args.meseta, args.silencio))
            print(json.dumps({k: filas[-1][k] for k in ("modo", "predicado", "satisface")}), flush=True)
    finally:
        reenvio.terminate()
        reenvio.wait()
        copia.fijar("sondeo", 1000)
    return {"ns": args.ns, "modos": filas}


def orden_reposo(args):
    copia = Copia(args.ns)
    filas = []
    try:
        for modo, periodo in modos(args.periodos):
            copia.fijar(modo, periodo)
            time.sleep(args.asentamiento)
            copia.refrescar()
            c0, t0 = copia.cpu(), time.time()
            time.sleep(args.segundos)
            c1, t1 = copia.cpu(), time.time()
            dt = t1 - t0
            nucleos = {k: round((c1[k] - c0.get(k, 0)) / 1e6 / dt, 5) for k in c1}
            filas.append({"modo": nombre_modo(modo, periodo), "segundos": round(dt, 1),
                          "nucleos": {k: nucleos.get(k) for k in ("_total", "envios", "seguimiento", "rabbitmq")}})
            print(json.dumps(filas[-1]), flush=True)
    finally:
        copia.fijar("sondeo", 1000)
    return {"ns": args.ns, "modos": filas,
            "nota": "ventanas cortas con turbo activo: dimensionan el efecto, no lo miden"}


def orden_comprobar(args):
    plan = json.loads(Path(args.plan).read_text())
    copia = Copia(args.ns)
    filas, total = [], 0
    try:
        for nombre, info in plan["brazos"].items():
            r = campana.fijar_banderas(copia, info, args.ns)
            s = next(b["cuerpo"] for b in info["banderas"] if b["servicio"] == "seguimiento")
            m = info.get("manipulacion") or {}
            fila = {"brazo": nombre, "banderas_ok": r["ok"],
                    "silencio": silencio_modo(copia, s["modo"], s.get("periodo_ms"), args.segundos),
                    "equivalencia": equivalencia_modo(copia, s["modo"], s.get("periodo_ms"), args.tasa, args.duracion)}
            fallos = ([] if r["ok"] else ["banderas no fijadas"]) + fila["silencio"]["fallos"] + fila["equivalencia"]["fallos"]
            if "sondeos_por_s_reposo" in m and abs(fila["silencio"]["sondeos_por_s"] - m["sondeos_por_s_reposo"]) > 0.05 * max(1.0, m["sondeos_por_s_reposo"]):
                fallos.append(f"sondeos por segundo {fila['silencio']['sondeos_por_s']} frente a {m['sondeos_por_s_reposo']}")
            fila["fallos"] = fallos
            total += len(fallos)
            filas.append(fila)
            print(f"{nombre}: {fallos}", flush=True)
    finally:
        copia.fijar("sondeo", 1000)
    return {"ns": args.ns, "plan": args.plan, "brazos": filas, "ok": total == 0, "_codigo": 0 if total == 0 else 1}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("orden", choices=("equivalencia", "silencio", "censo", "reposo", "comprobar"))
    parser.add_argument("--ns", default=NS)
    parser.add_argument("--salida")
    parser.add_argument("--plan")
    parser.add_argument("--periodos", type=lambda s: [int(x) for x in s.split(",")], default=[1000, 200])
    parser.add_argument("--tasa", type=float, default=2.0)
    parser.add_argument("--duracion", type=float, default=15.0)
    parser.add_argument("--segundos", type=float, default=30.0)
    parser.add_argument("--asentamiento", type=float, default=15.0)
    parser.add_argument("--meseta", type=float, default=30.0)
    parser.add_argument("--silencio", type=float, default=60.0)
    args = parser.parse_args(argv)
    salida = {"equivalencia": orden_equivalencia, "silencio": orden_silencio, "censo": orden_censo, "reposo": orden_reposo,
              "comprobar": orden_comprobar}[args.orden](args)
    codigo = salida.pop("_codigo", 0)
    texto = json.dumps(salida, indent=1, ensure_ascii=False, default=str)
    if args.salida:
        Path(args.salida).parent.mkdir(parents=True, exist_ok=True)
        Path(args.salida).write_text(texto + "\n")
    else:
        print(texto)
    return codigo


if __name__ == "__main__":
    sys.exit(main())
