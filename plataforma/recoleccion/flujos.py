"""Los tres modos de ``plataforma recolectar``: archivos ya capturados, registro del arnés y en vivo.

Cada modo reúne las ``Partes`` de una observación y las escribe con ``construir.escribir``. Devuelven
``(ObservacionLeida, avisos)``.
"""

from pathlib import Path

if __package__ and "." in __package__:
    from ..modelo import archivos
    from ..modelo.procedencia import commit_actual
    from ..modelo.tipos import ErrorDeValidacion
else:
    from modelo import archivos
    from modelo.procedencia import commit_actual
    from modelo.tipos import ErrorDeValidacion

from . import arnes, manifiestos, prometheus, vivo
from .construir import FuenteArchivo, FuenteTrazas, Partes, escribir
from .declaraciones import leer_declaraciones
from .trazas import cargar, leer_archivo


def ventana_texto(texto):
    """«id:tramo:inicio_us:fin_us[:trazado]» → ventana (forma JSON)."""
    partes = texto.split(":")
    if len(partes) not in (4, 5):
        raise ErrorDeValidacion(f"se espera id:tramo:inicio_us:fin_us[:sin_trazado], no {texto!r}", "--ventana", categoria="formato")
    try:
        inicio, fin = int(partes[2]), int(partes[3])
    except ValueError:
        raise ErrorDeValidacion(f"inicio y fin en µs enteros, no {texto!r}", "--ventana", categoria="formato") from None
    return {"id": partes[0], "tramo": partes[1], "inicio_us": inicio, "fin_us": fin, "trazado": not (len(partes) == 5 and partes[4] == "sin_trazado")}


def manifiesto_texto(texto):
    """«[VENTANA,VENTANA:]ARCHIVO» → (ventanas, ruta)."""
    if ":" in texto and not Path(texto).exists():
        ventanas, _, ruta = texto.partition(":")
        return [v for v in ventanas.split(",") if v], Path(ruta)
    return [], Path(texto)


def ventana_de_carga(lectura, carga_us, ident, trazado=True, avisos=None):
    """La meseta de un censo: su intervalo de carga ``[inicio, fin)``, alargado si hace falta hasta cubrir
    los spans de las trazas que empezaron dentro de él (un pedido que empezó con carga es de la carga)."""
    inicio, fin = int(carga_us[0]), int(carga_us[1])
    if fin <= inicio:
        raise ErrorDeValidacion(f"intervalo de carga vacío {carga_us}", "carga_us", categoria="dato")
    por_traza = {}
    for crudo in lectura.crudos:
        por_traza.setdefault(crudo["traza"], []).append(crudo["inicio_us"])
    ultimo = max((max(inicios) for inicios in por_traza.values() if inicio <= min(inicios) < fin), default=None)
    if ultimo is not None and ultimo >= fin:
        if avisos is not None:
            avisos.append(f"{ident}: la meseta se alarga {ultimo + 1 - fin} µs tras el fin de la carga para cubrir las trazas que empezaron dentro")
        fin = ultimo + 1
    return {"id": ident, "tramo": "meseta", "inicio_us": inicio, "fin_us": fin, "trazado": trazado}


def ventana_que_cubre(partes_trazas, ident="meseta", trazado=True):
    """Una meseta que cubre todos los spans leídos: [primer inicio, último inicio + 1)."""
    inicios = [c["inicio_us"] for fuente in partes_trazas for c in fuente.lectura.crudos]
    if not inicios:
        raise ErrorDeValidacion("no hay spans con los que delimitar la ventana; dé --ventana", "--ventana", categoria="dato")
    return {"id": ident, "tramo": "meseta", "inicio_us": min(inicios), "fin_us": max(inicios) + 1, "trazado": trazado}


def _manifiestos(partes, entradas, declaracion, destino):
    """Añade los manifiestos de ``[(ventanas, ruta)]``; devuelve los límites de CPU por servicio o None."""
    if not entradas:
        return None
    volcados = []
    for ventanas, ruta in entradas:
        try:
            volcados.append((ventanas, cargar(ruta)))
        except ErrorDeValidacion as exc:
            raise exc.en(archivo=ruta) from None
    try:
        documento, limites = manifiestos.manifiestos(volcados, declaracion.alias_servicios or {})
        partes.digests = manifiestos.digests(volcados, declaracion.alias_servicios or {})
    except ErrorDeValidacion as exc:
        raise exc.en(archivo=entradas[0][1]) from None
    if len(entradas) == 1:
        partes.manifiestos_archivo = entradas[0][1]
    else:
        indice = Path(destino) / "fuentes" / "manifiestos.json"
        indice.parent.mkdir(parents=True, exist_ok=True)
        archivos.escribir_json(
            indice,
            {"volcados": [{"archivo": Path(ruta).name, "sha256": archivos.sha256_de_archivo(ruta), "ventanas": ventanas} for ventanas, ruta in entradas]},
        )
        partes.manifiestos_archivo = indice
    for i, (ventanas, ruta) in enumerate(entradas):
        partes.otras.append(FuenteArchivo(id=f"manifiestos-{i + 1}" if len(entradas) > 1 else "manifiestos", tipo="manifiestos", archivo=Path(ruta), consulta=",".join(ventanas) or None))
    conocidas = {v["id"] for v in partes.ventanas}
    for asignacion in documento["asignaciones"]:
        asignacion["ventanas"] = [v for v in asignacion["ventanas"] if v in conocidas]
    for despliegue in documento["despliegues"]:
        despliegue["replicas_por_ventana"] = {v: r for v, r in despliegue["replicas_por_ventana"].items() if v in conocidas}
    partes.manifiestos = documento
    return limites


def _prometheus(partes, ruta, asignaciones=None):
    captura, _ = archivos.leer_json(ruta)
    bordes = {v["id"]: (v["inicio_us"] / 1e6, v["fin_us"] / 1e6) for v in partes.ventanas if v["tramo"] in ("meseta", "silencio", "reposo")}
    partes.metricas.extend(prometheus.metricas(captura, bordes, asignaciones))
    partes.otras.append(FuenteArchivo(id="prometheus", tipo="prometheus", archivo=Path(ruta), consulta=" | ".join(prometheus.consultas(partes.namespace or "?"))))


def _commit_de(ruta):
    """Último commit que tocó un archivo del repositorio, o None."""
    import subprocess

    try:
        resultado = subprocess.run(["git", "log", "-n1", "--format=%H", "--", str(Path(ruta).resolve())], cwd=Path(ruta).resolve().parent, capture_output=True, text=True, timeout=10, check=False)
    except (OSError, subprocess.SubprocessError):
        return None
    commit = resultado.stdout.strip()
    return commit if resultado.returncode == 0 and commit else None


def desde_archivos(destino, ruta_declaraciones, trazas=(), limite=None, ventanas=(), manifiestos_=(), captura_prometheus=None, namespace=None, consulta=None):
    """Observación desde volcados de trazas ya capturados (``[(formato o None, ruta)]``)."""
    declaracion, _ = leer_declaraciones(ruta_declaraciones)
    partes = Partes(namespace=namespace)
    for i, (formato, ruta) in enumerate(trazas):
        lectura = leer_archivo(ruta, formato, limite=limite, consulta=consulta)
        partes.trazas.append(FuenteTrazas(id=f"{lectura.formato}-{i + 1}" if len(trazas) > 1 else lectura.formato, lectura=lectura, archivo=Path(ruta)))
    partes.ventanas = list(ventanas) or ([ventana_que_cubre(partes.trazas)] if partes.trazas else [])
    limites = _manifiestos(partes, list(manifiestos_), declaracion, destino)
    partes.imagenes = arnes.imagenes([], partes.digests)
    if captura_prometheus:
        _prometheus(partes, captura_prometheus, (partes.manifiestos or {}).get("asignaciones"))
    if limites is not None:
        partes.avisos.append("límites de CPU tomados de los manifiestos")
    return escribir(destino, partes, declaracion, ruta_declaraciones)


def _archivo_del_registro(nombre, sha, base, campo, ruta_registro):
    """Ruta de un archivo que el registro nombra (relativo a su directorio), con su huella comprobada."""
    ruta = Path(base) / nombre
    if not ruta.is_file():
        raise ErrorDeValidacion(f"no existe {nombre}, que el registro nombra", campo, ruta_registro, categoria="formato")
    if sha and archivos.sha256_de_archivo(ruta) != sha:
        raise ErrorDeValidacion(f"{nombre} no coincide con el sha256 del registro", campo, ruta_registro, categoria="huella")
    return ruta


def manifiestos_del_registro(filas, base, ruta_registro, dados=()):
    """[(ventanas, ruta)]: los volcados de apertura y cierre de cada fila (``manifiestos``), tras los dados a mano.

    Un volcado ya dado a mano conserva sus ventanas; los del registro se atan a la ventana de su fila.
    """
    entradas = list(dados)
    vistos = {Path(r).resolve() for _, r in entradas}
    for sid, fila in filas:
        for borde in ("apertura", "cierre"):
            volcado = (fila.get("manifiestos") or {}).get(borde)
            if not isinstance(volcado, dict) or not volcado.get("archivo"):
                continue
            ruta = _archivo_del_registro(volcado["archivo"], volcado.get("sha256"), base, f"steps.{sid}.manifiestos.{borde}.archivo", ruta_registro)
            if ruta.resolve() in vistos:
                continue
            vistos.add(ruta.resolve())
            entradas.append(([sid], ruta))
    return entradas


def precondiciones_del_registro(registro, base, ruta_registro):
    """El registro de precondiciones que nombra la cabecera (``meta.precondiciones_archivo``), o None."""
    archivo = registro["meta"].get("precondiciones_archivo")
    if not isinstance(archivo, dict) or not archivo.get("archivo"):
        return None
    ruta = _archivo_del_registro(archivo["archivo"], archivo.get("sha256"), base, "meta.precondiciones_archivo.archivo", ruta_registro)
    return archivos.leer_json(ruta)[0]


def desde_arnes(
    destino,
    ruta_declaraciones,
    ruta_registro,
    brazo=None,
    nivel=None,
    pasos=None,
    incluir_invalidas=False,
    reposo=False,
    censo=None,
    trazas_censo=None,
    limite=None,
    solo_censo=False,
    ruta_protocolo=None,
    ruta_precondiciones=None,
    manifiestos_=(),
):
    """Observación desde un registro del arnés: sus ventanas medidas y, si se da, un censo con su volcado.

    Lo que el registro nombra se lee sin repetirlo en la línea de comandos: el volcado del censo con su
    consulta, su límite y su huella (``--trazas`` y ``--limite`` lo sustituyen), los volcados de
    manifiestos de cada ventana y el registro de precondiciones de la cabecera.
    """
    declaracion, _ = leer_declaraciones(ruta_declaraciones)
    registro, _ = arnes.leer_registro(ruta_registro)
    base = Path(ruta_registro).resolve().parent
    filas = [] if solo_censo else arnes.ventanas_medidas(registro, brazo, nivel, pasos, incluir_invalidas)
    idle = arnes.reposos(registro) if reposo and not solo_censo else []
    if not filas and censo is None:
        raise ErrorDeValidacion("ninguna ventana del registro cumple los filtros (brazo, nivel, pasos, validez)", "steps", ruta_registro, categoria="dato")
    partes = Partes()
    partes.ventanas = arnes.ventanas(registro, filas, idle)
    partes.namespace = next((f.get("namespace") for _, f in filas if f.get("namespace")), None)
    partes.conteo_externo = arnes.conteo_externo(filas, base, partes.avisos)
    if ruta_precondiciones:
        precondiciones = archivos.leer_json(ruta_precondiciones)[0]
    else:
        precondiciones = precondiciones_del_registro(registro, base, ruta_registro)
    partes.anfitrion, avisos = arnes.anfitrion(registro, filas, precondiciones)
    partes.avisos.extend(avisos)
    resumen = arnes.censo(registro, censo) if censo is not None else None
    sistema = arnes.sistema_registrado(registro, resumen)
    if sistema is not None and sistema != declaracion.sistema:
        partes.avisos.append(f"el registro es del sistema {sistema!r} y las declaraciones de {declaracion.sistema!r}: la observación lleva el de las declaraciones")
    partes.carga = arnes.carga(registro, filas, resumen, partes.avisos) if filas or resumen is not None else None
    protocolo_sha = archivos.sha256_de_archivo(ruta_protocolo) if ruta_protocolo else None
    partes.protocolo = arnes.protocolo(
        registro, filas, archivo=Path(ruta_protocolo).as_posix() if ruta_protocolo else None, sha256=protocolo_sha, commit=_commit_de(ruta_protocolo) if ruta_protocolo else None
    )
    if resumen is not None:
        _censo(partes, registro, resumen, censo, trazas_censo, limite, base, ruta_registro)
    limites = _manifiestos(partes, manifiestos_del_registro(filas, base, ruta_registro, manifiestos_), declaracion, destino)
    partes.imagenes = arnes.imagenes(filas, partes.digests)
    partes.metricas = arnes.metricas(filas, limites)
    partes.energia = arnes.energia(filas)
    if filas:
        for tipo in ("cgroup", "rapl", "perf"):
            partes.otras.append(FuenteArchivo(id=f"arnes-{tipo}", tipo=tipo, archivo=Path(ruta_registro), consulta=", ".join(sid for sid, _ in filas)))
    return escribir(destino, partes, declaracion, ruta_declaraciones)


def _censo(partes, registro, resumen, censo, trazas_censo, limite, base, ruta_registro):
    """Añade la fuente de trazas del censo, su meseta y su conteo externo."""
    registrado = resumen.get("archivo_trazas")
    sha = resumen.get("sha256_trazas")
    if trazas_censo is None:
        if not registrado:
            raise ErrorDeValidacion(
                f"el registro no guarda las trazas del censo {censo!r}: dé el volcado de Jaeger con --trazas", "--trazas", ruta_registro, categoria="dato"
            )
        trazas_censo = _archivo_del_registro(registrado, sha, base, f"steps.{censo}.archivo_trazas", ruta_registro)
    elif sha and archivos.sha256_de_archivo(trazas_censo) != sha:
        partes.avisos.append(f"{censo}: el volcado dado con --trazas no es el que registra el censo ({registrado}, sha256 {sha[:12]})")
    limite_registrado = resumen.get("limite")
    if limite is not None and isinstance(limite_registrado, int) and limite != limite_registrado:
        partes.avisos.append(f"{censo}: --limite {limite} distinto del límite registrado de la consulta ({limite_registrado}); vale --limite")
    if limite is None and isinstance(limite_registrado, int) and not isinstance(limite_registrado, bool):
        limite = limite_registrado
    consultas = resumen.get("consultas")
    consultas = list(consultas) if isinstance(consultas, list) and len(consultas) > 1 and all(isinstance(c, str) for c in consultas) else None
    lectura = leer_archivo(trazas_censo, limite=limite, consulta=None if consultas else resumen.get("consulta"))
    lectura.truncada = lectura.truncada or resumen.get("truncado") is True
    carga_us = resumen.get("carga_us")
    con_carga = isinstance(carga_us, list) and len(carga_us) == 2 and all(isinstance(x, int) and not isinstance(x, bool) for x in carga_us)
    partes.trazas.append(FuenteTrazas(id=f"jaeger-{censo}", lectura=lectura, archivo=Path(trazas_censo), solo_en_ventanas=con_carga, consultas=consultas))
    if con_carga:
        ventana = ventana_de_carga(lectura, carga_us, censo, trazado=resumen.get("tracing", True) is not False, avisos=partes.avisos)
    else:
        ventana = ventana_que_cubre(partes.trazas, ident=censo)
    partes.ventanas = sorted(partes.ventanas + [ventana], key=lambda v: v["inicio_us"])
    if isinstance(resumen.get("pedidos_admitidos"), int):
        partes.conteo_externo.append({"ventana": censo, "conteo": resumen["pedidos_admitidos"], "fuente": "generador"})
    partes.namespace = partes.namespace or resumen.get("ns")
    if partes.protocolo.get("id") is None:
        partes.protocolo["id"] = (registro["meta"].get("params") or {}).get("nombre")


def en_vivo(destino, ruta_declaraciones, jaeger, servicios, inicio_us, fin_us, limite, ventanas=(), prometheus_base=None, namespace=None, manifiestos_=()):
    """Observación consultando Jaeger (y Prometheus) en vivo; las respuestas crudas quedan en ``destino/fuentes``."""
    declaracion, _ = leer_declaraciones(ruta_declaraciones)
    carpeta = Path(destino) / "fuentes"
    partes = Partes(namespace=namespace)
    for servicio in servicios:
        ruta, lectura = vivo.jaeger(jaeger, servicio, inicio_us, fin_us, limite, carpeta)
        partes.trazas.append(FuenteTrazas(id=f"jaeger-{servicio}", lectura=lectura, archivo=ruta))
    partes.ventanas = list(ventanas) or [{"id": "meseta", "tramo": "meseta", "inicio_us": inicio_us, "fin_us": fin_us, "trazado": True}]
    _manifiestos(partes, list(manifiestos_), declaracion, destino)
    partes.imagenes = arnes.imagenes([], partes.digests)
    if prometheus_base:
        if not namespace:
            raise ErrorDeValidacion("la consulta a Prometheus necesita el espacio de nombres", "--namespace", categoria="formato")
        bordes = {v["id"]: (v["inicio_us"] / 1e6, v["fin_us"] / 1e6) for v in partes.ventanas if v["tramo"] in ("meseta", "silencio", "reposo")}
        ruta = vivo.captura_prometheus(prometheus_base, namespace, bordes, carpeta)
        _prometheus(partes, ruta, (partes.manifiestos or {}).get("asignaciones"))
    return escribir(destino, partes, declaracion, ruta_declaraciones)


def resumen(leida, avisos):
    """Texto breve de lo escrito, para la línea de comandos."""
    documento = leida.documento
    lineas = [f"Observación {documento.version} ({leida.sha256[:12]}): {len(leida.spans)} spans, {len(leida.metricas)} métricas, {len(leida.energia)} registros de energía, {len(documento.ventanas)} ventanas"]
    for fuente in documento.fuentes:
        estado = "truncada" if fuente.truncada else "completa"
        descartes = ", ".join(f"{k} {v}" for k, v in fuente.descartes.items()) or "ninguno"
        lineas.append(f"  fuente {fuente.id} ({fuente.tipo}, {estado}, límite {fuente.limite}): {fuente.archivo} sha256 {fuente.sha256[:12]}; descartes: {descartes}")
    lineas += [f"Aviso: {a}" for a in avisos]
    return "\n".join(lineas)


__all__ = ["desde_archivos", "desde_arnes", "en_vivo", "resumen", "ventana_texto", "manifiesto_texto"]
