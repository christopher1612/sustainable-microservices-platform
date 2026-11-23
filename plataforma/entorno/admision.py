"""Admission for a dry purchase window, and the bounded Java graph.

Energy is not an input. The front-end log is attached and does not enter n.
A missing Java target means the graph is not complete, so no rule is emitted.
"""

import json
import sys
from pathlib import Path

if __package__ and "." in __package__:
    from ..motor.recomendacion import informar
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from motor.recomendacion import informar

JAVA = {"orders", "carts", "payment", "shipping", "user"}
REQUIRED_TARGETS = {"carts", "payment", "shipping", "user"}


def viaje_admitido(pasos):
    fallos = []
    pedido = next((paso for paso in pasos if paso["paso"] == "POST /orders"), None)
    if pedido is None or not _pedido_creado(pedido):
        fallos.append(pedido or {"paso": "POST /orders", "estado": None, "recorte": "", "latencia_s": None})
    for paso in pasos:
        if paso["paso"] == "POST /cart" and _carrito_roto(paso):
            fallos.append(paso)
    return {"admitido": not fallos, "fallos": fallos}


def censo_completo(aristas, pedidos):
    """Sibling edges must match the admitted orders. A surplus is not a census."""
    if pedidos < 1:
        return False
    by_target = {row["target"]: row["calls"] for row in aristas}
    return all(by_target.get(name) == pedidos for name in ("carts", "payment", "shipping"))


def grafo_java(jaeger_edges, front_edges):
    aristas = [
        {**edge, "origen": "jaeger"}
        for edge in jaeger_edges
        if edge.get("source") in JAVA and edge.get("target") in JAVA and edge.get("calls", 0) > 0
    ]
    targets = {edge["target"] for edge in aristas}
    faltan = sorted(REQUIRED_TARGETS - targets)
    completo = not faltan and any(edge["source"] == "orders" for edge in aristas)
    return {
        "aristas": aristas,
        "n": len(aristas) if completo else None,
        "completo": completo,
        "faltan": faltan,
        "front": list(front_edges),
        "informe": informar({"aristas": aristas, "completo": completo}),
    }


def _pedido_creado(paso):
    if paso.get("estado") != 201:
        return False
    try:
        body = json.loads(paso.get("recorte") or "")
    except json.JSONDecodeError:
        return False
    return isinstance(body, dict) and bool(body.get("id"))


def _carrito_roto(paso):
    if paso.get("estado") is None or paso["estado"] >= 400:
        return True
    return "Cannot find item" in (paso.get("recorte") or "")
