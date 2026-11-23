"""Caso construido «estado del envío» para R3 (campaña S4) sobre la copia de Sock Shop.

Sock Shop no tiene sondeo entre servicios de aplicación (investigación 10 §5.1). Este caso lo
construye anclado en piezas reales del sistema: la cola `shipping-task` que `shipping` llena con un
mensaje por pedido (`ShippingController.postShipping`), el papel de consumidor de despacho que en
upstream ocupa `queue-master` (cuyo manejador no hace nada: `ShippingTaskHandler`) y la consulta de
estado de envío que `shipping` expone como esqueleto (`GET /shipping/{id}`). Dos papeles:

ROL=estado (servicio `envios`, el proveedor `v` de R3)
    Consume `shipping-task` (en lugar de queue-master, que el overlay deja en cero réplicas), y
    registra cada envío como despachado tras `demora_ms` (0 por omisión): un cambio de estado con
    número de secuencia. Expone `GET /envios/estado?desde=N` (los cambios posteriores a N, como
    mucho 1000 por respuesta, y el último número) y `GET /envios/{id}`. Con `modo` aviso publica
    además cada cambio en el exchange fanout `envios-estado` de RabbitMQ (la cola existente).

ROL=consumidor (servicio `seguimiento`, el consumidor `u` de R3)
    Mantiene el estado conocido de cada envío. Con `modo` sondeo consulta
    `GET /envios/estado?desde=<cursor>` cada `periodo_ms`, haya cambios o no (sondeo de un feed a
    tasa constante: el patrón de R3). Con `modo` aviso no tiene temporizador: consume la cola
    `seguimiento-avisos`, ligada a `envios-estado`; al pasar a aviso hace una consulta de
    reconciliación para no perder lo ocurrido durante el cambio. Los cambios se aplican una sola
    vez (por número de secuencia) y para cada uno se mide el retraso con que se conoce: instante
    de aplicación menos instante de despacho (los contenedores comparten el reloj del anfitrión).

Punto de control en el puerto del servicio, con la interfaz de las imágenes con bandera:
`POST /admin/brazo` fija las banderas (`modo`, `periodo_ms` en el consumidor, `demora_ms` en el
estado, `trazas` en los dos; una clave desconocida o un valor no admitido devuelve 400 sin cambiar
nada) y `GET /admin/estado` devuelve las banderas vigentes y contadores acumulados desde el arranque.

Trazas (bandera `trazas`, apagada por omisión): spans Zipkin v2 a ZIPKIN_URL. Cada consulta saliente
es un span CLIENT con http.method, http.url (con la consulta), http.status_code, http.request.size,
http.response.size, http.response.hash (sha256 del cuerpo, la huella de tipo hash de la
especificación) y host.name (la instancia); cada consulta entrante, un span SERVER. Los avisos
llevan spans PRODUCER y CONSUMER (messaging.system rabbitmq, messaging.destination envios-estado)
enlazados por cabeceras B3 en el mensaje.

Biblioteca estándar más pika (cliente AMQP 0-9-1).
"""

import collections
import hashlib
import http.client
import json
import os
import queue
import secrets
import signal
import socket
import sys
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROL = os.environ.get("ROL", "estado")
PUERTO = int(os.environ.get("PUERTO", "8080"))
RABBIT = os.environ.get("RABBIT", "rabbitmq")
ESTADO_URL = os.environ.get("ESTADO_URL", "http://envios:8080")
ZIPKIN_URL = os.environ.get("ZIPKIN_URL", "http://zipkin.jaeger.svc.cluster.local:9411/api/v2/spans")
SERVICIO = os.environ.get("SERVICIO", "envios" if ROL == "estado" else "seguimiento")
INSTANCIA = socket.gethostname()

COLA_TAREAS = "shipping-task"
EXCHANGE_AVISOS = "envios-estado"
COLA_AVISOS = "seguimiento-avisos"
MAX_CAMBIOS_RESPUESTA = 1000
REGISTRO_MAX = 200_000
RETRASOS_MAX = 20_000
CUBETAS_MS = (1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 30000)
PERIODO_MIN_MS, PERIODO_MAX_MS = 10, 600_000


# Banderas (puras) ----------------------------------------------------------------------------

POR_DEFECTO = {
    "estado": {"modo": "sondeo", "demora_ms": 0, "trazas": False},
    "consumidor": {"modo": "sondeo", "periodo_ms": 1000, "trazas": False},
}


def validar_banderas(rol, cuerpo):
    """Mensaje de error, o None si el cuerpo es un cambio admitido para el rol."""
    if not isinstance(cuerpo, dict):
        return "el cuerpo debe ser un objeto"
    for clave, valor in cuerpo.items():
        if clave not in POR_DEFECTO[rol]:
            return f"clave desconocida: {clave}"
        if clave == "modo" and valor not in ("sondeo", "aviso"):
            return "modo debe ser sondeo o aviso"
        if clave == "trazas" and not isinstance(valor, bool):
            return "trazas debe ser booleano"
        if clave == "periodo_ms" and (isinstance(valor, bool) or not isinstance(valor, int) or not PERIODO_MIN_MS <= valor <= PERIODO_MAX_MS):
            return f"periodo_ms debe ser un entero en [{PERIODO_MIN_MS}, {PERIODO_MAX_MS}]"
        if clave == "demora_ms" and (isinstance(valor, bool) or not isinstance(valor, int) or not 0 <= valor <= 600_000):
            return "demora_ms debe ser un entero en [0, 600000]"
    return None


def cambios_desde(registro, desde, maximo=MAX_CAMBIOS_RESPUESTA):
    """Cambios con secuencia mayor que `desde` de un registro con secuencias consecutivas."""
    if not registro or desde >= registro[-1]["seq"]:
        return []
    inicio = max(0, desde - registro[0]["seq"] + 1)
    return registro[inicio:inicio + maximo]


def cubeta(retraso_ms):
    for limite in CUBETAS_MS:
        if retraso_ms <= limite:
            return str(limite)
    return "inf"


def percentil(valores, q):
    if not valores:
        return None
    orden = sorted(valores)
    return orden[min(len(orden) - 1, max(0, int(round(q * (len(orden) - 1)))))]


class Conocidos:
    """Estado conocido por el consumidor: aplica cada cambio una vez y mide su retraso."""

    def __init__(self):
        self.lock = threading.Lock()
        self.vistos = set()
        self.cursor = 0
        self.retrasos = collections.deque(maxlen=RETRASOS_MAX)
        self.c = {"cambios_aplicados": 0, "duplicados": 0, "retraso_suma_ms": 0.0, "retraso_max_ms": 0.0,
                  "retraso_hist": {str(x): 0 for x in CUBETAS_MS} | {"inf": 0}}

    def aplicar(self, cambio, ahora_us=None):
        ahora_us = ahora_us if ahora_us is not None else time.time_ns() // 1000
        with self.lock:
            seq = cambio["seq"]
            if seq in self.vistos:
                self.c["duplicados"] += 1
                return False
            self.vistos.add(seq)
            if len(self.vistos) > 2 * REGISTRO_MAX:
                corte = self.cursor - REGISTRO_MAX
                self.vistos = {s for s in self.vistos if s > corte}
            self.cursor = max(self.cursor, seq)
            retraso = max(0.0, (ahora_us - cambio["t_despacho_us"]) / 1000.0)
            self.retrasos.append(retraso)
            self.c["cambios_aplicados"] += 1
            self.c["retraso_suma_ms"] += retraso
            self.c["retraso_max_ms"] = max(self.c["retraso_max_ms"], retraso)
            self.c["retraso_hist"][cubeta(retraso)] += 1
            return True

    def vista(self):
        with self.lock:
            r = list(self.retrasos)
            return dict(self.c, retraso_hist=dict(self.c["retraso_hist"]), cursor=self.cursor,
                        retraso_recientes={"n": len(r), "p50_ms": percentil(r, 0.5), "p95_ms": percentil(r, 0.95),
                                           "max_ms": max(r) if r else None})


# Trazas -------------------------------------------------------------------------------------

_spans = queue.Queue(maxsize=50_000)
banderas = dict(POR_DEFECTO.get("consumidor" if ROL == "consumidor" else "estado"))
banderas_lock = threading.Lock()
contadores = collections.Counter()


def _ahora_us():
    return time.time_ns() // 1000


def _id():
    return secrets.token_hex(8)


def registrar_span(span):
    if not banderas["trazas"]:
        return
    span.setdefault("localEndpoint", {"serviceName": SERVICIO})
    span.setdefault("tags", {})["host.name"] = INSTANCIA
    try:
        _spans.put_nowait(span)
    except queue.Full:
        contadores["spans_descartados"] += 1


def _informador():
    while True:
        time.sleep(1)
        lote = []
        while not _spans.empty() and len(lote) < 5000:
            lote.append(_spans.get())
        if not lote:
            continue
        u = urllib.parse.urlsplit(ZIPKIN_URL)
        try:
            conn = http.client.HTTPConnection(u.hostname, u.port or 80, timeout=5)
            conn.request("POST", u.path, body=json.dumps(lote).encode(), headers={"Content-Type": "application/json"})
            conn.getresponse().read()
            conn.close()
            contadores["spans_enviados"] += len(lote)
        except OSError as exc:
            contadores["lotes_fallidos"] += 1
            print(f"zipkin: {exc}", flush=True)


def huella(cuerpo):
    return hashlib.sha256(cuerpo).hexdigest()


# AMQP ---------------------------------------------------------------------------------------

def _conexion():
    import pika

    parametros = pika.ConnectionParameters(host=RABBIT, credentials=pika.PlainCredentials("guest", "guest"),
                                           connection_attempts=3, retry_delay=2)
    return pika.BlockingConnection(parametros)


class Consumidor:
    """Un hilo con su conexión que consume una cola; `parar` lo detiene desde otro hilo."""

    def __init__(self, cola, al_mensaje, exchange=None):
        self.cola, self.al_mensaje, self.exchange = cola, al_mensaje, exchange
        self.activo = threading.Event()
        self.conn = self.canal = None
        self.hilo = None

    def arrancar(self):
        if self.hilo and self.hilo.is_alive():
            return
        self.activo.set()
        self.hilo = threading.Thread(target=self._bucle, daemon=True)
        self.hilo.start()

    def parar(self):
        self.activo.clear()
        conn, canal = self.conn, self.canal
        if conn is not None and canal is not None:
            try:
                conn.add_callback_threadsafe(canal.stop_consuming)
            except Exception:  # la conexión ya estaba cerrada
                pass
        if self.hilo:
            self.hilo.join(timeout=10)

    def _bucle(self):
        while self.activo.is_set():
            try:
                self.conn = _conexion()
                self.canal = self.conn.channel()
                self.canal.queue_declare(queue=self.cola, durable=False)
                if self.exchange:
                    self.canal.exchange_declare(exchange=self.exchange, exchange_type="fanout", durable=False)
                    self.canal.queue_bind(queue=self.cola, exchange=self.exchange)
                self.canal.basic_consume(queue=self.cola, on_message_callback=self._mensaje, auto_ack=True)
                if not self.activo.is_set():
                    break
                self.canal.start_consuming()
            except Exception as exc:
                contadores["amqp_errores"] += 1
                print(f"amqp {self.cola}: {exc!r}", flush=True)
                time.sleep(2)
            finally:
                try:
                    if self.conn is not None and self.conn.is_open:
                        self.conn.close()
                except Exception:
                    pass
                self.conn = self.canal = None

    def _mensaje(self, canal, entrega, propiedades, cuerpo):
        try:
            self.al_mensaje(cuerpo, propiedades.headers or {})
        except Exception as exc:
            contadores["mensajes_erroneos"] += 1
            print(f"mensaje de {self.cola}: {exc!r}", flush=True)


class Publicador:
    """Publica en el exchange de avisos desde un hilo propio; abre la conexión solo mientras publica."""

    def __init__(self):
        self.cola = queue.Queue()
        self.activo = threading.Event()
        self.hilo = None

    def arrancar(self):
        if self.hilo and self.hilo.is_alive():
            return
        self.activo.set()
        self.hilo = threading.Thread(target=self._bucle, daemon=True)
        self.hilo.start()

    def parar(self):
        self.activo.clear()
        if self.hilo:
            self.hilo.join(timeout=10)

    def publicar(self, cambio):
        self.cola.put(cambio)

    def _bucle(self):
        import pika

        while self.activo.is_set() or not self.cola.empty():
            try:
                conn = _conexion()
                canal = conn.channel()
                canal.exchange_declare(exchange=EXCHANGE_AVISOS, exchange_type="fanout", durable=False)
                while self.activo.is_set() or not self.cola.empty():
                    try:
                        cambio = self.cola.get(timeout=1.0)
                    except queue.Empty:
                        conn.process_data_events(time_limit=0)
                        continue
                    cuerpo = json.dumps(cambio).encode()
                    traza, span_id, inicio = secrets.token_hex(16), _id(), _ahora_us()
                    cabeceras = {"X-B3-TraceId": traza, "X-B3-SpanId": span_id, "X-B3-Sampled": "1"}
                    canal.basic_publish(exchange=EXCHANGE_AVISOS, routing_key="", body=cuerpo,
                                        properties=pika.BasicProperties(content_type="application/json", headers=cabeceras))
                    contadores["avisos_publicados"] += 1
                    registrar_span({"traceId": traza, "id": span_id, "kind": "PRODUCER", "name": f"publish {EXCHANGE_AVISOS}",
                                    "timestamp": inicio, "duration": max(1, _ahora_us() - inicio),
                                    "tags": {"messaging.system": "rabbitmq", "messaging.destination": EXCHANGE_AVISOS,
                                             "messaging.message.size": str(len(cuerpo))}})
                conn.close()
            except Exception as exc:
                contadores["amqp_errores"] += 1
                print(f"amqp publicar: {exc!r}", flush=True)
                time.sleep(2)


# Papel «estado» ------------------------------------------------------------------------------

class Estado:
    def __init__(self):
        self.lock = threading.Lock()
        self.seq = 0
        self.registro = []
        self.por_id = {}
        self.publicador = Publicador()
        self.consumidor = Consumidor(COLA_TAREAS, self._tarea)

    def _tarea(self, cuerpo, cabeceras):
        datos = json.loads(cuerpo)
        contadores["mensajes_consumidos"] += 1
        demora = banderas["demora_ms"]
        if demora:
            threading.Timer(demora / 1000.0, self._despachar, args=(datos,)).start()
        else:
            self._despachar(datos)

    def _despachar(self, datos):
        with self.lock:
            self.seq += 1
            cambio = {"seq": self.seq, "id": datos.get("id"), "nombre": datos.get("name"), "estado": "DESPACHADO",
                      "t_despacho_us": _ahora_us()}
            self.registro.append(cambio)
            if len(self.registro) > 2 * REGISTRO_MAX:
                del self.registro[:REGISTRO_MAX]
            self.por_id[cambio["id"]] = cambio
            if len(self.por_id) > REGISTRO_MAX:
                self.por_id.pop(next(iter(self.por_id)))
        contadores["cambios"] += 1
        if banderas["modo"] == "aviso":
            self.publicador.publicar(cambio)

    def consulta(self, desde):
        with self.lock:
            cambios = cambios_desde(self.registro, desde)
            return {"ultimo": self.seq, "cambios": cambios}

    def aplicar_modo(self, modo):
        if modo == "aviso":
            self.publicador.arrancar()
        else:
            self.publicador.parar()

    def arrancar(self):
        self.consumidor.arrancar()


# Papel «consumidor» -------------------------------------------------------------------------

class Seguimiento:
    def __init__(self):
        self.conocidos = Conocidos()
        self.sondeo_activo = threading.Event()
        self.hilo_sondeo = None
        self.consumidor = Consumidor(COLA_AVISOS, self._aviso, exchange=EXCHANGE_AVISOS)
        u = urllib.parse.urlsplit(ESTADO_URL)
        self.destino = (u.hostname, u.port or 80)
        self.conn = None
        self.conn_lock = threading.Lock()

    def consultar(self, motivo="sondeo"):
        """Una consulta GET /envios/estado?desde=cursor, trazada; aplica los cambios."""
        desde = self.conocidos.cursor
        ruta = f"/envios/estado?desde={desde}"
        traza, span_id, inicio = secrets.token_hex(16), _id(), _ahora_us()
        cabeceras = {"X-B3-TraceId": traza, "X-B3-SpanId": span_id, "X-B3-Sampled": "1"}
        estado, cuerpo = 0, b""
        with self.conn_lock:
            for intento in range(2):
                try:
                    if self.conn is None:
                        self.conn = http.client.HTTPConnection(*self.destino, timeout=5)
                    self.conn.request("GET", ruta, headers=cabeceras)
                    r = self.conn.getresponse()
                    estado, cuerpo = r.status, r.read()
                    break
                except (OSError, http.client.HTTPException):
                    if self.conn is not None:
                        self.conn.close()
                    self.conn = None
        fin = _ahora_us()
        registrar_span({"traceId": traza, "id": span_id, "kind": "CLIENT", "name": "get /envios/estado",
                        "timestamp": inicio, "duration": max(1, fin - inicio),
                        "remoteEndpoint": {"serviceName": "envios"},
                        "tags": {"http.method": "GET", "http.url": f"{ESTADO_URL}{ruta}", "http.status_code": str(estado),
                                 "http.request.size": "0", "http.response.size": str(len(cuerpo)),
                                 "http.response.hash": huella(cuerpo)}})
        if motivo == "sondeo":
            contadores["sondeos"] += 1
        else:
            contadores["reconciliaciones"] += 1
        if estado != 200:
            contadores["consultas_error"] += 1
            return
        cambios = json.loads(cuerpo)["cambios"]
        if not cambios and motivo == "sondeo":
            contadores["sondeos_sin_cambio"] += 1
        for cambio in cambios:
            self.conocidos.aplicar(cambio)

    def _sondear(self):
        siguiente = time.monotonic()
        while self.sondeo_activo.is_set():
            self.consultar()
            siguiente += banderas["periodo_ms"] / 1000.0
            espera = siguiente - time.monotonic()
            if espera < 0:  # atrasado: no se recupera en ráfaga
                siguiente = time.monotonic()
                contadores["sondeos_atrasados"] += 1
                continue
            time.sleep(espera)

    def _aviso(self, cuerpo, cabeceras):
        inicio = _ahora_us()
        cambio = json.loads(cuerpo)
        contadores["avisos_recibidos"] += 1
        self.conocidos.aplicar(cambio)
        traza = cabeceras.get("X-B3-TraceId")
        if traza:
            registrar_span({"traceId": traza, "id": _id(), "parentId": cabeceras.get("X-B3-SpanId"), "kind": "CONSUMER",
                            "name": f"consume {COLA_AVISOS}", "timestamp": inicio, "duration": max(1, _ahora_us() - inicio),
                            "tags": {"messaging.system": "rabbitmq", "messaging.destination": EXCHANGE_AVISOS,
                                     "messaging.message.size": str(len(cuerpo))}})

    def aplicar_modo(self, modo):
        if modo == "sondeo":
            self.consumidor.parar()
            if not (self.hilo_sondeo and self.hilo_sondeo.is_alive()):
                self.sondeo_activo.set()
                self.hilo_sondeo = threading.Thread(target=self._sondear, daemon=True)
                self.hilo_sondeo.start()
        else:
            self.sondeo_activo.clear()
            if self.hilo_sondeo:
                self.hilo_sondeo.join(timeout=PERIODO_MAX_MS / 1000 + 5)
            self.consumidor.arrancar()
            time.sleep(0.5)  # la cola queda ligada antes de reconciliar
            self.consultar(motivo="reconciliacion")

    def declarar_cola(self):
        """Declara y liga la cola de avisos al arrancar, en los dos modos: así existe siempre (el drenaje
        del arnés la lee) y en sondeo queda vacía, porque envios solo publica en aviso."""
        for intento in range(30):
            try:
                conn = _conexion()
                canal = conn.channel()
                canal.exchange_declare(exchange=EXCHANGE_AVISOS, exchange_type="fanout", durable=False)
                canal.queue_declare(queue=COLA_AVISOS, durable=False)
                canal.queue_bind(queue=COLA_AVISOS, exchange=EXCHANGE_AVISOS)
                conn.close()
                return
            except Exception as exc:
                contadores["amqp_errores"] += 1
                print(f"amqp declarar {COLA_AVISOS}: {exc!r}", flush=True)
                time.sleep(2)

    def arrancar(self):
        self.declarar_cola()
        self.aplicar_modo(banderas["modo"])


# HTTP ---------------------------------------------------------------------------------------

papel = None


def vista_estado():
    with banderas_lock:
        out = dict(banderas)
    out.update({"rol": ROL, "servicio": SERVICIO, "instancia": INSTANCIA})
    claves = ("mensajes_consumidos", "cambios", "avisos_publicados", "consultas", "consultas_sin_cambio", "sondeos",
              "sondeos_sin_cambio", "sondeos_atrasados", "reconciliaciones", "consultas_error", "avisos_recibidos",
              "amqp_errores", "mensajes_erroneos", "spans_enviados", "spans_descartados", "lotes_fallidos")
    out.update({k: contadores.get(k, 0) for k in claves})
    if ROL == "estado":
        out["ultimo"] = papel.seq
    else:
        out.update(papel.conocidos.vista())
    return out


class Manejador(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):
        pass

    def _responder(self, codigo, cuerpo):
        datos = json.dumps(cuerpo).encode()
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)
        return datos

    def _span_servidor(self, inicio, codigo, datos):
        registrar_span({"traceId": self.headers.get("X-B3-TraceId") or secrets.token_hex(16), "id": _id(),
                        "parentId": self.headers.get("X-B3-SpanId"), "kind": "SERVER",
                        "name": f"{self.command.lower()} {self.path.split('?')[0]}", "timestamp": inicio,
                        "duration": max(1, _ahora_us() - inicio),
                        "tags": {"http.method": self.command, "http.path": self.path, "http.status_code": str(codigo),
                                 "http.response.size": str(len(datos)), "http.response.hash": huella(datos)}})

    def do_GET(self):
        inicio = _ahora_us()
        u = urllib.parse.urlsplit(self.path)
        if u.path == "/admin/estado":
            self._responder(200, vista_estado())
        elif u.path == "/salud":
            self._responder(200, {"rol": ROL})
        elif ROL == "estado" and u.path == "/envios/estado":
            try:
                desde = int(urllib.parse.parse_qs(u.query).get("desde", ["0"])[0])
            except ValueError:
                self._responder(400, {"error": "desde debe ser entero"})
                return
            r = papel.consulta(desde)
            contadores["consultas"] += 1
            if not r["cambios"]:
                contadores["consultas_sin_cambio"] += 1
            self._span_servidor(inicio, 200, self._responder(200, r))
        elif ROL == "estado" and u.path.startswith("/envios/"):
            cambio = papel.por_id.get(u.path.rsplit("/", 1)[1])
            datos = self._responder(200 if cambio else 404, cambio or {"estado": "DESCONOCIDO"})
            self._span_servidor(inicio, 200 if cambio else 404, datos)
        else:
            self._responder(404, {"error": "ruta desconocida"})

    def do_POST(self):
        largo = int(self.headers.get("Content-Length") or 0)
        crudo = self.rfile.read(largo) if largo else b"{}"
        if self.path != "/admin/brazo":
            self._responder(404, {"error": "ruta desconocida"})
            return
        try:
            cuerpo = json.loads(crudo or b"{}")
        except json.JSONDecodeError:
            self._responder(400, {"error": "JSON no válido"})
            return
        rol = "consumidor" if ROL == "consumidor" else "estado"
        error = validar_banderas(rol, cuerpo)
        if error:
            self._responder(400, {"error": error})
            return
        with banderas_lock:
            modo_previo = banderas["modo"]
            banderas.update(cuerpo)
            if banderas["modo"] != modo_previo:
                papel.aplicar_modo(banderas["modo"])
        self._responder(200, vista_estado())


def _parar(signum, frame):
    sys.exit(0)


def main():
    global papel
    signal.signal(signal.SIGTERM, _parar)
    with banderas_lock:
        banderas.update({k: v for k, v in (("modo", os.environ.get("MODO")), ("trazas", os.environ.get("TRAZAS") == "1")) if v})
        if ROL == "consumidor" and os.environ.get("PERIODO_MS"):
            banderas["periodo_ms"] = int(os.environ["PERIODO_MS"])
    threading.Thread(target=_informador, daemon=True).start()
    papel = Estado() if ROL == "estado" else Seguimiento()
    papel.arrancar()
    if ROL == "estado" and banderas["modo"] == "aviso":
        papel.aplicar_modo("aviso")
    print(f"rol={ROL} banderas={banderas}", flush=True)
    ThreadingHTTPServer(("", PUERTO), Manejador).serve_forever()


if __name__ == "__main__":
    main()
