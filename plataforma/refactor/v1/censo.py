"""Censo de una celda de V1: el paso `censo` del arnés (`campana.py`) cuando el plan declara
`"perfil": {"censo": "censo_v1"}` (el módulo `plataforma/entorno/censo_v1.py` reexporta `censar`).

El arnés llama a `censar(ns, base, viajes, tasa, …, variante=paso["variante"])` tras fijar las banderas del
brazo del paso (las inyecciones de la celda). La variante dice qué se censa:

- `{"tipo": "especimen", "consultar": [...]}`: viajes de `viaje_v1.Generador` a `v1-entrada` (`base`, el NodePort
  de la copia en el plan) con llegadas uniformes; la consulta a Jaeger se hace por los servicios del espécimen
  que abren trazas (`v1-entrada`, `v1-panel`, `v1-sonda`) y por los que añada `consultar` (p. ej.
  `seguimiento`, el sondeo de S4), y las respuestas se funden por `traceID`.
- `{"tipo": "sistema", "sistema": "sock-shop" | "online-boutique", "nodeport": N, "ajeno_hz": f}`: el censo del
  sistema (`frontend_trazas.censo` o `censo_boutique`) contra su *front-end* (NodePort N). Con `ajeno_hz`,
  durante la carga un hilo pide `GET /ajeno/viaje?i=k` a `v1-ajeno-a` (NodePort `ajeno_nodeport`) a esa
  frecuencia (par ajeno con tráfico propio, control metamórfico) y la consulta incluye `v1-ajeno-a`.

En los dos casos se vuelcan los manifiestos de la copia al empezar y al terminar
(`manifiestos_censo.{apertura,cierre}`, como en las ventanas del arnés) para que G4 tenga evidencia aunque la
celda no tenga ventana medida; el análisis (`entorno/validacion_v1.py`) los ata a la ventana del censo con
`--manifiestos`. El resumen tiene las claves que lee la recolección (`archivo_trazas`, `sha256_trazas`,
`consulta`, `limite`, `truncado`, `carga_us`, `inicio_us`, `fin_us`, `pedidos_admitidos`, `silencio`,
`generador`) y las de la celda (`variante`, `banderas` vigentes leídas de `/admin/estado`, contadores).

Jaeger: el de la copia si tiene uno (`app=jaeger`, el componente de trazas de Online Boutique) y si no el
compartido (espacio de nombres `jaeger`), consultado con `curl` desde el nodo de su pod, sin reenvío de puertos.
"""

import gzip
import json
import subprocess
import sys
import threading
import time
from pathlib import Path
from urllib.parse import urlsplit

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ / "plataforma"))

SERVICIOS_ESPECIMEN = ("v1-entrada", "v1-panel", "v1-sonda")
SERVICIO_AJENO = "v1-ajeno-a"
PUERTO_JAEGER = 16686
PUERTO_ESPECIMEN = 8080
NODEPORT_AJENO = {"ss-x": 30115, "ob-x": 30116}


# Puras ------------------------------------------------------------------------------------------

def fundir(respuestas):
    """Documento de la API de Jaeger con las trazas de varias respuestas, sin repetir `traceID` (ordenadas)."""
    from entorno.censo_boutique import fundir_trazas

    return fundir_trazas(respuestas)


def base_con_puerto(base, puerto):
    partes = urlsplit(base)
    return f"{partes.scheme}://{partes.hostname}:{puerto}"


def validar_variante(variante):
    """Lista de errores de forma de la variante de una celda."""
    if not isinstance(variante, dict):
        return ["la variante de una celda de V1 es un objeto con «tipo»"]
    tipo = variante.get("tipo")
    if tipo == "especimen":
        extra = variante.get("consultar", [])
        if not (isinstance(extra, list) and all(isinstance(s, str) and s for s in extra)):
            return ["consultar debe ser una lista de servicios"]
        return []
    if tipo == "sistema":
        errores = []
        if variante.get("sistema") not in ("sock-shop", "online-boutique"):
            errores.append("variante sistema sin «sistema» (sock-shop u online-boutique)")
        if not isinstance(variante.get("nodeport"), int):
            errores.append("variante sistema sin «nodeport» del front-end")
        if variante.get("ajeno_hz") is not None and not (isinstance(variante["ajeno_hz"], (int, float)) and variante["ajeno_hz"] > 0):
            errores.append("ajeno_hz debe ser positivo")
        return errores
    return [f"tipo de celda desconocido: {tipo}"]


def contar_por_servicio(payload):
    """{servicio: spans} de un documento de la API de Jaeger (para el resumen)."""
    out = {}
    for t in payload.get("data") or []:
        procesos = t.get("processes") or {}
        for s in t.get("spans") or []:
            nombre = (procesos.get(s.get("processID")) or {}).get("serviceName")
            out[nombre] = out.get(nombre, 0) + 1
    return dict(sorted(out.items(), key=lambda kv: str(kv[0])))


# Clúster ----------------------------------------------------------------------------------------

def _run(cmd, timeout=120):
    return subprocess.run(cmd, capture_output=True, text=True, check=True, timeout=timeout).stdout


def _pods(ns, etiqueta):
    datos = json.loads(_run(["kubectl", "-n", ns, "get", "pods", "-l", etiqueta, "-o", "json"]))
    return [p for p in datos["items"] if p["status"].get("phase") == "Running" and not p["metadata"].get("deletionTimestamp")]


def jaeger_de(ns):
    """(espacio de nombres, nodo, IP) del pod de Jaeger que recibe los spans de la copia."""
    for donde in (ns, "jaeger"):
        pods = _pods(donde, "app=jaeger")
        if len(pods) == 1:
            return donde, pods[0]["spec"]["nodeName"], pods[0]["status"]["podIP"]
    raise RuntimeError(f"no hay un único pod de Jaeger en {ns} ni en jaeger")


def reinicios_jaeger(ns_jaeger):
    try:
        return {p["metadata"]["name"]: sum(c.get("restartCount", 0) for c in p["status"].get("containerStatuses") or [])
                for p in _pods(ns_jaeger, "app=jaeger")}
    except (subprocess.SubprocessError, OSError, ValueError):
        return None


def consultar(ns, inicio_us, fin_us, limite, servicios):
    """(bytes del documento fundido, consultas, truncado, trazas por consulta)."""
    ns_jaeger, nodo, ip = jaeger_de(ns)
    respuestas, consultas, por_consulta, truncado = [], [], {}, False
    for servicio in servicios:
        ruta = f"/api/traces?service={servicio}&start={inicio_us}&end={fin_us}&limit={limite}"
        r = subprocess.run(["docker", "exec", nodo, "curl", "-sS", "--fail", "-m", "180", f"http://{ip}:{PUERTO_JAEGER}{ruta}"],
                           capture_output=True, check=True, timeout=210)
        datos = json.loads(r.stdout.decode())
        n = len(datos.get("data") or [])
        por_consulta[servicio] = n
        truncado = truncado or n >= limite
        respuestas.append(datos)
        consultas.append(f"JAEGER{ruta}")
    fundido = fundir(respuestas)
    return json.dumps(fundido, ensure_ascii=False, separators=(",", ":")).encode(), consultas, truncado, por_consulta


def estado_especimen(ns):
    """{servicio: GET /admin/estado} de los pods del espécimen que corren en la copia."""
    out = {}
    try:
        datos = json.loads(_run(["kubectl", "-n", ns, "get", "pods", "-l", "v1=especimen", "-o", "json"]))
    except (subprocess.SubprocessError, OSError, ValueError):
        return out
    for p in datos["items"]:
        if p["status"].get("phase") != "Running":
            continue
        try:
            texto = _run(["docker", "exec", p["spec"]["nodeName"], "curl", "-sS", "-m", "5",
                          f"http://{p['status']['podIP']}:{PUERTO_ESPECIMEN}/admin/estado"], timeout=30)
            out[p["metadata"]["labels"].get("name")] = json.loads(texto)
        except (subprocess.SubprocessError, OSError, ValueError):
            out[p["metadata"]["labels"].get("name")] = None
    return out


def volcar_manifiestos(ns, salida, base_rutas, momento):
    from entorno import captura as cap

    if salida is None:
        return None
    ruta = Path(salida).with_name(Path(salida).name.replace("-jaeger.json.gz", f"-manifiestos-{momento}.json.gz"))
    try:
        return cap.volcar_manifiestos([ns], ruta, base_rutas)
    except (subprocess.SubprocessError, OSError, ValueError) as exc:
        return {"error": str(exc)[-300:]}


class Ajeno(threading.Thread):
    """Tráfico propio del par ajeno: GET /ajeno/viaje?i=k a `hz` peticiones por segundo durante `duracion_s`."""

    def __init__(self, base, hz, duracion_s, inicio):
        super().__init__(daemon=True)
        partes = urlsplit(base)
        self.host, self.puerto, self.hz, self.duracion_s, self.inicio = partes.hostname, partes.port, hz, duracion_s, inicio
        self.enviadas = self.correctas = 0

    def run(self):
        import http.client

        n = int(self.hz * self.duracion_s)
        for k in range(n):
            objetivo = self.inicio + k / self.hz
            falta = objetivo - time.time()
            if falta > 0:
                time.sleep(falta)
            try:
                conn = http.client.HTTPConnection(self.host, self.puerto, timeout=10)
                conn.request("GET", f"/ajeno/viaje?i={k}")
                r = conn.getresponse()
                r.read()
                conn.close()
                self.correctas += r.status == 200
            except OSError:
                pass
            self.enviadas += 1


def _anadir_al_volcado(resumen, ns, servicios, base_rutas):
    """Añade al volcado ya guardado por el censo del sistema las trazas de otros servicios, fundidas."""
    from entorno.frontend_trazas.censo import guardar_volcado

    ruta = Path(base_rutas) / resumen["archivo_trazas"] if base_rutas is not None else Path(resumen["archivo_trazas"])
    previo = json.loads(gzip.decompress(ruta.read_bytes()).decode()) if ruta.suffix == ".gz" else json.loads(ruta.read_bytes())
    previo.pop("truncado", None)
    crudo, consultas, truncado, por_consulta = consultar(ns, resumen["inicio_us"], resumen["fin_us"], resumen["limite"], servicios)
    fundido = fundir([previo, json.loads(crudo.decode())])
    volcado = guardar_volcado(json.dumps(fundido, ensure_ascii=False, separators=(",", ":")).encode(), ruta, base_rutas)
    resumen.update(volcado)
    resumen["consulta"] = " ; ".join([resumen["consulta"], *consultas])
    resumen["truncado"] = bool(resumen.get("truncado")) or truncado
    resumen["trazas_por_consulta_extra"] = por_consulta
    resumen["trazas"] = len(fundido["data"])


ERRORES_TRANSITORIOS = (OSError, subprocess.SubprocessError, ValueError, __import__("http.client").client.HTTPException)


def censo_fallido(ns, viajes, exc, jaeger_antes, jaeger_despues):
    """Resumen de una celda cuyo censo no terminó (p. ej. Jaeger reiniciado por memoria durante la consulta).

    El arnés lo guarda como cualquier censo y sigue con el plan; el análisis la marca no válida y no la recolecta
    (protocoloV1.md §5: se repite una sola vez con un registro propio). No se reintenta la consulta: las trazas
    que Jaeger perdió al reiniciarse no se recuperan, así que un reintento daría un volcado incompleto.
    """
    return {"ns": ns, "viajes": viajes, "pedidos_admitidos": None, "error": f"{type(exc).__name__}: {exc}"[:500],
            "jaeger_reinicios": {"antes": jaeger_antes, "despues": jaeger_despues},
            "jaeger_estable": None if jaeger_antes is None or jaeger_despues is None else jaeger_antes == jaeger_despues,
            "truncado": None, "archivo_trazas": None}


def _reinicios_jaeger_de(ns):
    try:
        return reinicios_jaeger(jaeger_de(ns)[0])
    except (RuntimeError, subprocess.SubprocessError, OSError, ValueError):
        return None


def censar(ns, base, viajes, tasa, semilla=20261114, espera_ingesta_s=10, salida=None, base_rutas=None, limite=5000,
           claves=None, silencio=None, arranque_s=0.0, variante=None):
    """Censo de una celda (especimen o sistema); devuelve el resumen que guarda el arnés."""
    errores = validar_variante(variante)
    if errores:
        raise ValueError("; ".join(errores))
    manif_abre = volcar_manifiestos(ns, salida, base_rutas, "apertura")
    jaeger_antes = _reinicios_jaeger_de(ns)
    try:
        if variante["tipo"] == "sistema":
            resumen = _censar_sistema(ns, base, viajes, tasa, semilla, salida, base_rutas, limite, claves, silencio, arranque_s, variante)
        else:
            servicios = SERVICIOS_ESPECIMEN + tuple(s for s in variante.get("consultar", []) if s not in SERVICIOS_ESPECIMEN)
            resumen = _censar_especimen(ns, base, viajes, tasa, semilla, espera_ingesta_s, salida, base_rutas, limite, silencio, servicios)
    except ERRORES_TRANSITORIOS as exc:
        resumen = censo_fallido(ns, viajes, exc, jaeger_antes, _reinicios_jaeger_de(ns))
    resumen["manifiestos_censo"] = {"apertura": manif_abre, "cierre": volcar_manifiestos(ns, salida, base_rutas, "cierre")}
    resumen["variante"] = variante
    resumen["especimen"] = estado_especimen(ns)
    return resumen


def _censar_sistema(ns, base, viajes, tasa, semilla, salida, base_rutas, limite, claves, silencio, arranque_s, variante):
    base_sis = base_con_puerto(base, variante["nodeport"])
    hz = variante.get("ajeno_hz")
    ajeno = None
    if hz:
        ajeno = Ajeno(base_con_puerto(base, variante.get("ajeno_nodeport") or NODEPORT_AJENO[ns]), hz, viajes / tasa, time.time() + 1.0)
    if variante["sistema"] == "sock-shop":
        from entorno import carga_aislada
        from entorno.cuentas import cuentas
        from entorno.frontend_trazas import censo as censo_ss
        from entorno.generador_abierto import cuentas_para

        previo = carga_aislada.FRONT
        carga_aislada.FRONT = base_sis
        try:
            for fila in cuentas(cuentas_para(tasa)):
                carga_aislada.asegurar(fila)
        finally:
            carga_aislada.FRONT = previo
        if ajeno:
            ajeno.start()
        resumen = censo_ss.censar(ns, base_sis, viajes, tasa, semilla=semilla, salida=salida, base_rutas=base_rutas, limite=limite,
                                  claves=claves, silencio=silencio)
        if ajeno:
            ajeno.join()
            _anadir_al_volcado(resumen, ns, [SERVICIO_AJENO], base_rutas)
    else:
        from entorno import censo_boutique

        servicios = censo_boutique.SERVICIOS + ((SERVICIO_AJENO,) if ajeno else ())
        if ajeno:
            ajeno.inicio = time.time() + 1.0 + arranque_s
            ajeno.start()
        resumen = censo_boutique.censar(ns, base_sis, viajes, tasa, semilla=semilla, salida=salida, base_rutas=base_rutas, limite=limite,
                                        claves=claves, silencio=silencio, arranque_s=arranque_s, servicios=servicios)
        if ajeno:
            ajeno.join()
    if ajeno:
        resumen["ajeno"] = {"hz": hz, "enviadas": ajeno.enviadas, "correctas": ajeno.correctas}
    return resumen


def _censar_especimen(ns, base, viajes, tasa, semilla, espera_ingesta_s, salida, base_rutas, limite, silencio, servicios=SERVICIOS_ESPECIMEN):
    from entorno.frontend_trazas.censo import _bordes_us, guardar_volcado
    from refactor.v1.viaje_v1 import Generador

    ns_jaeger = jaeger_de(ns)[0]
    jaeger_antes = reinicios_jaeger(ns_jaeger)
    gen = Generador(base, tasa, viajes / tasa, semilla, inicio=time.time() + 1, proceso="uniforme", retraso_max_s=1e9)
    inicio_us = int(gen.inicio * 1e6) - 1_000_000
    registros = gen.ejecutar()
    time.sleep(espera_ingesta_s)
    fin_carga_us = int(time.time() * 1e6)
    silencio_id = silencio_fila = None
    if silencio is not None:
        silencio_id, silencio_fila = silencio()
        time.sleep(espera_ingesta_s)
    fin_us = int(time.time() * 1e6)
    crudo, consultas, truncado, por_consulta = consultar(ns, inicio_us, fin_us, limite, servicios)
    jaeger_despues = reinicios_jaeger(ns_jaeger)
    volcado = guardar_volcado(crudo, salida, base_rutas) if salida is not None else {}
    payload = json.loads(crudo.decode())
    admitidos = sum(1 for r in registros if r["admitido"])
    return {
        "ns": ns,
        "sistema": "especimen-v1",
        "viajes": len(registros),
        "pedidos_admitidos": admitidos,
        "no_admitidos": [r.get("fallo") for r in registros if not r["admitido"]][:5],
        "trazas": len(payload.get("data") or []),
        "trazas_por_consulta": por_consulta,
        "spans_por_servicio": contar_por_servicio(payload),
        "truncado": truncado,
        "consulta": " ; ".join(consultas),
        "consultas": consultas,
        "jaeger_api": f"/api/traces (Jaeger de {ns_jaeger}, curl desde el nodo del pod)",
        "servicio_consultado": ",".join(servicios),
        "limite": limite,
        "inicio_us": inicio_us,
        "fin_us": fin_us,
        "carga_us": [inicio_us, fin_carga_us],
        "jaeger_reinicios": {"antes": jaeger_antes, "despues": jaeger_despues},
        "jaeger_estable": None if jaeger_antes is None or jaeger_despues is None else jaeger_antes == jaeger_despues,
        "silencio": silencio_id,
        "silencio_us": _bordes_us(silencio_fila),
        **volcado,
        "generador": {"tasa": tasa, "proceso": "uniforme", "semilla": semilla, "claves": gen.resumen_claves, "cuentas": 0,
                      "item": None, "emisor": "viaje_v1"},
    }
