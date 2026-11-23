"""Adaptadores: de los documentos del caso a las filas que dibujan las vistas, sin recalcular inferencia.

Los informes, las comparaciones y la sensibilidad ya traen lo que se muestra; aquí solo se agrupan y se
ordenan. El registro de campaña es la excepción: sus ventanas se leen con las funciones inscritas de la
plataforma (``comparacion.registro.Registro`` y ``entorno.analisis_campana3.window_metrics``) para obtener las
diferencias por bloque, la validez de cada ventana con su motivo y las medianas descriptivas por brazo. Ningún
estadístico inferencial (pruebas, intervalos, Holm) se calcula aquí: vienen del documento de comparación.
"""

import statistics

from ._importar import modulo


# ---------------------------------------------------------------- informe


def emitidas(informe):
    return [r for r in informe["resultados"] if r["estado"] == "emitida"]


def por_estado(informe):
    conteo = {"emitida": 0, "bloqueada": 0, "abstenida": 0, "no_emitida": 0}
    for r in informe["resultados"]:
        conteo[r["estado"]] = conteo.get(r["estado"], 0) + 1
    return conteo


def arista_de(resultado):
    alcance = resultado["alcance"]
    if alcance.get("u") is None or alcance.get("v") is None:
        return None
    return (alcance["u"], alcance["v"])


def alcance_texto(resultado):
    a = resultado["alcance"]
    partes = []
    if a.get("operacion"):
        partes.append(a["operacion"])
    if a.get("u") is not None:
        partes.append(f"{a['u']} → {a.get('v')}")
    if a.get("punto_de_acceso"):
        partes.append(a["punto_de_acceso"])
    if a.get("direccion"):
        partes.append(a["direccion"])
    return " · ".join(partes) or resultado["id"]


def margen_minimo(resultado):
    """(índice, término) del término con menor margen (el que decide), o None."""
    mejores = None
    for i, termino in enumerate(resultado.get("terminos") or []):
        margen = _racional(termino.get("margen"))
        if margen is None:
            continue
        if mejores is None or margen < mejores[0]:
            mejores = (margen, i, termino)
    return None if mejores is None else (mejores[1], mejores[2])


def terminos_que_fallan(resultado):
    return [(i, t) for i, t in enumerate(resultado.get("terminos") or []) if t.get("verdad") is False]


def requisitos_que_faltan(resultado):
    salida = []
    for i, req in enumerate((resultado.get("estadisticos") or {}).get("requisitos") or []):
        if req.get("cumple") is not True:
            salida.append((i, req))
    return salida


def grupos_alternativas(resultados):
    """Grupos de resultados enlazados por ``calificadores.alternativas`` (R1 y R2 sobre la misma arista)."""
    indice = {r["id"]: i for i, r in enumerate(resultados)}
    padre = list(range(len(resultados)))

    def raiz(i):
        while padre[i] != i:
            padre[i] = padre[padre[i]]
            i = padre[i]
        return i

    for i, r in enumerate(resultados):
        for alt in (r.get("calificadores") or {}).get("alternativas") or []:
            if alt in indice:
                a, b = raiz(i), raiz(indice[alt])
                if a != b:
                    padre[max(a, b)] = min(a, b)
    grupos = {}
    for i in range(len(resultados)):
        grupos.setdefault(raiz(i), []).append(i)
    return [g for _, g in sorted(grupos.items())]


def _racional(texto):
    from .marcado import racional

    return racional(texto)


def k_inscritos(informe):
    parametro = (informe.get("entradas") or {}).get("parametros", {}).get("k") or {}
    valores = parametro.get("valor") or []
    return [_racional(k) for k in valores if _racional(k) is not None]


def p_llamadas(informe):
    """{(u, v): (índice en linea_base.k_n, p)} de la magnitud «llamadas»."""
    salida = {}
    for i, fila in enumerate((informe.get("linea_base") or {}).get("k_n") or []):
        if fila.get("magnitud") == "llamadas":
            salida[(fila["u"], fila["v"])] = (i, fila)
    return salida


def ingenua(informe):
    return {(e["u"], e["v"]) for e in ((informe.get("linea_base") or {}).get("ingenua") or {}).get("elige") or []}


# ---------------------------------------------------------------- registro de campaña


def campana(documento, brazo_antes=None, brazo_despues=None):
    """Lo que la vista de campañas dibuja de un registro del arnés.

    Devuelve ``{brazos, niveles, validez, invalidas, perdidas, bloques, ventanas, completos}``:

    - ``validez[nivel]``: filas por bloque con cada posición (brazo, válida, intentos, motivos);
    - ``invalidas``: cada ventana no válida con los motivos de cada intento;
    - ``perdidas[brazo]``: ventanas inválidas por brazo (último intento);
    - ``bloques[clave][nivel]``: diferencias por bloque de la métrica (``Registro.diferencias``) con su fase;
    - ``ventanas[clave][nivel][brazo]``: valores por ventana usada y su mediana (descriptiva).
    """
    Registro = modulo("comparacion.registro").Registro
    brazos_meta = list((documento.meta.get("brazos") or {}).keys())
    antes = brazo_antes or (brazos_meta[0] if brazos_meta else "A")
    despues = brazo_despues or (brazos_meta[1] if len(brazos_meta) > 1 else "B")
    registro = Registro(documento.ruta_absoluta, antes, despues)
    pasos = registro.datos["steps"]
    filas_bloque, invalidas, perdidas = {}, [], {}
    for paso, step in pasos.items():
        if not isinstance(step, dict) or step.get("type") != "window" or not step.get("attempts"):
            continue
        ultimo = step["attempts"][-1]
        brazo = ultimo.get("copy")
        if not step.get("valid", ultimo.get("valid")):
            perdidas[brazo] = perdidas.get(brazo, 0) + 1
            invalidas.append({
                "paso": paso,
                "brazo": brazo,
                "nivel": ultimo.get("level"),
                "bloque": ultimo.get("block"),
                "posicion": ultimo.get("position"),
                "intentos": [{"valida": bool(a.get("valid")), "motivos": list(a.get("reasons") or [])} for a in step["attempts"]],
            })
        if ultimo.get("block") is None:
            continue
        filas_bloque.setdefault(ultimo["level"], {}).setdefault(ultimo["block"], []).append({
            "paso": paso,
            "posicion": ultimo.get("position"),
            "brazo": brazo,
            "valida": bool(ultimo.get("valid")),
            "intentos": len(step["attempts"]),
            "motivos": list(ultimo.get("reasons") or []),
            "fase": ultimo.get("phase"),
            "orden": ultimo.get("order"),
        })
    validez = {}
    for nivel in sorted(filas_bloque):
        filas = []
        for bloque in sorted(filas_bloque[nivel]):
            posiciones = sorted(filas_bloque[nivel][bloque], key=lambda f: (f["posicion"] is None, f["posicion"]))
            filas.append({
                "bloque": bloque,
                "posiciones": posiciones,
                "completo": bloque in registro.completos.get(nivel, []),
                "fase": next((p["fase"] for p in posiciones if p["fase"]), None),
            })
        validez[nivel] = filas
    fases = {(n, f["bloque"]): f["fase"] for n, filas in validez.items() for f in filas}
    bloques = {}
    for metrica in documento.meta.get("metricas_bloque") or []:
        clave = metrica["clave"]
        try:
            diferencias = registro.diferencias(registro.de_campana(clave))
        except KeyError:
            diferencias = None
        if diferencias is not None:
            for nivel, filas in diferencias.items():
                for fila in filas:
                    fila["fase"] = fases.get((nivel, fila["block"]))
        bloques[clave] = diferencias
    ventanas = {}
    for metrica in documento.meta.get("metricas_ventana") or []:
        clave = metrica["clave"]
        valor = registro.de_campana(clave)
        por_nivel = {}
        try:
            for _, fila in registro.usadas():
                v = valor(fila)
                if v is None:
                    continue
                por_nivel.setdefault(fila["level"], {}).setdefault(fila["copy"], []).append(v)
        except KeyError:
            por_nivel = None
        if por_nivel is not None:
            por_nivel = {
                n: {b: {"n": len(vs), "mediana": statistics.median(vs), "min": min(vs), "max": max(vs)} for b, vs in sorted(brazos.items())}
                for n, brazos in sorted(por_nivel.items())
            }
        ventanas[clave] = por_nivel
    return {
        "antes": antes,
        "despues": despues,
        "niveles": registro.niveles(),
        "completos": {n: list(b) for n, b in registro.completos.items()},
        "validez": validez,
        "invalidas": invalidas,
        "perdidas": perdidas,
        "total_ventanas": sum(len(f["posiciones"]) for filas in validez.values() for f in filas),
        "bloques": bloques,
        "ventanas": ventanas,
    }
