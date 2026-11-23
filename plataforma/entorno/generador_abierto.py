"""Generador de carga abierta a tasa constante para Sock Shop.

    python3 plataforma/entorno/generador_abierto.py --base http://IP:PUERTO --tasa 20 \
        --duracion 210 --semilla 1 [--inicio EPOCA] [--cpus 5,11] \
        [--registro viajes.jsonl.gz] [--resumen resumen.json] [--ventana 30 180]

Las llegadas se sortean antes de empezar, con la semilla, como un proceso de Poisson de
tasa constante (o espaciadas de forma uniforme con --proceso uniforme). Cada llegada es un
viaje de compra completo y determinista, el mismo de `recorrido.viaje_registrado` sin pausa
tras el inicio de sesión: catálogo, portada, inicio de sesión, categoría, detalle, vaciar el
carrito, añadir el artículo, cesta y pedido. El artículo es el primero de precio menor que 50,
como en el recorrido inscrito, y se fija una sola vez al arrancar.

La carga es abierta: una llegada no espera a que termine la anterior. La latencia del viaje se
mide desde el instante programado y no desde el instante en que se pudo enviar, de modo que un
generador o un sistema atrasado no esconde su retraso (omisión coordinada). El retraso de
arranque de cada viaje (inicio real menos instante programado) se registra aparte.

Cada viaje usa la cuenta `carga-NN` que le toca por turno (llegada i, cuenta i mod N), con una
conexión HTTP persistente durante el viaje. Si la cuenta sigue ocupada por el viaje anterior,
el viaje espera y esa espera cuenta en su latencia.

Se aborta (código 3) si algún viaje arranca con más de --retraso-max segundos de atraso: el
generador ya no sostiene la tasa pedida y la ventana no sirve. Al terminar se informa la tasa
lograda frente a la pedida.

El registro es un .jsonl.gz con una fila por viaje y, dentro, una fila compacta por petición:
[paso, estado HTTP, inicio relativo al viaje en s, duración en s, bytes de respuesta].

Cuentas: por omisión max(40, 2 × tasa), para que una cuenta quede libre al menos 2 s entre dos
viajes y la espera por la cuenta solo aparezca cuando el sistema ya está saturado. El arnés las
registra antes de medir.

Distribución de claves (--claves JSON, o "claves" en el plan del arnés). Por omisión el viaje es
el determinista de siempre: un solo producto (el primero de precio menor que 50) y la cuenta por
turno. Se puede declarar, con su propia semilla:

    {"productos": {"distribucion": "zipf", "s": 1.0, "precio_max": 50},
     "cuentas": {"distribucion": "zipf", "s": 1.0},
     "semilla": 7}

- productos: "fijo" (el de siempre), "uniforme" o "zipf" con exponente s sobre los productos del
  catálogo de precio menor que precio_max (el pago rechaza importes altos), ordenados por id y
  con el rango de cada uno sorteado con la semilla (el catálogo devuelve la lista en orden
  variable, así que el rango no puede depender de ese orden);
- cuentas: "turno" (llegada i, cuenta i mod N), "uniforme" o "zipf" sobre las N cuentas; una
  cuenta ocupada sigue haciendo esperar al viaje y la espera cuenta en su latencia.

La asignación de cada llegada se sortea antes de empezar, como el programa. El resumen registra
la especificación, las claves distintas usadas, sus frecuencias y la huella de la asignación
("keys"), y cada viaje lleva su producto.

Por qué en Python y no en Go. Medido el 2026-11-14 contra la copia ss-x, confinado a las CPU 5 y
11: 20 viajes/s con 0,063 núcleos (4,5 s de CPU en 71 s) y 40 viajes/s con 0,12 núcleos, con un
retraso de arranque p99 de 1,3 ms y 4,4 ms. El generador anterior (urllib, lazo cerrado, sin
conexión persistente) gastaba 0,8–0,9 núcleos a 44 pedidos/s. El intérprete aguanta las tasas
del diseño con un núcleo físico de sobra, así que un emisor en Go no cambiaría la medición. El
límite es la resolución: con el GIL y un intervalo de cambio de 0,5 ms, la latencia que se
informa tiene una incertidumbre del orden del milisegundo, suficiente para p50 y p95 de viajes
de 100–700 ms.
"""

import argparse
import gzip
import hashlib
import http.client
import json
import math
import os
import queue
import random
import sys
import threading
import time
from base64 import b64encode
from pathlib import Path
from urllib.parse import urlsplit

if __package__ and "." in __package__:
    from .cuentas import cuentas
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from entorno.cuentas import cuentas

CUENTAS = 40
RETRASO_MAX_S = 1.0
RAZON_MINIMA = 0.97
RETRASO_P99_MAX_S = 0.050
TIEMPO_ESPERA_S = 30
CODIGO_ABORTO = 3


# Programa de llegadas --------------------------------------------------------------

def programa(tasa, duracion_s, semilla, proceso="poisson"):
    """Instantes de llegada (s desde el inicio) en [0, duracion_s), fijados por la semilla."""
    if tasa <= 0 or duracion_s <= 0:
        raise ValueError("la tasa y la duración deben ser positivas")
    rng = random.Random(semilla)
    if proceso == "uniforme":
        paso = 1.0 / tasa
        fase = rng.random() * paso
        n = int((duracion_s - fase) / paso) + 1
        return [fase + i * paso for i in range(n) if fase + i * paso < duracion_s]
    if proceso != "poisson":
        raise ValueError(f"proceso desconocido: {proceso}")
    out, t = [], 0.0
    while True:
        t += rng.expovariate(tasa)
        if t >= duracion_s:
            return out
        out.append(t)


def huella_programa(instantes):
    """sha256 de los instantes en microsegundos: identifica el programa sin guardarlo entero."""
    texto = ",".join(str(int(round(t * 1_000_000))) for t in instantes)
    return hashlib.sha256(texto.encode()).hexdigest()


def _pesos(n, distribucion, s=1.0):
    if distribucion == "uniforme":
        return [1.0] * n
    if distribucion == "zipf":
        return [1.0 / (k ** s) for k in range(1, n + 1)]
    raise ValueError(f"distribución desconocida: {distribucion}")


def asignar_claves(claves, n_llegadas, productos, n_cuentas, item_fijo=None):
    """(producto por llegada, cuenta por llegada, resumen) según la especificación de claves.

    `productos` son las filas del catálogo; sin especificación (o «fijo» y «turno») se reproduce el
    viaje determinista: siempre `item_fijo` y la cuenta i mod N.
    """
    claves = claves or {}
    semilla = claves.get("semilla", 0)
    spec_p = claves.get("productos") or {"distribucion": "fijo"}
    spec_c = claves.get("cuentas") or {"distribucion": "turno"}
    rng = random.Random(f"claves-{semilla}")
    if spec_p.get("distribucion", "fijo") == "fijo":
        disponibles = [item_fijo]
        items = [item_fijo] * n_llegadas
    else:
        precio_max = spec_p.get("precio_max", 50)
        disponibles = sorted(f["id"] for f in productos if float(f.get("price", 999)) < precio_max)
        if not disponibles:
            raise RuntimeError(f"el catálogo no tiene productos de precio menor que {precio_max}")
        rangos = list(disponibles)
        rng.shuffle(rangos)
        pesos = _pesos(len(rangos), spec_p["distribucion"], spec_p.get("s", 1.0))
        items = rng.choices(rangos, weights=pesos, k=n_llegadas)
    if spec_c.get("distribucion", "turno") == "turno":
        cuentas_i = [i % n_cuentas for i in range(n_llegadas)]
    else:
        orden = list(range(n_cuentas))
        rng.shuffle(orden)
        pesos = _pesos(n_cuentas, spec_c["distribucion"], spec_c.get("s", 1.0))
        cuentas_i = rng.choices(orden, weights=pesos, k=n_llegadas)
    frec_p, frec_c = {}, {}
    for it in items:
        frec_p[it] = frec_p.get(it, 0) + 1
    for k in cuentas_i:
        frec_c[k] = frec_c.get(k, 0) + 1
    huella = hashlib.sha256(json.dumps([items, cuentas_i], separators=(",", ":")).encode()).hexdigest()
    resumen = {
        "spec": {"productos": spec_p, "cuentas": spec_c, "semilla": semilla},
        "productos_disponibles": len(disponibles),
        "productos_distintos": len(frec_p),
        "cuentas_disponibles": n_cuentas,
        "cuentas_distintas": len(frec_c),
        "frecuencias_productos": dict(sorted(frec_p.items(), key=lambda kv: (-kv[1], str(kv[0])))),
        "frecuencia_cuenta_max": max(frec_c.values()) if frec_c else 0,
        "asignacion_sha256": huella,
    }
    return items, cuentas_i, resumen


def cuentas_para(tasa):
    """Cuentas que deja libre cada una al menos 2 s entre viajes."""
    return max(CUENTAS, math.ceil(2 * tasa))


# Viaje ------------------------------------------------------------------------------

def pasos_viaje(item):
    """El viaje inscrito, sin la pausa tras el inicio de sesión."""
    return (
        ("GET", "/catalogue", None),
        ("GET", "/", None),
        ("GET", "/login", None),
        ("GET", "/category.html", None),
        ("GET", f"/detail.html?id={item}", None),
        ("DELETE", "/cart", None),
        ("POST", "/cart", {"id": item, "quantity": 1}),
        ("GET", "/basket.html", None),
        ("POST", "/orders", None),
    )


def articulo(filas):
    """Primer artículo de precio menor que 50, como `recorrido._item`."""
    for fila in filas:
        if float(fila.get("price", 999)) < 50:
            return fila["id"]
    return None


def admitido(pasos):
    """Mismo criterio que `admision.viaje_admitido` sobre la forma compacta de los pasos.

    El pedido debe devolver 201 con un id, y añadir al carrito no puede fallar ni decir que
    no encuentra el artículo.
    """
    pedido = next((p for p in pasos if p["paso"] == "POST /orders"), None)
    if pedido is None or pedido["estado"] != 201:
        return False
    try:
        cuerpo = json.loads(pedido.get("cuerpo") or "")
    except json.JSONDecodeError:
        return False
    if not (isinstance(cuerpo, dict) and cuerpo.get("id")):
        return False
    for paso in pasos:
        if paso["paso"] == "POST /cart":
            if paso["estado"] is None or paso["estado"] >= 400 or "Cannot find item" in (paso.get("cuerpo") or ""):
                return False
    return True


def recorte_pedido(crudo):
    """El id del pedido creado, o los primeros 400 caracteres si no hay id (`recorrido._order_snippet`)."""
    texto = crudo.decode(errors="replace")
    try:
        cuerpo = json.loads(texto)
    except json.JSONDecodeError:
        return texto[:400]
    if isinstance(cuerpo, dict) and cuerpo.get("id"):
        return json.dumps({"id": cuerpo["id"]})
    return texto[:400]


def _galletas(cabeceras, tarro):
    for nombre, valor in cabeceras:
        if nombre.lower() == "set-cookie":
            par = valor.split(";", 1)[0]
            if "=" in par:
                clave, dato = par.split("=", 1)
                tarro[clave] = dato


def viaje(host, puerto, cuenta, item, reloj=time.monotonic, conexion=http.client.HTTPConnection):
    """Un viaje con conexión persistente. Devuelve los pasos con estado, tiempos y cuerpos útiles."""
    auth = "Basic " + b64encode(f"{cuenta['username']}:{cuenta['password']}".encode()).decode()
    tarro = {}
    conn = conexion(host, puerto, timeout=TIEMPO_ESPERA_S)
    pasos = []
    try:
        for metodo, ruta, cuerpo in pasos_viaje(item):
            cabeceras = {"Authorization": auth}
            if tarro:
                cabeceras["Cookie"] = "; ".join(f"{k}={v}" for k, v in tarro.items())
            datos = None
            if cuerpo is not None:
                datos = json.dumps(cuerpo).encode()
                cabeceras["Content-Type"] = "application/json"
            nombre = f"{metodo} {ruta.split('?')[0]}"
            t0 = reloj()
            try:
                conn.request(metodo, ruta, body=datos, headers=cabeceras)
                resp = conn.getresponse()
                crudo = resp.read()
                estado = resp.status
                _galletas(resp.getheaders(), tarro)
                if resp.will_close:
                    conn.close()
                    conn = conexion(host, puerto, timeout=TIEMPO_ESPERA_S)
                error = None
            except (OSError, http.client.HTTPException) as exc:
                crudo, estado, error = b"", None, repr(exc)[:200]
                conn.close()
                conn = conexion(host, puerto, timeout=TIEMPO_ESPERA_S)
            t1 = reloj()
            fila = {"paso": nombre, "estado": estado, "t0": t0, "dur": t1 - t0, "bytes": len(crudo)}
            if nombre == "POST /orders":
                fila["cuerpo"] = recorte_pedido(crudo)
            elif nombre == "POST /cart" and (estado is None or estado >= 400):
                fila["cuerpo"] = crudo[:400].decode(errors="replace")
            if error:
                fila["error"] = error
            pasos.append(fila)
    finally:
        conn.close()
    return pasos


# Resumen ----------------------------------------------------------------------------

def percentil(valores, q):
    if not valores:
        return None
    orden = sorted(valores)
    pos = q * (len(orden) - 1)
    bajo = int(pos)
    alto = min(bajo + 1, len(orden) - 1)
    peso = pos - bajo
    return orden[bajo] * (1 - peso) + orden[alto] * peso


def probabilidad_poisson_menor(k, media):
    """P(N ≤ k) para N ~ Poisson(media), exacta por suma de términos en escala logarítmica."""
    if k < 0:
        return 0.0
    if media <= 0:
        return 1.0
    termino_log, total = -media, 0.0
    log_media = math.log(media)
    for i in range(int(k) + 1):
        if i:
            termino_log += log_media - math.log(i)
        total += math.exp(termino_log)
    return min(total, 1.0)


def regla_emision(registros, t_abre, t_cierra, tasa, instantes=None, inicio=None):
    """Regla de validez del generador propuesta (documentacion/mejora/entorno/regla-generador.md).

    Se calcula siempre junto a la anterior (`sustained`: razón lograda/pedida ≥ 0,97 y retraso p99 ≤ 50 ms);
    cuál de las dos decide la validez lo fija el plan (`"regla_generador"` en `campana.py`; `"emision"` en
    los planes desde la enmienda 1 del protocolo de E0). La anterior compara los pedidos terminados en la
    ventana con la tasa nominal, de modo que el sorteo de Poisson de las llegadas invalida ventanas sin que el
    generador falle. La propuesta separa lo que depende del generador de lo que depende del sorteo:

    - `programadas`: llegadas del programa con instante en [t_abre, t_cierra) (del programa, si se da con
      `instantes` e `inicio`; si no, las que dejaron registro);
    - `emitidas`: de esas, las que arrancaron (tienen registro); `todas_emitidas` si no falta ninguna;
    - `retraso_p99_s` ≤ 50 ms, como en la vigente;
    - `completadas`: de las programadas en la ventana, las admitidas, terminen cuando terminen; la razón
      `completadas / programadas` ≥ 0,97 compara el mismo conjunto de llegadas y no depende del sorteo;
    - `ok`: las tres a la vez.

    Descriptivos del sorteo, que no deciden: `razon_sorteo` = programadas / (tasa · duración) y
    `p_sorteo_menor` = P(N ≤ programadas) con N ~ Poisson(tasa · duración); sin un programa, `null`.
    """
    duracion = t_cierra - t_abre
    propios = [r for r in registros if t_abre <= r["t_prog"] < t_cierra]
    if instantes is not None and inicio is not None:
        programadas = sum(1 for s in instantes if t_abre <= inicio + s < t_cierra)
    else:
        programadas = len(propios)
    emitidas = sum(1 for r in propios if r.get("t_ini") is not None or r.get("retraso_s") is not None)
    completadas = sum(1 for r in propios if r.get("admitido") and r.get("t_fin") is not None)
    retrasos = [r["retraso_s"] for r in propios if r.get("retraso_s") is not None]
    p99 = percentil(retrasos, 0.99)
    razon = completadas / programadas if programadas else None
    media = tasa * duracion if tasa and duracion > 0 else None
    con_programa = instantes is not None and inicio is not None and media is not None
    todas = programadas > 0 and emitidas >= programadas
    return {
        "version": 1,
        "programadas": programadas,
        "programa_conocido": instantes is not None and inicio is not None,
        "emitidas": emitidas,
        "todas_emitidas": todas,
        "completadas": completadas,
        "razon_completadas": razon,
        "retraso_p99_s": p99,
        "ok": bool(todas and razon is not None and razon >= RAZON_MINIMA and p99 is not None and p99 <= RETRASO_P99_MAX_S),
        "razon_sorteo": programadas / media if con_programa else None,
        "p_sorteo_menor": probabilidad_poisson_menor(programadas, media) if con_programa else None,
    }


def resumen_ventana(registros, t_abre, t_cierra, tasa, instantes=None, inicio=None):
    """Tasa lograda frente a pedida y latencias, para la ventana [t_abre, t_cierra] (época).

    Las claves en inglés son las mismas de `campana2.journey_stats`, para que los análisis
    existentes lean la ventana sin cambios. `regla_emision` es la regla del generador por emisión,
    calculada junto a `sustained` (cuál decide lo fija el plan del arnés); con `instantes` e `inicio` (el programa)
    cuenta las llegadas programadas que no llegaron a emitirse.
    """
    duracion = t_cierra - t_abre
    programados = [r for r in registros if t_abre <= r["t_prog"] < t_cierra]
    hechos = [r for r in registros if r.get("t_fin") is not None and t_abre <= r["t_fin"] <= t_cierra]
    pedidos = [r for r in hechos if r["admitido"]]
    retrasos = [r["retraso_s"] for r in programados if r.get("retraso_s") is not None]
    lat_viaje = [r["latencia_s"] for r in pedidos]
    lat_pedido = [r["pedido_latencia_s"] for r in pedidos if r.get("pedido_latencia_s") is not None]
    lograda = len(pedidos) / duracion if duracion > 0 else None
    razon = lograda / tasa if lograda is not None and tasa else None
    p99 = percentil(retrasos, 0.99)
    errores = sum(1 for r in registros if r.get("t_fin") is not None and not r["admitido"])
    return {
        "rate_requested_per_s": tasa,
        "rate_achieved_per_s": lograda,
        "rate_ratio": razon,
        "scheduled_in_window": len(programados),
        "start_delay_p50_s": percentil(retrasos, 0.5),
        "start_delay_p99_s": p99,
        "start_delay_max_s": max(retrasos) if retrasos else None,
        "sustained": bool(razon is not None and razon >= RAZON_MINIMA and p99 is not None and p99 <= RETRASO_P99_MAX_S),
        "orders_in_window": len(pedidos),
        "journeys_total": len(registros),
        "orders_201_total": sum(1 for r in registros if r.get("pedido_estado") == 201),
        "errors_total": errores,
        "throughput_per_s": lograda,
        "order_latency_p50_s": percentil(lat_pedido, 0.5),
        "order_latency_p95_s": percentil(lat_pedido, 0.95),
        "journey_latency_p50_s": percentil(lat_viaje, 0.5),
        "journey_latency_p95_s": percentil(lat_viaje, 0.95),
        "journey_latency_p99_s": percentil(lat_viaje, 0.99),
        "latency_origin": "scheduled",
        "regla_emision": regla_emision(registros, t_abre, t_cierra, tasa, instantes, inicio),
    }


# Ejecución --------------------------------------------------------------------------

class Generador:
    """Despacha el programa con un hilo y lo ejecuta con un grupo de hilos trabajadores."""

    def __init__(self, base, tasa, duracion_s, semilla, inicio=None, n_cuentas=None, item=None,
                 proceso="poisson", retraso_max_s=RETRASO_MAX_S, trabajadores=None, claves=None):
        partes = urlsplit(base)
        self.host, self.puerto = partes.hostname, partes.port or 80
        self.tasa, self.duracion_s, self.semilla, self.proceso = tasa, duracion_s, semilla, proceso
        self.instantes = programa(tasa, duracion_s, semilla, proceso)
        n_cuentas = n_cuentas or cuentas_para(tasa)
        self.cuentas = cuentas(n_cuentas)
        self.cerrojos = [threading.Lock() for _ in self.cuentas]
        self.item = item
        self.retraso_max_s = retraso_max_s
        self.trabajadores = trabajadores or n_cuentas
        self.desfase = time.time() - time.monotonic()
        self.inicio = inicio if inicio is not None else time.time() + 1.0
        self.cola = queue.Queue()
        self.registros = []
        self.cerrojo = threading.Lock()
        self.aborto = None
        self.parar = threading.Event()
        self.claves = claves
        self.items = None
        self.cuenta_de = None
        self.resumen_claves = None

    def descubrir_item(self, intentos=3):
        # Tras un reinicio de los servicios (p. ej. al conmutar el trazado) la primera lectura del
        # catálogo puede agotar el tiempo de espera: se reintenta antes de rendirse.
        for intento in range(intentos):
            conn = http.client.HTTPConnection(self.host, self.puerto, timeout=TIEMPO_ESPERA_S)
            try:
                conn.request("GET", "/catalogue")
                filas = json.loads(conn.getresponse().read())
                break
            except (OSError, http.client.HTTPException, ValueError):
                if intento == intentos - 1:
                    raise
                time.sleep(5)
            finally:
                conn.close()
        self.catalogo = filas
        self.item = articulo(filas)
        if self.item is None:
            raise RuntimeError("el catálogo no tiene un artículo de precio menor que 50")
        return self.item

    def preparar_claves(self, catalogo=None):
        """Producto y cuenta de cada llegada, sorteados antes de empezar."""
        self.items, self.cuenta_de, self.resumen_claves = asignar_claves(
            self.claves, len(self.instantes), catalogo if catalogo is not None else getattr(self, "catalogo", []),
            len(self.cuentas), self.item)
        return self.resumen_claves

    def _epoca(self, mono):
        return mono + self.desfase

    def _despachar(self):
        base = self.inicio - self.desfase
        for i, s in enumerate(self.instantes):
            objetivo = base + s
            while not self.parar.is_set():
                falta = objetivo - time.monotonic()
                if falta <= 0:
                    break
                time.sleep(min(falta, 0.05) if falta > 0.002 else 0)
            if self.parar.is_set():
                break
            self.cola.put((i, objetivo))
        for _ in range(self.trabajadores):
            self.cola.put(None)

    def _trabajar(self):
        while True:
            tarea = self.cola.get()
            if tarea is None:
                return
            i, objetivo = tarea
            if self.parar.is_set():
                continue
            k = self.cuenta_de[i] if self.cuenta_de is not None else i % len(self.cuentas)
            item = self.items[i] if self.items is not None else self.item
            with self.cerrojos[k]:
                inicio = time.monotonic()
                retraso = inicio - objetivo
                if retraso > self.retraso_max_s and self.aborto is None:
                    self.aborto = f"viaje {i} arrancó con {retraso:.3f} s de atraso (máximo {self.retraso_max_s} s)"
                    self.parar.set()
                pasos = viaje(self.host, self.puerto, self.cuentas[k], item)
            fin = time.monotonic()
            pedido = next((p for p in pasos if p["paso"] == "POST /orders"), {})
            fila = {
                "i": i,
                "cuenta": self.cuentas[k]["username"],
                "t_prog": round(self._epoca(objetivo), 6),
                "t_ini": round(self._epoca(inicio), 6),
                "t_fin": round(self._epoca(fin), 6),
                "retraso_s": round(retraso, 6),
                "latencia_s": round(fin - objetivo, 6),
                "admitido": admitido(pasos),
                "pedido_estado": pedido.get("estado"),
                "pedido_latencia_s": round(pedido["dur"], 6) if "dur" in pedido else None,
                "pasos": [[p["paso"], p["estado"], round(p["t0"] - inicio, 6), round(p["dur"], 6), p["bytes"]] for p in pasos],
            }
            if self.claves:
                fila["item"] = item
            if not fila["admitido"]:
                fila["fallo"] = [{k2: p.get(k2) for k2 in ("paso", "estado", "cuerpo", "error")} for p in pasos
                                 if p.get("error") or p["estado"] is None or p["estado"] >= 400 or p["paso"] == "POST /orders"][:2]
            with self.cerrojo:
                self.registros.append(fila)

    def ejecutar(self):
        if self.item is None:
            self.descubrir_item()
        if self.cuenta_de is None:
            self.preparar_claves()
        hilos = [threading.Thread(target=self._trabajar, daemon=True) for _ in range(self.trabajadores)]
        for hilo in hilos:
            hilo.start()
        despachador = threading.Thread(target=self._despachar, daemon=True)
        despachador.start()
        despachador.join()
        for hilo in hilos:
            hilo.join(timeout=TIEMPO_ESPERA_S * 10)
        with self.cerrojo:
            self.registros.sort(key=lambda r: r["i"])
            return list(self.registros)


def escribir_registro(ruta, registros):
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(ruta, "wt") as salida:
        for fila in registros:
            salida.write(json.dumps(fila, separators=(",", ":")) + "\n")


def leer_registro(ruta):
    with gzip.open(ruta, "rt") as entrada:
        return [json.loads(linea) for linea in entrada if linea.strip()]


def _cpu_propio():
    return time.process_time()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--base", required=True)
    parser.add_argument("--tasa", type=float, required=True, help="viajes por segundo")
    parser.add_argument("--duracion", type=float, required=True, help="segundos de llegadas")
    parser.add_argument("--semilla", type=int, required=True)
    parser.add_argument("--inicio", type=float, help="época del instante 0 del programa")
    parser.add_argument("--proceso", choices=("poisson", "uniforme"), default="poisson")
    parser.add_argument("--cuentas", type=int, help="por omisión max(40, 2 x tasa)")
    parser.add_argument("--item")
    parser.add_argument("--cpus", help="lista de CPU, p. ej. 5,11: el proceso se confina a ellas")
    parser.add_argument("--retraso-max", type=float, default=RETRASO_MAX_S)
    parser.add_argument("--ventana", type=float, nargs=2, metavar=("DESDE", "DURACION"),
                        help="ventana medida, en s desde el instante 0; por omisión todo el programa")
    parser.add_argument("--registro")
    parser.add_argument("--resumen")
    parser.add_argument("--claves", help="distribución de claves en JSON (véase la cabecera); por omisión el viaje determinista")
    args = parser.parse_args(argv)
    if args.cpus:
        os.sched_setaffinity(0, {int(c) for c in args.cpus.split(",")})
    sys.setswitchinterval(0.0005)
    gen = Generador(args.base, args.tasa, args.duracion, args.semilla, args.inicio, args.cuentas, args.item,
                    args.proceso, args.retraso_max, claves=json.loads(args.claves) if args.claves else None)
    cpu0, t0 = _cpu_propio(), time.time()
    registros = gen.ejecutar()
    cpu1, t1 = _cpu_propio(), time.time()
    desde, largo = args.ventana or (0.0, args.duracion)
    resumen = resumen_ventana(registros, gen.inicio + desde, gen.inicio + desde + largo, args.tasa, gen.instantes, gen.inicio)
    resumen.update({
        "emitter": "python",
        "seed": args.semilla,
        "process": args.proceso,
        "arrivals": len(gen.instantes),
        "schedule_sha256": huella_programa(gen.instantes),
        "start_epoch": gen.inicio,
        "window_s": [desde, largo],
        "item": gen.item,
        "accounts": len(gen.cuentas),
        "cpus": sorted(os.sched_getaffinity(0)),
        "generator_cpu_s": round(cpu1 - cpu0, 3),
        "generator_wall_s": round(t1 - t0, 3),
        "aborted": gen.aborto,
        "keys": gen.resumen_claves,
    })
    if args.registro:
        escribir_registro(args.registro, registros)
        resumen["log_sha256"] = hashlib.sha256(Path(args.registro).read_bytes()).hexdigest()
    texto = json.dumps(resumen, indent=1)
    if args.resumen:
        Path(args.resumen).write_text(texto + "\n")
    print(texto, flush=True)
    return CODIGO_ABORTO if gen.aborto else 0


if __name__ == "__main__":
    raise SystemExit(main())
