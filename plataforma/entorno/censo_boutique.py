"""Censo estructural de Online Boutique con el generador determinista y el Jaeger propio de la copia.

    python3 plataforma/entorno/censo_boutique.py censar --ns ob-x --viajes 40 --tasa 2 \
        --out material-local/tmp/censo.json [--variante base] [--arranque 0] [--limite 5000]
    python3 plataforma/entorno/censo_boutique.py diagnosticar --registro R.json --censo PASO ... \
        --salida DIR [--declaraciones D.json]

Es el paso `censo` del arnés (`campana.py`) cuando el plan declara `"sistema": "online-boutique"`,
con la forma del censo de Sock Shop (`frontend_trazas/censo.py`): la recolección lo lee igual
(`python3 -m plataforma recolectar arnes --censo PASO`). Requiere la copia con el componente de
trazado (`ob-x-trazas`: colector y Jaeger 1.22 en memoria en el mismo espacio de nombres).

1. Lee los contadores de llamadas cliente de `frontend` y `checkoutservice` (`GET /admin/llamadas`).
2. Lanza `viajes` viajes de `viaje_boutique.Generador` a la tasa dada, con llegadas uniformes, tras
   `arranque` segundos de la misma carga que no cuentan (la meseta empieza al acabar el arranque, y
   la consulta a Jaeger, un segundo antes).
3. Vuelve a leer los contadores, espera a que el SDK (lotes de 5 s) y el colector entreguen los
   spans, y, si el arnés la da, mide la ventana de silencio con el trazado encendido.
4. Consulta Jaeger (`/api/traces`) una vez por servicio de `SERVICIOS` en el intervalo completo, sin
   reenvío de puertos: con `curl` desde el nodo del pod de Jaeger de la copia. `checkoutservice`
   rompe la propagación en `Convert` (`context.TODO()`), así que sus conversiones abren trazas
   propias que no contienen spans de `frontend`: por eso se consulta también por `checkoutservice` y
   `recommendationservice`. Las respuestas se funden por `traceID` (una traza repetida es la misma) y
   se guardan como un solo documento de la API de Jaeger (`{"data": [...]}`), ordenado por
   `traceID` y comprimido sin fecha; el resumen registra las consultas, el límite, si alguna quedó
   truncada (devolvió tantas trazas como el límite), el archivo y su SHA-256.
5. Resume la meseta: llamadas por viaje y por arista según las trazas y según los contadores,
   tamaños medios por método (`rpc.request.size`, `rpc.response.size`), aristas del lector heredado
   y, con `variante`, las discrepancias con la predicción de `refactor/boutique/comprobaciones.py`.

`diagnosticar` recolecta cada censo con `python3 -m plataforma recolectar arnes` y lo pasa por
`python3 -m plataforma diagnosticar`, y deja la salida de cada uno en `DIR/<censo>/`.
"""

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "plataforma"))
from dependencias.aristas import edges_from_jaeger  # noqa: E402
from entorno import viaje_boutique as vb  # noqa: E402
from entorno.frontend_trazas.censo import guardar_volcado  # noqa: E402
from refactor.boutique import comprobaciones as cb  # noqa: E402

SERVICIOS = ("frontend", "checkoutservice", "recommendationservice")
PUERTO_ADMIN = {"frontend": 8080, "checkoutservice": 8081}
PUERTO_JAEGER = 16686
DECLARACIONES = RAIZ / "plataforma" / "entorno" / "campana" / "declaraciones" / "online-boutique.json"


# Puras ------------------------------------------------------------------------------------------

def fundir_trazas(respuestas):
    """Un documento de la API de Jaeger con las trazas de varias respuestas, sin repetir `traceID`.

    Las trazas se ordenan por `traceID` para que el volcado no dependa del orden de las consultas.
    Una respuesta con errores es un error, no cero trazas.
    """
    trazas = {}
    for r in respuestas:
        if r.get("errors"):
            raise ValueError(f"Jaeger devolvió errores: {r['errors']}")
        for t in r.get("data") or []:
            trazas.setdefault(t.get("traceID"), t)
    datos = [trazas[k] for k in sorted(trazas, key=str)]
    return {"data": datos, "total": len(datos), "limit": 0, "offset": 0, "errors": None}


def en_intervalo(payload, desde_us, hasta_us):
    """Las trazas con sus spans de inicio en [desde_us, hasta_us) (las trazas vacías se quitan)."""
    out = []
    for t in payload.get("data") or []:
        spans = [s for s in t.get("spans") or [] if desde_us <= int(s.get("startTime", 0)) < hasta_us]
        if spans:
            out.append(dict(t, spans=spans))
    return {"data": out}


def sumar_contadores(lecturas):
    """{servicio: {"por_servicio": {...}, "por_metodo": {...}}} sumando los pods de cada servicio."""
    out = {}
    for servicio, por_pod in lecturas.items():
        total = {"por_servicio": {}, "por_metodo": {}}
        for datos in por_pod:
            for clave in total:
                for k, v in (datos.get(clave) or {}).items():
                    total[clave][k] = total[clave].get(k, 0) + v
        out[servicio] = total
    return out


def diferencia_metodos(antes, despues, viajes):
    """Llamadas por viaje de cada método cliente según los contadores: {"servicio→método": n}."""
    out = {}
    for origen, d in despues.items():
        a = (antes.get(origen) or {}).get("por_metodo") or {}
        for metodo, n in (d.get("por_metodo") or {}).items():
            delta = n - a.get(metodo, 0)
            if delta and not any(x in metodo for x in ("TraceService", "grpc.health")):
                out[f"{origen}→{metodo.lstrip('/')}"] = round(delta / viajes, 3) if viajes else None
    return dict(sorted(out.items()))


# Clúster ----------------------------------------------------------------------------------------

def _run(cmd, timeout=120):
    return subprocess.run(cmd, capture_output=True, text=True, check=True, timeout=timeout).stdout


def _pods(ns, app):
    datos = json.loads(_run(["kubectl", "-n", ns, "get", "pods", "-l", f"app={app}", "-o", "json"]))
    return [p for p in datos["items"] if p["status"].get("phase") == "Running" and not p["metadata"].get("deletionTimestamp")]


def _curl(nodo, url, timeout=60):
    """Bytes tal cual de una petición GET hecha desde un nodo del clúster."""
    r = subprocess.run(["docker", "exec", nodo, "curl", "-sS", "--fail", "-m", str(timeout), url], capture_output=True,
                       check=True, timeout=timeout + 30)
    return r.stdout


def contadores(ns):
    """Contadores de llamadas cliente de frontend y checkoutservice, sumados por servicio."""
    lecturas = {}
    for app, puerto in PUERTO_ADMIN.items():
        lecturas[app] = [json.loads(_curl(p["spec"]["nodeName"], f"http://{p['status']['podIP']}:{puerto}/admin/llamadas", 15))
                         for p in _pods(ns, app)]
    return sumar_contadores(lecturas)


def reinicios_jaeger(ns):
    try:
        return {p["metadata"]["name"]: sum(c.get("restartCount", 0) for c in p["status"].get("containerStatuses") or [])
                for p in _pods(ns, "jaeger")}
    except (subprocess.SubprocessError, OSError, ValueError):
        return None


def consultar(ns, inicio_us, fin_us, limite, servicios=SERVICIOS):
    """(bytes del documento fundido, consultas, truncado, trazas por consulta)."""
    pods = _pods(ns, "jaeger")
    if len(pods) != 1:
        raise RuntimeError(f"{len(pods)} pods de Jaeger en {ns}; el censo exige el componente de trazado")
    nodo, ip = pods[0]["spec"]["nodeName"], pods[0]["status"]["podIP"]
    respuestas, consultas, por_consulta, truncado = [], [], {}, False
    for servicio in servicios:
        ruta = f"/api/traces?service={servicio}&start={inicio_us}&end={fin_us}&limit={limite}"
        datos = json.loads(_curl(nodo, f"http://{ip}:{PUERTO_JAEGER}{ruta}", 180).decode())
        n = len(datos.get("data") or [])
        por_consulta[servicio] = n
        truncado = truncado or n >= limite
        respuestas.append(datos)
        consultas.append(f"JAEGER{ruta}")
    fundido = fundir_trazas(respuestas)
    return json.dumps(fundido, ensure_ascii=False, separators=(",", ":")).encode(), consultas, truncado, por_consulta


def censar(ns, base, viajes, tasa, semilla=20261114, espera_ingesta_s=15, salida=None, base_rutas=None, limite=5000,
           claves=None, silencio=None, arranque_s=0.0, variante=None, servicios=SERVICIOS):
    """Censo con carga uniforme y, si se da, ventana de silencio (`silencio()` -> (id, fila)).

    Devuelve el resumen con las claves que lee la recolección (`archivo_trazas`, `sha256_trazas`,
    `consulta`, `limite`, `truncado`, `carga_us`, `pedidos_admitidos`, `ns`, `generador`) y las del
    censo estructural de Online Boutique.
    """
    from entorno.frontend_trazas.censo import _bordes_us

    ausentes = [p["metadata"]["name"] for p in _pods(ns, "currencyservice")] if variante == "sin_divisas" else []
    c0 = contadores(ns)
    jaeger_antes = reinicios_jaeger(ns)
    duracion = arranque_s + viajes / tasa
    gen = vb.Generador(base, tasa, duracion, semilla, inicio=time.time() + 1, proceso="uniforme", retraso_max_s=1e9, claves=claves)
    meseta_us = int((gen.inicio + arranque_s) * 1e6) if arranque_s else int(gen.inicio * 1e6) - 1_000_000
    # Con arranque, la consulta empieza 1 s antes de la meseta: las trazas del arranque no cuentan y
    # gastarían el límite de la consulta.
    inicio_us = meseta_us - 1_000_000 if arranque_s else meseta_us
    registros = gen.ejecutar()
    time.sleep(1.0)
    c1 = contadores(ns)
    time.sleep(espera_ingesta_s)
    fin_carga_us = int(time.time() * 1e6)
    silencio_id = silencio_fila = None
    if silencio is not None:
        silencio_id, silencio_fila = silencio()
        time.sleep(espera_ingesta_s)
    fin_us = int(time.time() * 1e6)
    crudo, consultas, truncado, por_consulta = consultar(ns, inicio_us, fin_us, limite, servicios)
    jaeger_despues = reinicios_jaeger(ns)
    volcado = guardar_volcado(crudo, salida, base_rutas) if salida is not None else {}
    payload = json.loads(crudo.decode())
    meseta = [r for r in registros if r["t_prog"] * 1e6 >= meseta_us]
    pedidos = sum(1 for r in meseta if r["admitido"])
    en_meseta = en_intervalo(payload, meseta_us, fin_carga_us)
    traza = cb.resumen_spans(cb.spans_cliente(en_meseta["data"]), len(meseta)) if meseta else None
    total_admitidos = sum(1 for r in registros if r["admitido"])
    por_contador = cb.diferencias_contador(c0, c1, len(registros))
    resumen = {
        "ns": ns,
        "sistema": "online-boutique",
        "viajes": len(meseta),
        "viajes_arranque": len(registros) - len(meseta),
        "pedidos_admitidos": pedidos,
        "pedidos_admitidos_total": total_admitidos,
        "no_admitidos": [r.get("fallo") for r in registros if not r["admitido"]][:5],
        "trazas": len(payload.get("data") or []),
        "trazas_por_consulta": por_consulta,
        "truncado": truncado,
        "consulta": " ; ".join(consultas),
        "consultas": consultas,
        "jaeger_api": f"/api/traces (Jaeger de {ns}, curl desde el nodo del pod)",
        "servicio_consultado": ",".join(servicios),
        "limite": limite,
        "inicio_us": inicio_us,
        "fin_us": fin_us,
        "carga_us": [meseta_us, fin_carga_us],
        "arranque_s": arranque_s,
        "jaeger_reinicios": {"antes": jaeger_antes, "despues": jaeger_despues},
        "jaeger_estable": None if jaeger_antes is None or jaeger_despues is None else jaeger_antes == jaeger_despues,
        "silencio": silencio_id,
        "silencio_us": _bordes_us(silencio_fila),
        **volcado,
        "generador": {"tasa": tasa, "proceso": "uniforme", "semilla": semilla, "claves": gen.resumen_claves,
                      "cuentas": gen.n_sesiones, "item": None, "emisor": "viaje_boutique"},
        "aristas": [dict(a, por_viaje=round(a["calls"] / len(meseta), 3) if meseta else None)
                    for a in edges_from_jaeger(en_meseta)],
        "traza": traza,
        "contadores_antes": c0,
        "contadores_despues": c1,
        "contador_por_arista": por_contador,
        "contador_llamadas_por_viaje": round(sum(por_contador.values()), 3),
        "contador_por_metodo": diferencia_metodos(c0, c1, len(registros)),
    }
    if variante is not None:
        esperado = cb.prediccion(variante)
        sin_rec = {k: v for k, v in esperado.items() if not k.startswith("recommendationservice")}
        errores = []
        if ausentes:
            errores.append(f"variante sin_divisas con currencyservice desplegado: {ausentes}")
        if total_admitidos != len(registros):
            errores.append(f"viajes no admitidos: {len(registros) - total_admitidos}")
        if truncado:
            errores.append("consulta de Jaeger truncada")
        if traza is not None:
            errores += ["traza: " + e for e in cb.comparar_prediccion(traza["por_arista"], esperado, cb.tolerancia(variante))]
            errores += ["traza: " + e for e in cb.comparar_metodos(traza["por_metodo"], variante)]
        errores += ["contador: " + e for e in cb.comparar_prediccion(por_contador, sin_rec, cb.tolerancia(variante))]
        resumen.update({"variante": variante, "prediccion": {"llamadas_por_viaje": sum(esperado.values()), "aristas": len(esperado),
                                                              "por_arista": esperado},
                        "errores": errores, "ok": not errores})
    return resumen


# Recolección y diagnóstico de los censos de un registro ---------------------------------------------

def diagnosticar(registro, censos, salida, declaraciones=DECLARACIONES, protocolo=None, incluir_invalidas=False):
    """`plataforma recolectar arnes` y `plataforma diagnosticar` sobre cada censo; {censo: salida}.

    Si el censo tuvo ventana de silencio, se recolecta con ella (`--paso`): trae las lecturas por pod,
    los volcados de manifiestos y el silencio trazado que piden G1b, G4 y R3. Con `incluir_invalidas`,
    también si esa ventana es inválida.
    """
    datos = json.loads(Path(registro).read_text())
    out = {}
    for censo in censos:
        destino = Path(salida) / censo
        destino.mkdir(parents=True, exist_ok=True)
        silencio = (datos.get("steps", {}).get(censo) or {}).get("silencio")
        filtro = ["--paso", silencio] + (["--incluir-invalidas"] if incluir_invalidas else []) if silencio else ["--solo-censo"]
        cmd = [sys.executable, "-m", "plataforma", "recolectar", "arnes", "--registro", str(registro), "--censo", censo,
               *filtro, "--declaraciones", str(declaraciones), "--salida", str(destino / "obs")]
        if protocolo:
            cmd += ["--protocolo", str(protocolo)]
        r = subprocess.run(cmd, capture_output=True, text=True, cwd=RAIZ)
        (destino / "recolectar.txt").write_text(r.stdout + r.stderr)
        fila = {"recolectar": r.returncode}
        if r.returncode == 0:
            d = subprocess.run([sys.executable, "-m", "plataforma", "diagnosticar", str(destino / "obs" / "observacion.json")],
                               capture_output=True, text=True, cwd=RAIZ)
            (destino / "diagnostico.txt").write_text(d.stdout + d.stderr)
            fila["diagnosticar"] = d.returncode
            fila["resumen"] = next((x for x in d.stdout.splitlines() if x.startswith("Diagnóstico:")), None)
        out[censo] = fila
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="orden", required=True)
    c = sub.add_parser("censar")
    c.add_argument("--ns", default="ob-x")
    c.add_argument("--nodeport", type=int, default=30110)
    c.add_argument("--viajes", type=int, default=40)
    c.add_argument("--tasa", type=float, default=2.0)
    c.add_argument("--arranque", type=float, default=0.0)
    c.add_argument("--variante", choices=sorted(list(cb.BANDERAS) + ["sin_divisas"]))
    c.add_argument("--limite", type=int, default=5000)
    c.add_argument("--semilla", type=int, default=20261114)
    c.add_argument("--out", required=True)
    d = sub.add_parser("diagnosticar")
    d.add_argument("--registro", required=True)
    d.add_argument("--censo", action="append", required=True)
    d.add_argument("--salida", required=True)
    d.add_argument("--declaraciones", default=str(DECLARACIONES))
    d.add_argument("--protocolo")
    d.add_argument("--incluir-invalidas", action="store_true")
    args = ap.parse_args(argv)
    if args.orden == "diagnosticar":
        r = diagnosticar(args.registro, args.censo, args.salida, args.declaraciones, args.protocolo, args.incluir_invalidas)
        print(json.dumps(r, indent=1, ensure_ascii=False))
        return 0 if all(x.get("recolectar") == 0 and x.get("diagnosticar") in (0, None) for x in r.values()) else 1
    from entorno import campana2 as c2

    out = Path(args.out)
    resultado = censar(args.ns, f"http://{c2.node_ip()}:{args.nodeport}", args.viajes, args.tasa, semilla=args.semilla,
                       salida=out.with_name(out.stem + "-jaeger.json.gz"), base_rutas=out.parent, limite=args.limite,
                       arranque_s=args.arranque, variante=args.variante)
    # Un censo suelto se guarda como un registro con un paso, para que la recolección lo lea igual.
    registro = {"meta": {"params": {"nombre": out.stem, "sistema": "online-boutique"}},
                "steps": {"censo": {"type": "census", "final": True, "tracing": True, **resultado}}}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(registro, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps({k: resultado.get(k) for k in ("viajes", "pedidos_admitidos", "trazas", "truncado", "ok", "errores")},
                     ensure_ascii=False))
    return 0 if resultado.get("ok", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())
