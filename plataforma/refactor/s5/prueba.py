"""Pruebas de la caché del front-end a catalogue (R5, campaña S5) sobre una copia de Sock Shop.

    python3 plataforma/refactor/s5/prueba.py viajes      --estado '{"cache": false}' --salida V.json
    python3 plataforma/refactor/s5/prueba.py comparar    --a V0.json --b V1.json
    python3 plataforma/refactor/s5/prueba.py comprobar   --plan plataforma/entorno/campana/s5.json --salida K.json
    python3 plataforma/refactor/s5/prueba.py aciertos    --tasa 10 --duracion 60 --tau 60 --salida A.json
    python3 plataforma/refactor/s5/prueba.py simular     --lecturas L.json --tau 60 [--tasa 20]

Todas aceptan `--ns` (por omisión `ss-x`). El estado de la caché se fija y se comprueba con
`campana.fijar_banderas`, la función del arnés (POST /admin/brazo y GET /admin/estado en el puerto
8090 de cada pod del front-end, desde su nodo).

- `viajes`: con el estado dado, N viajes del recorrido inscrito por el front-end con la cuenta
  carga-01 (respuestas normalizadas como en `refactor/x/banderas.py`) y, por viaje, las lecturas
  del front-end a catalogue contadas de dos maneras independientes: los contadores de la caché
  (lecturas, aciertos, llamadas al proveedor) y las peticiones que registra el propio catalogue en
  su /metrics; además, las consultas SELECT de catalogue-db y la memoria del front-end (RSS del
  proceso y memory.current de su cgroup). Sin el módulo (ss-x sin caché) solo cuenta catalogue.
- `comparar`: las respuestas normalizadas de dos salidas de `viajes` (equivalencia funcional).
- `comprobar`: para cada brazo del plan, fija su estado, hace los viajes y compara sus respuestas
  con las del primer brazo y sus lecturas por viaje con `manipulacion` del brazo. Sale con 1 si algo
  falla. Es el paso de comprobación de s5.json.
- `aciertos`: carga abierta corta con el generador del arnés y el registro de lecturas encendido;
  primero con la caché apagada (todas las lecturas van a catalogue y el registro da la distribución
  real de claves, sus instantes y la huella sha256 de cada respuesta), después encendida con la
  tolerancia dada. Compara la tasa de acierto medida con la que predice la simulación de la
  especificación (`operaciones.magnitudes.simular_cache`, 01 §1.4.4) sobre las lecturas de la
  primera fase, y declara la cardinalidad de claves, productos y cuentas.
- `simular`: la simulación sobre un registro de lecturas guardado y, con --tasa, la tasa de acierto
  analítica de una caché ideal con k claves leídas a tasa constante.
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

NS = "ss-x"
NODEPORT = {"ss-x": 30103}
PUERTO_CONTROL = 8090
JS_NINGUNO = None
SELECT_CATALOGUE_DB = ("mysql -uroot -p\"$MYSQL_ROOT_PASSWORD\" -N -B -e \"SHOW GLOBAL STATUS LIKE 'Com_select'\" "
                       "2>/dev/null | cut -f2")


def _run(cmd, timeout=120):
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0:
        raise RuntimeError(f"{' '.join(cmd[:6])}…: {r.stderr.strip()[-400:]}")
    return r.stdout


# Puras ------------------------------------------------------------------------------------------

def brazo_cache(estado):
    """Brazo en el formato del plan del arnés: banderas de la caché en el front-end."""
    return {"banderas": [{"servicio": "front-end", "puerto": PUERTO_CONTROL, "ruta": "/admin/brazo",
                          "estado": "/admin/estado", "cuerpo": dict(estado)}]}


def lecturas_catalogue(texto_metrics):
    """Peticiones servidas por catalogue según su /metrics, por método y ruta, sin salud ni métricas."""
    return campana.parse_prometheus(texto_metrics, "request_duration_seconds_count", ["method", "route"], ["health", "metrics"])


def delta(a, b):
    return {k: b.get(k, 0) - a.get(k, 0) for k in sorted(set(a) | set(b)) if b.get(k, 0) - a.get(k, 0)}


def contadores_cache(estado):
    claves = ("lecturas", "aciertos", "al_proveedor", "escrituras_vistas", "errores", "guardadas", "caducadas")
    return {k: estado[k] for k in claves if k in estado}


def lecturas_para_simular(registro, traza_de=None, campo_huella="huella"):
    """Objetos con la interfaz que espera `simular_cache` a partir del registro del módulo.

    Solo entran las lecturas que fueron al proveedor (con la caché apagada son todas). La traza de
    cada lectura no está en el registro: `traza_de` la asigna (por omisión, cada lectura es su propia
    traza, de modo que h = h_inter salvo por las lecturas repetidas dentro de un viaje).
    """
    out = []
    for i, fila in enumerate(registro["lecturas"]):
        if fila.get("acierto"):
            continue
        out.append(SimpleNamespace(clave=fila["clave"], huella=fila.get(campo_huella), inicio=fila["t0_us"], fin=fila["t1_us"],
                                   id=i, traza=traza_de(fila) if traza_de else i,
                                   span=SimpleNamespace(instancia=registro.get("instancia"))))
    return out


def simular(registro, tau_s):
    """Simulación de 01 §1.4.4; δ con la huella del cuerpo tal cual y con la de su forma canónica."""
    from operaciones.magnitudes import simular_cache

    tau = Fraction(int(round(tau_s * 1_000_000)))
    r = simular_cache(lecturas_para_simular(registro), tau)
    out = {k: (float(v) if isinstance(v, Fraction) else v) for k, v in r.items()}
    if any(f.get("huella_canonica") for f in registro["lecturas"]):
        canon = simular_cache(lecturas_para_simular(registro, campo_huella="huella_canonica"), tau)
        out["delta_canonica"] = float(canon["delta"]) if canon["delta"] is not None else None
    return out


def acierto_analitico(claves, tasa_lecturas, tau_s, duracion_s):
    """h de una caché ideal con `claves` claves equiprobables leídas a tasa total constante.

    Cada clave se llena una vez por periodo de τ más el tiempo hasta la siguiente lectura (≈ τ con
    tasas altas); en `duracion_s` hay unos claves × duracion_s / τ fallos, más uno por clave al empezar.
    """
    lecturas = tasa_lecturas * duracion_s
    if lecturas <= 0:
        return None
    por_clave = tasa_lecturas / claves
    periodo = tau_s + 1.0 / por_clave
    fallos = claves * max(1.0, duracion_s / periodo)
    return max(0.0, 1.0 - fallos / lecturas)


def cardinalidad(registro):
    claves = {}
    for fila in registro["lecturas"]:
        claves[fila["clave"]] = claves.get(fila["clave"], 0) + 1
    return {"claves_distintas": len(claves), "lecturas_por_clave": dict(sorted(claves.items(), key=lambda kv: -kv[1]))}


def huellas_por_clave(registro, campo="huella"):
    """Huellas distintas observadas por clave: con un recurso estable debería ser 1 (δ = 0)."""
    out = {}
    for fila in registro["lecturas"]:
        if fila.get(campo):
            out.setdefault(fila["clave"], set()).add(fila[campo])
    return {k: len(v) for k, v in out.items()}


# Clúster ----------------------------------------------------------------------------------------

class Copia:
    """Pods de la copia con la interfaz que espera `campana._curl` (atributo `paths`)."""

    def __init__(self, ns):
        self.ns = ns
        self.refrescar()

    def refrescar(self):
        datos = json.loads(_run(["kubectl", "-n", self.ns, "get", "pods", "-o", "json"]))
        self.paths = {self.ns: {}}
        for p in datos["items"]:
            if p["status"].get("phase") != "Running" or p["metadata"].get("deletionTimestamp"):
                continue
            self.paths[self.ns][p["metadata"]["name"]] = {"service": p["metadata"]["labels"].get("name"),
                                                          "node": p["spec"]["nodeName"], "ip": p["status"]["podIP"]}

    def pod(self, servicio):
        return next(n for n, i in self.paths[self.ns].items() if i["service"] == servicio)

    def http(self, servicio, puerto, ruta, metodo="GET", cuerpo=None):
        respuestas = campana._curl(self, self.ns, servicio, puerto, ruta, metodo, cuerpo)
        if len(respuestas) != 1:
            raise RuntimeError(f"{servicio}: {len(respuestas)} pods")
        return next(iter(respuestas.values()))

    def estado_cache(self):
        try:
            return json.loads(self.http("front-end", PUERTO_CONTROL, "/admin/estado"))
        except (RuntimeError, json.JSONDecodeError, subprocess.SubprocessError):
            return None

    def catalogue(self):
        return lecturas_catalogue(self.http("catalogue", 80, "/metrics"))

    def selects_catalogue_db(self):
        salida = _run(["kubectl", "-n", self.ns, "exec", "deploy/catalogue-db", "--", "sh", "-c", SELECT_CATALOGUE_DB])
        return int(salida.strip().splitlines()[-1])

    def memoria_front(self):
        texto = _run(["kubectl", "-n", self.ns, "exec", f"pod/{self.pod('front-end')}", "--", "sh", "-c",
                      "cat /sys/fs/cgroup/memory.current 2>/dev/null || cat /sys/fs/cgroup/memory/memory.usage_in_bytes"])
        return int(texto.strip())

    def frente(self):
        return campana.c2.node_ip(campana.NODO_FRONTAL), NODEPORT[self.ns]

    def fijar(self, estado):
        r = campana.fijar_banderas(self, brazo_cache(estado), self.ns)
        if not r["ok"]:
            raise RuntimeError(f"estado de la caché no fijado: {json.dumps(r)[:600]}")
        return r

    def lecturas(self):
        return json.loads(self.http("front-end", PUERTO_CONTROL, "/admin/lecturas"))

    def vaciar_lecturas(self):
        self.http("front-end", PUERTO_CONTROL, "/admin/lecturas/vaciar", "POST", {})


def _articulo(copia):
    import http.client

    from entorno.generador_abierto import articulo

    host, puerto = copia.frente()
    conn = http.client.HTTPConnection(host, puerto, timeout=30)
    try:
        conn.request("GET", "/catalogue")
        filas = json.loads(conn.getresponse().read())
    finally:
        conn.close()
    return articulo(filas), len(filas)


def lectura_estructural(copia):
    return {"cache": copia.estado_cache(), "catalogue": copia.catalogue(), "catalogue_db_select": copia.selects_catalogue_db(),
            "memoria_cgroup": copia.memoria_front(), "t": time.time()}


def por_viaje(antes, despues, n):
    out = {"catalogue": {k: v / n for k, v in delta(antes["catalogue"], despues["catalogue"]).items()},
           "catalogue_total": sum(delta(antes["catalogue"], despues["catalogue"]).values()) / n,
           "catalogue_db_select": (despues["catalogue_db_select"] - antes["catalogue_db_select"]) / n}
    if antes["cache"] and despues["cache"]:
        out["cache"] = {k: v / n for k, v in delta(contadores_cache(antes["cache"]), contadores_cache(despues["cache"])).items()}
    return out


def viajes(copia, n, estado=None):
    """N viajes con el estado dado; respuestas normalizadas y lecturas a catalogue por viaje."""
    from refactor.x.banderas import viaje

    if estado is not None:
        copia.fijar(estado)
    item, productos = _articulo(copia)
    host, puerto = copia.frente()
    filas, lecturas = [], []
    for i in range(n):
        antes = lectura_estructural(copia)
        pasos, pedido = viaje(host, puerto, item)
        despues = lectura_estructural(copia)
        filas.append(pasos)
        lecturas.append(por_viaje(antes, despues, 1))
    return {"ns": copia.ns, "estado": estado, "productos_en_catalogo": productos, "item": item, "viajes": filas,
            "por_viaje": lecturas, "estado_final": copia.estado_cache(), "memoria_cgroup": copia.memoria_front()}


def comparar_viajes(a, b):
    from refactor.x.banderas import comparar

    out = []
    for i, (x, y) in enumerate(zip(a["viajes"], b["viajes"])):
        out += [f"viaje {i}: {d}" for d in comparar(x, y)]
    if len(a["viajes"]) != len(b["viajes"]):
        out.append(f"{len(a['viajes'])} frente a {len(b['viajes'])} viajes")
    return out


def comprobar_manipulacion(esperado, medido):
    """Desviaciones de las lecturas por viaje frente a lo declarado (`manipulacion` del brazo)."""
    fallos = []
    viajes_ = medido["por_viaje"][esperado.get("desde_viaje", 0):]
    for clave, valor in esperado.items():
        if clave == "desde_viaje":
            continue
        if clave == "catalogue_por_viaje":
            obs = [v["catalogue_total"] for v in viajes_]
        elif clave.startswith("cache."):
            obs = [(v.get("cache") or {}).get(clave.split(".", 1)[1], 0) for v in viajes_]
        else:
            continue
        if any(o != valor for o in obs):
            fallos.append(f"{clave}: {obs} (esperado {valor})")
    return fallos


# Órdenes ---------------------------------------------------------------------------------------

def orden_viajes(args):
    copia = Copia(args.ns)
    return viajes(copia, args.n, json.loads(args.estado) if args.estado else None)


def orden_comparar(args):
    a, b = json.loads(Path(args.a).read_text()), json.loads(Path(args.b).read_text())
    diferencias = comparar_viajes(a, b)
    return {"a": args.a, "b": args.b, "iguales": not diferencias, "diferencias": diferencias, "_codigo": 0 if not diferencias else 1}


def orden_comprobar(args):
    plan = json.loads(Path(args.plan).read_text())
    copia = Copia(args.ns)
    filas, base, fallos_total = [], None, 0
    try:
        for nombre, info in plan["brazos"].items():
            estado = next(b["cuerpo"] for b in info["banderas"] if b["servicio"] == "front-end")
            medido = viajes(copia, args.n, estado)
            fallos = []
            if base is None:
                base = medido
            else:
                fallos += [f"equivalencia: {d}" for d in comparar_viajes(base, medido)]
            for pasos in medido["viajes"]:
                if any(p["estado"] >= 400 for p in pasos):
                    fallos.append(f"viaje con error: {[p['estado'] for p in pasos]}")
            fallos += comprobar_manipulacion(info.get("manipulacion") or {}, medido)
            fallos_total += len(fallos)
            filas.append({"brazo": nombre, "medido": medido, "fallos": fallos})
            print(f"{nombre}: catalogue por viaje {[v['catalogue_total'] for v in medido['por_viaje']]}, "
                  f"caché {[v.get('cache') for v in medido['por_viaje']]}, fallos {fallos}", flush=True)
    finally:
        copia.fijar({"cache": False})
    return {"ns": args.ns, "plan": args.plan, "brazos": filas, "ok": fallos_total == 0, "_codigo": 0 if fallos_total == 0 else 1}


def _carga(copia, tasa, duracion, semilla):
    from entorno.generador_abierto import Generador

    host, puerto = copia.frente()
    gen = Generador(f"http://{host}:{puerto}", tasa, duracion, semilla, inicio=time.time() + 1, retraso_max_s=1e9)
    registros = gen.ejecutar()
    return {"viajes": len(registros), "admitidos": sum(1 for r in registros if r.get("admitido")),
            "cuentas": len(gen.cuentas), "item": gen.item}


def orden_aciertos(args):
    copia = Copia(args.ns)
    fases = {}
    try:
        for fase, estado in (("apagada", {"cache": False, "registro": True}),
                             ("encendida", {"cache": True, "tau_s": args.tau, "registro": True})):
            copia.fijar(estado)
            copia.vaciar_lecturas()
            antes = lectura_estructural(copia)
            carga = _carga(copia, args.tasa, args.duracion, args.semilla)
            despues = lectura_estructural(copia)
            registro = copia.lecturas()
            n = carga["admitidos"] or 1
            c0, c1 = contadores_cache(antes["cache"]), contadores_cache(despues["cache"])
            dc = delta(c0, c1)
            fases[fase] = {
                "estado": estado, "carga": carga, "contadores": dc, "por_viaje": por_viaje(antes, despues, n),
                "h_medida": (dc.get("aciertos", 0) / dc["lecturas"]) if dc.get("lecturas") else None,
                "cardinalidad": cardinalidad(registro), "huellas_por_clave": huellas_por_clave(registro),
                "huellas_canonicas_por_clave": huellas_por_clave(registro, "huella_canonica"),
                "registradas": len(registro["lecturas"]),
                "memoria": {"rss_antes": antes["cache"]["memoria"]["rss"], "rss_despues": despues["cache"]["memoria"]["rss"],
                            "cgroup_antes": antes["memoria_cgroup"], "cgroup_despues": despues["memoria_cgroup"],
                            "bytes_guardados": despues["cache"]["bytes_guardados"], "entradas": despues["cache"]["entradas"]},
            }
            if fase == "apagada":
                fases[fase]["simulacion"] = {f"tau_{t}": simular(registro, t) for t in sorted({args.tau / 4, args.tau, args.tau * 4})}
                lecturas_s = len(registro["lecturas"]) / args.duracion
                fases[fase]["analitica"] = acierto_analitico(fases[fase]["cardinalidad"]["claves_distintas"], lecturas_s,
                                                              args.tau, args.duracion)
                if args.guardar_lecturas:
                    Path(args.guardar_lecturas).write_text(json.dumps(registro) + "\n")
    finally:
        copia.fijar({"cache": False, "registro": False})
        copia.vaciar_lecturas()
    sim = fases["apagada"]["simulacion"][f"tau_{args.tau}"]
    return {"ns": args.ns, "tasa": args.tasa, "duracion_s": args.duracion, "tau_s": args.tau, "fases": fases,
            "comparacion": {"h_simulada": sim["h"], "h_inter_simulada": sim["h_inter"], "delta_simulada": sim["delta"],
                            "delta_canonica_simulada": sim.get("delta_canonica"),
                            "h_medida": fases["encendida"]["h_medida"], "h_analitica": fases["apagada"]["analitica"]}}


def orden_simular(args):
    registro = json.loads(Path(args.lecturas).read_text())
    out = {"tau_s": args.tau, "simulacion": simular(registro, args.tau), "cardinalidad": cardinalidad(registro)}
    if args.tasa:
        out["analitica"] = acierto_analitico(out["cardinalidad"]["claves_distintas"], args.tasa, args.tau, args.duracion)
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("orden", choices=("viajes", "comparar", "comprobar", "aciertos", "simular"))
    parser.add_argument("--ns", default=NS)
    parser.add_argument("--salida")
    parser.add_argument("--estado")
    parser.add_argument("--n", type=int, default=3)
    parser.add_argument("--a")
    parser.add_argument("--b")
    parser.add_argument("--plan")
    parser.add_argument("--tasa", type=float, default=10.0)
    parser.add_argument("--duracion", type=float, default=60.0)
    parser.add_argument("--tau", type=float, default=60.0)
    parser.add_argument("--semilla", type=int, default=20261120)
    parser.add_argument("--lecturas")
    parser.add_argument("--guardar-lecturas")
    args = parser.parse_args(argv)
    salida = {"viajes": orden_viajes, "comparar": orden_comparar, "comprobar": orden_comprobar, "aciertos": orden_aciertos,
              "simular": orden_simular}[args.orden](args)
    codigo = salida.pop("_codigo", 0) if isinstance(salida, dict) else 0
    texto = json.dumps(salida, indent=1, ensure_ascii=False, default=str)
    if args.salida:
        Path(args.salida).parent.mkdir(parents=True, exist_ok=True)
        Path(args.salida).write_text(texto + "\n")
    else:
        print(texto)
    return codigo


if __name__ == "__main__":
    sys.exit(main())
