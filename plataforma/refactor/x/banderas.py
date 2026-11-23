"""Pruebas de las imágenes con bandera (tesis-orders-x, tesis-user-x) sobre una copia de Sock Shop.

    python3 plataforma/refactor/x/banderas.py referencia   --salida R.json     # con las imágenes de referencia
    python3 plataforma/refactor/x/banderas.py estructura   --salida E.json     # con las imágenes x
    python3 plataforma/refactor/x/banderas.py equivalencia --referencia R.json --salida Q.json
    python3 plataforma/refactor/x/banderas.py conmutacion  --salida C.json
    python3 plataforma/refactor/x/banderas.py comprobar    --plan P.json --salida K.json   # paso de un plan
    python3 plataforma/refactor/x/banderas.py muestra      --salida D.json   # proyección declarada de R4

Todas aceptan `--ns` (por omisión `ss-x`). Las banderas se fijan y se comprueban con
`campana.fijar_banderas`, la misma función que usa el arnés, de modo que la prueba ejerce la
interfaz real (POST /admin/brazo y GET /admin/estado en cada pod, desde su nodo).

Qué mide cada orden:

- `referencia` y `estructura`: un viaje de compra completo por el front-end con la cuenta
  carga-01 (respuestas normalizadas y pedido guardado en orders-db), las peticiones a `user` por
  ruta (`request_duration_seconds_count` de su /metrics) y las consultas a user-db por colección
  (`top` de MongoDB) por viaje y por pedido directo a `orders` (sin front-end, de modo que todas
  las peticiones a `user` salen de `orders`), los bytes de cuerpo de las respuestas de `user` a
  las mismas peticiones que hace `orders` (repetidas con curl desde el nodo, con las mismas
  cabeceras Accept) y los bytes transmitidos por la interfaz del pod de `user` por pedido
  directo, descontado el reposo (incluyen las consultas de `user` a user-db y las cabeceras
  HTTP y TCP: corroboran los bytes de cuerpo solo entre brazos con la misma lectura descartada). `estructura` lo repite para cada combinación de banderas
  pertinente.
- `equivalencia`: las 64 combinaciones de banderas; en cada una, un viaje y su pedido guardado se
  comparan con los de la referencia, salvo identificadores y fechas (y el orden de las etiquetas
  del catálogo). Después, con cada combinación de banderas de `orders`, la comprobación de la
  campaña 3 con un cliente de tres direcciones y tres tarjetas.
- `conmutacion`: cambia cada bandera y comprueba en la petición siguiente que surte efecto y que
  el punto de control informa el estado vigente.

Al terminar, todas dejan las banderas en su valor por defecto.
"""

import argparse
import http.client
import itertools
import json
import re
import subprocess
import sys
import time
from base64 import b64encode
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
from entorno import campana  # noqa: E402

NS = "ss-x"
NODEPORT = {"ss-x": 30103, "ss-a": 30101, "ss-b": 30102}
CUENTA = {"username": "carga-01", "password": "carga-pass"}
PUERTO = {"orders": 8080, "user": 80}

POR_DEFECTO_ORDERS = {"agregacion": False, "proyeccion": False}
POR_DEFECTO_USER = {"lectura_descartada": True, "proyeccion": False, "relleno_kib": 0}
DOSIS = (0, 4, 16, 64)

# Campos que orders declara (OrdersController.CUSTOMER_FIELDS, ADDRESS_FIELDS, CARD_FIELDS).
CAMPOS = {"customers": "firstName,lastName,username", "addresses": "number,street,city,postcode,country",
          "cards": "longNum,expires,ccv"}

# Predicciones por viaje (lectura del código, investigación 10 §3.2 y §6.3): peticiones a user
# y consultas a user-db (clientes, direcciones, tarjetas).
PREDICCION_VIAJE = {
    # (agregacion, lectura_descartada): (peticiones, (customers, addresses, cards))
    (False, True): (7, (5, 6, 6)),
    (False, False): (7, (5, 3, 3)),
    (True, True): (5, (5, 5, 5)),
    (True, False): (5, (5, 3, 3)),
}
PREDICCION_PEDIDO = {
    (False, True): (3, (1, 2, 2)),
    (False, False): (3, (1, 1, 1)),
    (True, True): (1, (1, 1, 1)),
    (True, False): (1, (1, 1, 1)),
}


# Normalización y comparación (puras) --------------------------------------------------------

_OBJECT_ID = re.compile(r"\b[0-9a-f]{24}\b")
_UUID = re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b")
_FECHA = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:?\d{2})?")
CLAVES_FECHA = {"date", "$date"}
# catalogue devuelve las etiquetas de cada calcetín en orden variable (GROUP_CONCAT sin ORDER
# BY, upstream): se comparan como conjunto.
CLAVES_CONJUNTO = {"tag"}


def normalizar_texto(texto):
    """Identificadores (ObjectId, UUID) y fechas ISO sustituidos por marcas fijas."""
    texto = _UUID.sub("<uuid>", texto)
    texto = _OBJECT_ID.sub("<id>", texto)
    return _FECHA.sub("<fecha>", texto)


def normalizar(valor):
    """Estructura JSON con identificadores y fechas neutralizados; las claves se conservan."""
    if isinstance(valor, dict):
        out = {}
        for k, v in valor.items():
            if k in CLAVES_FECHA and isinstance(v, (int, float, str)):
                out[k] = "<fecha>"
            elif k in CLAVES_CONJUNTO and isinstance(v, list) and all(isinstance(x, str) for x in v):
                out[k] = sorted(v)
            else:
                out[k] = normalizar(v)
        return out
    if isinstance(valor, list):
        return [normalizar(v) for v in valor]
    if isinstance(valor, str):
        return normalizar_texto(valor)
    return valor


def cuerpo_normalizado(crudo):
    """El cuerpo como JSON normalizado si lo es; si no, el texto normalizado."""
    texto = crudo.decode(errors="replace") if isinstance(crudo, bytes) else crudo
    try:
        return normalizar(json.loads(texto))
    except (json.JSONDecodeError, ValueError):
        return normalizar_texto(texto)


def comparar(a, b):
    """Diferencias entre dos registros, normalizados de nuevo (la normalización es idempotente)."""
    return diferencias(normalizar(a), normalizar(b))


def diferencias(a, b, ruta=""):
    """Rutas en las que dos estructuras normalizadas difieren (lista vacía si son iguales)."""
    if type(a) is not type(b):
        return [f"{ruta or '/'}: {type(a).__name__} frente a {type(b).__name__}"]
    if isinstance(a, dict):
        out = []
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                out.append(f"{ruta}/{k}: solo en {'la segunda' if k not in a else 'la primera'}")
            else:
                out += diferencias(a[k], b[k], f"{ruta}/{k}")
        return out
    if isinstance(a, list):
        if len(a) != len(b):
            return [f"{ruta}: {len(a)} frente a {len(b)} elementos"]
        return [d for i, (x, y) in enumerate(zip(a, b)) for d in diferencias(x, y, f"{ruta}[{i}]")]
    return [] if a == b else [f"{ruta}: {a!r} frente a {b!r}"]


def parse_metricas(texto):
    """{(método, ruta): cuenta} de `request_duration_seconds_count`, sumando códigos de estado."""
    out = {}
    for linea in texto.splitlines():
        if not linea.startswith("request_duration_seconds_count{"):
            continue
        etiquetas, valor = linea[len("request_duration_seconds_count{"):].rsplit("}", 1)
        pares = dict(re.findall(r'(\w+)="([^"]*)"', etiquetas))
        clave = (pares.get("method", ""), pares.get("route", ""))
        out[clave] = out.get(clave, 0) + float(valor)
    return out


RUTAS_AJENAS = ("health", "metrics", "admin")


def delta_peticiones(antes, despues):
    """Peticiones por ruta entre dos lecturas, sin salud, métricas ni control."""
    out = {}
    for clave in set(antes) | set(despues):
        if any(r in clave[1] for r in RUTAS_AJENAS):
            continue
        d = despues.get(clave, 0) - antes.get(clave, 0)
        if d:
            out[f"{clave[0]} {clave[1]}"] = int(d)
    return out


def delta_consultas(antes, despues):
    return {k: despues[k] - antes[k] for k in despues}


def combinaciones():
    """Las 64 combinaciones (orders, user) de las cinco banderas, la de referencia primero."""
    out = []
    for agr, proy_o, ld, proy_u, kib in itertools.product((False, True), (False, True), (True, False), (False, True), DOSIS):
        out.append(({"agregacion": agr, "proyeccion": proy_o},
                    {"lectura_descartada": ld, "proyeccion": proy_u, "relleno_kib": kib}))
    return out


def brazo(orders=None, user=None):
    """Brazo en el formato del plan del arnés (banderas de orders y de user)."""
    banderas = []
    if orders is not None:
        banderas.append({"servicio": "orders", "puerto": PUERTO["orders"], "ruta": "/admin/brazo",
                         "estado": "/admin/estado", "cuerpo": dict(orders)})
    if user is not None:
        banderas.append({"servicio": "user", "puerto": PUERTO["user"], "ruta": "/admin/brazo",
                         "estado": "/admin/estado", "cuerpo": dict(user)})
    return {"banderas": banderas}


# Clúster ------------------------------------------------------------------------------------

def _run(cmd, entrada=None, timeout=120):
    r = subprocess.run(cmd, input=entrada, capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0:
        raise RuntimeError(f"{' '.join(cmd[:6])}…: {r.stderr.strip()[-400:]}")
    return r.stdout


class Copia:
    """Pods de una copia y acceso HTTP desde el nodo de cada pod (como `campana._curl`)."""

    def __init__(self, ns):
        self.ns = ns
        self.refrescar()

    def refrescar(self):
        datos = json.loads(_run(["kubectl", "-n", self.ns, "get", "pods", "-o", "json"]))
        self.paths = {self.ns: {}}
        self.pod = {}
        for p in datos["items"]:
            if p["status"].get("phase") != "Running" or p["metadata"].get("deletionTimestamp"):
                continue
            servicio = p["metadata"]["labels"].get("name")
            info = {"service": servicio, "node": p["spec"]["nodeName"], "ip": p["status"]["podIP"], "pod": p["metadata"]["name"]}
            self.paths[self.ns][p["metadata"]["name"]] = info
            self.pod.setdefault(servicio, info)
        self.imagenes = {s: _run(["kubectl", "-n", self.ns, "get", f"deploy/{s}", "-o",
                                  "jsonpath={.spec.template.spec.containers[0].image}"]).strip() for s in ("orders", "user")}

    def curl(self, servicio, ruta, metodo="GET", cuerpo=None, cabeceras=(), con_tamano=False):
        info = self.pod[servicio]
        cmd = ["docker", "exec", info["node"], "curl", "-s", "-m", "20", "-X", metodo]
        for c in cabeceras:
            cmd += ["-H", c]
        if cuerpo is not None:
            cmd += ["-H", "Content-Type: application/json", "-d", json.dumps(cuerpo)]
        if con_tamano:
            cmd += ["-o", "/dev/null", "-w", "%{http_code} %{size_download}"]
        else:
            cmd += ["-w", "\n%{http_code}"]
        cmd.append(f"http://{info['ip']}:{PUERTO.get(servicio, 80)}{ruta}")
        salida = _run(cmd, timeout=60)
        if con_tamano:
            codigo, tamano = salida.split()
            return int(codigo), int(tamano)
        cuerpo_txt, _, codigo = salida.rpartition("\n")
        return int(codigo), cuerpo_txt

    def fijar(self, orders=None, user=None):
        r = campana.fijar_banderas(self, brazo(orders, user), self.ns)
        if not r["ok"]:
            raise RuntimeError(f"banderas no fijadas: {json.dumps(r)[:600]}")
        return r

    def estado(self, servicio):
        codigo, texto = self.curl(servicio, "/admin/estado")
        return json.loads(texto) if codigo == 200 else None

    def metricas_user(self):
        codigo, texto = self.curl("user", "/metrics")
        return parse_metricas(texto)

    def consultas_user_db(self):
        js = ('var t=db.adminCommand({top:1}).totals; var o={};'
              '["customers","addresses","cards"].forEach(function(c){o[c]=t["users."+c].queries.count});'
              'print(JSON.stringify(o))')
        return json.loads(_run(["kubectl", "-n", self.ns, "exec", "deploy/user-db", "--", "mongo", "--quiet", "--eval", js]).strip().splitlines()[-1])

    def tx_user(self):
        return int(_run(["kubectl", "-n", self.ns, "exec", f"pod/{self.pod['user']['pod']}", "--", "cat",
                         "/sys/class/net/eth0/statistics/tx_bytes"]).strip())

    def pedido_guardado(self, pedido_id):
        js = f'print(JSON.stringify(db.customerOrder.findOne({{_id: ObjectId("{pedido_id}")}})))'
        texto = _run(["kubectl", "-n", self.ns, "exec", "deploy/orders-db", "--", "mongo", "--quiet", "data", "--eval", js]).strip().splitlines()[-1]
        return json.loads(texto)

    def frente(self):
        ip = _run(["docker", "inspect", "-f", "{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}", campana.NODO_FRONTAL]).strip()
        return ip, NODEPORT[self.ns]

    def cliente(self):
        """Identificadores de carga-01: cliente, primera dirección y primera tarjeta."""
        auth = b64encode(f"{CUENTA['username']}:{CUENTA['password']}".encode()).decode()
        codigo, texto = self.curl("user", "/login", cabeceras=[f"Authorization: Basic {auth}"])
        if codigo != 200:
            raise RuntimeError(f"login {codigo}: {texto[:200]}")
        cid = json.loads(texto)["user"]["id"]
        _, dirs = self.curl("user", f"/customers/{cid}/addresses")
        _, tarjetas = self.curl("user", f"/customers/{cid}/cards")
        return {"customer": cid, "address": json.loads(dirs)["_embedded"]["address"][0]["id"],
                "card": json.loads(tarjetas)["_embedded"]["card"][0]["id"]}


# Viaje y pedidos ------------------------------------------------------------------------------

LECTURAS_FRONT = (("GET", "/customers/x"), ("GET", "/address"), ("GET", "/card"))


def viaje(host, puerto, item, lecturas_extra=False):
    """El viaje inscrito (generador_abierto.pasos_viaje) con los cuerpos completos normalizados."""
    from entorno.generador_abierto import pasos_viaje

    auth = "Basic " + b64encode(f"{CUENTA['username']}:{CUENTA['password']}".encode()).decode()
    tarro, pasos, pedido_id = {}, [], None
    conn = http.client.HTTPConnection(host, puerto, timeout=30)
    lista = list(pasos_viaje(item)) + ([(m, r, None) for m, r in LECTURAS_FRONT] if lecturas_extra else [])
    try:
        for metodo, ruta, cuerpo in lista:
            cab = {"Authorization": auth}
            if tarro:
                cab["Cookie"] = "; ".join(f"{k}={v}" for k, v in tarro.items())
            datos = None
            if cuerpo is not None:
                datos, cab["Content-Type"] = json.dumps(cuerpo).encode(), "application/json"
            conn.request(metodo, ruta, body=datos, headers=cab)
            resp = conn.getresponse()
            crudo = resp.read()
            for nombre, valor in resp.getheaders():
                if nombre.lower() == "set-cookie":
                    par = valor.split(";", 1)[0]
                    if "=" in par:
                        k, v = par.split("=", 1)
                        tarro[k] = v
            if resp.will_close:
                conn.close()
                conn = http.client.HTTPConnection(host, puerto, timeout=30)
            if metodo == "POST" and ruta == "/orders" and resp.status == 201:
                pedido_id = json.loads(crudo).get("id")
            pasos.append({"paso": f"{metodo} {ruta}", "estado": resp.status, "bytes": len(crudo), "cuerpo": cuerpo_normalizado(crudo)})
    finally:
        conn.close()
    return pasos, pedido_id


def articulo(copia):
    host, puerto = copia.frente()
    conn = http.client.HTTPConnection(host, puerto, timeout=30)
    try:
        conn.request("GET", "/catalogue")
        filas = json.loads(conn.getresponse().read())
    finally:
        conn.close()
    from entorno.generador_abierto import articulo as elegir
    return next(f for f in filas if f["id"] == elegir(filas))


def pedido_directo(copia, cli):
    cuerpo = {"customer": f"http://user/customers/{cli['customer']}", "address": f"http://user/addresses/{cli['address']}",
              "card": f"http://user/cards/{cli['card']}", "items": f"http://carts/carts/{cli['customer']}/items"}
    codigo, texto = copia.curl("orders", "/orders", "POST", cuerpo)
    if codigo != 201:
        raise RuntimeError(f"pedido directo {codigo}: {texto[:300]}")
    return json.loads(texto)["id"]


def llenar_carrito(copia, cli, item):
    copia.curl("carts", f"/carts/{cli['customer']}/items", "POST",
               {"itemId": item["id"], "unitPrice": item["price"], "quantity": 1})


def bytes_respuestas(copia, cli, proyectar, agregado=False):
    """Bytes de cuerpo de las respuestas de user a las peticiones que hace orders, repetidas.

    La lectura agregada lleva `&campos=` con los campos del cliente cuando orders proyecta (S6), como
    la pide orders-x con sus dos banderas encendidas.
    """
    hal = ["Accept: application/hal+json"]
    if agregado:
        ruta = f"/customers/{cli['customer']}/checkout?addressId={cli['address']}&cardId={cli['card']}"
        if proyectar:
            ruta += f"&campos={CAMPOS['customers']}"
        _, n = copia.curl("user", ruta, cabeceras=["Accept: application/json"], con_tamano=True)
        return {"checkout": n, "total": n}
    out = {}
    for recurso, ident in (("customers", cli["customer"]), ("addresses", cli["address"]), ("cards", cli["card"])):
        ruta = f"/{recurso}/{ident}" + (f"?campos={CAMPOS[recurso]}" if proyectar else "")
        codigo, n = copia.curl("user", ruta, cabeceras=hal, con_tamano=True)
        if codigo != 200:
            raise RuntimeError(f"{ruta}: {codigo}")
        out[recurso] = n
    out["total"] = sum(out.values())
    return out


def medir_pedidos(copia, cli, n, reposo_s=10.0):
    """n pedidos directos: peticiones a user por ruta, consultas a user-db y bytes tx por pedido."""
    t0 = time.time()
    tx0 = copia.tx_user()
    time.sleep(reposo_s)
    tx1 = copia.tx_user()
    tasa_reposo = (tx1 - tx0) / (time.time() - t0)
    m0, q0, tx2, t2 = copia.metricas_user(), copia.consultas_user_db(), copia.tx_user(), time.time()
    for _ in range(n):
        pedido_directo(copia, cli)
    tx3, t3 = copia.tx_user(), time.time()
    m1, q1 = copia.metricas_user(), copia.consultas_user_db()
    peticiones = delta_peticiones(m0, m1)
    consultas = delta_consultas(q0, q1)
    return {"pedidos": n,
            "peticiones_por_pedido": {k: v / n for k, v in peticiones.items()},
            "peticiones_user_por_pedido": sum(peticiones.values()) / n,
            "consultas_por_pedido": {k: v / n for k, v in consultas.items()},
            "tx_bytes_por_pedido": round(((tx3 - tx2) - tasa_reposo * (t3 - t2)) / n, 1),
            "tx_reposo_bytes_s": round(tasa_reposo, 1)}


def medir_viajes(copia, item, n=3):
    host, puerto = copia.frente()
    m0, q0 = copia.metricas_user(), copia.consultas_user_db()
    ultimo = None
    for _ in range(n):
        ultimo = viaje(host, puerto, item["id"])
    m1, q1 = copia.metricas_user(), copia.consultas_user_db()
    peticiones = delta_peticiones(m0, m1)
    pasos, pedido_id = ultimo
    return {"viajes": n,
            "peticiones_por_viaje": {k: v / n for k, v in peticiones.items()},
            "peticiones_user_por_viaje": sum(peticiones.values()) / n,
            "consultas_por_viaje": {k: v / n for k, v in delta_consultas(q0, q1).items()},
            "estados": [p["estado"] for p in pasos], "pedido": pedido_id}


def instantanea(copia, item, cli, n_pedidos):
    """Comportamiento observable con el estado actual: viaje, pedido, llamadas, consultas, bytes."""
    host, puerto = copia.frente()
    pasos, pedido_id = viaje(host, puerto, item["id"], lecturas_extra=True)
    guardado = normalizar(copia.pedido_guardado(pedido_id))
    llenar_carrito(copia, cli, item)
    directo = normalizar(copia.pedido_guardado(pedido_directo(copia, cli)))
    return {"imagenes": copia.imagenes, "viaje": pasos, "pedido_guardado": guardado, "pedido_directo_guardado": directo,
            "estructura_viaje": medir_viajes(copia, item), "estructura_pedido": medir_pedidos(copia, cli, n_pedidos),
            "bytes_respuestas": bytes_respuestas(copia, cli, proyectar=False)}


class _Registro:
    def __init__(self):
        self.filas = {}

    def done(self, sid):
        return False

    def record(self, sid, fila):
        self.filas[sid] = fila


def multidireccion(ns):
    """`campana3.equivalence` en la copia: cliente con tres direcciones y tres tarjetas y un pedido
    que nombra la segunda dirección y la tercera tarjeta; el guardado debe llevar esas dos."""
    from entorno import campana2 as c2
    from entorno import campana3 as c3

    previo = c2.COPIES
    c2.COPIES = {"X": ns}
    try:
        registro = _Registro()
        c3.equivalence(registro, "multi", "X")
    finally:
        c2.COPIES = previo
    fila = registro.filas["multi"]
    return {k: fila[k] for k in ("ok", "checks", "chosen", "stored")}


# Órdenes ------------------------------------------------------------------------------------

def orden_referencia(args):
    copia = Copia(args.ns)
    item, cli = articulo(copia), copia.cliente()
    return {"ns": args.ns, "cliente": cli, "item": item["id"], **instantanea(copia, item, cli, args.pedidos)}


def orden_estructura(args):
    copia = Copia(args.ns)
    item, cli = articulo(copia), copia.cliente()
    llenar_carrito(copia, cli, item)
    out = {"ns": args.ns, "imagenes": copia.imagenes, "por_defecto": None, "factorial": [], "dosis": []}
    try:
        copia.fijar(POR_DEFECTO_ORDERS, POR_DEFECTO_USER)
        out["por_defecto"] = instantanea(copia, item, cli, args.pedidos)
        for agr, ld in itertools.product((False, True), (True, False)):
            copia.fijar({"agregacion": agr, "proyeccion": False}, {"lectura_descartada": ld, "proyeccion": False, "relleno_kib": 0})
            llenar_carrito(copia, cli, item)
            fila = {"agregacion": agr, "lectura_descartada": ld, "viaje": medir_viajes(copia, item),
                    "pedido": medir_pedidos(copia, cli, args.pedidos),
                    "prediccion_viaje": PREDICCION_VIAJE[(agr, ld)], "prediccion_pedido": PREDICCION_PEDIDO[(agr, ld)]}
            llenar_carrito(copia, cli, item)
            fila["bytes_respuestas"] = bytes_respuestas(copia, cli, False, agregado=agr)
            out["factorial"].append(fila)
            print(f"factorial agr={agr} ld={ld}: {fila['viaje']['peticiones_user_por_viaje']} pet/viaje, "
                  f"{fila['pedido']['peticiones_user_por_pedido']} pet/pedido, consultas/viaje {fila['viaje']['consultas_por_viaje']}", flush=True)
        for proy, kib in itertools.product((False, True), DOSIS):
            copia.fijar({"agregacion": False, "proyeccion": proy}, {"lectura_descartada": True, "proyeccion": proy, "relleno_kib": kib})
            fila = {"proyeccion": proy, "relleno_kib": kib, "bytes_respuestas": bytes_respuestas(copia, cli, proy),
                    "pedido": medir_pedidos(copia, cli, args.pedidos)}
            out["dosis"].append(fila)
            print(f"dosis proy={proy} kib={kib}: cuerpo {fila['bytes_respuestas']['total']} B, "
                  f"tx {fila['pedido']['tx_bytes_por_pedido']} B/pedido", flush=True)
        for kib in (0, 16):
            copia.fijar({"agregacion": True, "proyeccion": False}, {"lectura_descartada": True, "proyeccion": False, "relleno_kib": kib})
            out.setdefault("agregado_bytes", []).append({"relleno_kib": kib, "bytes_respuestas": bytes_respuestas(copia, cli, False, agregado=True)})
        # El front-end no recibe relleno ni proyección: sus lecturas de user con todo encendido.
        copia.fijar({"agregacion": False, "proyeccion": True}, {"lectura_descartada": False, "proyeccion": True, "relleno_kib": 64})
        host, puerto = copia.frente()
        pasos, _ = viaje(host, puerto, item["id"], lecturas_extra=True)
        out["front_con_todo"] = [p for p in pasos if p["paso"] in {f"{m} {r}" for m, r in LECTURAS_FRONT}]
    finally:
        copia.fijar(POR_DEFECTO_ORDERS, POR_DEFECTO_USER)
    return out


def orden_equivalencia(args):
    ref = json.loads(Path(args.referencia).read_text())
    copia = Copia(args.ns)
    item = articulo(copia)
    host, puerto = copia.frente()
    filas, fallos = [], 0
    try:
        for orders, user in combinaciones():
            copia.fijar(orders, user)
            pasos, pedido_id = viaje(host, puerto, item["id"], lecturas_extra=True)
            guardado = normalizar(copia.pedido_guardado(pedido_id)) if pedido_id else None
            dif = comparar(ref["viaje"], pasos) + comparar(ref["pedido_guardado"], guardado)
            fallos += bool(dif)
            filas.append({"orders": orders, "user": user, "pedido": pedido_id, "diferencias": dif})
            print(f"{orders} {user}: {'igual' if not dif else dif[:3]}", flush=True)
        multi = []
        for agr, proy in itertools.product((False, True), (False, True)):
            copia.fijar({"agregacion": agr, "proyeccion": proy}, {"lectura_descartada": True, "proyeccion": proy, "relleno_kib": 16})
            multi.append({"agregacion": agr, "proyeccion": proy, **multidireccion(args.ns)})
            fallos += not multi[-1]["ok"]
            print(f"multidirección agr={agr} proy={proy}: {multi[-1]['ok']}", flush=True)
    finally:
        copia.fijar(POR_DEFECTO_ORDERS, POR_DEFECTO_USER)
    return {"ns": args.ns, "imagenes": copia.imagenes, "combinaciones": len(filas), "con_diferencias": fallos, "filas": filas,
            "multidireccion": multi}


def orden_conmutacion(args):
    copia = Copia(args.ns)
    item, cli = articulo(copia), copia.cliente()
    llenar_carrito(copia, cli, item)
    pasos = []

    def una_peticion():
        m0 = copia.metricas_user()
        pedido_directo(copia, cli)
        return delta_peticiones(m0, copia.metricas_user())

    def una_lectura_cliente():
        q0 = copia.consultas_user_db()
        copia.curl("user", f"/customers/{cli['customer']}")
        return delta_consultas(q0, copia.consultas_user_db())

    def tamano_cliente():
        return copia.curl("user", f"/customers/{cli['customer']}", cabeceras=["Accept: application/hal+json"], con_tamano=True)[1]

    try:
        copia.fijar(POR_DEFECTO_ORDERS, POR_DEFECTO_USER)
        for agr in (True, False, True, False):
            r = copia.fijar({"agregacion": agr})
            pasos.append({"bandera": "agregacion", "valor": agr, "estado": copia.estado("orders"),
                          "peticiones_siguiente_pedido": una_peticion(), "fijar_ok": r["ok"]})
        for proy in (True, False):
            copia.fijar({"proyeccion": proy}, {"proyeccion": proy})
            pasos.append({"bandera": "proyeccion", "valor": proy, "estado_orders": copia.estado("orders"),
                          "estado_user": copia.estado("user"), "bytes_siguiente": bytes_respuestas(copia, cli, proy)})
        for ld in (False, True, False, True):
            copia.fijar(user={"lectura_descartada": ld})
            pasos.append({"bandera": "lectura_descartada", "valor": ld, "estado": copia.estado("user"),
                          "consultas_siguiente_lectura": una_lectura_cliente()})
        for kib in (64, 0, 4, 16, 0):
            copia.fijar(user={"relleno_kib": kib})
            pasos.append({"bandera": "relleno_kib", "valor": kib, "estado": copia.estado("user"), "bytes_siguiente": tamano_cliente()})
        rechazos = []
        for servicio, cuerpo in (("user", {"relleno_kib": 8}), ("user", {"otra": True}), ("orders", {"agregacion": "si"}),
                                 ("orders", {"lectura_descartada": False})):
            antes = copia.estado(servicio)
            codigo, texto = copia.curl(servicio, "/admin/brazo", "POST", cuerpo)
            rechazos.append({"servicio": servicio, "cuerpo": cuerpo, "codigo": codigo, "sin_cambio": copia.estado(servicio) == antes})
        pasos.append({"rechazos": rechazos})
    finally:
        copia.fijar(POR_DEFECTO_ORDERS, POR_DEFECTO_USER)
    return {"ns": args.ns, "imagenes": copia.imagenes, "pasos": pasos}


def comparar_manipulacion(esperado, medido):
    """Desviaciones de lo medido frente a lo declarado en el brazo (`manipulacion` del plan)."""
    fallos = []
    for clave in ("peticiones_user_por_pedido", "bytes_respuestas_orders"):
        if clave in esperado and medido.get(clave) != esperado[clave]:
            fallos.append(f"{clave}: {medido.get(clave)} (esperado {esperado[clave]})")
    for coleccion, n in (esperado.get("consultas_por_pedido") or {}).items():
        if (medido.get("consultas_por_pedido") or {}).get(coleccion) != n:
            fallos.append(f"consultas {coleccion}: {(medido.get('consultas_por_pedido') or {}).get(coleccion)} (esperado {n})")
    return fallos


def banderas_de(brazo_plan, servicio):
    for b in brazo_plan.get("banderas") or []:
        if b["servicio"] == servicio:
            return b["cuerpo"]
    return {}


def orden_comprobar(args):
    """Comprobación de manipulación y de equivalencia funcional de los brazos de un plan.

    Para cada brazo: fija sus banderas con el arnés, hace un viaje completo y compara sus
    respuestas y su pedido guardado con los del primer brazo (salvo identificadores y fechas), y
    mide con pedidos directos las peticiones a user, las consultas a user-db y los bytes de las
    respuestas que recibe orders, contra lo declarado en `manipulacion`. Sale con 1 si algo falla.
    """
    plan = json.loads(Path(args.plan).read_text())
    copia = Copia(args.ns)
    item, cli = articulo(copia), copia.cliente()
    host, puerto = copia.frente()
    filas, base, fallos_total = [], None, 0
    try:
        for nombre, info in plan["brazos"].items():
            r = campana.fijar_banderas(copia, info, args.ns)
            pasos, pedido_id = viaje(host, puerto, item["id"], lecturas_extra=True)
            guardado = normalizar(copia.pedido_guardado(pedido_id)) if pedido_id else None
            llenar_carrito(copia, cli, item)
            medido = medir_pedidos(copia, cli, args.pedidos, reposo_s=5.0)
            o = banderas_de(info, "orders")
            medido["bytes_respuestas"] = bytes_respuestas(copia, cli, bool(o.get("proyeccion")), agregado=bool(o.get("agregacion")))
            medido["bytes_respuestas_orders"] = medido["bytes_respuestas"]["total"]
            fallos = [] if r["ok"] else [f"banderas no fijadas: {r}"]
            if base is None:
                base = (pasos, guardado)
            else:
                fallos += [f"equivalencia: {d}" for d in comparar(base[0], pasos) + comparar(base[1], guardado)]
            if any(p["estado"] >= 400 for p in pasos):
                fallos.append(f"viaje con error: {[p['estado'] for p in pasos]}")
            fallos += comparar_manipulacion(info.get("manipulacion") or {}, medido)
            medido["multidireccion"] = multidireccion(args.ns)
            if not medido["multidireccion"]["ok"]:
                fallos.append(f"multidirección: {medido['multidireccion']}")
            fallos_total += len(fallos)
            filas.append({"brazo": nombre, "estado": r.get("respuestas"), "medido": medido, "fallos": fallos})
            print(f"{nombre}: {medido['peticiones_user_por_pedido']} pet/pedido, consultas {medido['consultas_por_pedido']}, "
                  f"cuerpo {medido['bytes_respuestas_orders']} B, tx {medido['tx_bytes_por_pedido']} B/pedido, fallos {fallos}", flush=True)
    finally:
        copia.fijar(POR_DEFECTO_ORDERS, POR_DEFECTO_USER)
    salida = {"ns": args.ns, "plan": args.plan, "imagenes": copia.imagenes, "brazos": filas, "ok": fallos_total == 0}
    salida["_codigo"] = 0 if salida["ok"] else 1
    return salida


def mediana_superior(valores):
    """med⁺ de la especificación (01 §1.4): el elemento de rango ⌈n/2⌉ de los valores ordenados."""
    orden = sorted(valores)
    return orden[(len(orden) + 1) // 2 - 1]


def orden_muestra(args):
    """Muestra de cuerpos de la proyección declarada de R4 (S3): `S_min` = 30 por punto de acceso.

    Para las cuentas carga-01..carga-NN, los cuerpos completos de user a las tres lecturas de
    orders (relleno 0, Accept application/hal+json) y el tamaño de su proyección nativa (proyeccion
    encendida en user, con los campos que declara orders). u_frac = med⁺{1 − b_proy/b}.
    """
    from entorno.cuentas import cuentas

    copia = Copia(args.ns)
    salida = Path(args.salida)
    filas = []
    try:
        copia.fijar(POR_DEFECTO_ORDERS, dict(POR_DEFECTO_USER, proyeccion=True))
        for cuenta in cuentas(args.cuentas):
            auth = b64encode(f"{cuenta['username']}:{cuenta['password']}".encode()).decode()
            codigo, texto = copia.curl("user", "/login", cabeceras=[f"Authorization: Basic {auth}"])
            if codigo != 200:
                raise RuntimeError(f"login {cuenta['username']}: {codigo}")
            cid = json.loads(texto)["user"]["id"]
            ids = {"customers": cid,
                   "addresses": json.loads(copia.curl("user", f"/customers/{cid}/addresses")[1])["_embedded"]["address"][0]["id"],
                   "cards": json.loads(copia.curl("user", f"/customers/{cid}/cards")[1])["_embedded"]["card"][0]["id"]}
            for recurso, ident in ids.items():
                _, cuerpo = copia.curl("user", f"/{recurso}/{ident}", cabeceras=["Accept: application/hal+json"])
                _, proyectado = copia.curl("user", f"/{recurso}/{ident}?campos={CAMPOS[recurso]}", cabeceras=["Accept: application/hal+json"])
                # curl conserva el salto de línea final del codificador de user.
                filas.append({"punto_de_acceso": f"GET /{recurso}/{{id}}", "cuenta": cuenta["username"],
                              "cuerpo": cuerpo, "bytes": len(cuerpo.encode()), "bytes_proyectado": len(proyectado.encode())})
    finally:
        copia.fijar(POR_DEFECTO_ORDERS, POR_DEFECTO_USER)
    texto = "".join(json.dumps(f, ensure_ascii=False, sort_keys=True) + "\n" for f in filas)
    muestra = salida.with_name(salida.stem + "-muestra.jsonl")
    muestra.write_text(texto)
    import hashlib
    resumen = []
    for recurso in CAMPOS:
        de = [f for f in filas if f["punto_de_acceso"] == f"GET /{recurso}/{{id}}"]
        resumen.append({"consumidor": "orders", "proveedor": "user", "punto_de_acceso": f"GET /{recurso}/{{id}}",
                        "direccion": "respuesta", "campos": CAMPOS[recurso].split(","),
                        "identidad": "_links.self.href (el lector HAL de orders toma de él el id)",
                        "muestra": muestra.name, "sha256": hashlib.sha256(texto.encode()).hexdigest(), "cuerpos": len(de),
                        "beta_mediana_bytes": mediana_superior([f["bytes"] for f in de]),
                        "u_frac": round(mediana_superior([1 - f["bytes_proyectado"] / f["bytes"] for f in de]), 4)})
    return {"ns": args.ns, "imagenes": copia.imagenes, "proyecciones": resumen,
            "metodo": "cuerpos de user con las banderas por defecto (relleno 0); b_proy medido con la proyección nativa de tesis-user-x"}


def preparar_sesiones(ns, ejecutar=None):
    """Permite escribir en el Redis de sesiones del front-end (`session-db`), como hace el arnés al empezar.

    `session-db` no tiene dónde guardar sus instantáneas (sistema de archivos de solo lectura) y, con la opción
    por omisión `stop-writes-on-bgsave-error`, tras el primer guardado fallido rechaza las escrituras (MISCONF).
    Entonces cada respuesta del front-end que guarda la sesión termina con «Can't set headers after they are
    sent» y el front-end cierra la conexión: la petición siguiente por la misma conexión persistente no recibe
    respuesta. El arnés lo evita con `campana2.redis_writes` (perfil `preparar_copia` de Sock Shop) al empezar y
    tras cada despliegue; este guion corre fuera del arnés, sobre una copia que puede estar recién recreada.
    """
    orden = ["kubectl", "-n", ns, "exec", "deploy/session-db", "--", "redis-cli", "config", "set", "stop-writes-on-bgsave-error", "no"]
    salida = (ejecutar or (lambda cmd: subprocess.run(cmd, capture_output=True, text=True, check=True, timeout=60).stdout))(orden)
    if "OK" not in salida:
        raise RuntimeError(f"session-db no aceptó la configuración: {salida.strip()[:200]}")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("orden", choices=("referencia", "estructura", "equivalencia", "conmutacion", "comprobar", "muestra"))
    p.add_argument("--ns", default=NS)
    p.add_argument("--salida", required=True)
    p.add_argument("--referencia")
    p.add_argument("--plan")
    p.add_argument("--pedidos", type=int, default=20)
    p.add_argument("--cuentas", type=int, default=30)
    args = p.parse_args(argv)
    preparar_sesiones(args.ns)
    accion = {"referencia": orden_referencia, "estructura": orden_estructura, "equivalencia": orden_equivalencia,
              "conmutacion": orden_conmutacion, "comprobar": orden_comprobar, "muestra": orden_muestra}[args.orden]
    resultado = accion(args)
    codigo = resultado.pop("_codigo", 0)
    resultado["utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    Path(args.salida).parent.mkdir(parents=True, exist_ok=True)
    Path(args.salida).write_text(json.dumps(resultado, indent=1, ensure_ascii=False) + "\n")
    return codigo


if __name__ == "__main__":
    sys.exit(main())
