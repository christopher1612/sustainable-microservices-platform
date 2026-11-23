"""Volcado de Jaeger reconstruido de un censo de Sock Shop con el *front-end* trazado (no es una prueba).

``frontend_trazas/censo.py`` no guarda las trazas que lee: deja su resumen (aristas con llamadas y bytes,
enlaces del *front-end*, operaciones de entrada y peticiones por servicio). ``censo_reconstruido`` arma
un volcado de ``/api/traces`` con la forma que sirve la API de consulta de Jaeger para ese censo:

- spans del *front-end* con las etiquetas que escribe ``trazas.js`` (servidor: ``http.method``,
  ``http.path``, ``http.status_code``, tamaños; cliente: ``http.method``, ``http.url``, tamaños y
  ``peer.service`` con el destino) y resolución de microsegundos;
- spans de Sleuth (Java: ``orders``, ``carts``, ``shipping``) con ``http.host``, ``http.url``,
  ``http.path`` y el ``peer.service`` que repite el emisor, resolución de milisegundos y sin tamaños
  (como en el censo: ``spans_con_tamano`` 0 en las aristas de ``orders``);
- spans servidor de Go (``user``, ``catalogue``, ``payment``);
- el servidor de una invocación con identificador propio e hijo del cliente, como lo deja el ajuste de
  identificadores compartidos de la API de consulta.

Las llamadas por operación siguen el código del *front-end* 0.3.12 (login con fusión del carrito, pedido
con cliente, direcciones y tarjetas) y reproducen exactamente el resumen del censo: la prueba lo comprueba
pasando el volcado por ``censo.analizar`` y ``edges_from_jaeger``. Los tamaños de cada llamada son un
reparto de los totales del censo, no medidas por llamada. Es una reconstrucción, no una captura.
"""

import hashlib

PASOS = ("GET /catalogue", "GET /", "GET /login", "GET /category.html", "GET /detail.html", "DELETE /cart", "POST /cart", "GET /basket.html", "POST /orders")
CLIENTE = "6aef4389ad017f0012c693b0"
DIRECCION = "6aef438cad017f0012c693b1"
TARJETA = "6aef438dad017f0012c693b2"
ARTICULO = "3395a43e-2d88-40de-b95f-e00e1502085b"
JAVA = ("orders", "carts", "shipping")

# (destino, método, ruta, bytes de petición, bytes de respuesta) por paso del recorrido; None: sin tamaños.
LLAMADAS_FRONT = {
    "GET /catalogue": [("catalogue", "GET", "/catalogue?size=5", 0, 2795)],
    "GET /login": [("user", "GET", "/login", 0, 120), ("carts", "GET", f"/carts/{CLIENTE}/merge?sessionId=s", 0, 0)],
    "DELETE /cart": [("carts", "DELETE", f"/carts/{CLIENTE}", 0, 0)],
    "POST /cart": [("catalogue", "GET", f"/catalogue/{ARTICULO}", 0, 286), ("carts", "POST", f"/carts/{CLIENTE}/items", 64, 111)],
    "POST /orders": [
        ("user", "GET", f"/customers/{CLIENTE}", 0, 389),
        ("user", "GET", f"/customers/{CLIENTE}/addresses", 0, 523),
        ("user", "GET", f"/customers/{CLIENTE}/cards", 0, 293),
        ("orders", "POST", "/orders", 232, 845),
    ],
}
LLAMADAS_ORDERS = [
    ("user", "GET", f"/customers/{CLIENTE}"),
    ("user", "GET", f"/addresses/{DIRECCION}"),
    ("user", "GET", f"/cards/{TARJETA}"),
    ("carts", "GET", f"/carts/{CLIENTE}/items"),
    ("payment", "POST", "/paymentAuth"),
    ("shipping", "POST", "/shipping"),
]
ESTADOS = {"POST /orders": 201, "POST /cart": 201, "DELETE /cart": 202}


class _Ids:
    def __init__(self, semilla):
        self.semilla = semilla
        self.n = 0

    def __call__(self):
        self.n += 1
        return hashlib.sha256(f"{self.semilla}:{self.n}".encode()).hexdigest()[:16]


def _etiquetas(pares):
    return [{"key": k, "type": "int64" if isinstance(v, int) else "string", "value": v} for k, v in pares.items()]


class _Traza:
    def __init__(self, ids, traza):
        self.ids = ids
        self.traza = traza
        self.spans = []
        self.procesos = {}

    def proceso(self, servicio):
        for pid, proceso in self.procesos.items():
            if proceso["serviceName"] == servicio:
                return pid
        pid = f"p{len(self.procesos) + 1}"
        self.procesos[pid] = {"serviceName": servicio, "tags": []}
        return pid

    def span(self, servicio, nombre, inicio, duracion, padre, etiquetas):
        ident = self.ids()
        if servicio in JAVA:
            inicio, duracion = inicio - inicio % 1000, max(1000, duracion - duracion % 1000)
        self.spans.append(
            {
                "traceID": self.traza,
                "spanID": ident,
                "operationName": nombre,
                "references": [{"refType": "CHILD_OF", "traceID": self.traza, "spanID": padre}] if padre else [],
                "startTime": inicio,
                "duration": duracion,
                "tags": _etiquetas({**etiquetas, "internal.span.format": "zipkin"}),
                "logs": [],
                "processID": self.proceso(servicio),
                "warnings": None,
            }
        )
        return ident

    def documento(self):
        return {"traceID": self.traza, "spans": self.spans, "processes": self.procesos, "warnings": None}


def _servidor(traza, servicio, metodo, ruta, inicio, padre, estado=200):
    etiquetas = {"span.kind": "server", "http.method": metodo, "http.path": ruta.split("?")[0]}
    if servicio not in JAVA:
        etiquetas["http.status_code"] = str(estado)
    return traza.span(servicio, f"{metodo.lower()} {ruta.split('?')[0]}" if servicio in JAVA else ruta.split("?")[0], inicio, 900, padre, etiquetas)


def _cliente_front(traza, padre, destino, metodo, ruta, peticion, respuesta, inicio, estado=200):
    etiquetas = {"span.kind": "client", "http.method": metodo, "http.url": f"http://{destino}{ruta}", "http.request.size": str(peticion), "peer.service": destino,
                 "http.status_code": str(estado), "http.response.size": str(respuesta)}
    ident = traza.span("front-end", f"{metodo} {ruta.split('?')[0]}", inicio, 1500, padre, etiquetas)
    return ident


def _cliente_java(traza, padre, emisor, destino, metodo, ruta, inicio):
    etiquetas = {"span.kind": "client", "http.host": destino, "http.method": metodo, "http.path": ruta, "http.url": f"http://{destino}{ruta}", "peer.service": emisor, "peer.ipv4": "10.244.2.15"}
    return traza.span(emisor, f"http:{ruta}", inicio, 2000, padre, etiquetas)


def _transaccion(ids, paso, inicio):
    traza = _Traza(ids, ids() + ids())
    metodo, ruta = paso.split(" ", 1)
    estado = ESTADOS.get(paso, 200)
    raiz_etiquetas = {"span.kind": "server", "http.method": metodo, "http.path": ruta, "http.status_code": str(estado), "http.request.size": "0"}
    raiz = traza.span("front-end", paso, inicio, 60_000, None, raiz_etiquetas)
    t = inicio + 100
    for destino, metodo_c, ruta_c, peticion, respuesta in LLAMADAS_FRONT.get(paso, []):
        cliente = _cliente_front(traza, raiz, destino, metodo_c, ruta_c, peticion, respuesta, t, 201 if (destino, metodo_c) in (("orders", "POST"), ("carts", "POST")) else 200)
        servidor = _servidor(traza, destino, metodo_c, ruta_c, t + 200, cliente)
        if destino == "orders":
            u = t + 1200
            for destino_o, metodo_o, ruta_o in LLAMADAS_ORDERS:
                cliente_o = _cliente_java(traza, servidor, "orders", destino_o, metodo_o, ruta_o, u)
                _servidor(traza, destino_o, metodo_o, ruta_o, u + 1000, cliente_o)
                u += 3000
            t = u + 1000
        else:
            t += 2500
    return traza.documento()


def censo_reconstruido(resumen, semilla=20261114, inicio_us=1_794_696_463_000_000, tasa=3.0):
    """Volcado de /api/traces que reproduce el resumen de un censo de ``frontend_trazas/censo.py``."""
    ids = _Ids(semilla)
    pedidos = resumen["pedidos_admitidos"]
    entradas = resumen["operaciones_de_entrada"]
    trazas = []
    paso_us = int(round(1_000_000 / tasa))
    for i in range(pedidos):
        t = inicio_us + i * paso_us
        for paso in PASOS:
            trazas.append(_transaccion(ids, paso, t))
            t += 70_000
    extra = {paso: entradas.get(f"front-end: {paso}", 0) - pedidos for paso in PASOS}
    t = inicio_us + pedidos * paso_us
    for paso in PASOS:
        for _ in range(max(extra[paso], 0)):
            trazas.append(_transaccion(ids, paso, t))
            t += 333_000
    return {"data": trazas, "total": 0, "limit": 0, "offset": 0, "errors": None}
