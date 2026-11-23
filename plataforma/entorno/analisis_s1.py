"""S1: validez de los censos (protocoloS1.md §5), recolección y diagnóstico de cada uno.

    python3 plataforma/entorno/analisis_s1.py                 # escribe documentacion/solucion/s1Resultados.json
    python3 plataforma/entorno/analisis_s1.py --check         # comprueba que el archivo versionado coincide
    python3 plataforma/entorno/analisis_s1.py --versionar DIR # copia la captura de DIR a documentacion/solucion

Lee el registro versionado (`s1Registro.json.gz`, con los procesos ajenos anonimizados), los volcados crudos de
Jaeger de los tres censos y los manifiestos de sus ventanas de silencio; rehace en un directorio temporal la
disposición de la captura y, para cada censo, ejecuta `plataforma recolectar arnes` (el censo y su silencio) y
`plataforma diagnosticar`. De cada censo informa: los cuatro criterios de validez, las aristas por viaje con
bytes, las peticiones a `user` por pedido contadas de tres maneras, las operaciones de entrada, la calidad de
las trazas y el resumen del diagnóstico (estados por regla, emitidas, abstenciones y la línea base `k/n`).
"""

import argparse
import gzip
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SOLUCION = RAIZ / "documentacion" / "solucion"
RESULTADOS = SOLUCION / "s1Resultados.json"
DECLARACIONES = RAIZ / "plataforma" / "entorno" / "campana" / "declaraciones" / "sock-shop.json"
# Rediagnóstico con lo que declaró el protocolo de S5 (G5: τ = 60 s en las lecturas de catalogue; G4: sin políticas
# operacionales). Es posterior a S1 y no cambia su diagnóstico inscrito: se informa aparte, en `diagnostico_s5`.
DECLARACIONES_S5 = DECLARACIONES.with_name("sock-shop-s5.json")
CENSOS = ("censo-1", "censo-5", "censo-10")


def anonimizar(texto):
    texto = re.sub(r'"comm": ?"[^"]*"', lambda m: m.group(0).split(":")[0] + ': "ajeno"', texto)
    return re.sub(r"(por encima del l(?:í|\\u00ed)mite: )([^\"]*)", lambda m: m.group(1) + re.sub(r"[^\s,;()]+\((\d+)\)", r"ajeno(\1)", m.group(2)), texto)


def nombres_versionados():
    out = {"s1.json": "s1Registro.json.gz", "s1-viajes/precondiciones-001.json": "s1Precondiciones.json"}
    for c in CENSOS:
        n = c.split("-")[1]
        out[f"s1-viajes/{c}-jaeger.json.gz"] = f"s1TrazasCenso{n}.json.gz"
        for m in ("apertura", "cierre"):
            out[f"s1-viajes/{c}-silencio-manifiestos-{m}.json.gz"] = f"s1ManifiestosCenso{n}{m.capitalize()}.json.gz"
    return out


def versionar(origen, destino=SOLUCION):
    """Copia la captura anonimizada. El archivo de precondiciones nombra procesos ajenos del anfitrión: se anonimiza
    y su huella se recalcula también en el registro, que lo cita."""
    import hashlib

    tam = {}
    pre = anonimizar((Path(origen) / "s1-viajes" / "precondiciones-001.json").read_text()).encode()
    sha_pre = hashlib.sha256(pre).hexdigest()
    (Path(destino) / "s1Precondiciones.json").write_bytes(pre)
    tam["s1Precondiciones.json"] = len(pre)
    for rel, nombre in nombres_versionados().items():
        if rel == "s1-viajes/precondiciones-001.json":
            continue
        fuente = Path(origen) / rel
        if rel == "s1.json":
            registro = json.loads(anonimizar(fuente.read_text()))
            for entrada in [registro["meta"].get("precondiciones_archivo")] + [x.get("archivo") for x in registro["meta"].get("precondiciones") or []]:
                if isinstance(entrada, dict) and entrada.get("archivo") == "s1-viajes/precondiciones-001.json":
                    entrada["sha256"] = sha_pre
                    entrada["anonimizado"] = True
            datos = gzip.compress(json.dumps(registro, indent=1).encode(), compresslevel=9, mtime=0)
        else:
            datos = fuente.read_bytes()
        (Path(destino) / nombre).write_bytes(datos)
        tam[nombre] = len(datos)
    return tam


def disposicion(directorio, destino):
    """Rehace en `destino` la disposición de la captura a partir de los archivos versionados."""
    (Path(destino) / "s1-viajes").mkdir(parents=True, exist_ok=True)
    for rel, nombre in nombres_versionados().items():
        fuente = Path(directorio) / nombre
        if rel == "s1.json":
            (Path(destino) / rel).write_bytes(gzip.decompress(fuente.read_bytes()))
        else:
            shutil.copyfile(fuente, Path(destino) / rel)


def validez(censo):
    enlaces = censo["enlaces_front_end"]
    clientes = sum(v["clientes"] for v in enlaces.values())
    enlazados = sum(min(v["padre_es_entrada"], v["con_hijo_del_destino"]) for v in enlaces.values())
    cuentas = {
        "spans_cliente": censo["peticiones_por_pedido_clientes"].get("user"),
        "spans_servidor": censo["peticiones_por_pedido_servidores"].get("user"),
        "metrics_user": round(sum(v for k, v in censo["user_metrics_delta"].items() if k != "GET metrics") / censo["pedidos_admitidos"], 3),
    }
    return {
        "admitidos": [censo["pedidos_admitidos"], censo["viajes"]],
        "no_truncado": not censo["truncado"],
        "jaeger_estable": censo.get("jaeger_estable"),
        "enlaces_front_end": [enlazados, clientes, round(enlazados / clientes, 4)],
        "peticiones_user_por_pedido": cuentas,
        "valido": censo["pedidos_admitidos"] == censo["viajes"] == 150 and not censo["truncado"] and enlazados / clientes >= 0.99
                  and len(set(cuentas.values())) == 1 and censo.get("jaeger_estable") is not False,
    }


def diagnostico(base, censo, declaraciones=DECLARACIONES):
    salida = Path(base) / f"obs-{censo}-{Path(declaraciones).stem}"
    orden = [sys.executable, "-m", "plataforma", "recolectar", "arnes", "--registro", str(Path(base) / "s1.json"), "--censo", censo,
             "--paso", f"{censo}-silencio", "--incluir-invalidas", "--declaraciones", str(declaraciones), "--salida", str(salida)]
    subprocess.run(orden, check=True, capture_output=True, text=True, cwd=RAIZ)
    informe = json.loads(subprocess.run([sys.executable, "-m", "plataforma", "diagnosticar", str(salida / "observacion.json"), "--json"],
                                        check=True, capture_output=True, text=True, cwd=RAIZ).stdout)
    estados = {}
    emitidas, abstenidas = [], {}
    for r in informe["resultados"]:
        estados.setdefault(r["regla"], {}).setdefault(r["estado"], 0)
        estados[r["regla"]][r["estado"]] += 1
        if r["estado"] == "emitida":
            emitidas.append(r["id"])
        if r["estado"] == "abstenida":
            for nombre in r.get("requisitos_faltantes") or []:
                abstenidas[nombre] = abstenidas.get(nombre, 0) + 1
    calidad = informe.get("calidad") or {}
    base = informe.get("linea_base") or {}
    return {"estados": estados, "emitidas": sorted(emitidas), "requisitos_de_abstencion": dict(sorted(abstenidas.items())),
            "calidad": {"trazas": calidad.get("trazas"), "orf": calidad.get("orf"), "resolucion_us": calidad.get("resolucion_us"),
                        "descartes": calidad.get("descartes")},
            "k_n_superados": [{k: x[k] for k in ("u", "v", "magnitud", "p", "k_superados")} for x in base.get("k_n") or [] if x.get("k_superados")],
            "k_n_llamadas": {f"{x['u']}->{x['v']}": x["p"] for x in base.get("k_n") or [] if x["magnitud"] == "llamadas"},
            "ingenua": base.get("ingenua")}


def diagnostico_r5(base, censo):
    """Estados de R5 con las declaraciones de S5 y, por alcance, h_inter con τ = 60 s."""
    salida = Path(base) / f"obs-{censo}-{DECLARACIONES_S5.stem}"
    resumen = diagnostico(base, censo, DECLARACIONES_S5)
    informe = json.loads(subprocess.run([sys.executable, "-m", "plataforma", "diagnosticar", str(salida / "observacion.json"), "--json"],
                                        check=True, capture_output=True, text=True, cwd=RAIZ).stdout)
    r5 = {}
    for r in informe["resultados"]:
        if r["regla"] != "R5":
            continue
        h = next((t for t in r.get("terminos") or [] if t["nombre"].startswith("h_inter")), {})
        r5[r["id"]] = {"estado": r["estado"], "requisitos_faltantes": r.get("requisitos_faltantes") or [], "h_inter": h.get("valor")}
    return {"declaraciones": str(DECLARACIONES_S5.relative_to(RAIZ)), "estados": resumen["estados"], "emitidas": resumen["emitidas"], "r5": r5}


def analizar(directorio=SOLUCION):
    registro = json.loads(gzip.decompress((Path(directorio) / "s1Registro.json.gz").read_bytes()))
    silencios = {sid: p["attempts"][-1] for sid, p in registro["steps"].items() if isinstance(p, dict) and p.get("type") == "window"}
    with tempfile.TemporaryDirectory() as tmp:
        disposicion(directorio, tmp)
        censos = {}
        for c in CENSOS:
            x = registro["steps"][c]
            fila = silencios[f"{c}-silencio"]
            censos[c] = {
                "tasa": next(p["tasa"] for p in registro["meta"]["params"]["pasos"] if p.get("id") == c),
                "trazas": x["trazas"], "sha256_trazas": x["sha256_trazas"],
                "validez": validez(x),
                "aristas": [{k: a[k] for k in ("source", "target", "calls", "por_viaje", "bytes_peticion", "bytes_respuesta", "spans_con_tamano")} for a in x["aristas"]],
                "operaciones_de_entrada": x["operaciones_de_entrada"],
                "silencio": {"id": f"{c}-silencio", "valida_arnes": fila["valid"], "razones_arnes": fila["reasons"], "trazado": fila["tracing"],
                             "segundos": fila["counters"]["duration_s"] and round(fila["counters"]["duration_s"], 1)},
                "diagnostico": diagnostico(tmp, c),
                "diagnostico_s5": diagnostico_r5(tmp, c),
            }
    return {"esquema": "s1/resultados", "version": 1, "protocolo": "documentacion/solucion/protocoloS1.md", "censos": censos}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--versionar", metavar="DIR")
    parser.add_argument("--salida", default=str(RESULTADOS))
    args = parser.parse_args(argv)
    if args.versionar:
        print(json.dumps(versionar(args.versionar)))
    texto = json.dumps(analizar(), indent=1, ensure_ascii=False, sort_keys=True) + "\n"
    if args.check:
        iguales = Path(args.salida).read_text() == texto
        print(json.dumps({"iguales": iguales}))
        return 0 if iguales else 1
    Path(args.salida).write_text(texto)
    print(args.salida)
    return 0


if __name__ == "__main__":
    sys.exit(main())
