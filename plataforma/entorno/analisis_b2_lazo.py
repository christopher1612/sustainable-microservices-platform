"""B2: lazo cerrado con los censos de la campaña (protocoloB2.md §2): postcondición de R2 y rediagnóstico.

    python3 plataforma/entorno/analisis_b2_lazo.py --versionar DIR  # volcados de Jaeger de los censos y precondiciones (anonimizadas)
                                                                    # de DIR a documentacion/solucion, y b2LazoResultados.json
    python3 plataforma/entorno/analisis_b2_lazo.py                  # recalcula b2LazoResultados.json desde lo versionado
    python3 plataforma/entorno/analisis_b2_lazo.py --check          # comprueba que el archivo versionado coincide

Lee el registro anonimizado que versiona `analisis_b2.py` (`b2Registro.json.gz`). Como en B1 (`analisis_b1.py`),
rehace en un directorio temporal la disposición de la captura y, para cada censo con trazado (`censo-ref`,
`censo-lote`, `censo-divisas` y `censo-fin`), ejecuta `plataforma recolectar arnes --solo-censo` con
`declaraciones/online-boutique.json`. Después:

- `ref` → `lote`: `plataforma comparar` con las cuatro R2 sobre `u → productcatalogservice` tratadas a la vez (cada
  una es efecto lateral de las demás) y `m_desp` = 2 en la página de producto (§3): postcondición de cada una y
  qué deja de emitirse al rediagnosticar; lo mismo con `censo-fin` (brazo `lote` al final de la campaña);
- `ref` → `divisas`: `plataforma comparar` con R1 sobre `frontend → currencyservice` como tratada. R1 está abstenida
  antes de tratar, así que no hay postcondición que comprobar; el resultado es el rediagnóstico.

Las observaciones son censos (sin ventanas medidas): el efecto, las guardas y el veredicto de efecto no salen de
aquí, sino del análisis inscrito (`analisis_b2.py`).
"""

import argparse
import gzip
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno.analisis_e1 import anonimizar
from entorno.censo_boutique import DECLARACIONES

RAIZ = Path(__file__).resolve().parents[2]
SOLUCION = RAIZ / "documentacion" / "solucion"
RESULTADOS = SOLUCION / "b2LazoResultados.json"
ORIGEN = "b2.json"
REGISTRO = "b2Registro.json.gz"
PRECONDICIONES = "b2Precondiciones.json"
CENSOS = ("censo-ref", "censo-lote", "censo-divisas", "censo-fin")
PCAT = "productcatalogservice"
PAGINA_PRODUCTO = "GET /product/{id}"
PAREJAS = {"lote": ("censo-ref", "censo-lote"), "lote_fin": ("censo-ref", "censo-fin"), "divisas": ("censo-ref", "censo-divisas")}


# Versionado ------------------------------------------------------------------------------------------

def nombre_versionado(rel):
    """b2-viajes/censo-ref-jaeger.json.gz -> b2CensoRefJaeger.json.gz."""
    base, _, ext = Path(rel).name.partition(".")
    return "b2" + "".join(p[:1].upper() + p[1:] for p in base.replace("_", "-").split("-") if p) + "." + ext


def archivos_censos(registro):
    return {c: p["archivo_trazas"] for c in CENSOS if isinstance(p := registro["steps"].get(c), dict) and p.get("archivo_trazas")}


def versionar(origen, destino=SOLUCION):
    """Copia los volcados de los censos y las precondiciones (anonimizadas: nombran procesos ajenos)."""
    origen, destino = Path(origen), Path(destino)
    registro = json.loads((origen / ORIGEN).read_text())
    tam = {}
    for rel in archivos_censos(registro).values():
        datos = (origen / rel).read_bytes()
        (destino / nombre_versionado(rel)).write_bytes(datos)
        tam[nombre_versionado(rel)] = len(datos)
    pre = (registro["meta"].get("precondiciones_archivo") or {}).get("archivo")
    if pre:
        texto = anonimizar((origen / pre).read_text())
        (destino / PRECONDICIONES).write_text(texto)
        tam[PRECONDICIONES] = len(texto.encode())
    return tam


def leer_registro(directorio=SOLUCION):
    return json.loads(gzip.decompress((Path(directorio) / REGISTRO).read_bytes()))


def disposicion(directorio, destino, registro):
    """Registro y volcados de los censos en sus rutas relativas; [rel] de los que faltan."""
    (Path(destino) / ORIGEN).write_text(json.dumps(registro, ensure_ascii=False))
    faltan = []
    for rel in archivos_censos(registro).values():
        fuente = Path(directorio) / nombre_versionado(rel)
        if not fuente.is_file():
            faltan.append(rel)
            continue
        (Path(destino) / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(fuente, Path(destino) / rel)
    return faltan


# Plataforma -----------------------------------------------------------------------------------------

def _plataforma(*args):
    return subprocess.run([sys.executable, "-m", "plataforma", *map(str, args)], check=True, capture_output=True, text=True, cwd=RAIZ).stdout


def observar(base, censo, precondiciones):
    salida = Path(base) / f"obs-{censo}"
    args = ["recolectar", "arnes", "--registro", Path(base) / ORIGEN, "--censo", censo, "--solo-censo",
            "--declaraciones", DECLARACIONES, "--salida", salida]
    if precondiciones is not None:
        args += ["--precondiciones", precondiciones]
    _plataforma(*args)
    return salida / "observacion.json"


def diagnosticar(observacion):
    return json.loads(_plataforma("diagnosticar", observacion, "--json"))


def tratadas_lote(informe):
    """Las R2 emitidas sobre u → productcatalogservice."""
    return sorted(r["id"] for r in informe.get("resultados") or []
                  if r["regla"] == "R2" and r["estado"] == "emitida" and (r.get("alcance") or {}).get("v") == PCAT)


def tratada_divisas(informe):
    """R1 sobre frontend → currencyservice (abstenida antes de tratar)."""
    ids = sorted(r["id"] for r in informe.get("resultados") or []
                 if r["regla"] == "R1" and (r.get("alcance") or {}).get("u") == "frontend" and (r.get("alcance") or {}).get("v") == "currencyservice")
    return ids[:1]


def comparar(base, antes, despues, informe_antes, tratadas, m_desp=None):
    args = ["comparar", antes, despues, "--informe-antes", informe_antes, "--json"]
    for t in tratadas:
        args += ["--tratada", t]
    for t, n in (m_desp or {}).items():
        args += ["--m-desp", f"{t}={n}"]
    salida = Path(base) / f"comparacion-{Path(antes).parent.name}-{Path(despues).parent.name}.json"
    args += ["--salida", salida]
    try:
        _plataforma(*args)
    except subprocess.CalledProcessError as exc:
        if exc.returncode != 2 or not salida.is_file():
            raise
    return json.loads(salida.read_text())


def resumen_comparacion(c):
    return {
        "comparable": c["comparable"],
        "tratadas": (c["entradas"] or {}).get("tratadas"),
        "intervencion": (c["entradas"] or {}).get("intervencion"),
        "postcondiciones": [{"resultado_id": p["resultado_id"], "regla": p["regla"], "cumplida": p["cumplida"], "detalle": p["detalle"],
                             "terminos": [{k: t.get(k) for k in ("nombre", "comparador", "valor", "umbral", "margen", "cumple", "detalle")}
                                          for t in p.get("terminos") or []]} for p in c["postcondiciones"]],
        "lazo": None if not c.get("lazo") else {k: c["lazo"][k] for k in ("deja_de_emitirse", "sigue", "aparece")},
        "veredictos": [{k: v.get(k) for k in ("resultado_id", "regla", "transformacion", "efecto", "impedido_por")} for v in c.get("veredictos") or []],
        "advertencias": c.get("advertencias"),
    }


def emitidas(informe):
    return sorted(r["id"] for r in informe.get("resultados") or [] if r["estado"] == "emitida")


# Análisis --------------------------------------------------------------------------------------------

def analizar(directorio=SOLUCION):
    directorio = Path(directorio)
    registro = leer_registro(directorio)
    pre = directorio / PRECONDICIONES
    with tempfile.TemporaryDirectory() as base:
        faltan = disposicion(directorio, base, registro)
        presentes = [c for c, rel in archivos_censos(registro).items() if rel not in faltan]
        obs, informes = {}, {}
        for c in presentes:
            obs[c] = observar(base, c, pre if pre.is_file() else None)
            informes[c] = diagnosticar(obs[c])
            (Path(base) / f"informe-{c}.json").write_text(json.dumps(informes[c], ensure_ascii=False))
        comparaciones = {}
        for nombre, (a, d) in PAREJAS.items():
            if a not in obs or d not in obs:
                comparaciones[nombre] = None
                continue
            informe_antes = Path(base) / f"informe-{a}.json"
            if nombre == "divisas":
                tratadas, m_desp = tratada_divisas(informes[a]), None
            else:
                tratadas = tratadas_lote(informes[a])
                m_desp = {t: 2 for t in tratadas if f"|{PAGINA_PRODUCTO}|" in t}
            comparaciones[nombre] = resumen_comparacion(comparar(base, obs[a], obs[d], informe_antes, tratadas, m_desp))
    return {"esquema": "b2/lazo", "version": 1, "protocolo": "documentacion/solucion/protocoloB2.md §2",
            "declaraciones": str(DECLARACIONES.relative_to(RAIZ)), "faltan": faltan,
            "censos": {c: {"variante": registro["steps"][c].get("variante"), "emitidas": emitidas(informes[c])} for c in presentes},
            "comparaciones": comparaciones}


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
