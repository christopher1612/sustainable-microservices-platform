"""Vistas del visor: cada función devuelve el HTML de una pestaña a partir del caso cargado.

Ninguna vista contiene datos de un caso: nombres, rótulos y cifras vienen de los documentos (con su
procedencia, ``marcado.Fuentes``) o del manifiesto. Lo que un documento no trae se muestra como «ausente» y
queda anotado para la vista de trazabilidad.
"""

from . import adaptadores as ad
from . import figuras as fig
from . import graficos as g
from .casos import NOMBRE_TIPO
from .marcado import esc, estado, fmt, fmt_racional, figura, lista, racional, tabla

num = g.numero


def _catalogo(caso):
    docs = caso.de_tipo("catalogo")
    return docs[0] if docs else None


def _regla_catalogo(caso, regla):
    cat = _catalogo(caso)
    if not cat:
        return None, None
    for i, r in enumerate(cat.datos.get("reglas") or []):
        if r.get("id") == regla:
            return i, r
    return None, None


def _requisito_catalogo(caso, regla, req_id):
    cat = _catalogo(caso)
    if not cat:
        return None
    _, r = _regla_catalogo(caso, regla)
    for req in (r or {}).get("requisitos") or []:
        if req.get("id") == req_id:
            return req.get("descripcion")
    for req in cat.datos.get("requisitos_comunes") or []:
        if req.get("id") == req_id:
            return req.get("descripcion")
    return None


def _nombre_guarda(caso, gid):
    cat = _catalogo(caso)
    for gu in (cat.datos.get("guardas") if cat else None) or []:
        if gu.get("id") == gid:
            return gu.get("nombre")
    return None


def _informes(caso):
    return caso.de_tipo("informe")


def _envoltorio_diag(caso, contenido_por_informe, vista):
    """Un bloque por informe; el selector global elige cuál se ve (sin JavaScript se ven todos)."""
    partes = []
    for doc in _informes(caso):
        cuerpo = contenido_por_informe(doc)
        principal = " principal" if doc.id == caso.principal else ""
        partes.append(
            f'<div class="diag{principal}" data-diag="{esc(doc.id)}"><h3 class="diag-titulo">{esc(doc.etiqueta)}</h3>{cuerpo}</div>'
        )
    return "".join(partes)


# ================================================================ resumen


def resumen(caso, F):
    s = caso.sistema
    partes = [f'<p class="lead">{esc(caso.descripcion or "")}</p>']
    datos_sistema = [("Aplicación", esc(s.get("aplicacion")))]
    if s.get("espacio_de_nombres"):
        datos_sistema.append(("Espacio de nombres", f"<code>{esc(s['espacio_de_nombres'])}</code>"))
    if s.get("nota"):
        datos_sistema.append(("Nota", esc(s["nota"])))
    partes.append('<dl class="ficha">' + "".join(f"<dt>{a}</dt><dd>{b}</dd>" for a, b in datos_sistema) + "</dl>")

    # Capturas y calidad de trazas
    filas = []
    for doc in _informes(caso):
        d = doc.datos
        c = ad.por_estado(d)
        ruta_c = ("calidad", "trazas")
        filas.append([
            f'<a href="#doc-{esc(doc.id)}">{esc(doc.etiqueta)}</a>',
            F.v(doc.id, *ruta_c, "leidas"), F.v(doc.id, *ruta_c, "admitidas"), F.v(doc.id, *ruta_c, "huerfanas"),
            F.v(doc.id, *ruta_c, "incompletas"), F.v(doc.id, "calidad", "spans_leidos"),
            F.v(doc.id, "evaluable", "valor"),
            F.enlace(str(c["emitida"]), doc.id, "resultados"), str(c["bloqueada"]), str(c["abstenida"]), str(c["no_emitida"]),
            esc(fmt(d.get("prioridad", {}).get("estado"))),
        ])
    for doc in caso.de_tipo("observacion"):
        d = doc.datos
        filas.append([
            f'<a href="#doc-{esc(doc.id)}">{esc(doc.etiqueta)}</a> <span class="tenue">(observación)</span>',
            "—", "—", "—", "—", "—", "—", "—", "—", "—", "—",
            F.v(doc.id, "ventanas", f=lambda v: f"{len(v)} ventanas"),
        ])
    partes.append("<h3>Capturas y calidad de las trazas</h3>")
    partes.append(tabla(
        ["Diagnóstico", "Trazas leídas", "Admitidas", "Huérfanas", "Incompletas", "Spans", "Evaluable", "Emitidas", "Bloqueadas", "Abstenidas", "No emitidas", "Prioridad"],
        filas, numericas=range(1, 11)))

    # Principal: qué se emite y qué se abstiene
    if caso.principal:
        doc = caso.por_id(caso.principal)
        d = doc.datos
        partes.append(f"<h3>Qué se emite y qué se abstiene · {esc(doc.etiqueta)}</h3>")
        em = []
        for i, r in enumerate(d["resultados"]):
            if r["estado"] in ("emitida", "bloqueada"):
                _, rc = _regla_catalogo(caso, r["regla"])
                nombre = f" ({esc(rc.get('nombre'))})" if rc else ""
                em.append(f"{estado(r['estado'])} {F.enlace(esc(r['regla']), doc.id, 'resultados', i)}{nombre}: {esc(ad.alcance_texto(r))}")
        partes.append(f"<p>{len([r for r in d['resultados'] if r['estado'] == 'emitida'])} emitidas, "
                      f"{len([r for r in d['resultados'] if r['estado'] == 'bloqueada'])} bloqueadas.</p>" + lista(em, "ninguna recomendación emitida"))
        motivos = {}
        for r in d["resultados"]:
            if r["estado"] == "abstenida":
                for req in r.get("requisitos_faltantes") or []:
                    motivos.setdefault(req, []).append(r["regla"])
        filas_ab = [[f"<code>{esc(req)}</code>", esc(_requisito_catalogo(caso, reglas[0], req) or "—"), str(len(reglas)), esc(", ".join(sorted(set(reglas))))]
                    for req, reglas in sorted(motivos.items(), key=lambda kv: -len(kv[1]))]
        partes.append("<p>Abstenciones por el dato que falta:</p>")
        partes.append(tabla(["Requisito", "Qué falta", "Candidatos", "Reglas"], filas_ab, numericas=(2,)) if filas_ab else '<p class="tenue">ninguna</p>')
    # Comparaciones y sensibilidad
    comps = caso.de_tipo("comparacion")
    if comps:
        partes.append("<h3>Antes y después</h3>")
        filas_c = []
        for doc in comps:
            d = doc.datos
            for j, ver in enumerate(d.get("veredictos") or []):
                filas_c.append([esc(doc.etiqueta), esc(ver["resultado_id"]), estado(ver["transformacion"]), estado(ver["efecto"]),
                                esc(", ".join(ver.get("impedido_por") or []) or "—"), _efecto_principal(doc, F)])
            if not d.get("veredictos"):
                filas_c.append([esc(doc.etiqueta), "—", estado("no comparable" if not d["comparable"]["valor"] else "sin veredicto"), "—", "—", "—"])
        partes.append(tabla(["Comparación", "Recomendación tratada", "Transformación", "Efecto", "Impedido por", "Métrica principal"], filas_c))
    for doc in caso.de_tipo("sensibilidad"):
        d = doc.datos
        cambian = [p["id"] for p in d["parametros"] if any(v.get("aparecen") or v.get("desaparecen") for v in p["valores"])]
        partes.append(f"<h3>Sensibilidad</h3><p>{esc(doc.etiqueta)}: con los valores inscritos se emiten "
                      f"{F.v(doc.id, 'inscrito', 'emitidas', f=lambda v: str(len(v)))}; "
                      f"{len(cambian)} de {len(d['parametros'])} parámetros cambian las emisiones dentro de su rejilla"
                      + (f" ({esc(', '.join(cambian))})" if cambian else "") + ".</p>")
    return "".join(partes)


def _efecto_principal(doc, F):
    efecto = doc.datos.get("efecto") or {}
    principal = efecto.get("metrica_principal")
    trozos = []
    for i, m in enumerate(efecto.get("metricas") or []):
        if m["id"] == principal and m.get("relativo") is not None:
            trozos.append(f"{esc(m['descripcion'])}, nivel {esc(m['nivel'])}: " + F.v(doc.id, "efecto", "metricas", i, "relativo", f=g.porcentaje))
    return "<br>".join(trozos) if trozos else '<span class="tenue">sin efecto medido</span>'


# ================================================================ grafo


def grafo(caso, F):
    def cuerpo(doc):
        d = doc.datos
        if not d.get("aristas"):
            F.falta("grafo", doc.id, "/aristas", "aristas del grafo")
            return '<p class="ausente">El informe no trae aristas.</p>'
        partes = []
        lienzo = fig.grafo_diagnostico(d, doc.etiqueta)
        partes.append(figura(lienzo, esc(lienzo.titulo) + ". Las aristas en verde llevan una recomendación del catálogo emitida o bloqueada; el resto, en la tabla.",
                             fuente_html=F.enlace("aristas y resultados", doc.id, "aristas")))
        # Tabla de aristas: catálogo frente a k/n e ingenua
        p_ll = ad.p_llamadas(d)
        elige = ad.ingenua(d)
        por_arista = {}
        for i, r in enumerate(d["resultados"]):
            par = ad.arista_de(r)
            if par:
                por_arista.setdefault(par, []).append((i, r))
        filas, cat_set, kn_set = [], set(), set()
        for j, a in enumerate(d["aristas"]):
            par = (a["u"], a["v"])
            resumen_reglas = []
            for i, r in sorted(por_arista.get(par, []), key=lambda x: (x[1]["regla"], x[1]["estado"] != "emitida")):
                if r["estado"] in ("emitida", "bloqueada"):
                    cat_set.add(par)
                decide = ad.margen_minimo(r)
                margen = F.opcional(doc.id, "resultados", i, "terminos", decide[0], "margen") if decide else "—"
                resumen_reglas.append(f"{F.enlace(esc(r['regla']), doc.id, 'resultados', i)} {estado(r['estado'])} margen {margen}")
            if a.get("k_superados"):
                kn_set.add(par)
            ip = p_ll.get(par)
            filas.append([
                f"{esc(a['u'])} → {esc(a['v'])}",
                F.v(doc.id, "aristas", j, "llamadas"),
                F.v(doc.id, "linea_base", "k_n", ip[0], "p") if ip else "—",
                F.v(doc.id, "aristas", j, "k_estrella"),
                F.v(doc.id, "aristas", j, "k_superados"),
                "sí" if par in elige else "no",
                "<br>".join(resumen_reglas) or '<span class="tenue">sin candidatos</span>',
            ])
        ingenua_set = elige
        partes.append(
            f"<p>El catálogo emite o bloquea en {len(cat_set)} arista(s); la línea base k/n señala {len(kn_set)}; la regla ingenua "
            f"(«la arista con más llamadas») elige {len(ingenua_set)}. Coinciden catálogo y k/n en {len(cat_set & kn_set)}; "
            f"k/n señala sin que el catálogo emita en {len(kn_set - cat_set)}; el catálogo emite donde k/n no señala en {len(cat_set - kn_set)}.</p>")
        partes.append(tabla(["Arista", "Llamadas", "p(e)", "k*", "k superados (k/n)", "Ingenua", "Resultados del catálogo y margen al umbral del término que decide"],
                            filas, numericas=(1, 2, 3)))
        lienzo_k, _ = fig.k_estrella(d, doc.etiqueta)
        partes.append(figura(lienzo_k, esc(lienzo_k.titulo) + ". La línea base k/n dispara cuando k* = p(e)·n alcanza un k inscrito; el catálogo decide con sus propios predicados.",
                             fuente_html=F.enlace("aristas[].k_estrella y entradas.parametros.k", doc.id, "aristas")))
        return "".join(partes)

    return _envoltorio_diag(caso, cuerpo, "grafo")


# ================================================================ reglas


def _terminos(F, doc_id, ruta, terminos):
    filas = []
    for i, t in enumerate(terminos):
        filas.append([esc(t.get("nombre")), F.opcional(doc_id, *ruta, i, "valor"), F.opcional(doc_id, *ruta, i, "umbral"), F.opcional(doc_id, *ruta, i, "margen"),
                      estado({True: "cumple", False: "no cumple", None: "desconocido"}[t.get("verdad", t.get("cumple"))],
                             {True: "cumplida", False: "incumplida", None: "no_evaluada"}[t.get("verdad", t.get("cumple"))])])
    return tabla(["Término", "Valor observado", "Umbral", "Margen", "Verdad"], filas, numericas=(1, 2, 3))


def _tarjeta(caso, F, doc, i, r, alternativa=False):
    d_id = doc.id
    ic, rc = _regla_catalogo(caso, r["regla"])
    cat = _catalogo(caso)
    cabecera = (f'<header><h4>{esc(r["regla"])}{" · " + esc(rc.get("nombre")) if rc else ""}</h4>'
                f'{estado(r["estado"])} <span class="tenue">{esc(ad.alcance_texto(r))}</span></header>')
    ficha = r.get("ficha") or {}
    if alternativa:
        # Una alternativa que no se emite: solo lo que la separa de la emitida (el detalle, en «Por qué no»).
        motivos = [f"{esc(t['nombre'])}: {F.opcional(d_id, 'resultados', i, 'terminos', k, 'valor')} frente a "
                   f"{F.opcional(d_id, 'resultados', i, 'terminos', k, 'umbral')}, margen {F.opcional(d_id, 'resultados', i, 'terminos', k, 'margen')}"
                   for k, t in ad.terminos_que_fallan(r)]
        motivos += [f"falta <code>{esc(x)}</code>" + (f": {esc(_requisito_catalogo(caso, r['regla'], x))}" if _requisito_catalogo(caso, r["regla"], x) else "")
                    for x in r.get("requisitos_faltantes") or []]
        return (f'<article class="tarjeta alternativa" id="r-{esc(d_id)}-{i}">{cabecera}'
                f"<p>Alternativa no emitida. {F.v(d_id, 'resultados', i, 'ficha', 'transformacion') if ficha else ''}</p>"
                + lista(motivos, "sin término falso ni requisito registrado") + "</article>")
    partes = [f'<article class="tarjeta" id="r-{esc(d_id)}-{i}">', cabecera, '<dl class="componentes">']
    partes.append("<dt>1. Transformación</dt><dd>" + (F.v(d_id, "resultados", i, "ficha", "transformacion") if ficha else F.falta("reglas", d_id, f"/resultados/{i}/ficha", "ficha")) + "</dd>")
    partes.append("<dt>2. Predicado</dt><dd>" + (_terminos(F, d_id, ("resultados", i, "terminos"), r.get("terminos") or []) if r.get("terminos") else '<span class="tenue">sin términos evaluados</span>') + "</dd>")
    compromisos = ficha.get("compromisos") or []
    partes.append("<dt>3. Compromisos</dt><dd>" + lista([F.v(d_id, "resultados", i, "ficha", "compromisos", j) for j in range(len(compromisos))]) + "</dd>")
    partes.append("<dt>4. Alcance metrológico</dt><dd>" + (F.v(d_id, "resultados", i, "ficha", "alcance_metrologico") if ficha else "—") + "</dd>")
    partes.append("</dl>")
    # Requisitos y guardas, separados
    reqs = (r.get("estadisticos") or {}).get("requisitos") or []
    if reqs:
        partes.append("<h5>Requisitos (datos que la regla necesita)</h5>" + _terminos(F, d_id, ("resultados", i, "estadisticos", "requisitos"), reqs))
    if r.get("requisitos_faltantes"):
        partes.append("<p>Requisitos que faltan: " + ", ".join(f"<code>{esc(x)}</code>" for x in r["requisitos_faltantes"]) + "</p>")
    guardas_regla = (rc or {}).get("guardas") or []
    estados_g = {gu["id"]: (j, gu) for j, gu in enumerate(doc.datos.get("guardas") or [])}
    filas_g = []
    for gid in guardas_regla:
        j, gu = estados_g.get(gid, (None, None))
        filas_g.append([esc(gid), esc(_nombre_guarda(caso, gid) or ""), F.v(d_id, "guardas", j, "estado") if gu else "—"])
    if r.get("guarda"):
        filas_g.append(["(en este resultado)", "", F.v(d_id, "resultados", i, "guarda", f=lambda v: f"{v.get('id', '')} {v.get('estado', '')}".strip() if isinstance(v, dict) else str(v))])
    partes.append("<h5>Guardas (bloquean una emisión aunque el predicado se cumpla)</h5>" + (tabla(["Guarda", "Nombre", "Estado en el informe"], filas_g) if filas_g else '<p class="tenue">La regla no tiene guardas.</p>'))
    # Calificadores
    cal = r.get("calificadores") or {}
    filas_c = []
    for clave, valor in cal.items():
        if clave == "alternativas" or valor is None:
            continue
        if isinstance(valor, dict):
            valor_txt = "; ".join(f"{k}: {fmt(v)}" for k, v in valor.items() if not isinstance(v, (dict, list)))
            filas_c.append([esc(clave.replace("_", " ")), F.enlace(esc(valor_txt), d_id, "resultados", i, "calificadores", clave)])
        else:
            filas_c.append([esc(clave.replace("_", " ")), F.v(d_id, "resultados", i, "calificadores", clave)])
    if filas_c:
        partes.append("<h5>Calificadores</h5>" + tabla(["Calificador", "Valor"], filas_c))
    if r.get("postcondicion"):
        pc = r["postcondicion"]
        partes.append(f"<h5>Postcondición que comprobará la comparación</h5><p>{F.enlace(esc(f'{pc.get('magnitud')} {pc.get('comparador')} {fmt(pc.get('valor'))}'), d_id, 'resultados', i, 'postcondicion')}"
                      + (" en toda transacción" if pc.get("en_toda_transaccion") else "") + "</p>")
    # Ancla y evidencia: la ficha del catálogo se escribe una vez por regla, al principio de la vista
    if rc and cat:
        partes.append(f'<p>Anclas y estado de la evidencia: <a href="#ficha-{esc(r["regla"])}">ficha de {esc(r["regla"])} en el catálogo</a> '
                      f"(evidencia: {F.v(cat.id, 'reglas', ic, 'evidencia', 'nivel')}).</p>")
    elif ficha.get("evidencia"):
        partes.append(f"<h5>Estado de la evidencia</h5><p>{F.v(d_id, 'resultados', i, 'ficha', 'evidencia')}</p>")
    else:
        partes.append(f"<h5>Anclas y evidencia</h5><p>{F.falta('reglas', d_id, '(catálogo)', 'anclas y evidencia: el caso no incluye el catálogo')}</p>")
    partes.append("</article>")
    return "".join(partes)


def reglas(caso, F):
    def cuerpo(doc):
        res = doc.datos["resultados"]
        grupos = ad.grupos_alternativas(res)
        partes = []
        mostrados = 0
        for grupo in grupos:
            relevantes = [i for i in grupo if res[i]["estado"] in ("emitida", "bloqueada")]
            if not relevantes:
                continue
            mostrados += 1
            if len(grupo) > 1:
                par = ad.arista_de(res[grupo[0]])
                nombre_par = f"{par[0]} → {par[1]}" if par else ""
                partes.append(f'<section class="alternativas"><h4 class="grupo">Alternativas para {esc(nombre_par)} ({len(grupo)})</h4>'
                              '<p class="tenue">Se aplica una sola: el catálogo las ordena por su preferencia declarada.</p>')
                for i in sorted(grupo, key=lambda k: (res[k]["estado"] not in ("emitida", "bloqueada"), k)):
                    partes.append(_tarjeta(caso, F, doc, i, res[i], alternativa=res[i]["estado"] not in ("emitida", "bloqueada")))
                partes.append("</section>")
            else:
                partes.append(_tarjeta(caso, F, doc, grupo[0], res[grupo[0]]))
        if not mostrados:
            partes.append('<p>Ninguna regla se emite ni se bloquea en este diagnóstico. Los motivos, regla por regla, están en «Por qué no».</p>')
        return "".join(partes)

    return _fichas_catalogo(caso, F) + _envoltorio_diag(caso, cuerpo, "reglas")


def _fichas_catalogo(caso, F):
    cat = _catalogo(caso)
    if not cat:
        return ""
    usadas = sorted({r["regla"] for d in _informes(caso) for r in d.datos["resultados"] if r["estado"] in ("emitida", "bloqueada")})
    if not usadas:
        return ""
    partes = ["<details><summary>Fichas del catálogo de las reglas que se emiten (anclas y estado de la evidencia)</summary>"]
    for regla in usadas:
        ic, rc = _regla_catalogo(caso, regla)
        if rc is None:
            continue
        anclas = rc.get("anclas") or []
        partes.append(f'<section class="ficha-regla" id="ficha-{esc(regla)}"><h4>{esc(regla)} · {F.v(cat.id, "reglas", ic, "nombre")}</h4>'
                      f"<p>{F.v(cat.id, 'reglas', ic, 'transformacion', 'descripcion')}</p>"
                      f"<p>Evidencia: {estado(F.get(cat.id, 'reglas', ic, 'evidencia', 'nivel') or 'ausente', 'e-neutro')} {F.v(cat.id, 'reglas', ic, 'evidencia', 'resumen')}</p>"
                      + lista([f"{F.v(cat.id, 'reglas', ic, 'anclas', j, 'cita')}: {esc(x.get('afirmacion'))} "
                               f"<span class=\"tenue\">({'verificada' if x.get('verificada') else 'no verificada'}; {esc(x.get('procedencia'))})</span>"
                               for j, x in enumerate(anclas)], "sin anclas en el catálogo") + "</section>")
    partes.append("</details>")
    return "".join(partes)


# ================================================================ por qué no


def por_que_no(caso, F):
    def cuerpo(doc):
        d = doc.datos
        partes = []
        if not d["evaluable"]["valor"]:
            partes.append("<p><strong>Observación no evaluable</strong>: " + F.v(doc.id, "evaluable", "motivos") + "</p>")
        filas_g = []
        for j, gu in enumerate(d.get("guardas") or []):
            filas_g.append([esc(gu["id"]), esc(_nombre_guarda(caso, gu["id"]) or ""), estado(gu["estado"]), F.v(doc.id, "guardas", j, "origen"),
                            "sí" if gu.get("conflicto") else "no", lista([esc(e) for e in gu.get("evidencia") or []])])
        partes.append("<h4>Guardas del informe</h4>" + tabla(["Guarda", "Nombre", "Estado", "Origen", "Conflicto", "Evidencia"], filas_g))
        # No emitidas: el término que falla y su distancia al umbral
        por_regla = {}
        for i, r in enumerate(d["resultados"]):
            if r["estado"] == "no_emitida":
                por_regla.setdefault(r["regla"], []).append(i)
        partes.append("<h4>Reglas evaluadas que no se emiten</h4>")
        if not por_regla:
            partes.append('<p class="tenue">ninguna</p>')
        for regla in sorted(por_regla):
            filas = []
            for i in por_regla[regla]:
                r = d["resultados"][i]
                for k, t in ad.terminos_que_fallan(r):
                    filas.append([esc(ad.alcance_texto(r)), esc(t["nombre"]), F.v(doc.id, "resultados", i, "terminos", k, "valor"),
                                  F.v(doc.id, "resultados", i, "terminos", k, "umbral"), F.opcional(doc.id, "resultados", i, "terminos", k, "margen")])
                if not ad.terminos_que_fallan(r):
                    filas.append([esc(ad.alcance_texto(r)), '<span class="tenue">sin término falso registrado</span>', "—", "—", "—"])
            _, rc = _regla_catalogo(caso, regla)
            partes.append(f"<details{' open' if len(filas) <= 8 else ''}><summary>{esc(regla)}{' · ' + esc(rc.get('nombre')) if rc else ''}: "
                          f"{len(por_regla[regla])} candidatos no emitidos</summary>"
                          + tabla(["Alcance", "Término que falla", "Valor", "Umbral", "Distancia al umbral (margen)"], filas, numericas=(2, 3, 4)) + "</details>")
        # Abstenidas: el dato que falta
        abst = [(i, r) for i, r in enumerate(d["resultados"]) if r["estado"] == "abstenida"]
        partes.append("<h4>Abstenciones: el dato que falta</h4>")
        if not abst:
            partes.append('<p class="tenue">ninguna</p>')
        por_regla = {}
        for i, r in abst:
            por_regla.setdefault(r["regla"], []).append((i, r))
        for regla in sorted(por_regla):
            filas = []
            for i, r in por_regla[regla]:
                faltan = []
                for req in r.get("requisitos_faltantes") or []:
                    texto = _requisito_catalogo(caso, regla, req)
                    faltan.append(f"<code>{esc(req)}</code>" + (f": {esc(texto)}" if texto else ""))
                detalle = [f"{esc(req.get('nombre'))}: {F.v(doc.id, 'resultados', i, 'estadisticos', 'requisitos', k, 'valor')} frente a "
                           f"{F.v(doc.id, 'resultados', i, 'estadisticos', 'requisitos', k, 'umbral')}"
                           for k, req in ad.requisitos_que_faltan(r)]
                filas.append([esc(ad.alcance_texto(r)), lista(faltan), lista(detalle, "—")])
            partes.append(f"<details{' open' if len(filas) <= 6 else ''}><summary>{esc(regla)}: {len(filas)} candidatos abstenidos</summary>"
                          + tabla(["Alcance", "Requisito que falta", "Valor observado frente al exigido"], filas) + "</details>")
        if d.get("advertencias"):
            partes.append("<h4>Advertencias del informe</h4>" + lista([esc(a) for a in d["advertencias"]]))
        return "".join(partes)

    return _envoltorio_diag(caso, cuerpo, "por_que_no")


# ================================================================ prioridad


def _resumen_intervalo(F, doc_id, *ruta, f=None, escala=1):
    valor = F.get(doc_id, *ruta)
    if not isinstance(valor, dict):
        return F.v(doc_id, *ruta)
    f = f or (lambda x: num(x * escala, g.decimales_para([x * escala])))
    if valor.get("mediana") is None:
        return "—"
    return F.enlace(esc(f"{f(valor['mediana'])} [{f(valor['min'])}; {f(valor['max'])}]"), doc_id, *ruta)


def prioridad(caso, F):
    def cuerpo(doc):
        d = doc.datos
        p = d.get("prioridad") or {}
        partes = [f"<p>Estado de la prioridad: {estado(p.get('estado', 'ausente'))}. "
                  f"Motivos: {F.v(doc.id, 'prioridad', 'motivos')}. Ventanas de diagnóstico: {F.v(doc.id, 'prioridad', 'ventanas_diagnostico')}.</p>"]
        orden = p.get("orden") or []
        if p.get("estado") == "calculada" and orden:
            filas = []
            for j, o in enumerate(orden):
                clases = (o.get("componentes") or {}).get("clases")
                filas.append([F.v(doc.id, "prioridad", "orden", j, "rango"), esc(o["resultado_id"]), F.v(doc.id, "prioridad", "orden", j, "grupo_empate"),
                              _resumen_intervalo(F, doc.id, "prioridad", "orden", j, "W"),
                              F.v(doc.id, "prioridad", "orden", j, "instrucciones_uf"),
                              F.v(doc.id, "prioridad", "orden", j, "energia_j_uf"), F.v(doc.id, "prioridad", "orden", j, "carbono_ug_uf"),
                              esc(fmt(clases)) if clases else '<span class="tenue">—</span>',
                              F.v(doc.id, "prioridad", "orden", j, "criterio_desempate")])
            lienzo = fig.prioridad(d, doc.etiqueta)
            partes.append(figura(lienzo, esc(lienzo.titulo) + ". W es la fracción del CPU del espacio de nombres expuesta a la recomendación (modelada por asignación proporcional a las llamadas).",
                                 fuente_html=F.enlace("prioridad.orden", doc.id, "prioridad", "orden")))
            partes.append(tabla(["Rango", "Recomendación", "Grupo de empate", "W mediana [mín.; máx.]", "Instrucciones/UF (medida)", "Energía J/UF",
                                 "Carbono µg/UF (modelado)", "Clases", "Desempate"], filas, numericas=(0, 2, 4, 5, 6)))
            componentes = [o.get("componentes", {}).get("unidad") for o in orden if (o.get("componentes") or {}).get("unidad")]
            if componentes:
                partes.append(f'<p class="tenue">Componentes del peso: {esc(componentes[0])}.</p>')
        if d.get("hotspots"):
            lienzo = fig.hotspots(d, doc.etiqueta)
            filas = [[esc(h["servicio"]), _resumen_intervalo(F, doc.id, "hotspots", j, "cuota", f=lambda x: num(x * 100, 1) + " %"),
                      "sí" if h.get("en_H") else "no", estado(h.get("etiqueta", "—"), "e-neutro"), esc(", ".join(h.get("recomendaciones") or []) or "—")]
                     for j, h in enumerate(d["hotspots"])]
            partes.append(figura(lienzo, esc(lienzo.titulo) + ".", tabla(["Servicio", "Cuota del CPU", "En H", "Etiqueta", "Recomendaciones"], filas),
                                 F.enlace("hotspots", doc.id, "hotspots")))
        carbono = d.get("carbono")
        if carbono:
            filas = [
                ["Energía por unidad funcional", _resumen_intervalo(F, doc.id, "carbono", "energia_j_uf"), "J/UF", F.v(doc.id, "carbono", "clase_energia")],
                ["Potencia", _resumen_intervalo(F, doc.id, "carbono", "potencia_w"), "W", F.v(doc.id, "carbono", "clase_energia")],
                ["Productividad", _resumen_intervalo(F, doc.id, "carbono", "productividad_uf_s"), "UF/s",
                 F.falta("prioridad", doc.id, "/carbono (clase de la productividad)", "clase metrológica de la productividad: el informe no la declara")],
                ["Carbono operacional", _resumen_intervalo(F, doc.id, "carbono", "operacional_ug_uf"), "µgCO₂e/UF", F.v(doc.id, "carbono", "clase_carbono")],
                ["Carbono incorporado", F.v(doc.id, "carbono", "incorporado_ug_uf"), "µgCO₂e/UF", "—"],
                ["SCI", _resumen_intervalo(F, doc.id, "carbono", "sci_ug_uf"), "µgCO₂e/UF", F.v(doc.id, "carbono", "clase_carbono")],
            ]
            partes.append("<h4>Energía y carbono por unidad funcional</h4>"
                          f"<p>Ventanas: {F.v(doc.id, 'carbono', 'ventanas')}; dominios: {F.v(doc.id, 'carbono', 'dominios')}. "
                          f"Factor: {F.v(doc.id, 'carbono', 'factor', 'valor_g_kwh')} g/kWh ({F.v(doc.id, 'carbono', 'factor', 'tipo')}, "
                          f"{F.v(doc.id, 'carbono', 'factor', 'fuente')}).</p>")
            partes.append(tabla(["Magnitud", "Mediana [mín.; máx.]", "Unidad", "Clase metrológica"], filas, numericas=(1,)))
            sens = carbono.get("sensibilidad_factor") or []
            if sens:
                partes.append("<p>Sensibilidad al factor de emisión (el cambio de factor no es evidencia sobre el diseño):</p>" + tabla(
                    ["Tipo", "Factor g/kWh", "Carbono operacional µg/UF", "Fuente"],
                    [[esc(s.get("tipo")), F.v(doc.id, "carbono", "sensibilidad_factor", j, "valor_g_kwh"),
                      F.v(doc.id, "carbono", "sensibilidad_factor", j, "operacional_ug_uf"), esc(s.get("fuente"))] for j, s in enumerate(sens)], numericas=(1, 2)))
            partes.append(f'<p class="tenue">Frontera: {F.v(doc.id, "carbono", "frontera")}</p>')
        else:
            partes.append('<p class="tenue">El informe no trae bloque de energía y carbono (informe 1.0.0 o sin RAPL en las ventanas de diagnóstico).</p>')
        return "".join(partes)

    return _envoltorio_diag(caso, cuerpo, "prioridad")


# ================================================================ antes y después


def antes_despues(caso, F):
    partes = []
    if caso.pares:
        partes.append("<h3>Diagnósticos antes y después (diferencia estructural)</h3>")
    for par in caso.pares:
        a, b = caso.por_id(par["antes"]), caso.por_id(par["despues"])
        lienzo = fig.aristas_antes_despues(a.datos, b.datos, a.etiqueta, b.etiqueta, par["etiqueta"])
        ea = {r["id"] for r in a.datos["resultados"] if r["estado"] == "emitida"}
        eb = {r["id"] for r in b.datos["resultados"] if r["estado"] == "emitida"}
        texto = (f"<p>Deja de emitirse: {esc(', '.join(sorted(ea - eb)) or 'ninguna')}. Sigue: {esc(', '.join(sorted(ea & eb)) or 'ninguna')}. "
                 f"Aparece: {esc(', '.join(sorted(eb - ea)) or 'ninguna')}.</p>")
        partes.append(f'<section class="bloque"><h4>{esc(par["etiqueta"])}</h4>'
                      + figura(lienzo, esc(lienzo.titulo) + ".", fuente_html=F.enlace(esc(a.etiqueta), a.id, "aristas") + " y " + F.enlace(esc(b.etiqueta), b.id, "aristas"))
                      + texto + "</section>")
    comps = caso.de_tipo("comparacion")
    if not comps and not caso.pares:
        return '<p class="tenue">Este caso no tiene diagnósticos antes y después ni documentos de comparación.</p>'
    for doc in comps:
        partes.append(f'<section class="bloque comparacion" id="cmp-{esc(doc.id)}"><h3>{esc(doc.etiqueta)}</h3>' + _comparacion(caso, F, doc) + "</section>")
    return "".join(partes)


def _comparacion(caso, F, doc):
    d, i = doc.datos, doc.id
    e = d["entradas"]
    partes = []
    informes = {x.sha256: x for x in caso.de_tipo("informe")}
    def informe_txt(sha):
        x = informes.get(sha)
        return f'<a href="#doc-{esc(x.id)}">{esc(x.etiqueta)}</a>' if x else '<span class="tenue">no figura en el caso</span>'
    filas = [
        ["Observación antes", F.v(i, "entradas", "antes", "observacion_sha256", f=lambda v: v[:12]), "Informe antes", F.v(i, "entradas", "antes", "informe_sha256", f=lambda v: v[:12]) + " " + informe_txt(e["antes"].get("informe_sha256"))],
        ["Observación después", F.v(i, "entradas", "despues", "observacion_sha256", f=lambda v: v[:12]), "Informe después", F.v(i, "entradas", "despues", "informe_sha256", f=lambda v: v[:12]) + " " + informe_txt(e["despues"].get("informe_sha256"))],
    ]
    if e.get("registro"):
        filas.append(["Registro de campaña", F.v(i, "entradas", "registro", "archivo") + " " + F.v(i, "entradas", "registro", "sha256", f=lambda v: v[:12]),
                      "Brazos", F.v(i, "entradas", "registro", "brazo_antes") + " → " + F.v(i, "entradas", "registro", "brazo_despues")])
    inter = e.get("intervencion") or {}
    filas.append(["Tratadas", F.v(i, "entradas", "tratadas"), "Estimador y métrica principal",
                  F.v(i, "entradas", "intervencion", "estimador") + " · " + F.v(i, "entradas", "intervencion", "metrica_principal")])
    desviados = [k for k, p in (e.get("parametros") or {}).items() if p.get("desviado")]
    filas.append(["Parámetros desviados", esc(", ".join(desviados) or "ninguno"), "Tolerancia del balance", F.v(i, "entradas", "intervencion", "tolerancia")])
    partes.append('<div class="tabla"><table class="clave-valor"><tbody>' + "".join("<tr>" + "".join(
        f"<th scope=\"row\">{c}</th>" if k % 2 == 0 else f"<td>{c}</td>" for k, c in enumerate(fila)) + "</tr>" for fila in filas) + "</tbody></table></div>")
    if inter.get("declaraciones"):
        partes.append("<p>Declaraciones de control:</p>" + lista([f"<code>{esc(k)}</code>: {F.v(i, 'entradas', 'intervencion', 'declaraciones', k)}" for k in inter["declaraciones"]]))
    if not d["comparable"]["valor"]:
        partes.append("<p><strong>No comparable</strong>: " + F.v(i, "comparable", "motivos") + "</p>")
        return "".join(partes)
    # Postcondición
    partes.append("<h4>Postcondición estructural</h4>")
    for j, pc in enumerate(d.get("postcondiciones") or []):
        cumplida = {True: "cumplida", False: "incumplida", None: "no_evaluable"}[pc.get("cumplida")]
        partes.append(f"<p>{esc(pc['resultado_id'])}: {estado(cumplida)} <span class=\"tenue\">{esc(pc.get('descripcion'))}</span></p>")
        filas = [[esc(t["nombre"]), esc(t["comparador"]), F.v(i, "postcondiciones", j, "terminos", k, "umbral"), F.v(i, "postcondiciones", j, "terminos", k, "valor"),
                  F.v(i, "postcondiciones", j, "terminos", k, "margen"), estado({True: "cumple", False: "no cumple", None: "desconocido"}[t.get("cumple")],
                                                                              {True: "cumplida", False: "incumplida", None: "no_evaluada"}[t.get("cumple")]), esc(t.get("detalle") or "")]
                 for k, t in enumerate(pc.get("terminos") or [])]
        partes.append(tabla(["Término", "Comparador", "Umbral", "Valor", "Margen", "Cumple", "Detalle"], filas, numericas=(2, 3, 4)))
    # Lazo
    lazo = d.get("lazo")
    if lazo:
        partes.append("<h4>Lazo cerrado (rediagnóstico de la observación de después)</h4>")
        partes.append(f"<p>Deja de emitirse: {F.v(i, 'lazo', 'deja_de_emitirse')}. Sigue: {F.v(i, 'lazo', 'sigue')}. Aparece: {F.v(i, 'lazo', 'aparece')}.</p>")
        por_regla = {}
        for k, t in enumerate(lazo.get("transiciones") or []):
            por_regla.setdefault(t["id"].split("|", 1)[0], []).append((k, t))
        filas = [[esc(regla), "<br>".join(f"{esc(t['id'])}: {estado(t['antes'])} → {estado(t['despues'])}" for _, t in ts)] for regla, ts in sorted(por_regla.items())]
        partes.append(f"<details><summary>{len(lazo.get('transiciones') or [])} candidatos cambian de estado</summary>" + tabla(["Regla", "Transiciones"], filas) + "</details>")
    # Controles y guardas
    filas = []
    for k, c in enumerate(d.get("controles") or []):
        filas.append([esc(c["id"]), esc(c.get("aspecto")), estado(c.get("estado")), esc(c.get("origen")), esc(", ".join(c.get("bloquea") or [])),
                      lista([esc(x) for x in c.get("evidencia") or []])])
    partes.append("<h4>Guardas de la comparación y control del anfitrión</h4>" + tabla(["Control", "Aspecto", "Estado", "Origen", "Bloquea", "Evidencia"], filas))
    # Veredicto
    for k, ver in enumerate(d.get("veredictos") or []):
        partes.append(f"<h4>Veredicto · {esc(ver['resultado_id'])}</h4><p>Transformación {estado(ver['transformacion'])}; efecto {estado(ver['efecto'])}"
                      + (f"; impedido por {F.v(i, 'veredictos', k, 'impedido_por')}" if ver.get("impedido_por") else "") + ".</p>"
                      + lista([F.v(i, "veredictos", k, "explicacion", m) for m in range(len(ver.get("explicacion") or []))]))
    efecto = d.get("efecto") or {}
    if efecto.get("marcas"):
        partes.append(f"<p>Marcas del efecto: {F.v(i, 'efecto', 'marcas')}.</p>")
    if efecto.get("motivos"):
        partes.append(f"<p>Motivos: {F.v(i, 'efecto', 'motivos')}.</p>")
    # Balance por servicio
    for k, b in enumerate(efecto.get("balance") or []):
        lienzo = fig.balance(d, k, doc.etiqueta)
        filas = [[esc(s), F.v(i, "efecto", "balance", k, "servicios", s, f=g.porcentaje), "sí" if s in (b.get("afectados") or []) else "no"]
                 for s in sorted(b.get("servicios") or {})]
        partes.append(figura(lienzo, esc(lienzo.titulo) + ". " + esc(b.get("detalle") or ""), tabla(["Servicio", "Cambio relativo", "Afectado"], filas, numericas=(1,)),
                             F.enlace(f"efecto.balance[{k}]", i, "efecto", "balance", k)))
    # Carbono
    carbono = efecto.get("carbono")
    if carbono and carbono.get("niveles"):
        lienzo = fig.carbono_comparacion(d, doc.etiqueta)
        filas = []
        for n, x in sorted(carbono["niveles"].items(), key=lambda kv: float(kv[0])):
            ruta = ("efecto", "carbono", "niveles", n)
            filas.append([esc(n), F.v(i, *ruta, "energia_j_uf_antes"), F.v(i, *ruta, "energia_j_uf_despues"), F.v(i, *ruta, "delta_energia_j_uf"),
                          F.v(i, *ruta, "operacional_ug_uf_antes"), F.v(i, *ruta, "operacional_ug_uf_despues"), F.v(i, *ruta, "delta_operacional_ug_uf"),
                          F.v(i, *ruta, "clase_energia")])
        partes.append(figura(lienzo, esc(lienzo.titulo) + f". Carbono {esc(carbono.get('clase_carbono'))}; atribuible al diseño: {fmt(carbono.get('atribuible_al_diseno'))}. {esc(carbono.get('nota') or '')}",
                             tabla(["Nivel", "Energía antes J/UF", "Después", "Δ", "Carbono antes µg/UF", "Después", "Δ", "Clase de la energía"], filas, numericas=range(1, 7)),
                             F.enlace("efecto.carbono", i, "efecto", "carbono")))
        if carbono.get("motivos"):
            partes.append(f"<p class=\"tenue\">Motivos: {F.v(i, 'efecto', 'carbono', 'motivos')}</p>")
    elif efecto.get("carbono") is None:
        partes.append('<p class="tenue">Sin carbono: la comparación no trae energía medida.</p>')
    return "".join(partes)


# ================================================================ campañas


def campanas(caso, F):
    registros = caso.de_tipo("registro_campana")
    if not registros:
        return '<p class="tenue">Este caso no tiene registros de campaña.</p>'
    partes = []
    for reg in registros:
        comp = next((c for c in caso.de_tipo("comparacion") if c.meta.get("registro") == reg.id), None)
        e = (comp.datos.get("entradas") or {}).get("registro") if comp else None
        datos = ad.campana(reg, e.get("brazo_antes") if e else None, e.get("brazo_despues") if e else None)
        rotulos = reg.meta.get("brazos") or {}
        rot = (rotulos.get(datos["antes"], datos["antes"]), rotulos.get(datos["despues"], datos["despues"]))
        partes.append(f'<section class="bloque" id="camp-{esc(reg.id)}"><h3>{esc(reg.etiqueta)}</h3>')
        partes.append(f"<p>Brazos: {esc(datos['antes'])} = {esc(rot[0])}, {esc(datos['despues'])} = {esc(rot[1])}. Niveles con bloques completos: "
                      f"{esc(', '.join(map(str, datos['niveles'])))}. Documento de comparación: "
                      + (f'<a href="#cmp-{esc(comp.id)}">{esc(comp.etiqueta)}</a>' if comp else '<span class="ausente">ninguno</span>') + ".</p>")
        # Efectos con su intervalo
        if comp and (comp.datos.get("efecto") or {}).get("metricas"):
            niveles = sorted({str(m["nivel"]) for m in comp.datos["efecto"]["metricas"]}, key=float)
            for nivel in niveles:
                lienzo = fig.efectos(comp.datos, nivel, reg.etiqueta)
                filas = []
                for k, m in enumerate(comp.datos["efecto"]["metricas"]):
                    if str(m["nivel"]) != nivel:
                        continue
                    ruta = ("efecto", "metricas", k)
                    filas.append([esc(m["descripcion"]) + (" <strong>(principal)</strong>" if m["id"] == comp.datos["efecto"].get("metrica_principal") else ""),
                                  esc(m.get("clase")), esc(m.get("rol")), F.v(comp.id, *ruta, "n"), F.v(comp.id, *ruta, "antes"), F.v(comp.id, *ruta, "despues"),
                                  F.v(comp.id, *ruta, "relativo", f=g.porcentaje),
                                  F.v(comp.id, *ruta, "ic95_relativo", f=lambda v: f"[{g.porcentaje(v[0])}; {g.porcentaje(v[1])}]" if v else "sin IC"),
                                  F.v(comp.id, *ruta, "p"), F.v(comp.id, *ruta, "p_holm"), esc(m.get("sentido") or ""), esc(m.get("unidad") or "")])
                partes.append(figura(lienzo, esc(lienzo.titulo) + ". Solo la métrica principal lleva p ajustada por Holm; las demás son descriptivas.",
                                     tabla(["Métrica", "Clase", "Rol", "n", "Antes", "Después", "Relativo", "IC 95 %", "p", "p de Holm", "Sentido", "Unidad"], filas, numericas=range(3, 10)),
                                     F.enlace("efecto.metricas", comp.id, "efecto", "metricas")))
        elif comp:
            partes.append(F.falta("campañas", comp.id, "/efecto/metricas", "efectos con intervalo"))
        # Diferencias por bloque
        for metrica in reg.meta.get("metricas_bloque") or []:
            if not datos["bloques"].get(metrica["clave"]):
                partes.append(F.falta("campañas", reg.id, f"métrica por ventana {metrica['clave']}", "diferencias por bloque"))
                continue
            marcas = None
            if comp:
                marcas = _hl_de(comp.datos, metrica)
            lienzo = fig.bloques(datos, metrica, rot, marcas)
            filas = [[esc(n), esc(f["block"]), esc(f.get("fase") or "—"), num(f["a"] * metrica.get("escala", 1), 4), num(f["b"] * metrica.get("escala", 1), 4),
                      num(f["diff"] * metrica.get("escala", 1), 4, True)] for n, fs in sorted(datos["bloques"][metrica["clave"]].items()) for f in fs]
            partes.append(figura(lienzo, esc(lienzo.titulo) + ".", tabla(["Nivel", "Bloque", "Fase", rot[0], rot[1], "Diferencia"], filas, numericas=(3, 4, 5)),
                                 F.enlace(f"ventanas del registro ({esc(metrica['clave'])})", reg.id, "steps")))
        # Validez de ventanas
        perdidas = ", ".join(f"{esc(b)} ({esc(rotulos.get(b, b))}) {n}" for b, n in sorted(datos["perdidas"].items(), key=lambda kv: str(kv[0])))
        partes.append(f"<h4>Validez de las ventanas</h4><p>{datos['total_ventanas'] - sum(datos['perdidas'].values())} de {datos['total_ventanas']} ventanas de bloque válidas; "
                      f"inválidas por brazo: {perdidas or 'ninguna'}.</p>")
        for nivel in sorted(datos["validez"]):
            lienzo = fig.validez(datos, nivel, rotulos)
            partes.append(figura(lienzo, esc(lienzo.titulo) + ". Un bloque entra en el contraste con dos ventanas válidas de cada brazo.",
                                 fuente_html=F.enlace("steps[].attempts[].valid y reasons", reg.id, "steps")))
        if datos["invalidas"]:
            filas = [[F.enlace(esc(x["paso"]), reg.id, "steps", x["paso"]), esc(x["nivel"]), esc(x["bloque"]), esc(x["posicion"]), esc(x["brazo"]),
                      lista([f"intento {k + 1}: " + esc("; ".join(a["motivos"]) or ("válido" if a["valida"] else "sin motivo registrado")) for k, a in enumerate(x["intentos"])])]
                     for x in datos["invalidas"]]
            partes.append("<details><summary>Ventanas inválidas y su motivo</summary>" + tabla(["Ventana", "Nivel", "Bloque", "Posición", "Brazo", "Motivos por intento"], filas) + "</details>")
        # Potencia, productividad y energía por unidad, por separado
        for metrica in reg.meta.get("metricas_ventana") or []:
            if not datos["ventanas"].get(metrica["clave"]):
                partes.append(F.falta("campañas", reg.id, f"métrica por ventana {metrica['clave']}", metrica["etiqueta"]))
                continue
            lienzo = fig.ventanas(datos, metrica, rotulos)
            partes.append(figura(lienzo, esc(lienzo.titulo) + ". Mediana descriptiva de las ventanas usadas en el contraste; no es un efecto estimado.",
                                 fuente_html=F.enlace(f"ventanas del registro ({esc(metrica['clave'])})", reg.id, "steps")))
        partes.append('<p class="tenue">Potencia estadística: el registro y la comparación no la traen; las campañas declaran su diseño en sus protocolos.</p>')
        F.falta("campañas", reg.id, "(potencia estadística)", "potencia estadística del diseño: ningún documento la registra")
        partes.append("</section>")
    return "".join(partes)


def _hl_de(comparacion, metrica):
    """{nivel: HL} de la métrica de la comparación que el manifiesto asocia (``metrica``) a la del registro."""
    salida = {}
    if not metrica.get("metrica"):
        return salida
    for m in (comparacion.get("efecto") or {}).get("metricas") or []:
        if m["id"] == metrica["metrica"]:
            hl = (m.get("detalle") or {}).get("hl")
            if hl is not None:
                salida[str(m["nivel"])] = hl
    return salida


# ================================================================ sensibilidad


def sensibilidad(caso, F):
    docs = caso.de_tipo("sensibilidad")
    if not docs:
        return '<p class="tenue">Este caso no tiene documento de sensibilidad.</p>'
    partes = []
    for doc in docs:
        d, i = doc.datos, doc.id
        partes.append(f'<section class="bloque"><h3>{esc(doc.etiqueta)}</h3>')
        partes.append(f"<p>Con los valores inscritos se emiten {F.v(i, 'inscrito', 'emitidas')} ({F.v(i, 'inscrito', 'candidatos')} candidatos). "
                      f"Catálogo {F.v(i, 'catalogo', 'version')} ({F.v(i, 'catalogo', 'sha256', f=lambda v: v[:12])}).</p>")
        lienzo, _ = fig.sensibilidad_conteos(d, doc.etiqueta)
        filas = []
        for k, p in enumerate(d["parametros"]):
            celdas = []
            for j, v in enumerate(p["valores"]):
                cambio = []
                if v.get("aparecen"):
                    cambio.append("aparecen " + ", ".join(v["aparecen"]))
                if v.get("desaparecen"):
                    cambio.append("desaparecen " + ", ".join(v["desaparecen"]))
                celdas.append(f"{'<strong>' if v.get('inscrito') else ''}{F.v(i, 'parametros', k, 'valores', j, 'valor')}{'</strong>' if v.get('inscrito') else ''}: "
                              f"{len(v.get('emitidas') or [])} emitidas" + (f" ({esc('; '.join(cambio))})" if cambio else ""))
            filas.append([esc(p["id"]), F.v(i, "parametros", k, "inscrito"), "<br>".join(celdas)])
        partes.append(figura(lienzo, esc(lienzo.titulo) + ".", None, F.enlace("parametros[].valores", i, "parametros")))
        partes.append(tabla(["Parámetro", "Inscrito", "Valores de la rejilla: emitidas y cambios"], filas))
        for k, par in enumerate(d.get("pares") or []):
            filas = [[esc(", ".join(f"{a} = {b}" for a, b in c["valores"].items())), F.v(i, "pares", k, "celdas", j, "emitidas", f=lambda v: str(len(v))),
                      esc("; ".join(filter(None, ["aparecen " + ", ".join(c.get("aparecen") or []) if c.get("aparecen") else "",
                                                  "desaparecen " + ", ".join(c.get("desaparecen") or []) if c.get("desaparecen") else ""])) or "sin cambios")]
                     for j, c in enumerate(par["celdas"])]
            partes.append(f"<details><summary>Par {esc(' × '.join(par['parametros']))}</summary>" + tabla(["Valores", "Emitidas", "Cambios"], filas, numericas=(1,)) + "</details>")
        if (d.get("linea_base_k") or {}).get("por_k"):
            lienzo = fig.linea_base_k(d, doc.etiqueta)
            partes.append(figura(lienzo, esc(lienzo.titulo) + ". La línea base k/n cambia con k; las emisiones del catálogo no dependen de k.",
                                 fuente_html=F.enlace("linea_base_k.por_k", i, "linea_base_k", "por_k")))
        if d.get("advertencias"):
            partes.append("<p>Advertencias:</p>" + lista([F.v(i, "advertencias", k) for k in range(len(d["advertencias"]))]))
        partes.append("</section>")
    return "".join(partes)


# ================================================================ trazabilidad


def trazabilidad(caso, F, version_visor):
    partes = [f"<p>Manifiesto <code>{esc(caso.manifiesto.name)}</code>, SHA-256 <code>{esc(caso.sha256_manifiesto)}</code>. "
              f"Generado por el visor {esc(version_visor)}. Cada cifra enlaza con la fila de su documento (ruta y huella); su texto emergente da el documento y el campo como puntero JSON (RFC 6901).</p>"]
    filas = []
    for doc in caso.documentos:
        d = doc.datos if isinstance(doc.datos, dict) else {}
        esquema = d.get("esquema") or d.get("tipo") or "—"
        cat = (d.get("entradas") or {}).get("catalogo") or d.get("catalogo") or {}
        plat = (d.get("entradas") or {}).get("plataforma") or {}
        grupos = {}
        for u in F.usados[doc.id]:
            trozos = u.split("/")
            clave = "/".join(trozos[:2]) or "/"
            grupos[clave] = grupos.get(clave, 0) + 1
        total = sum(grupos.values())
        detalle = (f"<details><summary>{total} campos mostrados</summary><ul class=\"punteros\">"
                   + "".join(f"<li><code>{esc(k)}</code> · {n}</li>" for k, n in sorted(grupos.items())) + "</ul></details>") if total else '<span class="tenue">ningún campo mostrado</span>'
        filas.append([
            f'<span id="doc-{esc(doc.id)}"></span><strong>{esc(doc.etiqueta)}</strong><br><code>{esc(doc.id)}</code>',
            esc(NOMBRE_TIPO[doc.tipo]), f"<code>{esc(doc.ruta)}</code>", f'<code class="huella">{esc(doc.sha256)}</code>', num(doc.bytes, 0),
            esc(f"{esquema} {doc.version or ''}".strip()),
            esc(f"{cat.get('version', '')} {str(cat.get('sha256', ''))[:12]}".strip() or "—"),
            esc(f"{plat.get('version', '')} {str(plat.get('commit') or '')[:12]}".strip() or "—"),
            (esc(doc.nota) + "<br>" if doc.nota else "") + ("Avisos: " + esc("; ".join(doc.avisos)) + "<br>" if doc.avisos else "") + detalle,
        ])
    partes.append("<h3>Documentos del caso (huellas verificadas al generar)</h3>")
    partes.append(tabla(["Documento", "Tipo", "Ruta", "SHA-256", "Bytes", "Esquema", "Catálogo", "Plataforma", "Notas y campos"], filas, "trazas", numericas=(4,)))
    # Versiones del catálogo y enmiendas
    cat = _catalogo(caso)
    partes.append("<h3>Catálogo, enmiendas y parámetros</h3>")
    if cat:
        huellas = {}
        for doc in caso.documentos:
            c = ((doc.datos.get("entradas") or {}).get("catalogo") if isinstance(doc.datos, dict) else None) or (doc.datos.get("catalogo") if isinstance(doc.datos, dict) and doc.tipo == "sensibilidad" else None)
            if isinstance(c, dict) and c.get("sha256"):
                huellas.setdefault(c["sha256"], []).append(doc.etiqueta)
        filas = [[f"<code>{esc(h[:12])}</code>", "sí" if h == cat.sha256 else "no", esc("; ".join(etiquetas))] for h, etiquetas in sorted(huellas.items())]
        partes.append(f"<p>Catálogo del caso: versión {F.v(cat.id, 'version')}, SHA-256 <code>{esc(cat.sha256[:12])}</code>, inscrito el "
                      f"{F.v(cat.id, 'inscripcion', 'fecha')} (commit {F.v(cat.id, 'inscripcion', 'commit')}).</p>")
        partes.append(tabla(["Huella del catálogo usada", "Coincide con el del caso", "Documentos"], filas))
        enm = cat.datos.get("enmiendas") or []
        partes.append(f"<details><summary>{len(enm)} enmiendas del catálogo</summary>" + tabla(
            ["Id", "Fecha", "Qué cambia", "Efecto"],
            [[F.v(cat.id, "enmiendas", k, "id"), esc(x.get("fecha")), esc(x.get("que_cambia")), esc(x.get("efecto"))] for k, x in enumerate(enm)]) + "</details>")
    else:
        partes.append(F.falta("trazabilidad", "—", "(catálogo)", "el caso no incluye el catálogo"))
    filas = []
    for doc in caso.documentos:
        if not isinstance(doc.datos, dict):
            continue
        entradas = doc.datos.get("entradas") or {}
        for pid, p in (entradas.get("parametros") or {}).items():
            if p.get("desviado"):
                filas.append([esc(doc.etiqueta), esc(pid), F.v(doc.id, "entradas", "parametros", pid, "valor"), F.v(doc.id, "entradas", "parametros", pid, "inscrito")])
        enm_doc = entradas.get("enmiendas_aplicadas")
        if enm_doc is not None and cat:
            faltan = [x.get("id") for x in cat.datos.get("enmiendas") or [] if x.get("id") not in enm_doc]
            if faltan:
                filas.append([esc(doc.etiqueta), "enmiendas", esc("aplicadas: " + ", ".join(enm_doc)), esc("del catálogo no aplicadas: " + ", ".join(faltan))])
    partes.append("<h4>Parámetros desviados y enmiendas no aplicadas</h4>" + (tabla(["Documento", "Parámetro", "Valor usado", "Inscrito"], filas) if filas else '<p>Ninguno: todos los documentos usan los valores inscritos.</p>'))
    if caso.principal:
        doc = caso.por_id(caso.principal)
        params = (doc.datos.get("entradas") or {}).get("parametros") or {}
        partes.append(f"<details><summary>Parámetros efectivos de {esc(doc.etiqueta)}</summary>" + tabla(
            ["Parámetro", "Valor", "Inscrito", "En la rejilla"],
            [[esc(k), F.v(doc.id, "entradas", "parametros", k, "valor"), F.v(doc.id, "entradas", "parametros", k, "inscrito"), esc(fmt(p.get("en_rejilla")))] for k, p in params.items()]) + "</details>")
    return "".join(partes)


def ausentes(F):
    if not F.ausentes:
        return "<p>Ninguna vista echó en falta un dato.</p>"
    return tabla(["Vista", "Documento", "Campo", "Qué se necesitaba"],
                 [[esc(v), f'<a href="#doc-{esc(d)}">{esc(d)}</a>' if d in F.docs else esc(d), f"<code>{esc(c)}</code>", esc(n)] for v, d, c, n in F.ausentes])
