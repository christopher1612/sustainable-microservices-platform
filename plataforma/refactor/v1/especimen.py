"""Espécimen de inyección de la validación V1 (07 §7.1): servicios pequeños con antipatrones conmutables.

Caso construido, y se declara así: Sock Shop y Online Boutique no tienen bucles de lectura conmutables,
proveedores exclusivos, sondeos, lecturas con cardinalidad de claves controlada ni escrituras periódicas
a un recurso leído, y añadirlos dentro de sus servicios exigiría reconstruir imágenes Java, Go, Node y C#.
El espécimen se despliega por overlay en el espacio de nombres de la copia de cada sistema (`ss-x`,
`ob-x`), envía sus spans al mismo colector que el sistema y lo recorre un viaje determinista propio
(`viaje_v1.py`). Una sola imagen (`tesis-v1:1.0`) y un papel por servicio, fijado por `SERVICIO`:

- `v1-entrada`: servicio de entrada del espécimen. `GET /v1/viaje?i=N` (N, el índice de la llegada en el
  programa del generador) abre la traza con un span SERVER raíz y hace las llamadas de la operación
  que fija la bandera `op` (abajo). Sus temporizadores (`escritura_s`, `sondeo_s`) abren trazas propias
  con un span raíz sin tipo (`internal`).
- `v1-medio`: `GET /medio/{x}` llama una vez a `v1-prov` (`GET /items/{x}`); es la `u` de la repetición
  entre activaciones.
- `v1-prov`: proveedor general. `GET /items/{x}`, `GET /comp{r}/{x}`, `GET /datos/{k}` y `PUT /datos/{k}`
  (la escritura sube la versión de la clave), `GET /perfil/{x}` (300 B de base más el campo `relleno`
  con `relleno_kib` KiB), `GET /estado` (estado sin cambios: el sondeo) y `GET /health`.
- `v1-excl`: proveedor exclusivo de `v1-entrada`: `GET /excl/{x}` con `trabajo_ms` de CPU por petición.
- `v1-panel`: consumidor que sondea `GET /estado` de `v1-prov` cada `sondeo_s` (punto de acceso propio).
- `v1-sonda`: sondeo de salud, `GET /health` de `v1-prov` cada `salud_s`.
- `v1-ajeno-a`, `v1-ajeno-b`: par ajeno con tráfico propio (control metamórfico). `GET /ajeno/viaje?i=N`
  en `v1-ajeno-a` abre una traza propia (raíz `internal`) y llama a `v1-ajeno-b` (`GET /ajeno/{N}`).

Operaciones de `v1-entrada` (`op`, con `j`, `paralelo`, `cuartos`, `k`); la llegada `i` decide claves y ramas,
de modo que todo lo que hace una transacción queda fijado por el programa del generador:

| `op` | Llamadas de la transacción `i` |
|---|---|
| `base` (por omisión) | 1 × `v1-prov GET /items/{i}`: la operación «que hoy hace 1 llamada a `v`» |
| `bucle` | `j` × `v1-prov GET /items/{i·j + r}` (lote), secuenciales o, con `paralelo`, a la vez |
| `comp` | `v1-prov GET /comp1/{i}` … `GET /comp{j}/{i}` (composición: `j` puntos de acceso distintos) |
| `rama` | `j` × `GET /items/…` si `i mod 4 < cuartos`; si no, 1 (repetición en una fracción `cuartos/4`) |
| `medio` | `j` × `v1-medio GET /medio/{i·j + r}`; cada activación de `v1-medio` llama una vez a `v1-prov` |
| `excl` | `j` × `v1-excl GET /excl/{i·j + r}` (proveedor exclusivo) |
| `cache` | 1 × `v1-prov GET /datos/{i mod k}` (lecturas idénticas con cardinalidad de claves `k`) |
| `perfil` | 1 × `v1-prov GET /perfil/{i mod 100}` (respuesta de 300 B más el relleno de `v1-prov`) |

Banderas (`POST /admin/brazo` en el puerto 8080; `GET /admin/estado` las devuelve con los contadores).
El cuerpo **sustituye** el estado: todas las banderas vuelven a su valor por omisión y se aplican las
dadas, los contadores se ponen a cero y los temporizadores vuelven a empezar (el primer disparo llega
un periodo después de la petición). Una clave desconocida o un valor no admitido devuelve 400 sin
cambiar nada. Por omisión no hay ninguna inyección, ningún temporizador y ningún span: desplegado y
apagado, el espécimen no llama a nadie ni a ningún servicio del sistema (nunca lo hace).

Trazas (bandera `trazas`): spans Zipkin v2 a `ZIPKIN_URL`, en lotes cada 0,5 s. Cada llamada saliente es
un span CLIENT (`http.method`, `http.url`, `http.status_code`, `http.request.size`, `http.response.size`,
`http.response.hash` = SHA-256 del cuerpo, `peer.service`) con su span SERVER hijo en el destino
(`parentId` = el CLIENT, propagado con cabeceras B3); todos llevan `k8s.pod.name` (la instancia) y
`trazado.resolucion_us`. Con `resolucion_ms`, el servicio trunca a milisegundos el inicio y la duración
de sus spans (como el conversor de Sleuth: una duración de 0 ms pasa a 1 µs) y declara 1000 µs; si no,
declara 1 µs. Las sondas del kubelet van a `GET /listo`, que nunca se traza.

Solo biblioteca estándar.
"""

import hashlib
import http.client
import json
import os
import queue
import re
import secrets
import socket
import sys
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SERVICIOS = ("v1-entrada", "v1-medio", "v1-prov", "v1-excl", "v1-panel", "v1-sonda", "v1-ajeno-a", "v1-ajeno-b")
OPS = ("base", "bucle", "comp", "rama", "medio", "excl", "cache", "perfil")
POR_DEFECTO = {
    "trazas": False,
    "resolucion_ms": False,
    "op": "base",
    "j": 1,
    "paralelo": False,
    "cuartos": 0,
    "k": 0,
    "escritura_s": 0,
    "sondeo_s": 0,
    "salud_s": 0,
    "relleno_kib": 0,
    "trabajo_ms": 0,
}
LIMITES = {"j": (1, 64), "cuartos": (0, 4), "k": (0, 100_000), "relleno_kib": (0, 1024), "trabajo_ms": (0, 1000)}
PERIODOS = ("escritura_s", "sondeo_s", "salud_s")
PERIODO_MIN_S, PERIODO_MAX_S = 0.1, 600
PERFIL_BASE_B = 300
RELLENO_EXTRA_B = 13  # ,"relleno":"…" sin contar los KiB: 13 bytes, como el relleno de tesis-user-x
PUERTO_POR_OMISION = 8080
DESTINOS = {"prov": "v1-prov", "medio": "v1-medio", "excl": "v1-excl", "ajeno-b": "v1-ajeno-b"}
CONTADORES = ("peticiones", "llamadas", "llamadas_fallidas", "spans", "spans_descartados", "spans_enviados", "lotes_fallidos",
              "temporizador")


# Banderas y cuerpos (puras) ------------------------------------------------------------------------

def validar_banderas(cuerpo):
    """Mensaje de error, o None si el cuerpo es un juego de banderas admitido."""
    if not isinstance(cuerpo, dict):
        return "el cuerpo debe ser un objeto"
    for clave, valor in cuerpo.items():
        if clave not in POR_DEFECTO:
            return f"clave desconocida: {clave}"
        if clave in ("trazas", "resolucion_ms", "paralelo"):
            if not isinstance(valor, bool):
                return f"{clave} debe ser booleano"
        elif clave == "op":
            if valor not in OPS:
                return f"op debe ser una de {', '.join(OPS)}"
        elif clave in LIMITES:
            bajo, alto = LIMITES[clave]
            if isinstance(valor, bool) or not isinstance(valor, int) or not bajo <= valor <= alto:
                return f"{clave} debe ser un entero en [{bajo}, {alto}]"
        elif clave in PERIODOS:
            if isinstance(valor, bool) or not isinstance(valor, (int, float)) or not (valor == 0 or PERIODO_MIN_S <= valor <= PERIODO_MAX_S):
                return f"{clave} debe ser 0 o un número de segundos en [{PERIODO_MIN_S}, {PERIODO_MAX_S}]"
    if cuerpo.get("op") == "cache" and not cuerpo.get("k"):
        return "op cache exige k ≥ 1"
    return None


def banderas_de(cuerpo):
    """El estado completo que deja un cuerpo admitido: los valores por omisión con los dados encima."""
    return {**POR_DEFECTO, **cuerpo}


def llamadas_de(banderas, i):
    """[(destino, método, ruta)] de la transacción i de `v1-entrada` con estas banderas."""
    op, j = banderas["op"], banderas["j"]
    if op == "base":
        return [("prov", "GET", f"/items/{i}")]
    if op == "bucle":
        return [("prov", "GET", f"/items/{i * j + r}") for r in range(j)]
    if op == "comp":
        return [("prov", "GET", f"/comp{r + 1}/{i}") for r in range(j)]
    if op == "rama":
        n = j if i % 4 < banderas["cuartos"] else 1
        return [("prov", "GET", f"/items/{i * j + r}") for r in range(n)]
    if op == "medio":
        return [("medio", "GET", f"/medio/{i * j + r}") for r in range(j)]
    if op == "excl":
        return [("excl", "GET", f"/excl/{i * j + r}") for r in range(j)]
    if op == "cache":
        return [("prov", "GET", f"/datos/{i % banderas['k']}")]
    if op == "perfil":
        return [("prov", "GET", f"/perfil/{i % 100}")]
    raise ValueError(f"op desconocida: {op}")


def cuerpo_json(doc):
    return json.dumps(doc, separators=(",", ":"), sort_keys=True).encode()


def perfil(x, relleno_kib=0):
    """Respuesta de `GET /perfil/{x}`: 300 B exactos y, con relleno, 13 + 1024·S bytes más al final."""
    doc = {"id": f"{x:04d}", "nombre": f"Cliente {x:04d}", "correo": f"cliente{x:04d}@ejemplo.test", "ciudad": "Cuenca",
           "pais": "EC", "nivel": "plata", "nota": ""}
    falta = PERFIL_BASE_B - len(cuerpo_json(doc))
    if falta < 0:
        raise ValueError("el perfil base supera 300 B")
    doc["nota"] = "n" * falta
    datos = cuerpo_json(doc)
    if relleno_kib:
        letras = "abcdefghijklmnopqrstuvwxyz"
        relleno = "".join(letras[n % 26] for n in range(1024 * relleno_kib))
        datos = datos[:-1] + b',"relleno":"' + relleno.encode() + b'"}'
    return datos


def truncar_ms(inicio_us, fin_us):
    """(inicio, duración) a milisegundos, como Sleuth: duración de 0 ms -> 1 µs."""
    inicio = inicio_us // 1000 * 1000
    duracion = (fin_us - inicio_us) // 1000 * 1000
    return inicio, max(1, duracion)


def ahora_us():
    return time.time_ns() // 1000


def quemar_cpu(ms):
    """Ocupa la CPU del hilo `ms` milisegundos de tiempo de CPU (no de pared)."""
    fin = time.thread_time() + ms / 1000.0
    x = 0
    while time.thread_time() < fin:
        x += 1
    return x


# Trazas -------------------------------------------------------------------------------------------

class Informador:
    """Envía los spans en lotes a un colector Zipkin v2 (`url`) o los guarda en una lista (`sumidero`)."""

    def __init__(self, url=None, sumidero=None, contadores=None, periodo_s=0.5):
        self.url, self.sumidero, self.periodo_s = url, sumidero, periodo_s
        self.cola = queue.Queue(maxsize=100_000)
        self.contadores = contadores if contadores is not None else {}
        if url:
            threading.Thread(target=self._bucle, daemon=True).start()

    def registrar(self, span):
        if self.sumidero is not None:
            self.sumidero.append(span)
            return
        try:
            self.cola.put_nowait(span)
        except queue.Full:
            self.contadores["spans_descartados"] = self.contadores.get("spans_descartados", 0) + 1

    def vaciar(self):
        lote = []
        while not self.cola.empty() and len(lote) < 5000:
            lote.append(self.cola.get())
        if not lote:
            return 0
        u = urllib.parse.urlsplit(self.url)
        try:
            conn = http.client.HTTPConnection(u.hostname, u.port or 80, timeout=10)
            conn.request("POST", u.path, body=json.dumps(lote).encode(), headers={"Content-Type": "application/json"})
            conn.getresponse().read()
            conn.close()
            self.contadores["spans_enviados"] = self.contadores.get("spans_enviados", 0) + len(lote)
        except OSError as exc:
            self.contadores["lotes_fallidos"] = self.contadores.get("lotes_fallidos", 0) + 1
            print(f"zipkin: {exc}", flush=True)
        return len(lote)

    def _bucle(self):
        while True:
            time.sleep(self.periodo_s)
            while self.vaciar():
                pass


class Contexto:
    """Traza y span en curso de una activación (para propagar B3 a las llamadas hijas)."""

    def __init__(self, traza, span):
        self.traza, self.span = traza, span


# Servicio -----------------------------------------------------------------------------------------

class Servicio:
    """Un servicio del espécimen: banderas, temporizadores, llamadas trazadas y manejadores HTTP.

    `direcciones` traduce el nombre lógico de un destino (`v1-prov`) a la base HTTP a la que se conecta
    (en el clúster, `http://v1-prov:8080`); los spans llevan siempre el nombre lógico.
    """

    def __init__(self, nombre, direcciones=None, zipkin_url=None, sumidero=None, instancia=None):
        if nombre not in SERVICIOS:
            raise ValueError(f"servicio desconocido: {nombre}")
        self.nombre = nombre
        self.instancia = instancia or socket.gethostname()
        self.direcciones = direcciones or {s: f"http://{s}:{PUERTO_POR_OMISION}" for s in SERVICIOS}
        self.cerrojo = threading.Lock()
        self.banderas = dict(POR_DEFECTO)
        self.contadores = {c: 0 for c in CONTADORES}
        self.por_ruta = {}
        self.generacion = 0
        self.contador_llegadas = 0
        self.versiones = {}
        self.informador = Informador(zipkin_url, sumidero, self.contadores)

    # ------------------------------------------------------------ banderas

    def fijar(self, cuerpo):
        error = validar_banderas(cuerpo)
        if error:
            return error
        with self.cerrojo:
            self.banderas = banderas_de(cuerpo)
            self.contadores = {c: 0 for c in CONTADORES}
            self.informador.contadores = self.contadores
            self.por_ruta = {}
            self.contador_llegadas = 0
            self.versiones = {}
            self.generacion += 1
            generacion = self.generacion
        self._arrancar_temporizadores(generacion)
        return None

    def estado(self):
        with self.cerrojo:
            return {**self.banderas, "servicio": self.nombre, "instancia": self.instancia,
                    "contadores": dict(self.contadores), "por_ruta": dict(sorted(self.por_ruta.items()))}

    def _contar(self, clave, n=1):
        with self.cerrojo:
            self.contadores[clave] = self.contadores.get(clave, 0) + n

    # ------------------------------------------------------------ temporizadores

    def _arrancar_temporizadores(self, generacion):
        b = self.banderas
        tareas = []
        if self.nombre == "v1-entrada" and b["escritura_s"]:
            tareas.append((b["escritura_s"], "escritura", lambda: self._propia("temporizador escritura", [("prov", "PUT", "/datos/0")])))
        if self.nombre in ("v1-entrada", "v1-panel") and b["sondeo_s"]:
            tareas.append((b["sondeo_s"], "sondeo", lambda: self._propia("temporizador sondeo", [("prov", "GET", "/estado")])))
        if self.nombre == "v1-sonda" and b["salud_s"]:
            tareas.append((b["salud_s"], "salud", lambda: self._propia("temporizador salud", [("prov", "GET", "/health")])))
        for periodo, nombre, accion in tareas:
            threading.Thread(target=self._temporizador, args=(generacion, periodo, accion), name=nombre, daemon=True).start()

    def _temporizador(self, generacion, periodo, accion):
        siguiente = time.monotonic() + periodo
        while self.generacion == generacion:
            falta = siguiente - time.monotonic()
            if falta > 0:
                time.sleep(min(falta, 0.05))
                continue
            if self.generacion != generacion:
                return
            self._contar("temporizador")
            try:
                accion()
            except Exception as exc:  # un fallo de red no detiene el temporizador
                print(f"temporizador: {exc!r}", flush=True)
            siguiente += periodo
            if siguiente < time.monotonic():
                siguiente = time.monotonic() + periodo

    def _propia(self, nombre, llamadas):
        """Una traza de actividad propia: raíz sin tipo y las llamadas como hijas."""
        traza, raiz, inicio = secrets.token_hex(16), secrets.token_hex(8), ahora_us()
        ctx = Contexto(traza, raiz)
        for destino, metodo, ruta in llamadas:
            self.llamar(ctx, destino, metodo, ruta)
        self.emitir(traza, raiz, None, None, nombre, inicio, ahora_us(), {})

    # ------------------------------------------------------------ spans y llamadas

    def emitir(self, traza, span, padre, tipo, nombre, inicio_us, fin_us, etiquetas, remoto=None):
        b = self.banderas
        if not b["trazas"]:
            return
        if b["resolucion_ms"]:
            inicio, duracion = truncar_ms(inicio_us, fin_us)
        else:
            inicio, duracion = inicio_us, max(1, fin_us - inicio_us)
        doc = {"traceId": traza, "id": span, "name": nombre, "timestamp": inicio, "duration": duracion,
               "localEndpoint": {"serviceName": self.nombre},
               "tags": {**{k: str(v) for k, v in etiquetas.items()}, "k8s.pod.name": self.instancia,
                        "trazado.resolucion_us": "1000" if b["resolucion_ms"] else "1"}}
        if padre:
            doc["parentId"] = padre
        if tipo:
            doc["kind"] = tipo
        if remoto:
            doc["remoteEndpoint"] = {"serviceName": remoto}
        self._contar("spans")
        self.informador.registrar(doc)

    def llamar(self, ctx, destino, metodo, ruta, cuerpo=b""):
        """Una llamada HTTP trazada a otro servicio del espécimen; (estado, cuerpo de la respuesta)."""
        nombre = DESTINOS.get(destino, destino)
        base = urllib.parse.urlsplit(self.direcciones[nombre])
        span, inicio = secrets.token_hex(8), ahora_us()
        cabeceras = {"X-B3-TraceId": ctx.traza, "X-B3-SpanId": span, "X-B3-ParentSpanId": ctx.span, "X-B3-Sampled": "1"}
        if cuerpo:
            cabeceras["Content-Type"] = "application/json"
        estado, datos = 0, b""
        try:
            conn = http.client.HTTPConnection(base.hostname, base.port or 80, timeout=10)
            conn.request(metodo, ruta, body=cuerpo or None, headers=cabeceras)
            r = conn.getresponse()
            estado, datos = r.status, r.read()
            conn.close()
        except OSError:
            self._contar("llamadas_fallidas")
        fin = ahora_us()
        self._contar("llamadas")
        etiquetas = {"http.method": metodo, "http.url": f"http://{nombre}:{PUERTO_POR_OMISION}{ruta}", "http.status_code": estado,
                     "http.request.size": len(cuerpo), "http.response.size": len(datos),
                     "http.response.hash": hashlib.sha256(datos).hexdigest(), "peer.service": nombre}
        if estado == 0:
            etiquetas["error"] = "true"
        self.emitir(ctx.traza, span, ctx.span, "CLIENT", f"{metodo.lower()} {ruta}", inicio, fin, etiquetas, remoto=nombre)
        return estado, datos

    # ------------------------------------------------------------ manejadores

    def atender(self, metodo, ruta, cuerpo, cabeceras):
        """(código, cuerpo, rastrear_como) de una petición; `rastrear_como` es "server", "internal" o None."""
        partes = urllib.parse.urlsplit(ruta)
        camino, consulta = partes.path, urllib.parse.parse_qs(partes.query)
        if camino == "/listo":
            return 200, b'{"listo":true}', None
        if camino == "/admin/estado" and metodo == "GET":
            return 200, cuerpo_json(self.estado()), None
        if camino == "/admin/brazo" and metodo == "POST":
            try:
                pedido = json.loads(cuerpo or b"{}")
            except json.JSONDecodeError:
                return 400, cuerpo_json({"error": "JSON no válido"}), None
            error = self.fijar(pedido)
            if error:
                return 400, cuerpo_json({"error": error}), None
            return 200, cuerpo_json(self.estado()), None
        return None

    def ruta_de(self, metodo, camino):
        """Plantilla de la ruta para los contadores (sin identificadores)."""
        return f"{metodo} {re.sub(r'/[0-9]+(?=/|$)', '/{id}', camino)}"

    def servir(self, metodo, ruta, cuerpo, cabeceras):
        """Atiende una petición de aplicación y emite su span; (código, cuerpo)."""
        control = self.atender(metodo, ruta, cuerpo, cabeceras)
        if control is not None:
            return control[0], control[1]
        inicio = ahora_us()
        camino = urllib.parse.urlsplit(ruta).path
        with self.cerrojo:
            clave = self.ruta_de(metodo, camino)
            self.por_ruta[clave] = self.por_ruta.get(clave, 0) + 1
            self.contadores["peticiones"] += 1
        traza = cabeceras.get("X-B3-TraceId")
        padre = cabeceras.get("X-B3-SpanId")
        propia = self.nombre == "v1-ajeno-a" and camino == "/ajeno/viaje"
        span = secrets.token_hex(8)
        if not traza:
            traza = secrets.token_hex(16)
            padre = None
        ctx = Contexto(traza, span)
        codigo, datos = self._aplicacion(metodo, ruta, cuerpo, ctx)
        fin = ahora_us()
        if propia:
            self.emitir(traza, span, None, None, "ajeno viaje", inicio, fin, {})
        else:
            self.emitir(traza, span, padre, "SERVER", f"{metodo.lower()} {camino}", inicio, fin,
                        {"http.method": metodo, "http.path": ruta, "http.status_code": codigo, "http.request.size": len(cuerpo),
                         "http.response.size": len(datos), "http.response.hash": hashlib.sha256(datos).hexdigest()})
        return codigo, datos

    def _aplicacion(self, metodo, ruta, cuerpo, ctx):
        partes = urllib.parse.urlsplit(ruta)
        camino = partes.path
        segmentos = camino.strip("/").split("/")
        b = self.banderas
        if b["trabajo_ms"]:
            quemar_cpu(b["trabajo_ms"])
        if self.nombre == "v1-entrada" and camino == "/v1/viaje" and metodo == "GET":
            consulta = urllib.parse.parse_qs(partes.query)
            with self.cerrojo:
                if "i" in consulta:
                    i = int(consulta["i"][0])
                else:
                    i = self.contador_llegadas
                self.contador_llegadas += 1
            llamadas = llamadas_de(b, i)
            if b["paralelo"] and len(llamadas) > 1:
                resultados = [None] * len(llamadas)

                def una(n, destino, m, r):
                    resultados[n] = self.llamar(ctx, destino, m, r)

                hilos = [threading.Thread(target=una, args=(n, *ll)) for n, ll in enumerate(llamadas)]
                for h in hilos:
                    h.start()
                for h in hilos:
                    h.join()
            else:
                resultados = [self.llamar(ctx, *ll) for ll in llamadas]
            ok = all(r is not None and r[0] == 200 for r in resultados)
            return (200 if ok else 502), cuerpo_json({"i": i, "op": b["op"], "llamadas": len(llamadas)})
        if self.nombre == "v1-medio" and len(segmentos) == 2 and segmentos[0] == "medio" and metodo == "GET":
            estado, datos = self.llamar(ctx, "prov", "GET", f"/items/{segmentos[1]}")
            return (200 if estado == 200 else 502), cuerpo_json({"medio": segmentos[1], "item": json.loads(datos or b"{}")})
        if self.nombre == "v1-ajeno-a" and camino == "/ajeno/viaje" and metodo == "GET":
            consulta = urllib.parse.parse_qs(partes.query)
            i = int(consulta.get("i", ["0"])[0])
            estado, _ = self.llamar(ctx, "ajeno-b", "GET", f"/ajeno/{i}")
            return (200 if estado == 200 else 502), cuerpo_json({"i": i})
        if self.nombre == "v1-ajeno-b" and segmentos[0] == "ajeno" and metodo == "GET":
            return 200, cuerpo_json({"ajeno": segmentos[-1]})
        if self.nombre == "v1-excl" and segmentos[0] == "excl" and metodo == "GET":
            return 200, cuerpo_json({"excl": segmentos[-1]})
        if self.nombre == "v1-prov":
            return self._proveedor(metodo, camino, segmentos, cuerpo)
        return 404, cuerpo_json({"error": "ruta desconocida"})

    def _proveedor(self, metodo, camino, segmentos, cuerpo):
        if camino == "/health" and metodo == "GET":
            return 200, b'{"estado":"ok"}'
        if camino == "/estado" and metodo == "GET":
            return 200, cuerpo_json({"version": 0, "cambios": []})
        if len(segmentos) == 2 and segmentos[0] == "items" and metodo == "GET":
            return 200, cuerpo_json({"item": segmentos[1], "precio": 10})
        if len(segmentos) == 2 and re.fullmatch(r"comp[0-9]+", segmentos[0]) and metodo == "GET":
            return 200, cuerpo_json({"parte": segmentos[0], "id": segmentos[1]})
        if len(segmentos) == 2 and segmentos[0] == "datos":
            clave = segmentos[1]
            if metodo == "GET":
                with self.cerrojo:
                    version = self.versiones.get(clave, 0)
                return 200, cuerpo_json({"clave": clave, "version": version, "valor": hashlib.sha256(f"{clave}:{version}".encode()).hexdigest()})
            if metodo in ("PUT", "POST"):
                with self.cerrojo:
                    self.versiones[clave] = self.versiones.get(clave, 0) + 1
                return 200, cuerpo_json({"clave": clave, "escrita": True})
        if len(segmentos) == 2 and segmentos[0] == "perfil" and metodo == "GET" and segmentos[1].isdigit():
            return 200, perfil(int(segmentos[1]), self.banderas["relleno_kib"])
        return 404, cuerpo_json({"error": "ruta desconocida"})


# HTTP ---------------------------------------------------------------------------------------------

def manejador(servicio):
    class Manejador(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *args):
            pass

        def _atender(self):
            largo = int(self.headers.get("Content-Length") or 0)
            cuerpo = self.rfile.read(largo) if largo else b""
            codigo, datos = servicio.servir(self.command, self.path, cuerpo, self.headers)
            self.send_response(codigo)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(datos)))
            self.end_headers()
            self.wfile.write(datos)

        do_GET = do_POST = do_PUT = _atender

    return Manejador


def servidor(servicio, puerto=0, anfitrion=""):
    """ThreadingHTTPServer del servicio (puerto 0: uno libre); se arranca con serve_forever."""
    srv = ThreadingHTTPServer((anfitrion, puerto), manejador(servicio))
    srv.daemon_threads = True
    return srv


def main():
    nombre = os.environ.get("SERVICIO", "v1-entrada")
    puerto = int(os.environ.get("PUERTO", str(PUERTO_POR_OMISION)))
    zipkin = os.environ.get("ZIPKIN_URL", "http://zipkin.jaeger.svc.cluster.local:9411/api/v2/spans")
    servicio = Servicio(nombre, zipkin_url=zipkin)
    print(f"{nombre} en {puerto}; spans a {zipkin}; banderas {servicio.banderas}", flush=True)
    servidor(servicio, puerto).serve_forever()


if __name__ == "__main__":
    sys.exit(main())
