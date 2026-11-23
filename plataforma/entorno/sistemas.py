"""Perfiles de sistema del arnés de campañas (`campana.py`): lo que depende del sistema medido.

El plan declara `"sistema"` (por omisión `sock-shop`, el de todos los planes anteriores a esta clave)
y, si hace falta, `"perfil"` con ajustes que se superponen al perfil inscrito clave a clave. El
arnés no conoce ningún servicio por su nombre: lo que hace distinto en cada sistema sale de aquí.

Claves de un perfil:

- `generador`: ruta (relativa a la raíz del repositorio) del generador de carga abierta por omisión.
  Todos tienen la interfaz de `generador_abierto.py` (`--base --tasa --duracion --semilla --inicio
  --registro --resumen --ventana --cpus --cuentas --retraso-max --claves`); el plan puede nombrar
  otro con `"generador"` (una ruta, o `{"ruta": …, "opciones": {"proceso": "poisson"}}`; cada
  opción se pasa como `--opcion valor`).
- `etiquetas_servicio`: etiquetas del pod que nombran su servicio, en orden (`name` en Sock Shop,
  `app` en Online Boutique).
- `reposo_previo`: lectura del reposo de un servicio justo antes de abrir cada ventana
  (`{"servicio", "umbral_nucleos", "segundos", "campo"}`); `None` si el sistema no tiene un
  intermediario que deba estar quieto.
- `pedidos`: cómo se cuentan los pedidos admitidos sin el generador, antes de lanzar la carga y
  después del drenaje, en cada copia; la ventana es inválida si la diferencia de la copia activa
  no es la cuenta de admitidos del generador. `{"tipo": "orders_db", "campo": "orders_db"}`
  (documentos de `customerOrder` en `orders-db`, Sock Shop) o `{"tipo": "admin_json", "servicio",
  "puerto", "ruta", "camino", "campo"}` (un contador JSON servido por los pods de un servicio,
  sumado entre ellos; `camino` es la lista de claves hasta el número).
- `colas_drenaje`: colas de RabbitMQ que deben quedar vacías en el drenaje (vacía: el drenaje es
  solo la CPU de la copia por debajo del umbral durante 10 s). El plan las sustituye con
  `ventana.colas_drenaje` si las declara no vacías.
- `preparar_copia`: acciones tras desplegar y al empezar (`redis_escrituras`: `session-db` sigue
  escribiendo aunque falle un volcado; Sock Shop).
- `cuentas`: si el generador necesita cuentas registradas antes de empezar (Sock Shop).
- `esperar_http`: servicios sin sonda de disponibilidad a los que se espera tras desplegar, con su
  ruta (`{"servicios": [...], "ruta": "/health"}`), o `None`.
- `reglas`: reglas de validez de ventana propias del sistema, además de las generales:
  `reposo_previo` (con el nombre del servicio: `rabbitmq_reposo`), `pedidos` (la de `pedidos` con su `campo`) y `estrangulamiento`
  (`nr_throttled` > 0 en algún pod de la copia medida).
- `censo`: módulo que hace el paso `censo` (`frontend_trazas.censo` o `censo_boutique`).
- `declaraciones`: archivo de declaraciones del sistema para la recolección.
"""

import copy

PERFILES = {
    "sock-shop": {
        "generador": "plataforma/entorno/generador_abierto.py",
        "etiquetas_servicio": ["name"],
        "reposo_previo": {"servicio": "rabbitmq", "umbral_nucleos": 0.05, "segundos": 5, "campo": "rabbit_idle_cores"},
        "pedidos": {"tipo": "orders_db", "campo": "orders_db"},
        "colas_drenaje": ["shipping-task"],
        "preparar_copia": ["redis_escrituras"],
        "cuentas": True,
        "esperar_http": {"servicios": ["carts", "orders", "queue-master", "shipping"], "ruta": "/health"},
        "reglas": ["reposo_previo", "pedidos"],
        "censo": "frontend_trazas.censo",
        "declaraciones": "plataforma/entorno/campana/declaraciones/sock-shop.json",
    },
    "online-boutique": {
        "generador": "plataforma/entorno/viaje_boutique.py",
        "etiquetas_servicio": ["app"],
        "reposo_previo": None,
        # checkoutservice llama a SendOrderConfirmation una vez por pedido, después del cobro y del
        # envío y antes de responder; el contador de llamadas cliente (GET /admin/llamadas,
        # plataforma/refactor/boutique/fuentes/comun/tesis_observacion.go) lo cuenta con el trazado
        # apagado y no depende del generador.
        "pedidos": {"tipo": "admin_json", "servicio": "checkoutservice", "puerto": 8081, "ruta": "/admin/llamadas",
                    "camino": ["por_metodo", "/hipstershop.EmailService/SendOrderConfirmation"], "campo": "pedidos_sistema"},
        "colas_drenaje": [],
        "preparar_copia": [],
        "cuentas": False,
        # Todos los servicios declaran sondas de disponibilidad (gRPC o /_healthz): basta rollout status.
        "esperar_http": None,
        "reglas": ["pedidos", "estrangulamiento"],
        "censo": "censo_boutique",
        "declaraciones": "plataforma/entorno/campana/declaraciones/online-boutique.json",
    },
}

POR_OMISION = "sock-shop"
REGLAS = ("reposo_previo", "pedidos", "estrangulamiento")
TIPOS_PEDIDOS = {"orders_db": (), "admin_json": ("servicio", "puerto", "ruta", "camino")}
PREPARACIONES = ("redis_escrituras",)


def nombre(plan):
    return plan.get("sistema") or POR_OMISION


def perfil(plan):
    """El perfil del sistema del plan con los ajustes de `plan["perfil"]` superpuestos clave a clave."""
    base = PERFILES.get(nombre(plan))
    if base is None:
        raise KeyError(f"sistema {nombre(plan)} sin perfil (hay: {', '.join(sorted(PERFILES))})")
    out = copy.deepcopy(base)
    for clave, valor in (plan.get("perfil") or {}).items():
        out[clave] = copy.deepcopy(valor)
    return out


def errores(plan):
    """Errores de forma del sistema, del perfil y del generador del plan."""
    out = []
    if nombre(plan) not in PERFILES:
        return [f"sistema {nombre(plan)} sin perfil"]
    p = perfil(plan)
    desconocidas = set(plan.get("perfil") or {}) - set(PERFILES[POR_OMISION])
    if desconocidas:
        out.append(f"perfil: claves desconocidas {sorted(desconocidas)}")
    for regla in p.get("reglas") or []:
        if regla not in REGLAS:
            out.append(f"perfil: regla {regla} desconocida")
    pedidos = p.get("pedidos")
    if pedidos is not None:
        tipo = pedidos.get("tipo")
        if tipo not in TIPOS_PEDIDOS:
            out.append(f"perfil: pedidos de tipo {tipo} desconocido")
        else:
            out += [f"perfil: pedidos sin {c}" for c in TIPOS_PEDIDOS[tipo] if c not in pedidos]
    elif "pedidos" in (p.get("reglas") or []):
        out.append("perfil: la regla pedidos exige declarar cómo se cuentan")
    if "reposo_previo" in (p.get("reglas") or []) and not p.get("reposo_previo"):
        out.append("perfil: la regla reposo_previo exige reposo_previo")
    for accion in p.get("preparar_copia") or []:
        if accion not in PREPARACIONES:
            out.append(f"perfil: preparación {accion} desconocida")
    gen = plan.get("generador")
    if gen is not None:
        if isinstance(gen, dict):
            if not gen.get("ruta"):
                out.append("generador sin ruta")
            if gen.get("opciones") is not None and not isinstance(gen["opciones"], dict):
                out.append("generador: opciones no es un objeto")
        elif not isinstance(gen, str) or not gen:
            out.append("generador: se espera una ruta o {ruta, opciones}")
    return out


def generador(plan):
    """(ruta, opciones) del generador del plan, o el del perfil."""
    gen = plan.get("generador")
    if gen is None:
        return perfil(plan)["generador"], {}
    if isinstance(gen, str):
        return gen, {}
    return gen["ruta"], dict(gen.get("opciones") or {})


def opciones_cli(opciones):
    """Opciones del generador como argumentos: {"proceso": "poisson"} -> ["--proceso", "poisson"]."""
    out = []
    for clave in sorted(opciones):
        valor = opciones[clave]
        bandera = "--" + clave.replace("_", "-")
        if valor is True:
            out.append(bandera)
        elif valor is False or valor is None:
            continue
        elif isinstance(valor, (list, tuple)):
            out += [bandera, *[str(v) for v in valor]]
        else:
            out += [bandera, str(valor)]
    return out


def servicio_de_etiquetas(etiquetas, claves=("name", "app")):
    """El servicio de un pod: la primera de las etiquetas declaradas que tenga."""
    etiquetas = etiquetas or {}
    for clave in claves:
        if etiquetas.get(clave):
            return etiquetas[clave]
    return None


def valor_en(datos, camino):
    """El número al final de `camino` (lista de claves) en un objeto JSON; KeyError si falta."""
    valor = datos
    for parte in camino:
        if not isinstance(valor, dict) or parte not in valor:
            raise KeyError(f"falta {'/'.join(camino)}")
        valor = valor[parte]
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        raise ValueError(f"{'/'.join(camino)} no es un número: {valor!r}")
    return valor
