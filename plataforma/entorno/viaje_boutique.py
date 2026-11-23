"""Generador determinista de carga abierta para Online Boutique (campañas B0 a B3).

    python3 plataforma/entorno/viaje_boutique.py --base http://IP:PUERTO --tasa 10 \
        --duracion 210 --semilla 1 [--inicio EPOCA] [--cpus 5,11] \
        [--registro viajes.jsonl.gz] [--resumen resumen.json] [--ventana 30 180] [--claves JSON]

Misma interfaz de línea de órdenes y mismas claves de resumen que `generador_abierto.py`
(el generador de Sock Shop), del que reutiliza el programa de llegadas: el arnés puede
lanzar uno u otro cambiando solo la ruta. Lo propio de Online Boutique:

Viaje fijo y declarado (`PASOS`), sin pausas, con una conexión HTTP persistente:

    1. GET  /                      portada
    2. GET  /product/{p1}          producto
    3. POST /cart                  añadir p1, cantidad 1 (302, no se sigue)
    4. GET  /cart                  carrito con un artículo
    5. GET  /product/{p2}          producto
    6. POST /cart                  añadir p2, cantidad 1
    7. GET  /cart                  carrito con dos artículos
    8. POST /cart/checkout         pedido con la tarjeta válida del formulario

Es el viaje del informe 11 §5.1: 89 llamadas gRPC por viaje en el sistema sin tratar. El
generador de Locust del sistema no sirve: mezcla tareas al azar, sin semilla, y su tarjeta
aleatoria provoca un 500 de vez en cuando (`visa_electron`).

- Sesiones. Cada viaje usa la sesión `shop_session-id` de su turno (llegada i, sesión
  i mod N), fija y conocida, con un carrito propio. El pedido vacía el carrito, así que el
  viaje siguiente de esa sesión empieza vacío y hace las mismas llamadas. Si un viaje falla
  antes de pedir, la sesión queda sucia y el siguiente viaje que la usa la vacía primero
  (`POST /cart/empty`, paso «limpieza», marcado en su fila): sin fallos no hay limpieza.
  Una sesión ocupada por el viaje anterior hace esperar al siguiente y la espera cuenta en
  su latencia (como las cuentas de Sock Shop). Por omisión, max(40, 2 × tasa) sesiones.
- Productos y divisa (--claves, o "claves" en el plan). Por omisión, rotación determinista
  sobre los nueve productos del catálogo de v0.10.7 ordenados por id (p1 = P[i mod 9],
  p2 = P[(i+1) mod 9], siempre distintos: con dos artículos distintos el carrito hace
  siempre el mismo número de llamadas) y divisa EUR fija (cookie `shop_currency`).
  Declarable, con su propia semilla:

      {"productos": {"distribucion": "rotacion" | "uniforme" | "zipf", "s": 1.0},
       "divisas": {"distribucion": "fija", "valor": "EUR"}
                  | {"distribucion": "uniforme", "valores": ["EUR", "USD", "JPY"]},
       "semilla": 7}

  Con «uniforme» o «zipf» se sortea p1 y después p2 entre los otros ocho. La asignación de
  cada llegada se sortea antes de empezar; el resumen guarda la especificación, las
  frecuencias y la huella de la asignación.
- Carga abierta y latencia: como `generador_abierto` (Poisson o uniforme con semilla,
  latencia desde el instante programado, retraso de arranque aparte). Se aborta (código 3)
  si un viaje arranca con más de --retraso-max s de atraso.
- Admisión: el pedido responde 200 con «Your order is complete!» y un número de
  confirmación, y ningún paso anterior falla (estado >= 400 o error de red).

Registro (.jsonl.gz): una fila por viaje con sesión, productos, divisa, tiempos, el número
de confirmación, el total pagado tal como lo muestra la página y, por petición, la forma
compacta [paso, estado HTTP, inicio relativo al viaje en s, duración en s, bytes]. El
resumen añade a las claves de `generador_abierto` la latencia por paso (p50 y p95).
"""

import argparse
import hashlib
import http.client
import json
import os
import queue
import random
import re
import sys
import threading
import time
from pathlib import Path
from urllib.parse import urlencode, urlsplit

if __package__ and "." in __package__:
    from . import generador_abierto as ga
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from entorno import generador_abierto as ga

# Catálogo de Online Boutique v0.10.7 (src/productcatalogservice/products.json), por id.
PRODUCTOS = ("0PUK6V6EV0", "1YMWWN1N4O", "2ZYFJ3GM2N", "66VCHSJNUP", "6E92ZMYYFZ",
             "9SIQT8TOJO", "L9ECAV7KIM", "LS4PSXUNUM", "OLJCESPC7Z")
DIVISAS = ("EUR", "USD", "JPY", "CAD", "GBP", "TRY")  # lista blanca del frontend (main.go)
DIVISA_POR_OMISION = "EUR"
SESIONES = 40
TIEMPO_ESPERA_S = 30

# Formulario del pedido: la tarjeta es la que trae el propio formulario (templates/cart.html).
FORMULARIO_PEDIDO = {
    "email": "someone@example.com",
    "street_address": "1600 Amphitheatre Parkway",
    "zip_code": "94043",
    "city": "Mountain View",
    "state": "CA",
    "country": "United States",
    "credit_card_number": "4432801561520454",
    "credit_card_expiration_month": "1",
    "credit_card_expiration_year": "2030",
    "credit_card_cvv": "672",
}

PASO_PEDIDO = "POST /cart/checkout"
_CONFIRMACION = re.compile(r"Confirmation #\s*</div>\s*<div[^>]*>\s*([^<\s]+)\s*</div>", re.S)
_TOTAL = re.compile(r"Total Paid\s*</div>\s*<div[^>]*>\s*([^<]+?)\s*</div>", re.S)


def sesion(k):
    """Identificador fijo de la sesión k (forma de UUID, como los que genera el frontend)."""
    return f"00000000-0000-4000-8000-{k:012d}"


def pasos_viaje(p1, p2):
    """El viaje declarado: (método, ruta, formulario o None)."""
    return (
        ("GET", "/", None),
        ("GET", f"/product/{p1}", None),
        ("POST", "/cart", {"product_id": p1, "quantity": "1"}),
        ("GET", "/cart", None),
        ("GET", f"/product/{p2}", None),
        ("POST", "/cart", {"product_id": p2, "quantity": "1"}),
        ("GET", "/cart", None),
        ("POST", "/cart/checkout", FORMULARIO_PEDIDO),
    )


def nombre_paso(metodo, ruta):
    """Nombre estable del paso: la ruta del producto como plantilla."""
    if ruta.startswith("/product/"):
        ruta = "/product/{id}"
    return f"{metodo} {ruta}"


def leer_pedido(html):
    """(número de confirmación, total pagado) de la página del pedido, o (None, None)."""
    if "Your order is complete!" not in html:
        return None, None
    conf = _CONFIRMACION.search(html)
    total = _TOTAL.search(html)
    return (conf.group(1) if conf else None), (" ".join(total.group(1).split()) if total else None)


def admitido(pasos):
    """El pedido respondió 200 con número de confirmación y ningún paso falló."""
    pedido = next((p for p in pasos if p["paso"] == PASO_PEDIDO), None)
    if pedido is None or pedido["estado"] != 200 or not pedido.get("confirmacion"):
        return False
    return all(p["estado"] is not None and p["estado"] < 400 and not p.get("error") for p in pasos)


# Asignación de claves ----------------------------------------------------------------

def asignar_claves(claves, n_llegadas, n_sesiones):
    """(pares (p1, p2), divisas, sesiones por llegada, resumen), sorteados antes de empezar."""
    claves = claves or {}
    semilla = claves.get("semilla", 0)
    spec_p = claves.get("productos") or {"distribucion": "rotacion"}
    spec_d = claves.get("divisas") or {"distribucion": "fija", "valor": DIVISA_POR_OMISION}
    rng = random.Random(f"boutique-{semilla}")
    dist_p = spec_p.get("distribucion", "rotacion")
    n = len(PRODUCTOS)
    if dist_p == "rotacion":
        pares = [(PRODUCTOS[i % n], PRODUCTOS[(i + 1) % n]) for i in range(n_llegadas)]
    elif dist_p in ("uniforme", "zipf"):
        rangos = list(PRODUCTOS)
        rng.shuffle(rangos)
        pesos = ga._pesos(n, dist_p, spec_p.get("s", 1.0))
        pares = []
        for _ in range(n_llegadas):
            i1 = rng.choices(range(n), weights=pesos)[0]
            otros = [j for j in range(n) if j != i1]
            i2 = rng.choices(otros, weights=[pesos[j] for j in otros])[0]
            pares.append((rangos[i1], rangos[i2]))
    else:
        raise ValueError(f"distribución de productos desconocida: {dist_p}")
    dist_d = spec_d.get("distribucion", "fija")
    if dist_d == "fija":
        valor = spec_d.get("valor", DIVISA_POR_OMISION)
        if valor not in DIVISAS:
            raise ValueError(f"divisa {valor} fuera de la lista blanca del frontend")
        divisas = [valor] * n_llegadas
    elif dist_d == "uniforme":
        valores = list(spec_d.get("valores") or DIVISAS)
        if any(v not in DIVISAS for v in valores):
            raise ValueError("divisa fuera de la lista blanca del frontend")
        divisas = [rng.choice(valores) for _ in range(n_llegadas)]
    else:
        raise ValueError(f"distribución de divisas desconocida: {dist_d}")
    sesiones = [i % n_sesiones for i in range(n_llegadas)]
    frec_p, frec_d = {}, {}
    for p1, p2 in pares:
        frec_p[p1] = frec_p.get(p1, 0) + 1
        frec_p[p2] = frec_p.get(p2, 0) + 1
    for d in divisas:
        frec_d[d] = frec_d.get(d, 0) + 1
    huella = hashlib.sha256(json.dumps([pares, divisas, sesiones], separators=(",", ":")).encode()).hexdigest()
    resumen = {
        "spec": {"productos": spec_p, "divisas": spec_d, "semilla": semilla},
        "productos_distintos": len(frec_p),
        "frecuencias_productos": dict(sorted(frec_p.items(), key=lambda kv: (-kv[1], kv[0]))),
        "frecuencias_divisas": dict(sorted(frec_d.items(), key=lambda kv: (-kv[1], kv[0]))),
        "sesiones": n_sesiones,
        "asignacion_sha256": huella,
    }
    return pares, divisas, sesiones, resumen


def sesiones_para(tasa):
    return max(SESIONES, int(-(-2 * tasa // 1)))


# Viaje --------------------------------------------------------------------------------

def _peticion(conn_ref, host, puerto, metodo, ruta, formulario, cookies, reloj, conexion):
    """Una petición sobre la conexión persistente; la reabre si el servidor la cierra."""
    cabeceras = {"Cookie": "; ".join(f"{k}={v}" for k, v in cookies.items())}
    datos = None
    if formulario is not None:
        datos = urlencode(formulario).encode()
        cabeceras["Content-Type"] = "application/x-www-form-urlencoded"
    t0 = reloj()
    try:
        conn_ref[0].request(metodo, ruta, body=datos, headers=cabeceras)
        resp = conn_ref[0].getresponse()
        crudo = resp.read()
        estado, error = resp.status, None
        if resp.will_close:
            conn_ref[0].close()
            conn_ref[0] = conexion(host, puerto, timeout=TIEMPO_ESPERA_S)
    except (OSError, http.client.HTTPException) as exc:
        crudo, estado, error = b"", None, repr(exc)[:200]
        conn_ref[0].close()
        conn_ref[0] = conexion(host, puerto, timeout=TIEMPO_ESPERA_S)
    return t0, reloj(), estado, crudo, error


def viaje(host, puerto, id_sesion, p1, p2, divisa, limpiar=False, reloj=time.monotonic,
          conexion=http.client.HTTPConnection, cuerpos=False):
    """Un viaje completo. Devuelve los pasos con estado, tiempos y bytes (y el pedido leído).

    Con `cuerpos`, cada paso guarda además su cuerpo (lo usan las comprobaciones de
    equivalencia, no la carga).
    """
    cookies = {"shop_session-id": id_sesion, "shop_currency": divisa}
    conn = [conexion(host, puerto, timeout=TIEMPO_ESPERA_S)]
    pasos = []
    lista = list(pasos_viaje(p1, p2))
    if limpiar:
        lista.insert(0, ("POST", "/cart/empty", {}))
    try:
        for metodo, ruta, formulario in lista:
            t0, t1, estado, crudo, error = _peticion(conn, host, puerto, metodo, ruta, formulario, cookies, reloj, conexion)
            nombre = "limpieza" if ruta == "/cart/empty" else nombre_paso(metodo, ruta)
            fila = {"paso": nombre, "estado": estado, "t0": t0, "dur": t1 - t0, "bytes": len(crudo)}
            if error:
                fila["error"] = error
            if nombre == PASO_PEDIDO:
                conf, total = leer_pedido(crudo.decode(errors="replace"))
                fila["confirmacion"], fila["total"] = conf, total
            if cuerpos:
                fila["cuerpo"] = crudo.decode(errors="replace")
            pasos.append(fila)
    finally:
        conn[0].close()
    return pasos


# Resumen ------------------------------------------------------------------------------

def latencias_por_paso(registros, t_abre, t_cierra):
    """p50 y p95 de la duración de cada paso, en los viajes admitidos que terminan en la ventana."""
    por_paso = {}
    for r in registros:
        if not r.get("admitido") or r.get("t_fin") is None or not (t_abre <= r["t_fin"] <= t_cierra):
            continue
        for paso, _estado, _t0, dur, _b in r["pasos"]:
            por_paso.setdefault(paso, []).append(dur)
    return {p: {"n": len(v), "p50_s": ga.percentil(v, 0.5), "p95_s": ga.percentil(v, 0.95)} for p, v in sorted(por_paso.items())}


def resumen_ventana(registros, t_abre, t_cierra, tasa, instantes=None, inicio=None):
    """Las claves de `generador_abierto.resumen_ventana` (con `regla_emision`); el pedido correcto es un 200."""
    out = ga.resumen_ventana(registros, t_abre, t_cierra, tasa, instantes, inicio)
    out["orders_201_total"] = sum(1 for r in registros if r.get("admitido"))
    out["orders_ok_total"] = out["orders_201_total"]
    out["order_status_ok"] = 200
    out["limpiezas_total"] = sum(1 for r in registros if r.get("limpieza"))
    out["latencia_por_paso"] = latencias_por_paso(registros, t_abre, t_cierra)
    return out


# Ejecución ----------------------------------------------------------------------------

class Generador:
    """Despacha el programa con un hilo y lo ejecuta con un grupo de hilos trabajadores."""

    def __init__(self, base, tasa, duracion_s, semilla, inicio=None, n_sesiones=None, proceso="poisson",
                 retraso_max_s=ga.RETRASO_MAX_S, claves=None, viaje_fn=None):
        partes = urlsplit(base)
        self.host, self.puerto = partes.hostname, partes.port or 80
        self.tasa, self.duracion_s, self.semilla, self.proceso = tasa, duracion_s, semilla, proceso
        self.instantes = ga.programa(tasa, duracion_s, semilla, proceso)
        self.n_sesiones = n_sesiones or sesiones_para(tasa)
        self.cerrojos = [threading.Lock() for _ in range(self.n_sesiones)]
        self.sucias = [False] * self.n_sesiones
        self.retraso_max_s = retraso_max_s
        self.desfase = time.time() - time.monotonic()
        self.inicio = inicio if inicio is not None else time.time() + 1.0
        self.cola = queue.Queue()
        self.registros = []
        self.cerrojo = threading.Lock()
        self.aborto = None
        self.parar = threading.Event()
        self.claves = claves
        self.viaje_fn = viaje_fn or viaje
        self.pares, self.divisas, self.sesion_de, self.resumen_claves = asignar_claves(
            claves, len(self.instantes), self.n_sesiones)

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
        for _ in range(self.n_sesiones):
            self.cola.put(None)

    def _trabajar(self):
        while True:
            tarea = self.cola.get()
            if tarea is None:
                return
            i, objetivo = tarea
            if self.parar.is_set():
                continue
            k = self.sesion_de[i]
            p1, p2 = self.pares[i]
            with self.cerrojos[k]:
                inicio = time.monotonic()
                retraso = inicio - objetivo
                if retraso > self.retraso_max_s and self.aborto is None:
                    self.aborto = f"viaje {i} arrancó con {retraso:.3f} s de atraso (máximo {self.retraso_max_s} s)"
                    self.parar.set()
                limpiar = self.sucias[k]
                pasos = self.viaje_fn(self.host, self.puerto, sesion(k), p1, p2, self.divisas[i], limpiar)
                ok = admitido(pasos)
                self.sucias[k] = not ok
            fin = time.monotonic()
            pedido = next((p for p in pasos if p["paso"] == PASO_PEDIDO), {})
            fila = {
                "i": i,
                "sesion": k,
                "productos": [p1, p2],
                "divisa": self.divisas[i],
                "t_prog": round(self._epoca(objetivo), 6),
                "t_ini": round(self._epoca(inicio), 6),
                "t_fin": round(self._epoca(fin), 6),
                "retraso_s": round(retraso, 6),
                "latencia_s": round(fin - objetivo, 6),
                "admitido": ok,
                "pedido_estado": pedido.get("estado"),
                "pedido_latencia_s": round(pedido["dur"], 6) if "dur" in pedido else None,
                "confirmacion": pedido.get("confirmacion"),
                "total": pedido.get("total"),
                "pasos": [[p["paso"], p["estado"], round(p["t0"] - inicio, 6), round(p["dur"], 6), p["bytes"]] for p in pasos],
            }
            if limpiar:
                fila["limpieza"] = True
            if not ok:
                fila["fallo"] = [{c: p.get(c) for c in ("paso", "estado", "error")} for p in pasos
                                 if p.get("error") or p["estado"] is None or p["estado"] >= 400 or p["paso"] == PASO_PEDIDO][:2]
            with self.cerrojo:
                self.registros.append(fila)

    def ejecutar(self):
        hilos = [threading.Thread(target=self._trabajar, daemon=True) for _ in range(self.n_sesiones)]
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


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--base", required=True)
    parser.add_argument("--tasa", type=float, required=True, help="viajes por segundo")
    parser.add_argument("--duracion", type=float, required=True, help="segundos de llegadas")
    parser.add_argument("--semilla", type=int, required=True)
    parser.add_argument("--inicio", type=float, help="época del instante 0 del programa")
    parser.add_argument("--proceso", choices=("poisson", "uniforme"), default="poisson")
    parser.add_argument("--cuentas", "--sesiones", dest="sesiones", type=int, help="sesiones; por omisión max(40, 2 x tasa)")
    parser.add_argument("--cpus", help="lista de CPU, p. ej. 5,11: el proceso se confina a ellas")
    parser.add_argument("--retraso-max", type=float, default=ga.RETRASO_MAX_S)
    parser.add_argument("--ventana", type=float, nargs=2, metavar=("DESDE", "DURACION"),
                        help="ventana medida, en s desde el instante 0; por omisión todo el programa")
    parser.add_argument("--registro")
    parser.add_argument("--resumen")
    parser.add_argument("--claves", help="productos y divisa en JSON (véase la cabecera)")
    args = parser.parse_args(argv)
    if args.cpus:
        os.sched_setaffinity(0, {int(c) for c in args.cpus.split(",")})
    sys.setswitchinterval(0.0005)
    gen = Generador(args.base, args.tasa, args.duracion, args.semilla, args.inicio, args.sesiones, args.proceso,
                    args.retraso_max, claves=json.loads(args.claves) if args.claves else None)
    cpu0, t0 = time.process_time(), time.time()
    registros = gen.ejecutar()
    cpu1, t1 = time.process_time(), time.time()
    desde, largo = args.ventana or (0.0, args.duracion)
    resumen = resumen_ventana(registros, gen.inicio + desde, gen.inicio + desde + largo, args.tasa, gen.instantes, gen.inicio)
    resumen.update({
        "emitter": "python",
        "system": "online-boutique",
        "journey": [nombre_paso(m, r) for m, r, _ in pasos_viaje("{p1}", "{p2}")],
        "seed": args.semilla,
        "process": args.proceso,
        "arrivals": len(gen.instantes),
        "schedule_sha256": ga.huella_programa(gen.instantes),
        "start_epoch": gen.inicio,
        "window_s": [desde, largo],
        "accounts": gen.n_sesiones,
        "cpus": sorted(os.sched_getaffinity(0)),
        "generator_cpu_s": round(cpu1 - cpu0, 3),
        "generator_wall_s": round(t1 - t0, 3),
        "aborted": gen.aborto,
        "keys": gen.resumen_claves,
    })
    if args.registro:
        ga.escribir_registro(args.registro, registros)
        resumen["log_sha256"] = hashlib.sha256(Path(args.registro).read_bytes()).hexdigest()
    texto = json.dumps(resumen, indent=1)
    if args.resumen:
        Path(args.resumen).write_text(texto + "\n")
    print(texto, flush=True)
    return ga.CODIGO_ABORTO if gen.aborto else 0


if __name__ == "__main__":
    raise SystemExit(main())
