"""B1: análisis inscrito (protocoloB1.md §5–§6), estructural, de los censos con tamaños gRPC de Online Boutique.

    python3 plataforma/entorno/analisis_b1.py --versionar DIR  # captura de DIR (registro anonimizado, volcados de Jaeger,
                                                               # manifiestos y precondiciones) a documentacion/solucion, y b1Resultados.json
    python3 plataforma/entorno/analisis_b1.py                  # recalcula b1Resultados.json desde lo versionado
    python3 plataforma/entorno/analisis_b1.py --check          # comprueba que el archivo versionado coincide

Sin energía ni CPU. Como en S1 (`analisis_s1.py`), rehace en un directorio temporal la disposición de la captura
desde lo versionado y, para cada celda de diagnóstico (`diag-*`), ejecuta `plataforma recolectar arnes` (el censo
con su silencio trazado) y `plataforma diagnosticar --json` con `declaraciones/online-boutique.json`. Informa:

- §5, validez por celda: todos los viajes admitidos (arranque incluido), Jaeger sin reinicios, cobertura de los
  spans servidor de `productcatalogservice` frente a los spans cliente que lo llaman en 1 ± 0,05, todos los spans
  cliente de aplicación con `rpc.request.size` y `rpc.response.size`, y la consulta sin truncar;
- §6.1, el motor por celda: estados por regla, y cada resultado con su regla, arista, operación y requisitos;
- §6.2, predicciones de §1 (p(f→pcat) > 4/14, p(f→curr) > 2/14, R4 sobre rec→pcat con su r) y el diagnóstico
  con Locust (`segundoSistema.json`, p por arista de cada celda);
- §6.3, validación cruzada de tamaños: Σ `rpc.response.size` de los spans cliente frente a los servidor de
  `productcatalogservice` en las mismas llamadas (span servidor hijo del cliente) y tamaños medios frente a la
  estimación por codificación (148,9 B por `Product`, 1 365 B por `ListProductsResponse`);
- §8, criterios de aborto evaluados sobre lo registrado.
"""

import argparse
import gzip
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno.analisis_e1 import anonimizar
from entorno.censo_boutique import DECLARACIONES, en_intervalo
from refactor.boutique.comprobaciones import EXCLUIR, metodo_completo, servicio_destino

RAIZ = Path(__file__).resolve().parents[2]
SOLUCION = RAIZ / "documentacion" / "solucion"
RESULTADOS = SOLUCION / "b1Resultados.json"
ORIGEN = "b1.json"
REGISTRO = "b1Registro.json.gz"
LOCUST = SOLUCION / "segundoSistema.json"
APLICACION = ("frontend", "checkoutservice", "recommendationservice")
PCAT = "productcatalogservice"
COBERTURA_TOLERANCIA = 0.05
ESTIMACION_B = {"hipstershop.ProductCatalogService/GetProduct": 148.9, "hipstershop.ProductCatalogService/ListProducts": 1365.0}
PREDICCION = {"frontend→productcatalogservice": Fraction(4), "frontend→currencyservice": Fraction(2)}
R4_ARISTA = ("recommendationservice", PCAT)


# Versionado ------------------------------------------------------------------------------------------

def nombre_versionado(rel):
    """Nombre plano en documentacion/solucion de un archivo de la captura: b1-viajes/diag-D2-1-jaeger.json.gz -> b1DiagD21Jaeger.json.gz."""
    nombre = Path(rel).name
    base, _, ext = nombre.partition(".")
    return "b1" + "".join(p[:1].upper() + p[1:] for p in re.split(r"[-_]", base) if p) + "." + ext


def _archivo(entrada):
    return entrada.get("archivo") if isinstance(entrada, dict) else None


def archivos_captura(registro):
    """{rel: tipo} de los archivos que el registro nombra y que la recolección lee."""
    out = {}
    meta = registro.get("meta") or {}
    for entrada in [meta.get("precondiciones_archivo")] + [x.get("archivo") for x in meta.get("precondiciones") or []]:
        if _archivo(entrada):
            out[entrada["archivo"]] = "precondiciones"
    for sid, p in (registro.get("steps") or {}).items():
        if not isinstance(p, dict):
            continue
        if p.get("type") == "census" and p.get("archivo_trazas"):
            out[p["archivo_trazas"]] = "trazas"
        if p.get("type") == "window":
            for f in p.get("attempts") or []:
                for borde in ("apertura", "cierre"):
                    if _archivo((f.get("manifiestos") or {}).get(borde)):
                        out[f["manifiestos"][borde]["archivo"]] = "manifiestos"
    return out


def versionar(origen, destino=SOLUCION):
    """Copia la captura; las precondiciones nombran procesos ajenos: se anonimizan y su huella se rehace en el registro."""
    origen, destino = Path(origen), Path(destino)
    registro = json.loads(anonimizar((origen / ORIGEN).read_text()))
    tam = {}
    for rel, tipo in sorted(archivos_captura(registro).items()):
        fuente = origen / rel
        if not fuente.is_file():
            tam[nombre_versionado(rel)] = None
            continue
        datos = fuente.read_bytes()
        if tipo == "precondiciones":
            datos = anonimizar(datos.decode()).encode()
            sha = hashlib.sha256(datos).hexdigest()
            meta = registro["meta"]
            for entrada in [meta.get("precondiciones_archivo")] + [x.get("archivo") for x in meta.get("precondiciones") or []]:
                if _archivo(entrada) == rel:
                    entrada["sha256"] = sha
                    entrada["anonimizado"] = True
        (destino / nombre_versionado(rel)).write_bytes(datos)
        tam[nombre_versionado(rel)] = len(datos)
    datos = gzip.compress(json.dumps(registro, indent=1, ensure_ascii=False).encode(), compresslevel=9, mtime=0)
    (destino / REGISTRO).write_bytes(datos)
    tam[REGISTRO] = len(datos)
    return tam


def leer_registro(directorio=SOLUCION):
    return json.loads(gzip.decompress((Path(directorio) / REGISTRO).read_bytes()))


def disposicion(directorio, destino, registro):
    """Rehace en `destino` la disposición de la captura (registro y archivos a sus rutas relativas)."""
    (Path(destino) / ORIGEN).write_text(json.dumps(registro, ensure_ascii=False))
    faltan = []
    for rel in archivos_captura(registro):
        fuente = Path(directorio) / nombre_versionado(rel)
        if not fuente.is_file():
            faltan.append(rel)
            continue
        (Path(destino) / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(fuente, Path(destino) / rel)
    return faltan


def volcado(directorio, censo):
    ruta = Path(directorio) / nombre_versionado(censo["archivo_trazas"])
    if not ruta.is_file():
        return None
    return json.loads(gzip.decompress(ruta.read_bytes()))


# Trazas: cobertura, tamaños y validación cruzada --------------------------------------------------------

def _tags(span):
    return {x["key"]: x["value"] for x in span.get("tags") or []}


def spans_unicos(payload):
    """[(span, servicio, tags)] sin repetir spanID (una traza puede llegar por varias consultas)."""
    vistos, out = set(), []
    for t in payload.get("data") or []:
        procesos = t.get("processes") or {}
        for s in t.get("spans") or []:
            if s["spanID"] in vistos:
                continue
            vistos.add(s["spanID"])
            out.append((s, procesos.get(s.get("processID"), {}).get("serviceName", "?"), _tags(s)))
    return out


def _padre(span):
    return next((r.get("spanID") for r in span.get("references") or [] if r.get("refType") == "CHILD_OF"), None)


def trazas_celda(payload, desde_us, hasta_us):
    """Cobertura de `productcatalogservice`, spans cliente sin tamaño y validación cruzada de tamaños en la meseta."""
    spans = spans_unicos(en_intervalo(payload, desde_us, hasta_us))
    clientes = [(s, origen, t) for s, origen, t in spans if t.get("span.kind") == "client" and origen in APLICACION
                and (d := servicio_destino(t)) is not None and d not in EXCLUIR]
    sin_tamano = [s["spanID"] for s, _, t in clientes if "rpc.request.size" not in t or "rpc.response.size" not in t]
    a_pcat = {s["spanID"]: (s, origen, t) for s, origen, t in clientes if servicio_destino(t) == PCAT}
    servidores = [(s, t) for s, servicio, t in spans if servicio == PCAT and t.get("span.kind") == "server"]
    pares, distintos = 0, 0
    suma_cliente, suma_servidor = 0, 0
    for s, t in servidores:
        cliente = a_pcat.get(_padre(s))
        if cliente is None or "rpc.response.size" not in cliente[2] or "rpc.response.size" not in t:
            continue
        pares += 1
        c, v = int(cliente[2]["rpc.response.size"]), int(t["rpc.response.size"])
        suma_cliente += c
        suma_servidor += v
        distintos += c != v
    medias = {}
    for s, origen, t in clientes:
        if "rpc.response.size" not in t:
            continue
        m = medias.setdefault(metodo_completo(t), [0, 0])
        m[0] += 1
        m[1] += int(t["rpc.response.size"])
    estimacion = {}
    for metodo, b in ESTIMACION_B.items():
        n, total = medias.get(metodo, (0, 0))
        media = total / n if n else None
        estimacion[metodo] = {"llamadas": n, "respuesta_media_B": round(media, 2) if media is not None else None, "estimacion_B": b,
                              "diferencia_B": round(media - b, 2) if media is not None else None}
    cobertura = len(servidores) / len(a_pcat) if a_pcat else None
    return {"spans_cliente_aplicacion": len(clientes), "spans_cliente_sin_tamano": len(sin_tamano),
            "cobertura_pcat": {"servidor": len(servidores), "cliente": len(a_pcat), "razon": round(cobertura, 4) if cobertura is not None else None},
            "validacion_cruzada_pcat": {"pares": pares, "respuesta_cliente_B": suma_cliente, "respuesta_servidor_B": suma_servidor,
                                         "iguales": pares > 0 and suma_cliente == suma_servidor and distintos == 0, "pares_distintos": distintos},
            "frente_a_estimacion": estimacion}


def validez(censo, trazas):
    admitidos = censo.get("pedidos_admitidos_total")
    lanzados = (censo.get("viajes") or 0) + (censo.get("viajes_arranque") or 0)
    razon = (trazas or {}).get("cobertura_pcat", {}).get("razon")
    criterios = {
        "todos_admitidos": admitidos == lanzados,
        "jaeger_sin_reinicios": censo.get("jaeger_estable") is True,
        "cobertura_pcat": razon is not None and abs(razon - 1) <= COBERTURA_TOLERANCIA,
        "spans_cliente_con_tamano": trazas is not None and trazas["spans_cliente_aplicacion"] > 0 and trazas["spans_cliente_sin_tamano"] == 0,
        "consulta_sin_truncar": censo.get("truncado") is False,
    }
    return {"criterios": criterios, "valida": all(criterios.values()), "admitidos": [admitidos, lanzados]}


# Motor ----------------------------------------------------------------------------------------------

def diagnostico_motor(base, censo, declaraciones=DECLARACIONES):
    """`recolectar arnes` del censo con su silencio y `diagnosticar --json`; el informe del motor."""
    salida = Path(base) / f"obs-{censo}"
    orden = [sys.executable, "-m", "plataforma", "recolectar", "arnes", "--registro", str(Path(base) / ORIGEN), "--censo", censo,
             "--paso", f"{censo}-silencio", "--incluir-invalidas", "--declaraciones", str(declaraciones), "--salida", str(salida)]
    subprocess.run(orden, check=True, capture_output=True, text=True, cwd=RAIZ)
    return json.loads(subprocess.run([sys.executable, "-m", "plataforma", "diagnosticar", str(salida / "observacion.json"), "--json"],
                                     check=True, capture_output=True, text=True, cwd=RAIZ).stdout)


def resumen_motor(informe):
    """Estados por regla y cada resultado con su regla, arista y operación; k/n por arista y r de rec→pcat."""
    estados, resultados = {}, []
    for r in informe.get("resultados") or []:
        estados.setdefault(r["regla"], {}).setdefault(r["estado"], 0)
        estados[r["regla"]][r["estado"]] += 1
        alcance = r.get("alcance") or {}
        fila = {"id": r.get("id"), "regla": r["regla"], "estado": r["estado"], "arista": f"{alcance.get('u')}→{alcance.get('v')}" if alcance.get("u") else None,
                "operacion": alcance.get("operacion"), "requisitos_faltantes": r.get("requisitos_faltantes") or []}
        if r["estado"] == "no_emitida":
            fila["terminos_falsos"] = [{"nombre": t.get("nombre"), "valor": t.get("valor"), "umbral": t.get("umbral")} for t in r.get("terminos") or [] if t.get("verdad") is False]
        resultados.append(fila)
    base = informe.get("linea_base") or {}
    k_n = {(x["u"], x["v"], x["magnitud"]): x for x in base.get("k_n") or []}
    r4 = [f for f in resultados if f["regla"] == "R4" and f["arista"] == "→".join(R4_ARISTA)]
    bytes_rec = k_n.get((*R4_ARISTA, "bytes"))
    return {"estados": estados, "resultados": sorted(resultados, key=lambda f: (f["regla"], f["arista"] or "", f["operacion"] or "", f["id"] or "")),
            "emitidas": sorted(f["id"] for f in resultados if f["estado"] == "emitida"),
            "k_n_superados": [{k: x[k] for k in ("u", "v", "magnitud", "p", "k_superados")} for x in base.get("k_n") or [] if x.get("k_superados")],
            "r4_rec_pcat": {"estados": sorted({f["estado"] for f in r4}), "r_observado": bytes_rec.get("p") if bytes_rec else None},
            "calidad": {k: (informe.get("calidad") or {}).get(k) for k in ("trazas", "orf", "resolucion_us", "descartes")}}


# Predicciones -----------------------------------------------------------------------------------------

def predicciones(censo):
    traza = censo.get("traza") or {}
    por_arista = traza.get("por_arista") or {}
    total, n = sum(por_arista.values()), len(por_arista)
    out = {"aristas": n, "llamadas_por_viaje": traza.get("llamadas_por_viaje")}
    for arista, k in PREDICCION.items():
        p = por_arista.get(arista, 0) / total if total else None
        umbral = float(k / n) if n else None
        out[arista] = {"p": round(p, 4) if p is not None else None, "k_n": umbral, "supera": p is not None and umbral is not None and p > umbral}
    return out


def locust(ruta=LOCUST):
    if not Path(ruta).is_file():
        return None
    datos = json.loads(Path(ruta).read_text())
    out = []
    for c in datos.get("celdas") or []:
        p = {f"{a['source']}→{a['target']}": a.get("p") for a in c.get("aristas") or []}
        out.append({"usuarios": c.get("usuarios"), "repeticion": c.get("repeticion"), "completa": (c.get("completitud") or {}).get("completo"),
                    **{k: p.get(k) for k in (*PREDICCION, "→".join(R4_ARISTA))}})
    return {"celdas": out, "nota": "p por arista de segundoSistema.json; lo que emitió el motor sobre el diagnóstico con Locust está en segundoSistema.md (R1/R2 con k = 2 y 4 sobre f→pcat y k = 2 sobre f→curr; R4 abstenida sin bytes de arista)"}


# Análisis --------------------------------------------------------------------------------------------

def analizar(directorio=SOLUCION, motor=diagnostico_motor, ruta_locust=LOCUST):
    directorio = Path(directorio)
    registro = leer_registro(directorio)
    pasos = registro["steps"]
    celdas, inicial = {}, None
    with tempfile.TemporaryDirectory() as tmp:
        faltan = disposicion(directorio, tmp, registro)
        for sid, p in sorted(pasos.items()):
            if not (isinstance(p, dict) and p.get("type") == "census"):
                continue
            payload = volcado(directorio, p) if p.get("archivo_trazas") else None
            trazas = trazas_celda(payload, *p["carga_us"]) if payload is not None and p.get("carga_us") else None
            fila = {"tasa": next((x.get("tasa") for x in (registro["meta"].get("params") or {}).get("pasos") or [] if x.get("id") == sid), None),
                    "viajes": p.get("viajes"), "trazas": p.get("trazas"), "sha256_trazas": p.get("sha256_trazas"),
                    "validez": validez(p, trazas), "trazas_meseta": trazas, "predicciones": predicciones(p),
                    "por_arista_trazas": (p.get("traza") or {}).get("por_arista"), "llamadas_por_viaje_contadores": p.get("contador_llamadas_por_viaje"),
                    "por_metodo": (p.get("traza") or {}).get("por_metodo")}
            if trazas is None:
                fila["nota"] = "sin volcado de Jaeger versionado: validez de cobertura y tamaños no calculable"
            if sid.startswith("diag-"):
                silencio = (pasos.get(f"{sid}-silencio") or {}).get("attempts") or [{}]
                fila["silencio"] = {"id": f"{sid}-silencio", "valida_arnes": silencio[-1].get("valid"), "razones_arnes": silencio[-1].get("reasons")}
                try:
                    fila["motor"] = resumen_motor(motor(tmp, sid)) if trazas is not None else None
                except (subprocess.CalledProcessError, OSError, ValueError, KeyError) as exc:
                    fila["motor"] = None
                    fila["motor_error"] = f"{type(exc).__name__}: {str(getattr(exc, 'stderr', '') or exc)[-500:]}"
                celdas[sid] = fila
            else:
                fila.update({"ok": p.get("ok"), "variante": p.get("variante"), "errores": p.get("errores")})
                inicial = dict(fila, id=sid)
    fuera = [c for c, f in celdas.items() if not f["validez"]["criterios"]["cobertura_pcat"]]
    sin_tamano = [c for c, f in celdas.items() if not f["validez"]["criterios"]["spans_cliente_con_tamano"]]
    aborto = {"censo_no_reproduce_89_en_14": None if inicial is None else not (
                  (inicial["predicciones"]["llamadas_por_viaje"] == 89 and inicial["predicciones"]["aristas"] == 14)),
              "spans_cliente_sin_tamano": sin_tamano, "cobertura_fuera_en_mas_de_una_celda": len(fuera) > 1, "celdas_con_cobertura_fuera": fuera}
    validas = [f for f in celdas.values() if f["validez"]["valida"] and f.get("motor")]
    emitidas_todas = sorted(set.intersection(*(set(f["motor"]["emitidas"]) for f in validas))) if validas else []
    return {
        "esquema": "b1/resultados", "version": 1, "protocolo": "documentacion/solucion/protocoloB1.md",
        "declaraciones": str(Path(DECLARACIONES).relative_to(RAIZ)),
        "archivos_que_faltan": sorted(faltan),
        "censo_inicial": inicial, "celdas": celdas,
        "resumen": {"celdas": len(celdas), "validas": sum(1 for f in celdas.values() if f["validez"]["valida"]),
                    "emitidas_en_todas_las_celdas_validas": emitidas_todas,
                    "diagnostico_del_plan": (lambda p: {"ok": p.get("ok"), "codigo": p.get("codigo")} if isinstance(p, dict) else None)(pasos.get("diagnostico"))},
        "criterios_de_aborto": aborto,
        "locust": locust(ruta_locust),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--versionar", metavar="DIR")
    parser.add_argument("--registros", default=str(SOLUCION))
    parser.add_argument("--salida", default=str(RESULTADOS))
    args = parser.parse_args(argv)
    if args.versionar:
        print(json.dumps(versionar(args.versionar, args.registros)))
    res = analizar(args.registros)
    texto = json.dumps(res, indent=1, ensure_ascii=False, sort_keys=True) + "\n"
    if args.check:
        iguales = Path(args.salida).read_text() == texto
        print(json.dumps({"iguales": iguales}))
        return 0 if iguales else 1
    Path(args.salida).write_text(texto)
    print(json.dumps({"salida": args.salida, **res["resumen"], "aborto": res["criterios_de_aborto"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
