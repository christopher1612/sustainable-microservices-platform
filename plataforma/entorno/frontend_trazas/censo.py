"""Censo estructural con el front-end trazado: grafo completo, enlaces y peticiones a user.

    python3 plataforma/entorno/frontend_trazas/censo.py --ns ss-x --base http://172.18.0.2:30103 \
        --viajes 150 --tasa 3 --out material-local/tmp/entorno/censo.json

Requiere el trazado encendido en la copia (`conmutar.py encender --todo`). Lanza N viajes del
recorrido inscrito con el generador abierto, lee de Jaeger las trazas cuya raíz es el front-end
y calcula:

- las aristas (`dependencias.aristas.edges_from_jaeger`), con llamadas y bytes por viaje;
- los enlaces: cuántos spans CLIENT del front-end tienen como padre el span SERVER de entrada
  y cuántos tienen un span hijo emitido por el servicio de destino (la traza sigue aguas abajo);
- las operaciones de entrada (spans raíz) y las peticiones a cada servicio por pedido,
  contadas de dos maneras independientes: spans CLIENT hacia el servicio (de cualquier
  llamador) y spans SERVER emitidos por el propio servicio;
- para user, además, la diferencia de `request_duration_seconds_count` de su `/metrics`
  (sin la ruta health), una tercera cuenta que no depende del trazado.

Con --out se guarda además la respuesta cruda de `/api/traces` (`<out sin .json>-jaeger.json.gz`,
comprimida sin fecha para que su huella sea estable) y el resumen registra la consulta completa,
el límite, el intervalo [inicio_us, fin_us), el archivo, su SHA-256 y si quedó truncada: con eso la
recolección (`plataforma recolectar arnes --censo … --trazas …`) lee el censo sin reconstruirlo.
El reenvío de puerto a jaeger-query se abre solo durante la consulta.

En el arnés, el censo puede ir seguido de una ventana de silencio con el trazado encendido (para
R3): la consulta se hace después del silencio y cubre la carga y el silencio, y el resumen guarda
el intervalo de la carga (`carga_us`) y el identificador de la ventana de silencio.
"""

import argparse
import contextlib
import hashlib
import json
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

if __package__ and __package__.count(".") >= 2:  # plataforma.entorno.frontend_trazas
    from ...dependencias.aristas import edges_from_jaeger
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from dependencias.aristas import edges_from_jaeger

JAEGER_LOCAL = "http://127.0.0.1:16686"


def _tags(span):
    return {t.get("key"): t.get("value") for t in span.get("tags") or []}


def _servicio(traza, span):
    return ((traza.get("processes") or {}).get(span.get("processID")) or {}).get("serviceName")


def _padre(span):
    for ref in span.get("references") or []:
        if ref.get("refType") == "CHILD_OF":
            return ref.get("spanID")
    return None


def _destino(tags):
    url = tags.get("http.url") or ""
    host = urllib.parse.urlparse(url if "://" in url else f"//{url}").hostname
    return host.split(".")[0] if host else tags.get("peer.service")


def analizar(payload, origen="front-end"):
    """Enlaces, raíces y peticiones por servicio de un payload de /api/traces."""
    enlaces = {}
    raices = {}
    clientes_hacia = {}
    servidores_de = {}
    for traza in payload.get("data") or []:
        spans = {s["spanID"]: s for s in traza.get("spans") or []}
        hijos = {}
        for s in spans.values():
            hijos.setdefault(_padre(s), []).append(s)
        for s in spans.values():
            tags = _tags(s)
            servicio = _servicio(traza, s)
            tipo = tags.get("span.kind")
            if _padre(s) is None:
                raices[f"{servicio}: {s.get('operationName')}"] = raices.get(f"{servicio}: {s.get('operationName')}", 0) + 1
            if tipo == "server":
                servidores_de[servicio] = servidores_de.get(servicio, 0) + 1
            if tipo != "client":
                continue
            destino = _destino(tags)
            clientes_hacia[destino] = clientes_hacia.get(destino, 0) + 1
            if servicio != origen:
                continue
            fila = enlaces.setdefault(destino, {"clientes": 0, "padre_es_entrada": 0, "con_hijo_del_destino": 0})
            fila["clientes"] += 1
            padre = spans.get(_padre(s))
            if padre is not None and _servicio(traza, padre) == origen and _tags(padre).get("span.kind") == "server":
                fila["padre_es_entrada"] += 1
            if any(_servicio(traza, h) == destino for h in hijos.get(s["spanID"], [])):
                fila["con_hijo_del_destino"] += 1
    return {"enlaces": enlaces, "raices": raices, "clientes_hacia": clientes_hacia, "servidores_de": servidores_de}


def por_pedido(conteos, pedidos):
    return {k: round(v / pedidos, 3) for k, v in conteos.items()} if pedidos else None


def parse_peticiones_user(texto):
    """Suma de request_duration_seconds_count por ruta, sin health."""
    out = {}
    for linea in texto.splitlines():
        if not linea.startswith("request_duration_seconds_count{"):
            continue
        etiquetas, _, valor = linea.rpartition(" ")
        ruta = etiquetas.split('route="', 1)[1].split('"', 1)[0] if 'route="' in etiquetas else "?"
        metodo = etiquetas.split('method="', 1)[1].split('"', 1)[0] if 'method="' in etiquetas else "?"
        if ruta == "health":
            continue
        clave = f"{metodo} {ruta}"
        out[clave] = out.get(clave, 0) + int(float(valor))
    return out


def diferencia(a, b):
    return {k: b.get(k, 0) - a.get(k, 0) for k in sorted(set(a) | set(b)) if b.get(k, 0) - a.get(k, 0)}


# Acceso al clúster -------------------------------------------------------------------------------

def _run(cmd, timeout=120):
    return subprocess.run(cmd, capture_output=True, text=True, check=True, timeout=timeout).stdout


def metricas_user(ns):
    pod = json.loads(_run(["kubectl", "-n", ns, "get", "pods", "-l", "name=user", "-o", "json"]))["items"][0]
    texto = _run(["docker", "exec", pod["spec"]["nodeName"], "curl", "-s", "-m", "5", f"http://{pod['status']['podIP']}:80/metrics"])
    return parse_peticiones_user(texto)


def consulta_url(inicio_us, fin_us, servicio="front-end", limite=5000, base=JAEGER_LOCAL):
    return f"{base}/api/traces?service={servicio}&start={inicio_us}&end={fin_us}&limit={limite}"


def trazas_crudas(url):
    """Bytes tal cual de la respuesta de /api/traces."""
    with urllib.request.urlopen(url, timeout=120) as resp:
        return resp.read()


def trazas(inicio_us, fin_us, servicio="front-end", limite=5000, base=JAEGER_LOCAL):
    datos = json.loads(trazas_crudas(consulta_url(inicio_us, fin_us, servicio, limite, base)).decode())
    datos["truncado"] = len(datos.get("data") or []) >= limite
    return datos


def guardar_volcado(crudo, ruta, base_rutas=None):
    """Guarda la respuesta cruda comprimida sin fecha; {archivo_trazas, sha256_trazas, bytes…}."""
    import gzip
    import os

    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    contenido = gzip.compress(crudo, compresslevel=6, mtime=0) if ruta.suffix == ".gz" else crudo
    ruta.write_bytes(contenido)
    archivo = os.path.relpath(ruta, base_rutas) if base_rutas is not None else str(ruta)
    return {"archivo_trazas": Path(archivo).as_posix(), "sha256_trazas": hashlib.sha256(contenido).hexdigest(),
            "bytes_trazas": len(contenido), "bytes_trazas_sin_comprimir": len(crudo)}


def reinicios_jaeger(ejecutar=None):
    """{pod: reinicios} de los pods de Jaeger. Jaeger guarda en memoria: un reinicio pierde trazas."""
    ejecutar = ejecutar or _run
    try:
        pods = json.loads(ejecutar(["kubectl", "-n", "jaeger", "get", "pods", "-o", "json"]))["items"]
    except (subprocess.SubprocessError, OSError, ValueError):
        return None
    return {p["metadata"]["name"]: sum(c.get("restartCount", 0) for c in p["status"].get("containerStatuses") or []) for p in pods}


def jaeger_estable(antes, despues):
    """True si los mismos pods de Jaeger siguen con los mismos reinicios; None si no se pudo leer."""
    if antes is None or despues is None:
        return None
    return antes == despues


@contextlib.contextmanager
def reenvio_jaeger(puerto=16686, espera_s=3):
    """Reenvío de puerto a jaeger-query mientras dura el bloque; se cierra siempre."""
    proceso = subprocess.Popen(["kubectl", "-n", "jaeger", "port-forward", "svc/jaeger-query", f"{puerto}:80"],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        time.sleep(espera_s)
        yield f"http://127.0.0.1:{puerto}"
    finally:
        proceso.terminate()
        proceso.wait()


def censar(ns, base, viajes, tasa, semilla=20261114, espera_ingesta_s=8, salida=None, base_rutas=None, limite=5000,
           claves=None, silencio=None, servicio="front-end"):
    """Censo con carga uniforme; con `salida`, guarda el volcado crudo. `silencio()` corre tras la carga.

    `silencio` es una función sin argumentos que mide una ventana sin carga con el trazado
    encendido y devuelve (id, fila); la consulta a Jaeger se hace después y cubre ambas.
    """
    if __package__ and __package__.count(".") >= 2:  # plataforma.entorno.frontend_trazas
        from ..generador_abierto import Generador
    else:
        from entorno.generador_abierto import Generador

    antes = metricas_user(ns)
    jaeger_antes = reinicios_jaeger()
    duracion = viajes / tasa
    gen = Generador(base, tasa, duracion, semilla, inicio=time.time() + 1, proceso="uniforme", retraso_max_s=1e9, claves=claves)
    inicio_us = int(gen.inicio * 1e6) - 1_000_000
    registros = gen.ejecutar()
    time.sleep(espera_ingesta_s)
    fin_carga_us = int(time.time() * 1e6)
    despues = metricas_user(ns)
    silencio_id = silencio_fila = None
    if silencio is not None:
        silencio_id, silencio_fila = silencio()
    time.sleep(espera_ingesta_s if silencio is not None else 0)
    fin_us = int(time.time() * 1e6)
    with reenvio_jaeger() as jaeger:
        url = consulta_url(inicio_us, fin_us, servicio, limite, jaeger)
        crudo = trazas_crudas(url)
    jaeger_despues = reinicios_jaeger()
    payload = json.loads(crudo.decode())
    payload["truncado"] = len(payload.get("data") or []) >= limite
    volcado = guardar_volcado(crudo, salida, base_rutas) if salida is not None else {}
    pedidos = sum(1 for r in registros if r["admitido"])
    analisis = analizar(payload)
    aristas = edges_from_jaeger(payload)
    user = diferencia(antes, despues)
    return {
        "ns": ns,
        "viajes": len(registros),
        "pedidos_admitidos": pedidos,
        "trazas": len(payload.get("data") or []),
        "truncado": payload["truncado"],
        "consulta": url.replace(jaeger, "JAEGER", 1),
        "jaeger_api": "/api/traces (jaeger-query, reenvío de puerto local)",
        "servicio_consultado": servicio,
        "limite": limite,
        "inicio_us": inicio_us,
        "fin_us": fin_us,
        "carga_us": [inicio_us, fin_carga_us],
        "jaeger_reinicios": {"antes": jaeger_antes, "despues": jaeger_despues},
        "jaeger_estable": jaeger_estable(jaeger_antes, jaeger_despues),
        "silencio": silencio_id,
        "silencio_us": _bordes_us(silencio_fila),
        **volcado,
        "generador": {"tasa": tasa, "proceso": "uniforme", "semilla": semilla, "claves": gen.resumen_claves,
                      "cuentas": len(gen.cuentas), "item": gen.item},
        "aristas": [dict(a, por_viaje=round(a["calls"] / pedidos, 3) if pedidos else None) for a in aristas],
        "enlaces_front_end": analisis["enlaces"],
        "operaciones_de_entrada": analisis["raices"],
        "peticiones_por_pedido_clientes": por_pedido(analisis["clientes_hacia"], pedidos),
        "peticiones_por_pedido_servidores": por_pedido(analisis["servidores_de"], pedidos),
        "user_metrics_delta": user,
        "user_metrics_por_pedido": round(sum(user.values()) / pedidos, 3) if pedidos else None,
    }


def _bordes_us(fila):
    if not fila or not fila.get("utc_open") or not fila.get("utc_close"):
        return None
    from datetime import datetime, timezone

    def us(texto):
        t = datetime.fromisoformat(texto.replace("Z", "+00:00"))
        return int(round(t.replace(tzinfo=t.tzinfo or timezone.utc).timestamp() * 1e6))

    return [us(fila["utc_open"]), us(fila["utc_close"])]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--ns", required=True)
    parser.add_argument("--base", required=True)
    parser.add_argument("--viajes", type=int, default=150)
    parser.add_argument("--tasa", type=float, default=3.0)
    parser.add_argument("--out")
    parser.add_argument("--limite", type=int, default=5000)
    args = parser.parse_args(argv)
    salida = Path(args.out).with_name(Path(args.out).stem + "-jaeger.json.gz") if args.out else None
    resultado = censar(args.ns, args.base, args.viajes, args.tasa, salida=salida,
                       base_rutas=Path(args.out).parent if args.out else None, limite=args.limite)
    texto = json.dumps(resultado, indent=1, ensure_ascii=False)
    if args.out:
        Path(args.out).write_text(texto + "\n")
    print(texto)
    return 0


if __name__ == "__main__":
    sys.exit(main())
