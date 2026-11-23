"""Observaciones y registros sintéticos para las pruebas de ``comparar`` (no es una prueba)."""

import json
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

if __package__ and "." in __package__:
    from ..catalogo import cargar_catalogo
    from ..operaciones.apoyo_pruebas import DRENAJE, MESETA, SILENCIO, Llamada, Sintetica  # noqa: F401
else:
    from catalogo import cargar_catalogo
    from operaciones.apoyo_pruebas import DRENAJE, MESETA, SILENCIO, Llamada, Sintetica

from .comparar import _preparar

DESPLAZAMIENTO = 10**9
SIN_POLITICAS = {"sin_politicas_operacionales": True, "origen": "operador"}
R2_ID = "R2|POST /orders|orders->user"


def lado(posterior=False, silencio=True, ventanas=None):
    """Sintetica con las ventanas desplazadas si es la observación posterior (ventanas disjuntas)."""
    d = DESPLAZAMIENTO if posterior else 0
    if ventanas is None:
        ventanas = [
            {"id": "meseta", "tramo": "meseta", "inicio_us": MESETA[0] + d, "fin_us": MESETA[1] + d, "trazado": True},
            {"id": "drenaje", "tramo": "drenaje", "inicio_us": DRENAJE[0] + d, "fin_us": DRENAJE[1] + d, "trazado": True},
        ]
        if silencio:
            ventanas.append({"id": "silencio", "tramo": "silencio", "inicio_us": SILENCIO[0] + d, "fin_us": SILENCIO[1] + d, "trazado": True})
    s = Sintetica(ventanas=ventanas)
    s._reloj = ventanas[0]["inicio_us"] + 1000
    return s


def pedidos(s, n=30, user=3, payment=1, ep_user="GET /customers/{id}", respuesta=None):
    for _ in range(n):
        hijas = [Llamada("user", ep_user, veces=user, respuesta=respuesta)] if user else []
        hijas.append(Llamada("payment", "POST /paymentAuth", veces=payment))
        s.transaccion("POST /orders", [Llamada("orders", "POST /orders", hijas)])


def preparado(s):
    return _preparar(s.leida(), cargar_catalogo(), None, None)


def resultado(regla, u="orders", v="user", operacion=None, ep=None, direccion=None, valor="1", variante=None, estadisticos=None, id_=None):
    """Un resultado del informe de antes con lo que la postcondición lee."""
    return SimpleNamespace(
        id=id_ or f"{regla}|{u}->{v}",
        regla=regla,
        estado="emitida",
        alcance=SimpleNamespace(operacion=operacion, u=u, v=v, punto_de_acceso=ep, direccion=direccion),
        postcondicion=SimpleNamespace(valor=valor),
        calificadores={"variante": variante},
        estadisticos=estadisticos or {},
    )


def _iso(segundos):
    return (datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=segundos)).isoformat().replace("+00:00", "Z")


def registro(ruta, factores=None, bloques=6, niveles=(10,), host_despues=None, orders=10.0):
    """Registro de campaña sintético con bloques ABBA: el brazo B multiplica el CPU de orders por su factor."""
    factores = factores or [0.9] * bloques
    pasos, t = {}, 0
    for nivel in niveles:
        for b in range(1, bloques + 1):
            for i, copia in enumerate("ABBA"):
                factor = factores[b - 1] if copia == "B" else 1.0
                base = orders * (1 + 0.01 * b)
                cpu = {"orders": base * factor, "user": 8.0 * (1 + 0.01 * b), "front-end": 20.0}
                ns = f"ss-{copia.lower()}"
                host = {"no_turbo": [1], "governor": ["powersave"], "epp": ["performance"]}
                if copia == "B" and host_despues:
                    host.update(host_despues)
                fila = {
                    "copy": copia,
                    "namespace": ns,
                    "level": nivel,
                    "block": b,
                    "valid": True,
                    "utc_open": _iso(t),
                    "utc_close": _iso(t + 180),
                    "counters": {
                        "duration_s": 180.0,
                        "cpu": {ns: {**{k: {"cpu_s": v} for k, v in cpu.items()}, "_total": {"cpu_s": sum(cpu.values())}}},
                        "host_cpu_s": 360.0,
                        "rapl_j": {"package": 400.0 + 10 * sum(cpu.values()), "dram": 40.0},
                    },
                    "journeys": {"orders_in_window": 1000, "order_latency_p50_s": 0.03, "order_latency_p95_s": 0.06, "journey_latency_p50_s": 0.3, "throughput_per_s": 5.5},
                    "host": host,
                    "missing_pods": [],
                    "restart_problems": [],
                }
                pasos[f"blq-L{nivel}-b{b}-{i + 1}"] = {"type": "window", "attempts": [fila], "final": fila, "valid": True}
                t += 200
    with open(ruta, "w", encoding="utf-8") as archivo:
        json.dump({"meta": {"params": {"name": "sintetico"}}, "steps": pasos}, archivo)
    return ruta


# ---------------------------------------------------------------- R3 en reposo (E17)

R3_ID = "R3|seguimiento->envios|GET /estado"
SERVICIOS_REPOSO = {"seguimiento": 0.005, "envios": 0.004, "rabbitmq": 0.05, "orders": 0.002, "front-end": 0.001}


def lado_r3(posterior=False, reposo=None):
    """Observación con sondeo de seguimiento a envios (antes) o con aviso de envios a seguimiento (después).

    reposo: {servicio: núcleos} en la ventana de silencio (60 s); None, sin métricas de reposo.
    """
    s = lado(posterior=posterior)
    pedidos(s, user=1)
    d = DESPLAZAMIENTO if posterior else 0
    if posterior:
        s.sondeo("envios", "seguimiento", "POST /aviso", 100_000_000, MESETA[0] + d + 500_000, MESETA[1] + d - 1)
    else:
        s.sondeo("seguimiento", "envios", "GET /estado", 10_000_000, MESETA[0] + 500_000, SILENCIO[1] - 1)
    s.declarar(operacional=dict(SIN_POLITICAS))
    segundos = (SILENCIO[1] - SILENCIO[0]) / 1e6
    for servicio, nucleos in (reposo or {}).items():
        s.metrica("silencio", servicio, int(round(nucleos * segundos * 1e6)))
    return s


def registro_plan(ruta, plan, brazo_antes, brazo_despues, reposo_despues=None, carga_despues=None, bloques=None):
    """Registro sintético con la forma del arnés para un plan con niveles sin carga (como S4).

    Una ventana por brazo, nivel y bloque. En los niveles sin carga, CPU en núcleos de SERVICIOS_REPOSO
    durante 180 s (``idle_level``, sin pedidos); bajo carga, 1000 pedidos con CPU proporcional. El brazo
    «después» multiplica cada servicio por ``reposo_despues[s]`` en reposo y por ``carga_despues[s]`` bajo
    carga (por defecto 1); los demás brazos del plan quedan como en «antes».
    """
    reposo_despues, carga_despues = reposo_despues or {}, carga_despues or {}
    paso_bloques = next(p for p in plan["pasos"] if p["tipo"] == "bloques")
    niveles = {n["nombre"]: n for n in plan["niveles"]}
    pasos, t = {}, 0
    for b in range(1, (bloques or paso_bloques["bloques"]) + 1):
        for nombre in paso_bloques["niveles"]:
            sin_carga = bool(niveles[nombre].get("sin_carga"))
            for posicion, brazo in enumerate(plan["brazos"], start=1):
                ruido = 1 + 0.003 * ((b * 7 + posicion) % 5)
                cpu = {}
                for s, nucleos in SERVICIOS_REPOSO.items():
                    factor = (reposo_despues if sin_carga else carga_despues).get(s, 1.0) if brazo == brazo_despues else 1.0
                    base = nucleos * 180 if sin_carga else nucleos * 180 * 40
                    cpu[s] = base * factor * ruido
                fila = {
                    "copy": brazo,
                    "arm": brazo,
                    "namespace": "ss-x",
                    "level": nombre,
                    "rate": niveles[nombre].get("tasa", 0),
                    "block": b,
                    "position": posicion,
                    "valid": True,
                    "utc_open": _iso(t),
                    "utc_close": _iso(t + 180),
                    "counters": {
                        "duration_s": 180.0,
                        "cpu": {"ss-x": {**{k: {"cpu_s": v} for k, v in cpu.items()}, "_total": {"cpu_s": sum(cpu.values())}}, "_missing": []},
                        "host_cpu_s": 360.0,
                        "rapl_j": {"package": 200.0 * 180 / 30, "core": 150.0},
                    },
                    "journeys": {"orders_in_window": 0 if sin_carga else 1000, "throughput_per_s": None if sin_carga else 5.5},
                    "host": {"no_turbo": [1], "governor": ["powersave"], "epp": ["performance"]},
                    "missing_pods": [],
                    "restart_problems": [],
                }
                if sin_carga:
                    fila["idle_level"] = True
                pasos[f"p-{nombre}-b{b}-{posicion}"] = {"type": "window", "attempts": [fila], "final": fila, "valid": True}
                t += 200
    with open(ruta, "w", encoding="utf-8") as archivo:
        json.dump({"meta": {"params": {"nombre": plan["nombre"]}}, "steps": pasos}, archivo)
    return ruta
