"""Resource balance of one pair (u, v). It is context, never a trigger.

A record is one window of one namespace: a total per service of one
quantity (CPU seconds, CPU milliseconds or the joules of one Kepler zone,
never zones summed) and the count of completed functional units in that
window. Nothing here feeds evaluar: the rules R1-R4 fire on calls, bytes and
silence rates only, so the balance cannot decide which rule fires.

The comparison reads two records, before and after an intervention on the
edge u -> v, and classifies the per-unit change of the consumer u, the
provider v and the pair u + v. A relative change inside the tolerance counts
as no change. The default tolerance is 1 %.
"""

DEFAULT_TOLERANCE = 0.01

NET_OPTIMIZATION = "optimización neta"
SHIFT_TO_PROVIDER = "desplazamiento hacia el proveedor"
SHIFT_TO_CONSUMER = "desplazamiento hacia el consumidor"
NET_WORSENING = "empeoramiento neto"
NO_CHANGE = "sin cambio"
UNDETERMINED = "indeterminado"


def peso_del_par(registro, source, target):
    """Share of u, v and u + v in the namespace total, and per-unit values."""
    services = registro.get("servicios") or {}
    for name, value in services.items():
        _non_negative(value, f"servicio {name}")
    for name in (source, target):
        if name not in services:
            raise ValueError(f"falta el servicio {name} en el registro")
    units = registro.get("unidades")
    if not isinstance(units, (int, float)) or isinstance(units, bool) or units <= 0:
        raise ValueError("unidades debe ser un número mayor que cero")
    total = registro.get("total")
    total = sum(services.values()) if total is None else _non_negative(total, "total")
    consumer = services[source]
    provider = services[target]
    pair = consumer + provider
    if pair > total:
        raise ValueError("el total del namespace es menor que el par")

    def share(value):
        return value / total if total else None

    return {
        "source": source,
        "target": target,
        "namespace": registro.get("namespace"),
        "magnitud": registro.get("magnitud"),
        "unidad_funcional": registro.get("unidad_funcional"),
        "unidades": units,
        "total": total,
        "consumidor": consumer,
        "proveedor": provider,
        "par": pair,
        "peso": {"consumidor": share(consumer), "proveedor": share(provider), "par": share(pair)},
        "por_unidad": {
            "consumidor": consumer / units,
            "proveedor": provider / units,
            "par": pair / units,
            "namespace": total / units,
        },
    }


def comparar(antes, despues, source, target, tolerancia=DEFAULT_TOLERANCE):
    """Per-unit change of u, v and u + v after an intervention on u -> v, with its verdict."""
    if tolerancia < 0:
        raise ValueError("la tolerancia no puede ser negativa")
    for key in ("magnitud", "unidad_funcional"):
        if antes.get(key) != despues.get(key):
            raise ValueError(f"antes y después no comparten {key}")
    before = peso_del_par(antes, source, target)
    after = peso_del_par(despues, source, target)
    change = {
        role: _relative(before["por_unidad"][role], after["por_unidad"][role])
        for role in ("consumidor", "proveedor", "par")
    }
    return {
        "source": source,
        "target": target,
        "magnitud": before["magnitud"],
        "unidad_funcional": before["unidad_funcional"],
        "antes": before,
        "despues": after,
        "cambio_relativo": change,
        "tolerancia": tolerancia,
        "veredicto": _verdict(change, tolerancia),
    }


def _verdict(change, tolerance):
    if any(value is None for value in change.values()):
        return UNDETERMINED
    down = {role: value < -tolerance for role, value in change.items()}
    up = {role: value > tolerance for role, value in change.items()}
    if down["par"]:
        return NET_OPTIMIZATION
    if down["consumidor"] and up["proveedor"]:
        return SHIFT_TO_PROVIDER
    if up["consumidor"] and down["proveedor"]:
        return SHIFT_TO_CONSUMER
    if up["par"]:
        return NET_WORSENING
    return NO_CHANGE


def _relative(before, after):
    return None if before == 0 else after / before - 1


def _non_negative(value, label):
    if not isinstance(value, (int, float)) or isinstance(value, bool) or value < 0:
        raise ValueError(f"{label} debe ser un número no negativo")
    return value
