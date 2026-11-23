"""Observaciones de la relectura exploratoria (06) por el camino de la plataforma.

Lleva las celdas guardadas en ``documentacion/solucion`` (Sock Shop: ``coberturaSpans.jsonl``;
Online Boutique: ``segundoSistemaSpans.jsonl.gz``) a observaciones 1.0.0 planas con el adaptador
heredado y les añade, como declaraciones con su origen y su evidencia, lo mismo que declaró la
relectura (06 §6.3 y §6.4). Sin ellas una observación plana no tiene operaciones ni activaciones
(01 §1.2.6) y el motor se abstiene: las declaraciones son el dato, no un ajuste.

Declaraciones (todas ``origen: operador``):

- muestreo completo: las capturas se hicieron al 100 % y no lo declaran en el formato (06 §6.10);
- ``operacion_por_firma`` y ``activacion_unica``: las de 06 §6.3 (Sock Shop) y §6.4 (Online
  Boutique, clasificación del informe 11 validada con las trazas de factibilidad, 06 §6.5);
- Sock Shop: los tamaños ``http.request.size`` y ``http.response.size`` de la captura son de carga
  útil sin comprimir (lectura que la relectura hizo sin declararla; f1-cierre, decisión 8);
- Online Boutique: los métodos gRPC de lectura (los que no modifican estado en los protos del
  sistema), para el calificador ``incluye_escritura`` (enmienda E3).

``boutique_factibilidad()`` lleva además las 985 trazas Jaeger de factibilidad de Online Boutique
(``factibilidadBoutiqueTrazas.json.gz``, 06 §6.5) a una observación con estructura de árbol: es el
único conjunto con referencia al padre y spans servidor, y el que ejercita la admisión completa,
las activaciones, la cobertura y la exclusividad sobre datos reales. Como no tiene ventanas, se
declara una meseta que cubre todas las trazas; la plantilla ``/product/{id}`` y la clase de
telemetría del colector se declaran como en 06 §6.5.
"""

import gzip
import json
from dataclasses import replace
from pathlib import Path

if __package__ and "." in __package__:
    from ..dependencias.aristas import destino_de_etiquetas, edges_from_jaeger, tasas_silencio
    from ..dependencias.lectura import lectura_corrida
    from ..dependencias.ventanas import payload_de_filas
    from ..heredado import observacion_de_v0
    from ..modelo import archivos
    from ..modelo.observacion import ActivacionUnica, Declaraciones, FirmaDeOperacion, Muestreo, Observacion, OperacionPorFirma, Span, Tamanos
    from ..modelo.tipos import desde_json
else:
    from dependencias.aristas import destino_de_etiquetas, edges_from_jaeger, tasas_silencio
    from dependencias.lectura import lectura_corrida
    from dependencias.ventanas import payload_de_filas
    from heredado import observacion_de_v0
    from modelo import archivos
    from modelo.observacion import ActivacionUnica, Declaraciones, FirmaDeOperacion, Muestreo, Observacion, OperacionPorFirma, Span, Tamanos
    from modelo.tipos import desde_json

RAIZ = Path(__file__).resolve().parents[2]
SOLUCION = RAIZ / "documentacion" / "solucion"
JAVA = ("orders", "carts", "payment", "shipping", "user")
EVIDENCIA_MUESTREO = ["06-relectura-exploratoria.md §6.10: capturas al 100 % sin la política declarada en el formato"]

FIRMAS_BOUTIQUE = (
    ("frontend: hipstershop.CheckoutService/PlaceOrder", "POST /cart/checkout"),
    ("frontend: hipstershop.ProductCatalogService/ListProducts", "GET /"),
    ("frontend: hipstershop.ShippingService/GetQuote", "GET /cart"),
    ("frontend: hipstershop.CartService/AddItem", "POST /cart"),
    ("frontend: hipstershop.RecommendationService/ListRecommendations", "GET /product/{id}"),
)
LECTURAS_BOUTIQUE = (
    "hipstershop.AdService/GetAds",
    "hipstershop.CartService/GetCart",
    "hipstershop.CurrencyService/Convert",
    "hipstershop.CurrencyService/GetSupportedCurrencies",
    "hipstershop.ProductCatalogService/GetProduct",
    "hipstershop.ProductCatalogService/ListProducts",
    "hipstershop.RecommendationService/ListRecommendations",
    "hipstershop.ShippingService/GetQuote",
)
UNICOS_BOUTIQUE = ("checkoutservice", "frontend", "recommendationservice")


def _filas(ruta, clave):
    abrir = gzip.open if ruta.suffix == ".gz" else open
    filas = {}
    with abrir(ruta, "rt", encoding="utf-8") as archivo:
        for linea in archivo:
            if linea.strip():
                fila = json.loads(linea)
                filas.setdefault(clave(fila), []).append(fila)
    return filas


def _aristas(filas, tramo):
    return edges_from_jaeger(payload_de_filas([f for f in filas if f["tramo"] == tramo]))


def _con_declaraciones(documento, firmas, unicos, evidencia, lecturas=()):
    operaciones = sorted({operacion for _, operacion in firmas})
    declaraciones = Declaraciones(
        operacion_por_firma=OperacionPorFirma(
            firmas=[FirmaDeOperacion(secuencia=[elemento], operacion=operacion) for elemento, operacion in firmas],
            origen="operador",
            evidencia=[evidencia],
        ),
        activacion_unica=[ActivacionUnica(operacion=op, servicios=list(unicos), origen="operador", evidencia=[evidencia]) for op in operaciones],
    )
    trazado = replace(documento.trazado, muestreo=Muestreo(politica="completo", tasa=1.0))
    puntos = replace(documento.puntos_de_acceso, metodos_lectura=list(lecturas))
    return replace(documento, declaraciones=declaraciones, trazado=trazado, puntos_de_acceso=puntos)


def _tamanos_declarados(span):
    """Tamaños de la captura de Sock Shop, declarados como carga útil sin comprimir."""
    atributos = span.atributos or {}
    peticion, respuesta = atributos.get("http.request.size"), atributos.get("http.response.size")
    if peticion in (None, "") and respuesta in (None, ""):
        return span
    entero = lambda x: int(x) if x not in (None, "") else None  # noqa: E731
    return replace(span, tamanos=Tamanos(peticion=entero(peticion), respuesta=entero(respuesta), unidad="carga_util", comprimido=False))


def sock_shop():
    """[(clave, Observacion, [Span])] de las nueve celdas de cobertura (original, R2, R4 × 1, 5, 10 usuarios)."""
    registro = SOLUCION / "coberturaR1R4.json"
    ruta = SOLUCION / "coberturaSpans.jsonl"
    celdas = json.loads(registro.read_text(encoding="utf-8"))["celdas"]
    filas = _filas(ruta, lambda f: (f["condicion"], f["usuarios"]))
    salida = []
    for celda in celdas:
        clave = f"{celda['condicion']}/{celda['usuarios']}"
        cell = filas[(celda["condicion"], celda["usuarios"])]
        aristas = [{**a, "origen": "jaeger"} for a in _aristas(cell, "meseta") if a["source"] in JAVA and a["target"] in JAVA]
        tasas = tasas_silencio(aristas, _aristas(cell, "silencio"), celda["duracion_meseta_s"], celda["duracion_silencio_s"])
        v0 = {"aristas": aristas, "completo": bool(celda["censo"]), "silencio_por_arista": tasas}
        documento, spans = observacion_de_v0(
            v0,
            cell,
            tramos_us=celda["tramos_us"],
            fuente_spans={"archivo": ruta, "limite": None, "truncada": celda["jaeger_truncado"]},
            registro={"archivo": registro, "celda": {"condicion": celda["condicion"], "usuarios": celda["usuarios"]}},
            sistema="sock-shop",
            celda={"condicion": celda["condicion"], "nivel_carga": celda["usuarios"]},
            servicios_acotados=JAVA,
            duraciones_silencio=celda,
            raiz=RAIZ,
        )
        documento = _con_declaraciones(
            documento,
            [("orders: POST /paymentAuth", "POST /orders")],
            ["orders"],
            "06 §6.3: toda traza con una llamada orders -> payment es POST /orders; orders se invoca una vez por POST /orders (front-end 0.3.12)",
        )
        salida.append((clave, documento, [_tamanos_declarados(s) for s in spans]))
    return salida


def online_boutique():
    """[(clave, Observacion, [Span])] de las seis celdas de la campaña de diagnóstico (nivel/repetición)."""
    registro = SOLUCION / "segundoSistema.json"
    ruta = SOLUCION / "segundoSistemaSpans.jsonl.gz"
    celdas = json.loads(registro.read_text(encoding="utf-8"))["celdas"]
    filas = _filas(ruta, lambda f: (f["nivel"], f["repeticion"]))
    salida = []
    for celda in celdas:
        clave = f"{celda['nivel']}/{celda['repeticion']}"
        cell = filas.get((celda["nivel"], celda["repeticion"]), [])
        meseta = _aristas(cell, "meseta")
        v0 = {
            "aristas": lectura_corrida(meseta, []),
            "completo": bool(celda["completitud"]["completo"]),
            "silencio_por_arista": tasas_silencio(meseta, _aristas(cell, "silencio"), celda["duracion_meseta_s"], celda["duracion_silencio_s"]),
        }
        documento, spans = observacion_de_v0(
            v0,
            cell,
            tramos_us=celda["tramos_us"],
            fuente_spans={"archivo": ruta, "limite": celda["jaeger_limite"], "truncada": bool(celda["jaeger_truncado"])},
            registro={"archivo": registro, "celda": {"clave": clave}},
            sistema="online-boutique",
            duraciones_silencio=celda,
            raiz=RAIZ,
        )
        documento = _con_declaraciones(
            documento,
            FIRMAS_BOUTIQUE,
            UNICOS_BOUTIQUE,
            "06 §6.4: clasificación por firma del informe 11 §1.2 y activación única validadas con las trazas de factibilidad (06 §6.5)",
            LECTURAS_BOUTIQUE,
        )
        salida.append((clave, documento, spans))
    return salida


# ---------------------------------------------------------------- trazas completas de factibilidad (06 §6.5)

TIPOS = ("server", "client", "producer", "consumer", "internal")


def _span_jaeger(traza, span, servicios):
    etiquetas = {t["key"]: t["value"] for t in span.get("tags") or []}
    padre = next((r["spanID"] for r in span.get("references") or [] if r.get("refType") == "CHILD_OF"), None)
    tipo = etiquetas.get("span.kind") if etiquetas.get("span.kind") in TIPOS else "internal"
    http_codigo = etiquetas.get("http.response.status_code") or etiquetas.get("http.status_code")
    rpc_codigo = etiquetas.get("rpc.grpc.status_code", etiquetas.get("rpc.response.status_code"))
    registro = {
        "traza": traza["traceID"],
        "span": span["spanID"],
        "padre": padre,
        "referencias": [{"tipo": r["refType"], "span": r["spanID"]} for r in span.get("references") or [] if r.get("refType") in ("CHILD_OF", "FOLLOWS_FROM")],
        "servicio": servicios[span["processID"]],
        "instancia": etiquetas.get("host.name") or None,
        "tipo": tipo,
        "nombre": span.get("operationName") or "",
        "inicio_us": span["startTime"],
        "duracion_us": span.get("duration") or 0,
        "ventana": "meseta",
        "estado": {
            "error": etiquetas.get("error") in (True, "true") or etiquetas.get("otel.status_code") == "STATUS_CODE_ERROR",
            "http": int(http_codigo) if str(http_codigo or "").isdigit() else None,
            "rpc": None if rpc_codigo in (None, "") else str(rpc_codigo),
        },
        "atributos": etiquetas,
    }
    if etiquetas.get("http.request.method") or etiquetas.get("url.path"):
        registro["http"] = {"metodo": etiquetas.get("http.request.method"), "url": None, "ruta": etiquetas.get("url.path"), "ruta_plantilla": None}
    if etiquetas.get("rpc.method"):
        registro["rpc"] = {"sistema": etiquetas.get("rpc.system") or etiquetas.get("rpc.system.name"), "servicio": etiquetas.get("rpc.service"), "metodo": etiquetas.get("rpc.method")}
    if tipo == "client":
        destino = destino_de_etiquetas(etiquetas)
        registro["destino"] = None if destino is None else {"servicio": destino[0], "por": destino[1]}
    return registro


def boutique_factibilidad():
    """(Observacion, [Span]) con estructura de árbol de las trazas de factibilidad de Online Boutique."""
    ruta = SOLUCION / "factibilidadBoutiqueTrazas.json.gz"
    with gzip.open(ruta, "rt", encoding="utf-8") as archivo:
        datos = json.load(archivo)
    registros, vistos = [], set()
    for traza in datos["data"]:
        servicios = {pid: p["serviceName"].split(".")[-1] for pid, p in (traza.get("processes") or {}).items()}
        for span in traza["spans"]:
            registro = _span_jaeger(traza, span, servicios)
            identidad = (registro["traza"], registro["span"], registro["tipo"])
            if identidad not in vistos:
                vistos.add(identidad)
                registros.append(registro)
    inicio = min(r["inicio_us"] for r in registros)
    fin = max(r["inicio_us"] for r in registros) + 1
    nulos = lambda *campos: {campo: None for campo in campos}  # noqa: E731
    documento = desde_json(
        Observacion,
        {
            "esquema": "plataforma/observacion",
            "version": "1.0.0",
            "sistema": {"nombre": "online-boutique", "version": None, "namespace": None, "imagenes": []},
            "protocolo": nulos("id", "archivo", "sha256", "commit", "condicion", "nivel_carga", "repeticion", "bloque"),
            "anfitrion": nulos("no_turbo", "perf_event_paranoid", "nmi_watchdog", "swappiness", "gobernador", "cpuset_generador", "kernel", "modelo"),
            "ventanas": [{"id": "meseta", "tramo": "meseta", "inicio_us": inicio, "fin_us": fin, "trazado": True}],
            "unidad_funcional": {"nombre": None, "operacion": {"servicio_entrada": "frontend", "metodo": None, "ruta_plantilla": None}, "criterio_exito": None, "conteo_externo": []},
            "fuentes": [{"id": "jaeger", "tipo": "jaeger", "archivo": ruta.relative_to(RAIZ).as_posix(), "sha256": archivos.sha256_de_archivo(ruta), "consulta": None, "limite": None, "truncada": False, "descartes": {}}],
            "trazado": {"muestreo": {"politica": "completo", "tasa": 1.0}, "resolucion_us": {}, "estructura": "arbol"},
            "clasificacion_servicios": {"clases": {"traceservice": "telemetria"}, "servicio_entrada": "frontend", "servicios_con_actividad_propia": [], "almacenes_de": {}},
            "puntos_de_acceso": {
                "plantillas_ruta": [{"regex": "/product/[^/]+", "plantilla": "/product/{id}"}],
                "rutas_salud": ["/health", "/healthz", "/_healthz", "/ready", "/live", "/metrics", "grpc.health.v1.Health/Check"],
                "metodos_lectura": list(LECTURAS_BOUTIQUE),
            },
            "carga": {"generador": None, "modelo": None, "tasa": None, "usuarios": None, "cardinalidad_claves": {}, "semilla": None},
            "tablas": {},
        },
    )
    return documento, [desde_json(Span, r) for r in registros]
