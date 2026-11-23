#!/usr/bin/env python3
"""Reconstruye el registro de decisiones del primer cribado (título y resumen).

Fuentes, todas en documentacion/slr/:
  - muestraCalibracion30.md y ola{1,2,3}-{A,B}.md: identificador de paquete, clave,
    título, año y DOI de cada uno de los 273 registros.
  - cribadoMuestra30.md y cribadoOla*.md: correcciones y códigos registrados.
  - listaMaestra118.md: decisión final (pertenencia a los 118) y clase corregida.
  - cierreTituloAbstract.md: totales por paquete.

No completa códigos de exclusión que no estén escritos en esas fuentes: si un registro
excluido no tiene código registrado, el campo queda como «no registrado».

Uso:  python3 documentacion/slr/registro/construirRegistro.py
Salida: documentacion/slr/registro/decisionesPrimerCribado.csv
Termina con código 1 si alguna validación falla.
"""

import csv
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
SLR = os.path.dirname(AQUI)

PAQUETES = [
    ("muestraCalibracion30.md", "calibracion", "cribadoMuestra30.md"),
    ("ola1-A.md", "ola1-A", "cribadoOla1A.md"),
    ("ola1-B.md", "ola1-B", "cribadoOla1B.md"),
    ("ola2-A.md", "ola2-A", "cribadoOla2A.md"),
    ("ola2-B.md", "ola2-B", "cribadoOla2B.md"),
    ("ola3-A.md", "ola3-A", "cribadoOla3A.md"),
    ("ola3-B.md", "ola3-B", "cribadoOla3B.md"),
]

# Totales de cierreTituloAbstract.md (pasan, excluidos) por paquete.
CIERRE = {
    "calibracion": (15, 15),  # 14 inclusiones + 1 frontera que pasa
    "ola1-A": (14, 26),
    "ola1-B": (17, 23),
    "ola2-A": (16, 24),
    "ola2-B": (21, 19),
    "ola3-A": (18, 24),
    "ola3-B": (17, 24),
}

# Códigos de exclusión escritos de forma explícita en las fuentes.
# clave -> (código, fuente, nota)
CODIGOS = {
    # Calibración: columna «Guía» de cribadoMuestra30.md
    "2GGPW8IV": ("CE3", "cribadoMuestra30.md:31", ""),
    "4DMWUFUV": ("CE6", "cribadoMuestra30.md:34", ""),
    "7S7LJCP8": ("CE3", "cribadoMuestra30.md:38", ""),
    "9XBFUL5R": ("CE3", "cribadoMuestra30.md:40", ""),
    "AH79SGKA": ("CE3", "cribadoMuestra30.md:41", ""),
    "B8B2X6EL": ("CE3", "cribadoMuestra30.md:42", ""),
    "CBALEIWR": ("no-CI4", "cribadoMuestra30.md:43", ""),
    "FX5VS3KD": ("CE3", "cribadoMuestra30.md:45", ""),
    "GNGKJ8F4": ("no-CI3", "cribadoMuestra30.md:46", ""),
    "IZ3WMT8A": ("CE3", "cribadoMuestra30.md:48", ""),
    "K6RGHZDG": ("no-CI4", "cribadoMuestra30.md:50", ""),
    "P3EDH6QF": ("no-CI4", "cribadoMuestra30.md:51", ""),
    "RI7V4DD4": ("CE3", "cribadoMuestra30.md:53", ""),
    "UJNHCQDA": ("CE3", "cribadoMuestra30.md:55", ""),
    "VWX7WVLB": ("CE3", "cribadoMuestra30.md:56", ""),
    # Ola 1A
    "22IX884W": ("CE3", "cribadoOla1A.md:20", ""),
    "2WW6GXS3": ("CE2", "cribadoOla1A.md:21", ""),
    "3U9G959H": ("CE3", "cribadoOla1A.md:22", ""),
    "3VVXYP3X": ("CE3", "cribadoOla1A.md:23", ""),
    "56FINH5J": ("CE3", "cribadoOla1A.md:24", ""),
    # Ola 1B («Lo que se sostiene»)
    "HJSYWV93": ("CE2", "cribadoOla1B.md:23", "citado como WB06"),
    "JK9M2KNG": ("CE2", "cribadoOla1B.md:23", "citado como WB15"),
    "IMJWUHIT": ("no-CI4", "cribadoOla1B.md:23", "citado como WB11"),
    "KTEIN3EX": ("CE3", "cribadoOla1B.md:23", "citado como WB25"),
    "HD4RDYJJ": ("no-CI4", "cribadoOla1B.md:23", "citado como WB04"),
    # Ola 2A
    "7SX6VS3I": ("no-CI4", "cribadoOla2A.md:14", "intercambio de claves con 7WGI8UKV"),
    "7WGI8UKV": ("CE3", "cribadoOla2A.md:15", "intercambio de claves con 7SX6VS3I"),
    "CAUG45P5": ("CE6", "cribadoOla2A.md:25", ""),
    "AN449ZNF": ("CE3", "cribadoOla2A.md:29", ""),
    "ADS6R3UM": ("CE3", "cribadoOla2A.md:29", "par de mismo título con 3H8C7T6Z; CE7 no se ejerció"),
    "3H8C7T6Z": ("CE3", "cribadoOla2A.md:29",
                 "registro del paquete ola1-A (WA15); el código consta solo por la frase "
                 "«igual que el otro DOI del mismo título» en la nota de ADS6R3UM; CE7 no se ejerció"),
    # Ola 2B
    "PVCE4GE9": ("no-CI4", "cribadoOla2B.md:24", ""),
    "NXUUPS4K": ("no-CI4", "cribadoOla2B.md:24", ""),
    # Ola 3A
    "CMF2FUCF": ("no-CI4", "cribadoOla3A.md:12", ""),
    "DFIU7C5L": ("no-CI4", "cribadoOla3A.md:13", ""),
    "GCZPZ7LP": ("CE6", "cribadoOla3A.md:19", ""),
    "CZ6PJB57": ("CE3", "cribadoOla3A.md:23", ""),
    # Ola 3B
    "U9FIWNEF": ("no-CI3", "cribadoOla3B.md:24", ""),
    "ULDMQ8WY": ("no-CI3", "cribadoOla3B.md:25", ""),
    "XLEHTMRM": ("CE6", "cribadoOla3B.md:26", ""),
    "ZLZGR6BN": ("CE5", "cribadoOla3B.md:27", ""),
}

# Correcciones registradas por la verificación de cada lote (o por los autores en la
# calibración). clave -> (tipo, descripción, fuente)
CORRECCIONES = {
    # Calibración: decisión de la guía distinta de alguno de los dos cribados
    "B8B2X6EL": ("desacuerdo resuelto", "A: excluir CE3; B: frontera incluir|CE3; resuelto: excluir CE3 (regla 1)", "cribadoMuestra30.md:42"),
    "CBALEIWR": ("desacuerdo resuelto", "A: excluir CE4; B: frontera incluir|CE6; resuelto: excluir no-CI4 (regla 2)", "cribadoMuestra30.md:43"),
    "DHXHSJRB": ("clase", "A: plataforma; B: operacional; resuelto: plataforma", "cribadoMuestra30.md:44"),
    "GNGKJ8F4": ("frontera resuelta", "A y B: frontera incluir|CI3; resuelto: excluir no-CI3 (regla 3)", "cribadoMuestra30.md:46"),
    "K6RGHZDG": ("código", "A y B: excluir CE6; resuelto: excluir no-CI4", "cribadoMuestra30.md:50"),
    "P3EDH6QF": ("frontera resuelta", "A y B: frontera incluir|CE6; resuelto: excluir no-CI4 (regla 2)", "cribadoMuestra30.md:51"),
    "RI7V4DD4": ("código", "A: excluir CE3; B: excluir CE5; resuelto: CE3", "cribadoMuestra30.md:53"),
    "44ALZ2L7": ("frontera", "A y B: frontera incluir|CE4; pasa a texto completo", "cribadoMuestra30.md:33"),
    "7S7LJCP8": ("defecto de entrega", "B copió la clave de C07 en la fila C08; la decisión corresponde a C08", "cribadoMuestra30.md:12"),
    # Ola 1A
    "3NSUBZS7": ("decisión", "entregado: frontera no-CI3; corregido: incluir, operacional", "cribadoOla1A.md:13"),
    "6QUAV7DF": ("decisión", "entregado: excluir no-CI3; corregido: incluir, revisión", "cribadoOla1A.md:14"),
    "22IX884W": ("código", "entregado: no-CI3; corregido: CE3", "cribadoOla1A.md:20"),
    "2WW6GXS3": ("código", "entregado: no-CI3; corregido: CE2", "cribadoOla1A.md:21"),
    "3U9G959H": ("código", "entregado: no-CI3; corregido: CE3", "cribadoOla1A.md:22"),
    "3VVXYP3X": ("código", "entregado: no-CI3; corregido: CE3", "cribadoOla1A.md:23"),
    "56FINH5J": ("código", "entregado: no-CI3; corregido: CE3", "cribadoOla1A.md:24"),
    # Ola 1B
    "JHZL6V2N": ("decisión", "entregado: excluir no-CI4; corregido: incluir, plataforma", "cribadoOla1B.md:13"),
    "KGNC2NVS": ("clase", "entregado: incluir, arquitectónica; corregido: incluir, operacional", "cribadoOla1B.md:19"),
    # Ola 2A
    "7SX6VS3I": ("intercambio de claves", "el cribado cruzó W2A05 y W2A06; decisión corregida: excluir no-CI4", "cribadoOla2A.md:8-15"),
    "7WGI8UKV": ("intercambio de claves", "el cribado cruzó W2A05 y W2A06; decisión corregida: excluir CE3", "cribadoOla2A.md:8-15"),
    "A6UDCVFI": ("decisión", "entregado: excluir CE3; corregido: incluir, arquitectónica", "cribadoOla2A.md:23"),
    "BPSZQHJ9": ("decisión", "entregado: excluir CE3; corregido: incluir, revisión", "cribadoOla2A.md:24"),
    "CAUG45P5": ("decisión", "entregado: incluir, operacional; corregido: excluir CE6", "cribadoOla2A.md:25"),
    # Ola 2B
    "Q5DFVCR5": ("decisión", "entregado: excluir CE3; corregido: incluir, operacional", "cribadoOla2B.md:12"),
    "RPULKEBA": ("decisión", "entregado: excluir CE3; corregido: incluir, medición", "cribadoOla2B.md:13"),
    "SI97F7R3": ("decisión", "entregado: excluir CE2; corregido: incluir, operacional", "cribadoOla2B.md:14"),
    "PADJYJWH": ("clase", "entregado: incluir, arquitectónica; corregido: incluir, mixta", "cribadoOla2B.md:20"),
    # Ola 3A
    "CMF2FUCF": ("frontera resuelta", "entregado: frontera no-CI4; corregido: excluir no-CI4", "cribadoOla3A.md:12"),
    "DFIU7C5L": ("frontera resuelta", "entregado: frontera no-CI4; corregido: excluir no-CI4", "cribadoOla3A.md:13"),
    "GCZPZ7LP": ("código", "entregado: no-CI4; corregido: CE6", "cribadoOla3A.md:19"),
    # Ola 3B
    "X93P82UG": ("decisión", "entregado: excluir no-CI4; corregido: incluir, operacional", "cribadoOla3B.md:12"),
    "ZI97FKET": ("clase", "entregado: incluir, plataforma; corregido: incluir, operacional", "cribadoOla3B.md:18"),
    "U9FIWNEF": ("código", "entregado: no-CI4; corregido: no-CI3", "cribadoOla3B.md:24"),
    "ULDMQ8WY": ("código", "entregado: no-CI4; corregido: no-CI3", "cribadoOla3B.md:25"),
    "XLEHTMRM": ("código", "entregado: no-CI4; corregido: CE6", "cribadoOla3B.md:26"),
    "ZLZGR6BN": ("código", "entregado: no-CI4; corregido: CE5", "cribadoOla3B.md:27"),
}

# Clases que las notas de cribado atribuyen a un registro que pasa, para contrastarlas
# con la clase de listaMaestra118.md. clave -> (clase en la nota, fuente)
CLASES_NOTAS = {
    "2MRU8ERV": ("arquitectónica", "cribadoOla1A.md:39"),
    "J2CF6BGT": ("mixta", "cribadoOla1B.md:25"),
    "LPH2JHA6": ("medición", "cribadoOla1B.md:25"),
    "7FIVZKAA": ("mixta", "cribadoOla2A.md:29"),
    "BQVSGLUX": ("medición", "cribadoOla2A.md:29"),
    "9CR54DF7": ("operacional", "cribadoOla2A.md:29"),
    "QTP7YREF": ("arquitectónica", "cribadoOla2B.md:24"),
    "Q6K44ERE": ("medición", "cribadoOla2B.md:24"),
    "DC4ZMY4T": ("mixta", "cribadoOla3A.md:23"),
    "DE3C9Y5F": ("arquitectónica", "cribadoOla3A.md:23"),
    "DUEP8RSF": ("medición", "cribadoOla3A.md:23"),
    "EK2P5EXC": ("medición", "cribadoOla3A.md:23"),
    "UEGZCAUF": ("medición", "cribadoOla3B.md:31"),
    "VYPWIQ5W": ("mixta", "cribadoOla3B.md:31"),
    "Y5RZUE4D": ("operacional", "cribadoOla3B.md:31"),
    "WAFLHJ86": ("revisión", "cribadoOla3B.md:31"),
    "YIT7ZVC9": ("revisión", "cribadoOla3B.md:31"),
    "MP2NQLGA": ("revisión", "cribadoOla1B.md:25"),
}

# Exclusiones cuyo motivo se describe en una nota sin nombrar el código.
MOTIVOS_SIN_CODIGO = {
    "4TWCH763": ("cribadoOla1A.md:41",
                 "citado como WA26: «la energía es un beneficio afirmado del desacoplamiento, "
                 "sin aporte medible»; el código no se escribe"),
}

# Clases de las 14 inclusiones de la ola 1A (cribadoOla1A.md:37), por id de paquete.
CLASES_1A = {
    "WA03": "plataforma", "WA04": "arquitectónica", "WA06": "operacional",
    "WA10": "operacional", "WA16": "medición", "WA18": "operacional",
    "WA22": "operacional", "WA25": "arquitectónica", "WA31": "operacional",
    "WA32": "mixta", "WA34": "revisión", "WA36": "operacional",
    "WA38": "operacional", "WA39": "operacional",
}

# Clases de la guía de calibración para las 15 que pasan (cribadoMuestra30.md:29-60).
CLASES_CAL = {
    "3HUQXEWH": "operacional", "44ALZ2L7": "frontera", "57AIHYEQ": "mixta",
    "6N7IZBJ6": "mixta", "6RJ3CZA6": "operacional", "9EPN65BA": "operacional",
    "DHXHSJRB": "plataforma", "IDP3X2UU": "arquitectónica", "JH3V7N2T": "operacional",
    "R3BKH983": "operacional", "SENWCA8L": "operacional", "W9XHA8RD": "operacional",
    "WI3GQKNF": "operacional", "ZAVB6MMR": "operacional", "ZDJ9Z26V": "operacional",
}


def normalizar(clase):
    clase = clase.strip().lower()
    return {"arquitectonica": "arquitectónica", "medicion": "medición",
            "revision": "revisión"}.get(clase, clase)


def leer_paquetes():
    registros = []
    patron = re.compile(r"^## (\S+) · `([A-Z0-9]{8})`\s*$")
    for archivo, paquete, _ in PAQUETES:
        ruta = os.path.join(SLR, archivo)
        with open(ruta, encoding="utf-8") as f:
            lineas = f.read().splitlines()
        actual = None
        for n, linea in enumerate(lineas, 1):
            m = patron.match(linea)
            if m:
                actual = {"id_paquete": m.group(1), "clave": m.group(2),
                          "paquete": paquete, "titulo": "", "anio": "", "doi": "",
                          "fuente_registro": f"{archivo}:{n}"}
                registros.append(actual)
                continue
            if actual is None:
                continue
            for campo, etiqueta in (("titulo", "Título"), ("anio", "Año"), ("doi", "DOI")):
                prefijo = f"- **{etiqueta}:**"
                if linea.startswith(prefijo) and not actual[campo]:
                    actual[campo] = linea[len(prefijo):].strip()
    return registros


def leer_lista_maestra():
    ruta = os.path.join(SLR, "listaMaestra118.md")
    lote = None
    clases = {}
    with open(ruta, encoding="utf-8") as f:
        for n, linea in enumerate(f, 1):
            if linea.startswith("## Lote "):
                lote = linea.split()[2].rstrip(".")
            m = re.match(r"^\| `([A-Z0-9]{8})` \|", linea)
            if m and lote:
                celdas = [c.strip() for c in linea.strip().strip("|").split("|")]
                clase = "operacional" if lote == "3" else normalizar(celdas[1])
                clases[m.group(1)] = (lote, clase, f"listaMaestra118.md:{n}")
    return clases


def main():
    errores = []
    avisos = []
    registros = leer_paquetes()
    maestra = leer_lista_maestra()

    claves = [r["clave"] for r in registros]
    if len(registros) != 273:
        errores.append(f"se esperaban 273 registros y hay {len(registros)}")
    if len(set(claves)) != len(claves):
        errores.append("hay claves repetidas entre paquetes")
    if len(maestra) != 118:
        errores.append(f"listaMaestra118.md tiene {len(maestra)} claves, no 118")
    fuera = set(maestra) - set(claves)
    if fuera:
        errores.append(f"claves de la lista maestra ausentes de los paquetes: {sorted(fuera)}")
    for clave in CODIGOS:
        if clave not in claves:
            errores.append(f"código registrado para una clave inexistente: {clave}")
        elif clave in maestra:
            errores.append(f"código de exclusión para una clave que pasa: {clave}")

    filas = []
    for r in registros:
        clave = r["clave"]
        pasa = clave in maestra
        fila = {
            "clave": clave,
            "id_paquete": r["id_paquete"],
            "paquete": r["paquete"],
            "anio": r["anio"],
            "doi": r["doi"],
            "titulo": r["titulo"],
            "decision": "pasa" if pasa else "no pasa",
            "decision_detalle": "",
            "criterio": "",
            "fuente_criterio": "",
            "clase": "",
            "lote": "",
            "fuente_decision": "",
            "correccion": "",
            "fuente_correccion": "",
            "nota": "",
        }
        if pasa:
            lote, clase, fuente = maestra[clave]
            fila["decision_detalle"] = "frontera (pasa)" if clase == "frontera" else "incluir"
            fila["criterio"] = "no aplica"
            fila["clase"] = clase
            fila["lote"] = lote
            fila["fuente_decision"] = fuente
        else:
            fila["decision_detalle"] = "excluir"
            fila["fuente_decision"] = "ausente de listaMaestra118.md"
            if clave in CODIGOS:
                codigo, fuente, nota = CODIGOS[clave]
                fila["criterio"] = codigo
                fila["fuente_criterio"] = fuente
                fila["nota"] = nota
            else:
                fila["criterio"] = "no registrado"
                if clave in MOTIVOS_SIN_CODIGO:
                    fuente, nota = MOTIVOS_SIN_CODIGO[clave]
                    fila["fuente_criterio"] = fuente
                    fila["nota"] = nota
        if clave in CORRECCIONES:
            tipo, desc, fuente = CORRECCIONES[clave]
            fila["correccion"] = f"{tipo}: {desc}"
            fila["fuente_correccion"] = fuente
        filas.append(fila)

    # Contraste de clases entre notas de cribado y lista maestra.
    por_id = {(r["paquete"], r["id_paquete"]): r["clave"] for r in registros}
    contrastes = dict(CLASES_NOTAS)
    for idp, clase in CLASES_1A.items():
        contrastes[por_id[("ola1-A", idp)]] = (clase, "cribadoOla1A.md:37")
    for clave, clase in CLASES_CAL.items():
        contrastes[clave] = (clase, "cribadoMuestra30.md:29-60")
    for clave, (tipo, desc, fuente) in CORRECCIONES.items():
        m = re.search(r"corregido: incluir, (\w+)", desc)
        if m:
            contrastes[clave] = (normalizar(m.group(1)), fuente)
    for clave, (clase, fuente) in sorted(contrastes.items()):
        if clave not in maestra:
            errores.append(f"{clave}: la nota {fuente} lo da como incluido y no está en la lista maestra")
            continue
        clase_m = maestra[clave][1]
        if clase_m != normalizar(clase):
            avisos.append(f"{clave}: clase «{clase}» en {fuente} frente a «{clase_m}» en {maestra[clave][2]}")
            for fila in filas:
                if fila["clave"] == clave:
                    extra = f"clase en el cribado «{clase}» ({fuente}); la lista maestra registra «{clase_m}»"
                    fila["nota"] = (fila["nota"] + "; " if fila["nota"] else "") + extra

    # Totales por paquete frente a cierreTituloAbstract.md.
    for paquete, (esperado_pasa, esperado_excl) in CIERRE.items():
        pasa = sum(1 for f in filas if f["paquete"] == paquete and f["decision"] == "pasa")
        excl = sum(1 for f in filas if f["paquete"] == paquete and f["decision"] == "no pasa")
        if (pasa, excl) != (esperado_pasa, esperado_excl):
            errores.append(f"{paquete}: {pasa} pasan y {excl} se excluyen; el cierre dice "
                           f"{esperado_pasa} y {esperado_excl}")

    total_pasa = sum(1 for f in filas if f["decision"] == "pasa")
    total_excl = len(filas) - total_pasa
    con_codigo = sum(1 for f in filas if f["decision"] == "no pasa" and f["criterio"] != "no registrado")
    lotes = {}
    for f in filas:
        if f["lote"]:
            lotes[f["lote"]] = lotes.get(f["lote"], 0) + 1
    if (total_pasa, total_excl) != (118, 155):
        errores.append(f"totales {total_pasa}/{total_excl}, se esperaban 118/155")
    if lotes != {"1": 21, "2": 30, "3": 67}:
        errores.append(f"lotes {lotes}, se esperaban 21/30/67")

    salida = os.path.join(AQUI, "decisionesPrimerCribado.csv")
    campos = list(filas[0].keys())
    with open(salida, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(filas)

    print(f"registros: {len(filas)}; pasan: {total_pasa}; no pasan: {total_excl}")
    print(f"lotes de los que pasan: {dict(sorted(lotes.items()))}")
    print(f"exclusiones con código registrado: {con_codigo}; sin código: {total_excl - con_codigo}")
    cuenta = {}
    for f in filas:
        if f["decision"] == "no pasa":
            cuenta[f["criterio"]] = cuenta.get(f["criterio"], 0) + 1
    print("exclusiones por código:", dict(sorted(cuenta.items())))
    print(f"registros con corrección registrada: {sum(1 for f in filas if f['correccion'])}")
    print(f"clases contrastadas con la lista maestra: {len(contrastes)}; discrepan: {len(avisos)}")
    for a in avisos:
        print("AVISO", a)
    for e in errores:
        print("ERROR", e)
    return 1 if errores else 0


if __name__ == "__main__":
    sys.exit(main())
