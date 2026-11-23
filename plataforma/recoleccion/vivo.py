"""Consultas en vivo a Jaeger y a Prometheus. Cada respuesta se guarda cruda antes de leerla.

- Jaeger: ``GET {base}/api/traces?service=S&start=A&end=B&limit=N`` por servicio. La URL completa queda en
  ``consulta`` y ``limit`` en ``limite``; si una respuesta trae ``limit`` trazas o más, la fuente se marca
  truncada (01 §1.2.1) y la observación no será evaluable.
- Prometheus: ``GET {base}/api/v1/query?query=Q&time=T`` para cada consulta de ``prometheus.consultas`` en
  el inicio y el fin de cada ventana; la captura se escribe con la forma que ``prometheus.metricas`` lee.

No hay reintentos silenciosos: un error HTTP o de red es un error de la recolección, con la URL.
"""

import json
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

if __package__ and "." in __package__:
    from ..modelo import archivos
    from ..modelo.tipos import ErrorDeValidacion
else:
    from modelo import archivos
    from modelo.tipos import ErrorDeValidacion

from . import prometheus
from .trazas import leer_jaeger

CLIENTE_HTTP = "plataforma-recoleccion"


def obtener(url, tiempo_max=120):
    """Bytes de una respuesta HTTP 200; error de formato con la URL si falla."""
    peticion = urllib.request.Request(url, headers={"User-Agent": CLIENTE_HTTP, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(peticion, timeout=tiempo_max) as respuesta:
            return respuesta.read()
    except urllib.error.HTTPError as exc:
        raise ErrorDeValidacion(f"HTTP {exc.code} al consultar {url}", categoria="formato") from None
    except (urllib.error.URLError, OSError) as exc:
        raise ErrorDeValidacion(f"no se pudo consultar {url}: {exc}", categoria="formato") from None


def url_jaeger(base, servicio, inicio_us, fin_us, limite):
    parametros = urllib.parse.urlencode({"service": servicio, "start": inicio_us, "end": fin_us, "limit": limite})
    return f"{base.rstrip('/')}/api/traces?{parametros}"


def jaeger(base, servicio, inicio_us, fin_us, limite, carpeta):
    """(ruta del volcado crudo, LecturaTrazas) de una consulta a Jaeger por servicio."""
    url = url_jaeger(base, servicio, inicio_us, fin_us, limite)
    datos = obtener(url)
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    ruta = carpeta / f"jaeger-{servicio}.json"
    ruta.write_bytes(datos)
    try:
        valor = json.loads(datos.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ErrorDeValidacion(f"respuesta de Jaeger no es JSON: {exc}", archivo=ruta, categoria="formato") from None
    try:
        return ruta, leer_jaeger(valor, limite=limite, consulta=url)
    except ErrorDeValidacion as exc:
        raise exc.en(archivo=ruta) from None


def captura_prometheus(base, ns, ventanas, carpeta):
    """Ruta de la captura de Prometheus en los bordes de ``ventanas`` ``{id: (inicio_s, fin_s)}``."""
    consultas = []
    instantes = sorted({round(float(t), 3) for par in ventanas.values() for t in par})
    for instante in instantes:
        for consulta in prometheus.consultas(ns):
            url = f"{base.rstrip('/')}/api/v1/query?" + urllib.parse.urlencode({"query": consulta, "time": f"{instante:.3f}"})
            try:
                respuesta = json.loads(obtener(url).decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise ErrorDeValidacion(f"respuesta de Prometheus no es JSON ({url}): {exc}", categoria="formato") from None
            if respuesta.get("status") != "success":
                raise ErrorDeValidacion(f"Prometheus respondió {respuesta.get('status')!r} a {url}: {respuesta.get('error')}", categoria="formato")
            consultas.append({"consulta": consulta, "tiempo": instante, "respuesta": respuesta})
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    ruta = carpeta / "prometheus.json"
    archivos.escribir_json(ruta, {"esquema": "plataforma/captura-prometheus", "base": base, "consultas": consultas})
    return ruta
