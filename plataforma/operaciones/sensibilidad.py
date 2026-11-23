"""Sensibilidad del conjunto de emisiones a las rejillas inscritas del catálogo (02 §2.9).

Para cada parámetro con rejilla, la observación se diagnostica con cada valor de la rejilla (uno cada vez,
los demás en su valor inscrito) y, si se pide, con el producto de las rejillas de dos parámetros. Para
cada valor se devuelve el conjunto de recomendaciones emitidas y lo que cambia respecto del valor
inscrito: las que aparecen, las que desaparecen y todo candidato que cambia de estado. Junto a ello, la
línea base ``k/n`` con cada ``k`` de su rejilla heredada (1 a 10 en pasos de 1/4, como
``sensibilidadK.json``), calculada sobre las aristas del diagnóstico inscrito.

No sugiere valores: el resultado no lleva ninguna recomendación de umbral ni ningún orden entre valores
(02 §2.9, «ninguna rejilla se usa para elegir un valor»).
"""

from fractions import Fraction
from itertools import combinations

if __package__ and "." in __package__:
    from ..modelo import archivos
    from ..modelo.observacion import evaluabilidad
    from ..modelo.tipos import ErrorDeValidacion, a_json
else:
    from modelo import archivos
    from modelo.observacion import evaluabilidad
    from modelo.tipos import ErrorDeValidacion, a_json

from .diagnostico import diagnosticar

LINEA_BASE = ("k", "q")
SOLO_POSTCONDICIONES = ("delta_post",)


def _rejillas(catalogo):
    """{id: [valores]} de los parámetros escalares con rejilla de lista, en el orden del catálogo."""
    salida = {}
    for p in catalogo.documento.parametros:
        if p.id in LINEA_BASE or isinstance(p.valor, list) or not isinstance(p.sensibilidad, list):
            continue
        salida[p.id] = list(p.sensibilidad)
    return salida


def _estados(informe):
    return {r.id: r.estado for r in informe.resultados or []}


def _diferencia(base, otro):
    emit_b = sorted(i for i, e in base.items() if e == "emitida")
    emit_o = sorted(i for i, e in otro.items() if e == "emitida")
    return {
        "emitidas": emit_o,
        "aparecen": sorted(set(emit_o) - set(emit_b)),
        "desaparecen": sorted(set(emit_b) - set(emit_o)),
        "cambios": [{"id": i, "de": base.get(i), "a": otro.get(i)} for i in sorted(set(base) | set(otro)) if base.get(i) != otro.get(i)],
    }


def recorrer(leida, catalogo, solo=None, pares=(), todos_los_pares=False, base=None):
    """Resultado JSON de la sensibilidad (ver el docstring del módulo)."""
    sha = leida.sha256 or archivos.sha256_de_bytes(archivos.texto_json(a_json(leida.documento)).encode("utf-8"))
    rejillas = _rejillas(catalogo)
    inscritos = {p.id: p.valor for p in catalogo.documento.parametros}
    salida = {
        "tipo": "plataforma/sensibilidad",
        "observacion_sha256": sha,
        "catalogo": a_json(catalogo.huella()),
        "evaluable": True,
        "motivos": [],
    }
    estado = evaluabilidad(leida)
    if not estado.valor:
        salida.update({"evaluable": False, "motivos": list(estado.motivos)})
        return salida
    for id_ in solo or []:
        if id_ not in rejillas:
            raise ErrorDeValidacion(f"parámetro sin rejilla de valores: los que la tienen son {', '.join(rejillas)}", "--solo", categoria="dato")
    for a, b in pares:
        for id_ in (a, b):
            if id_ not in rejillas:
                raise ErrorDeValidacion(f"parámetro sin rejilla de valores: {id_!r}", "--par", categoria="dato")
    informe = diagnosticar(leida, catalogo, commit=None, base=base)
    base_estados = _estados(informe)
    salida["inscrito"] = {"emitidas": sorted(i for i, e in base_estados.items() if e == "emitida"), "candidatos": len(base_estados)}
    elegidos = [p for p in rejillas if not solo or p in solo]
    parametros = []
    for id_ in elegidos:
        valores = []
        for valor in rejillas[id_]:
            if Fraction(valor) == Fraction(inscritos[id_]):
                valores.append({"valor": valor, "inscrito": True, **_diferencia(base_estados, base_estados)})
                continue
            otro = diagnosticar(leida, catalogo, {id_: valor}, commit=None, base=base)
            valores.append({"valor": valor, "inscrito": False, **_diferencia(base_estados, _estados(otro))})
        parametros.append({"id": id_, "inscrito": inscritos[id_], "rejilla": rejillas[id_], "valores": valores})
    salida["parametros"] = parametros
    lista_pares = list(combinations(elegidos, 2)) if todos_los_pares else list(pares)
    resultados_pares = []
    for a, b in lista_pares:
        celdas = []
        for va in rejillas[a]:
            for vb in rejillas[b]:
                if Fraction(va) == Fraction(inscritos[a]) or Fraction(vb) == Fraction(inscritos[b]):
                    continue  # con uno de los dos en su valor inscrito, la celda es la del recorrido de uno cada vez
                otro = diagnosticar(leida, catalogo, {a: va, b: vb}, commit=None, base=base)
                celdas.append({"valores": {a: va, b: vb}, **_diferencia(base_estados, _estados(otro))})
        resultados_pares.append({"parametros": [a, b], "celdas": celdas})
    salida["pares"] = resultados_pares
    salida["linea_base_k"] = _linea_base_k(catalogo, informe)
    salida["advertencias"] = _advertencias(catalogo)
    return salida


def _linea_base_k(catalogo, informe):
    """Para cada k de la rejilla heredada, las aristas con k* = p·n ≥ k (sobre el diagnóstico inscrito)."""
    parametro = next(p for p in catalogo.documento.parametros if p.id == "k")
    rejilla = parametro.sensibilidad
    desde, hasta, paso = Fraction(rejilla.desde), Fraction(rejilla.hasta), Fraction(rejilla.paso)
    aristas = [(a.u, a.v, Fraction(a.k_estrella)) for a in informe.aristas or []]
    filas = []
    k = desde
    while k <= hasta:
        filas.append({"k": str(k), "inscrito": str(k) in parametro.valor, "aristas": [f"{u}->{v}" for u, v, ks in aristas if ks >= k]})
        k += paso
    return {"inscrito": list(parametro.valor), "rejilla": {"desde": rejilla.desde, "hasta": rejilla.hasta, "paso": rejilla.paso}, "por_k": filas}


def _advertencias(catalogo):
    sin_rejilla = [p.id for p in catalogo.documento.parametros if p.sensibilidad is None]
    salida = [f"parámetros sin rejilla inscrita (no se recorren): {', '.join(sin_rejilla)}"]
    for p in catalogo.documento.parametros:
        if getattr(p, "nota_sensibilidad", None) and p.id not in LINEA_BASE:
            salida.append(f"{p.id}: la rejilla inscrita añade «{p.nota_sensibilidad}», que no es un parámetro del catálogo y no se recorre aquí")
    salida.append(f"{', '.join(SOLO_POSTCONDICIONES)} solo interviene en las postcondiciones de R4 y R5: el conjunto de emisiones no depende de él")
    salida.append("la sensibilidad no sugiere valores: ninguna rejilla se usa para elegir un umbral (02 §2.9)")
    return salida


def tabla(resultado):
    """Tabla de texto de la sensibilidad."""
    lineas = [f"Sensibilidad: observación {resultado['observacion_sha256'][:12]}; catálogo {resultado['catalogo']['version']} ({resultado['catalogo']['sha256'][:12]})."]
    if not resultado["evaluable"]:
        lineas.append(f"Observación no evaluable: {', '.join(resultado['motivos'])}.")
        return "\n".join(lineas) + "\n"
    inscrito = resultado["inscrito"]
    lineas.append(f"Valores inscritos: {len(inscrito['emitidas'])} emitidas ({', '.join(inscrito['emitidas']) or 'ninguna'}) de {inscrito['candidatos']} candidatos.")
    lineas += ["", f"{'parámetro':<11} {'valor':>7}  {'emitidas':>8}  cambios respecto del valor inscrito"]
    for p in resultado["parametros"]:
        for v in p["valores"]:
            marca = "*" if v["inscrito"] else " "
            lineas.append(f"{p['id']:<11} {v['valor']:>6}{marca}  {len(v['emitidas']):>8}  {_cambios(v)}")
    for par in resultado["pares"]:
        a, b = par["parametros"]
        lineas += ["", f"Par {a} × {b}:"]
        for celda in par["celdas"]:
            lineas.append(f"  {a} = {celda['valores'][a]}, {b} = {celda['valores'][b]}: {len(celda['emitidas'])} emitidas; {_cambios(celda)}")
    base = resultado["linea_base_k"]
    lineas += ["", f"Línea base k/n (k inscrito {', '.join(base['inscrito'])}; rejilla {base['rejilla']['desde']} a {base['rejilla']['hasta']} en pasos de {base['rejilla']['paso']}):"]
    previo = None
    for fila in base["por_k"]:
        aristas = ", ".join(fila["aristas"]) or "ninguna"
        if aristas != previo or fila["inscrito"]:
            lineas.append(f"  k = {fila['k']}{'*' if fila['inscrito'] else ''}: {aristas}")
        previo = aristas
    lineas += ["", "(*) valor inscrito.", *[f"- {a}" for a in resultado["advertencias"]]]
    return "\n".join(lineas) + "\n"


def _cambios(v):
    if not v["cambios"]:
        return "sin cambios"
    partes = []
    if v["aparecen"]:
        partes.append(f"aparecen {', '.join(v['aparecen'])}")
    if v["desaparecen"]:
        partes.append(f"desaparecen {', '.join(v['desaparecen'])}")
    otros = len(v["cambios"]) - len(v["aparecen"]) - len(v["desaparecen"])
    if otros:
        partes.append(f"{otros} candidatos más cambian de estado")
    return "; ".join(partes)
