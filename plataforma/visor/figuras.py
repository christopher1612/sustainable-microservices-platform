"""Figuras del visor y del manuscrito: de los documentos de un caso a un ``graficos.Lienzo``.

Cada función recibe datos ya leídos (un informe, una comparación, la salida del adaptador de campaña) y los
rótulos que el manifiesto aporta; devuelve el lienzo con un título que enuncia la conclusión con sus cifras.
Las mismas funciones alimentan el HTML del visor y la exportación a SVG/PDF (``plataforma visor --figuras``).
"""

from fractions import Fraction

from . import graficos as g
from .adaptadores import arista_de, emitidas, k_inscritos, margen_minimo
from .marcado import racional

num = g.numero


def _k(k):
    return num(float(k), 2).rstrip("0").rstrip(",") if Fraction(k).denominator != 1 else str(Fraction(k).numerator)


def grafo_diagnostico(informe, etiqueta):
    """Grafo de dependencias con las aristas en las que el catálogo emite (o bloquea) una recomendación."""
    aristas = informe.get("aristas") or []
    nodos = sorted({a["u"] for a in aristas} | {a["v"] for a in aristas})
    por_arista = {}
    for r in informe["resultados"]:
        par = arista_de(r)
        if par and r["estado"] in ("emitida", "bloqueada"):
            decide = margen_minimo(r)
            margen = f" margen {decide[1]['margen']}" if decide else ""
            por_arista.setdefault(par, []).append(f"{r['regla']}{' bloqueada' if r['estado'] == 'bloqueada' else ''}{margen}")
    filas = []
    for a in aristas:
        par = (a["u"], a["v"])
        reglas = sorted(set(por_arista.get(par, [])))
        filas.append({
            "u": a["u"], "v": a["v"], "marcada": bool(reglas),
            "etiqueta": (f"desde {a['u']}: " if sum(1 for b in aristas if b["v"] == a["v"] and (b["u"], b["v"]) in por_arista) > 1 else "") + "; ".join(reglas) if reglas else None,
            "pista": f"{a['u']} → {a['v']}: {a['llamadas']} llamadas, k* = {a.get('k_estrella')}" + (f"; {', '.join(reglas)}" if reglas else ""),
        })
    marcadas = sum(1 for f in filas if f["marcada"])
    n_emit = len(emitidas(informe))
    if marcadas:
        titulo = f"{etiqueta}: el catálogo emite {n_emit} recomendación{'es' if n_emit != 1 else ''} en {marcadas} de {len(aristas)} aristas"
    else:
        titulo = f"{etiqueta}: ninguna de las {len(aristas)} aristas reúne las condiciones de una regla del catálogo"
    desc = "Grafo de llamadas observado; en verde, las aristas con una recomendación emitida o bloqueada."
    marcados = {f["u"] for f in filas if f["marcada"]} | {f["v"] for f in filas if f["marcada"]}
    return g.grafo(titulo, desc, nodos, filas, nodos_marcados=marcados)


def k_estrella(informe, etiqueta):
    """k* de cada arista frente a los umbrales k inscritos de la línea base k/n (barras desde cero)."""
    ks = k_inscritos(informe)
    filas = []
    aristas = sorted(informe.get("aristas") or [], key=lambda a: -(float(racional(a.get("k_estrella")) or 0)))
    superan = 0
    for a in aristas:
        valor = racional(a.get("k_estrella"))
        if valor is None:
            continue
        supera = bool(a.get("k_superados"))
        superan += supera
        filas.append({"etiqueta": f"{a['u']} → {a['v']}", "series": [
            {"valor": float(valor), "clase": "trat" if supera else "ref", "texto": f"{num(float(valor), 2)}", "pista": f"k* = {a.get('k_estrella')}"}
        ]})
    umbral = ", ".join(_k(k) for k in ks) or "ninguno"
    titulo = f"{etiqueta}: {superan} de {len(filas)} aristas superan algún umbral k/n (k inscritos: {umbral})"
    lienzo = g.barras(titulo, "k* = p(e)·n por arista, desde cero; líneas discontinuas en cada k inscrito.", filas[:30],
                      "k* = p(e)·n, sin unidad", nota="En verde, las aristas que la línea base k/n señala.",
                      umbrales=[(float(k), f"k = {_k(k)}") for k in ks])
    return lienzo, filas


def aristas_antes_despues(antes, despues, etiqueta_antes, etiqueta_despues, titulo_par):
    """Llamadas por arista antes y después (barras desde cero, gris referencia, verde intervenida)."""
    a = {(x["u"], x["v"]): x["llamadas"] for x in antes.get("aristas") or []}
    b = {(x["u"], x["v"]): x["llamadas"] for x in despues.get("aristas") or []}
    pares = sorted(set(a) | set(b), key=lambda p: (-(a.get(p) or 0), p))
    filas, cambios = [], []
    for par in pares:
        va, vb = a.get(par), b.get(par)
        primero = not filas
        filas.append({"etiqueta": f"{par[0]} → {par[1]}", "series": [
            {"valor": va, "clase": "ref", "texto": None if va is None else (f"{va} · antes" if primero else str(va))},
            {"valor": vb, "clase": "trat", "texto": None if vb is None else (f"{vb} · después" if primero else str(vb))},
        ]})
        if va != vb:
            cambios.append((par, va, vb))
    if len(cambios) == 1 and cambios[0][1] and cambios[0][2] is not None:
        par, va, vb = cambios[0]
        titulo = f"{titulo_par}: {par[0]} → {par[1]} pasa de {va} a {vb} llamadas ({g.porcentaje((vb - va) / va)}); las demás aristas no cambian"
    elif not cambios:
        titulo = f"{titulo_par}: ninguna arista cambia su número de llamadas"
    else:
        titulo = f"{titulo_par}: {len(cambios)} aristas cambian su número de llamadas"
    desc = f"Llamadas por arista en la meseta: antes ({etiqueta_antes}, gris) y después ({etiqueta_despues}, verde)."
    return g.barras(titulo, desc, filas, "llamadas en la meseta")


def efectos(comparacion, nivel, etiqueta):
    """Efecto relativo de cada métrica con su intervalo (gráfico de bosque) en un nivel de carga."""
    efecto = comparacion.get("efecto") or {}
    principal = efecto.get("metrica_principal")
    metricas = [m for m in efecto.get("metricas") or [] if str(m.get("nivel")) == str(nivel) and m.get("relativo") is not None]
    metricas.sort(key=lambda m: (m["id"] != principal, m.get("rol") != "efecto", m["id"]))
    filas = []
    for m in metricas:
        ic = m.get("ic95_relativo")
        p = m.get("p_holm") if m.get("p_holm") is not None else m.get("p")
        etiqueta_p = "p de Holm" if m.get("p_holm") is not None else "p"
        texto = g.porcentaje(m["relativo"])
        texto += f" [{num(ic[0] * 100, 1, True)}; {num(ic[1] * 100, 1, True)}]" if ic else " (sin IC)"
        if p is not None:
            texto += f" {etiqueta_p} {num(p, 3)}"
        filas.append({
            "etiqueta": m["descripcion"],
            "valor": m["relativo"], "ic": tuple(ic) if ic else None,
            "clase": "trat" if m.get("rol") == "efecto" else "ref", "negrita": m["id"] == principal, "texto": texto,
            "pista": f"{m['id']} · n = {m.get('n')} · {m.get('sentido')}",
        })
    p = next((m for m in metricas if m["id"] == principal), None)
    if p:
        ic = p.get("ic95_relativo")
        cola = f" [IC 95 %: {num(ic[0] * 100, 1, True)} %; {num(ic[1] * 100, 1, True)} %]" if ic else ", sin intervalo"
        holm = f"; p de Holm {num(p['p_holm'], 3)}" if p.get("p_holm") is not None else ""
        titulo = f"{etiqueta}, nivel {nivel}: {p['descripcion']} {g.porcentaje(p['relativo'])}{cola}{holm}, n = {p.get('n')}"
    else:
        titulo = f"{etiqueta}, nivel {nivel}: sin métrica principal con efecto"
    desc = "Efecto relativo (después frente a antes) por métrica, con su intervalo del 95 %; la principal, en negrita."
    return g.bosque(titulo, desc, filas, "cambio relativo, %")


def balance(comparacion, i, etiqueta):
    b = comparacion["efecto"]["balance"][i]
    afectados = set(b.get("afectados") or [])
    servicios = sorted((b.get("servicios") or {}).items(), key=lambda kv: (kv[0] not in afectados, kv[1] if kv[1] is not None else 0))
    filas = [{"etiqueta": s, "valor": v, "negrita": s in afectados,
              "clase": "ref" if v is None or abs(v) <= (b.get("tolerancia") or 0) else ("trat" if v < 0 else "sube")} for s, v in servicios]
    clasif = str(b.get("clasificacion")).replace("_", " ")
    titulo = (f"{etiqueta}, nivel {b.get('nivel')}: {clasif}; servicios afectados {g.porcentaje(b.get('afectados_relativo'))}, "
              f"resto {g.porcentaje(b.get('terceros_relativo'))}, espacio de nombres {g.porcentaje(b.get('namespace_relativo'))}")
    desc = "Cambio relativo del CPU por unidad funcional de cada servicio del espacio de nombres; banda: tolerancia."
    return g.divergentes(titulo, desc, filas, "cambio relativo del CPU por unidad funcional, %", b.get("tolerancia"))


def bloques(campana, metrica, rotulos_brazos, marcas=None):
    """Diferencias por bloque (después − antes) de una métrica, una fila por nivel, alrededor de cero."""
    diferencias = campana["bloques"].get(metrica["clave"]) or {}
    escala = metrica.get("escala", 1)
    grupos, todos, bajan = [], 0, 0
    for nivel in sorted(diferencias):
        puntos = []
        for fila in diferencias[nivel]:
            valor = fila["diff"] * escala
            todos += 1
            bajan += valor < 0
            puntos.append({"valor": valor, "clase": "hueco" if fila.get("fase") == "intercambio" else "trat",
                           "pista": f"bloque {fila['block']}" + (f", fase {fila['fase']}" if fila.get("fase") else "") + f": {num(valor, 3, True)}"})
        marca = (marcas or {}).get(str(nivel))
        grupos.append({"etiqueta": f"nivel {nivel}", "puntos": puntos, "marca": None if marca is None else marca * escala})
    antes, despues = rotulos_brazos
    titulo = f"{metrica['etiqueta']}: {bajan} de {todos} bloques completos bajan con {despues} frente a {antes}"
    desc = f"Diferencia por bloque completo ({despues} − {antes}) de {metrica['etiqueta']}; punto hueco, bloque de la fase de intercambio; la raya, el estimador de Hodges–Lehmann del documento de comparación."
    return g.puntos_por_grupo(titulo, desc, grupos, f"{despues} − {antes}, {metrica['unidad']}", "HL")


def validez(campana, nivel, rotulos):
    filas = campana["validez"].get(nivel) or []
    columnas = [str(i) for i in range(1, 1 + max((len(f["posiciones"]) for f in filas), default=0))]
    matriz, validas, total = [], 0, 0
    for f in filas:
        celdas = []
        for p in f["posiciones"]:
            total += 1
            validas += p["valida"]
            pista = f"{p['paso']}: brazo {p['brazo']} ({rotulos.get(p['brazo'], p['brazo'])}), {'válida' if p['valida'] else 'inválida'}"
            if p["motivos"]:
                pista += "; " + "; ".join(p["motivos"])
            if p["intentos"] > 1:
                pista += f"; {p['intentos']} intentos"
            celdas.append({"estado": "si" if p["valida"] else "no", "texto": p["brazo"], "pista": pista})
        matriz.append({"etiqueta": f"bloque {f['bloque']}", "celdas": celdas,
                       "resumen": ("completo" if f["completo"] else "incompleto") + (f" · {f['fase']}" if f.get("fase") else "")})
    completos = sum(1 for f in filas if f["completo"])
    titulo = f"Nivel {nivel}: {validas} de {total} ventanas válidas; {completos} de {len(filas)} bloques completos entran en el contraste"
    desc = "Una celda por ventana en su posición dentro del bloque; la letra es el brazo; verde válida, ámbar inválida."
    return g.matriz(titulo, desc, matriz, columnas, x_etiquetas=200, tam_celda=34, nota_columnas="posición de la ventana en el bloque")


def ventanas(campana, metrica, rotulos):
    """Mediana por brazo y nivel de una magnitud por ventana (potencia, productividad, energía por unidad)."""
    datos = campana["ventanas"].get(metrica["clave"]) or {}
    filas = []
    for nivel in sorted(datos):
        series = []
        for brazo, resumen in datos[nivel].items():
            clase = "ref" if brazo == campana["antes"] else "trat"
            series.append({"valor": resumen["mediana"], "clase": clase,
                           "texto": f"{num(resumen['mediana'], g.decimales_para([resumen['mediana']]))} · {rotulos.get(brazo, brazo)}",
                           "pista": f"n = {resumen['n']} ventanas; mín. {num(resumen['min'], 3)}, máx. {num(resumen['max'], 3)}"})
        filas.append({"etiqueta": f"nivel {nivel}", "series": series})
    cambios = []
    for nivel in sorted(datos):
        a, b = datos[nivel].get(campana["antes"]), datos[nivel].get(campana["despues"])
        if a and b and a["mediana"]:
            cambios.append(f"{g.porcentaje((b['mediana'] - a['mediana']) / a['mediana'])} en el nivel {nivel}")
    titulo = f"{metrica['etiqueta']}: mediana por ventana, " + ("; ".join(cambios) if cambios else "sin los dos brazos")
    desc = f"{metrica['etiqueta']} ({metrica['unidad']}), mediana de las ventanas válidas de los bloques completos; descriptiva."
    return g.barras(titulo, desc, filas, metrica["unidad"])


def prioridad(informe, etiqueta):
    orden = (informe.get("prioridad") or {}).get("orden") or []
    filas = []
    for fila in orden:
        w = fila.get("W") or {}
        filas.append({"etiqueta": f"{fila['rango']}. {fila['resultado_id'].split('|', 1)[0]} {fila['resultado_id'].split('|')[-1]}",
                      "series": [{"valor": w.get("mediana"), "clase": "trat",
                                  "texto": None if w.get("mediana") is None else f"{num(w['mediana'], 3)} [{num(w.get('min'), 3)}; {num(w.get('max'), 3)}]"}]})
    primero = orden[0] if orden else None
    titulo = (f"{etiqueta}: {primero['resultado_id']} encabeza la prioridad con W = {num((primero.get('W') or {}).get('mediana'), 3)}"
              if primero and (primero.get("W") or {}).get("mediana") is not None else f"{etiqueta}: prioridad sin peso W")
    return g.barras(titulo, "Peso por exposición W de cada recomendación emitida: mediana y recorrido entre ventanas.", filas,
                    "W, fracción del CPU del espacio de nombres")


def hotspots(informe, etiqueta):
    filas = []
    for h in informe.get("hotspots") or []:
        cuota = h.get("cuota") or {}
        filas.append({"etiqueta": h["servicio"], "negrita": bool(h.get("en_H")),
                      "series": [{"valor": cuota.get("mediana"), "clase": "trat" if h.get("recomendaciones") else "ref",
                                  "texto": None if cuota.get("mediana") is None else f"{num(cuota['mediana'] * 100, 1)} % · {str(h.get('etiqueta')).replace('_', ' ')}"}]})
    tocados = [h["servicio"] for h in informe.get("hotspots") or [] if h.get("recomendaciones")]
    titulo = f"{etiqueta}: las recomendaciones tocan {len(tocados)} de {len(filas)} servicios con cuota de CPU"
    return g.barras(titulo, "Cuota del CPU del espacio de nombres por servicio (mediana entre ventanas); en negrita, el conjunto H.",
                    filas, "cuota del CPU, fracción", formato=lambda v: num(v * 100, 1) + " %")


def sensibilidad_conteos(sens, etiqueta):
    """Número de recomendaciones emitidas en cada valor de la rejilla de cada parámetro que cambia algo."""
    base = len(sens["inscrito"].get("emitidas") or [])
    filas = []
    for p in sens["parametros"]:
        if not any(v.get("aparecen") or v.get("desaparecen") for v in p["valores"]):
            continue
        series = [{"valor": len(v.get("emitidas") or []), "clase": "ref" if v.get("inscrito") else "trat",
                   "texto": f"{len(v.get('emitidas') or [])} con {p['id']} = {v['valor']}" + (" (inscrito)" if v.get("inscrito") else "")}
                  for v in p["valores"]]
        filas.append({"etiqueta": p["id"], "series": series})
    titulo = (f"{etiqueta}: {len(filas)} de {len(sens['parametros'])} parámetros cambian las emisiones dentro de su rejilla; con los inscritos se emiten {base}"
              if filas else f"{etiqueta}: ningún valor de ninguna rejilla cambia las {base} emisiones inscritas")
    return g.barras(titulo, "Recomendaciones emitidas por valor de la rejilla; en gris, el valor inscrito.", filas, "recomendaciones emitidas"), filas


def linea_base_k(sens, etiqueta):
    por_k = (sens.get("linea_base_k") or {}).get("por_k") or []
    aristas = sorted({a for fila in por_k for a in fila.get("aristas") or []})
    columnas = [_k(fila["k"]) if Fraction(fila["k"]).denominator == 1 else "" for fila in por_k]
    filas = []
    for a in aristas:
        celdas = [{"estado": "si" if a in (fila.get("aristas") or []) else "nada",
                   "pista": f"k = {fila['k']}: {'dispara' if a in (fila.get('aristas') or []) else 'no dispara'}"} for fila in por_k]
        cuenta = sum(1 for c in celdas if c["estado"] == "si")
        filas.append({"etiqueta": a.replace("->", " → "), "celdas": celdas, "resumen": f"{cuenta} de {len(por_k)} valores"})
    inscritos = [fila["k"] for fila in por_k if fila.get("inscrito")]
    titulo = f"{etiqueta}: la línea base k/n señala {len(aristas)} arista{'s' if len(aristas) != 1 else ''} en algún k de la rejilla (inscrito: {', '.join(inscritos) or '—'})"
    return g.matriz(titulo, "Para cada k de la rejilla, las aristas en las que la línea base k/n dispara.", filas, columnas,
                    x_etiquetas=260, tam_celda=14, nota_columnas="k (de 1 a 10 en pasos de 1/4)")


def carbono_comparacion(comparacion, etiqueta):
    carbono = (comparacion.get("efecto") or {}).get("carbono") or {}
    niveles = carbono.get("niveles") or {}
    filas = []
    for nivel in sorted(niveles, key=lambda n: float(n)):
        d = niveles[nivel]
        filas.append({"etiqueta": f"nivel {nivel}", "series": [
            {"valor": d.get("energia_j_uf_antes"), "clase": "ref", "texto": f"{num(d.get('energia_j_uf_antes'), 4)} antes" if d.get("energia_j_uf_antes") is not None else None},
            {"valor": d.get("energia_j_uf_despues"), "clase": "trat", "texto": f"{num(d.get('energia_j_uf_despues'), 4)} después" if d.get("energia_j_uf_despues") is not None else None},
        ]})
    cambios = [f"{num(niveles[n].get('delta_energia_j_uf'), 4, True)} J/UF en el nivel {n}" for n in sorted(niveles, key=lambda n: float(n)) if niveles[n].get("delta_energia_j_uf") is not None]
    titulo = f"{etiqueta}: energía medida por unidad funcional, " + ("; ".join(cambios) if cambios else "sin datos")
    return g.barras(titulo, "Energía del paquete y de la DRAM por unidad funcional, antes y después (medida, RAPL).", filas, "J por unidad funcional")
