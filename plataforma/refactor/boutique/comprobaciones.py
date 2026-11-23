"""Comprobaciones estructurales y funcionales de los tratamientos de Online Boutique (B1–B5).

    python3 plataforma/refactor/boutique/comprobaciones.py censo --variante base --viajes 20 --salida C.json
    python3 plataforma/refactor/boutique/comprobaciones.py equivalencia C1.json C2.json ... --salida Q.json
    python3 plataforma/refactor/boutique/comprobaciones.py banderas --variante lote

Todas aceptan `--ns` (por omisión `ob-x`) y `--nodeport` (30110). Se ejecutan sobre una copia
desplegada con el trazado encendido (overlay `ob-x-trazas` o `ob-x-sin-divisas-trazas`).

Variantes (`--variante`): `base` (banderas apagadas), `lote`, `divisas` (divisas en proceso por
bandera, con currencyservice desplegado pero sin llamadas), `lote_divisas`, `sin_divisas` (brazo
tratado de B3: overlay sin currencyservice; las banderas no se tocan, se comprueba que
`divisas_en_proceso` está fija), `cache` (B4: caché del catálogo en frontend), `cache_xiao` (B4:
caché del catálogo y de GetSupportedCurrencies, la táctica P3 de Xiao et al.) y `solo_ids` (B5:
recommendationservice pide solo los identificadores). Las banderas se fijan con POST /admin/brazo
en cada pod de frontend (8080), checkoutservice (8081) y recommendationservice (8081) desde un
nodo, como hace el arnés, y se comprueban con GET /admin/estado. Los contadores de llamadas del
censo siguen siendo los de frontend y checkoutservice.

`censo` hace, en la variante pedida:

1. `--viajes` viajes del generador (`viaje_boutique.viaje`), uno tras otro, con sesiones nuevas,
   productos en rotación y divisa EUR; guarda los «hechos» de cada página (estado, importes que
   muestra, número de enlaces a productos, título) y el pedido (confirmación y total).
2. Los contadores de llamadas cliente de frontend y checkoutservice (GET /admin/llamadas) antes y
   después: llamadas por viaje y por arista con el trazado apagado o encendido.
3. Los spans cliente de Jaeger (el de la copia) de frontend, checkoutservice y recommendationservice
   en el intervalo, sin los del exportador: llamadas por viaje y por arista, aristas presentes y
   tamaños medios de petición y respuesta por método (`rpc.request.size`, `rpc.response.size`).
4. Compara con las predicciones del informe 11 (89 → 65 con el lote; 89 → 64 y de 14 a 12 aristas
   sin divisas) y de los tratamientos de B4 y B5, y sale con código 1 si algo no coincide. Con la
   caché (B4) las llamadas a productcatalogservice no son exactas: cada clave falla una vez al
   empezar, porque fijar la bandera vacía la caché; la predicción es la del estado caliente (0) con
   la tolerancia de `tolerancia(variante)` en esa arista. Con `solo_ids` (B5) las aristas no
   cambian y se comprueba el método: `prediccion_metodos`.

`equivalencia` compara los hechos de varias capturas viaje a viaje: mismas páginas, mismos importes
y mismo total de pedido; las recomendaciones y los anuncios son aleatorios en todas las variantes
(random.sample en recommendationservice, sorteo en adservice) y solo se compara cuántos enlaces hay.
"""

import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
from entorno import viaje_boutique as vb  # noqa: E402

NS = "ob-x"
NODEPORT = 30110
NODO = "tesis-worker"
PUERTO_ADMIN = {"frontend": 8080, "checkoutservice": 8081}  # contadores de llamadas del censo
PUERTO_BANDERAS = {**PUERTO_ADMIN, "recommendationservice": 8081}
CLIENTES = ("frontend", "checkoutservice", "recommendationservice")
EXCLUIR = ("traceservice",)  # exportador OpenTelemetry → colector

# Llamadas por viaje y por arista (informe 11 §5.1 y §3; las de lote y sin divisas se derivan de
# la transformación: f→pcat 33 → 10 y co→pcat 2 → 1; f→curr y co→curr desaparecen).
BASE = {
    "frontend→productcatalogservice": 33, "frontend→currencyservice": 22, "frontend→cartservice": 7,
    "frontend→recommendationservice": 5, "recommendationservice→productcatalogservice": 5,
    "frontend→adservice": 3, "frontend→shippingservice": 2, "frontend→checkoutservice": 1,
    "checkoutservice→cartservice": 2, "checkoutservice→productcatalogservice": 2,
    "checkoutservice→currencyservice": 3, "checkoutservice→shippingservice": 2,
    "checkoutservice→paymentservice": 1, "checkoutservice→emailservice": 1,
}


def prediccion(variante):
    p = dict(BASE)
    if variante in ("lote", "lote_divisas"):
        p["frontend→productcatalogservice"] = 10
        p["checkoutservice→productcatalogservice"] = 1
    if variante in ("divisas", "lote_divisas", "sin_divisas"):
        del p["frontend→currencyservice"]
        del p["checkoutservice→currencyservice"]
    if variante in ("cache", "cache_xiao"):
        # B4, estado caliente: ninguna lectura del catálogo desde frontend (tesis_cache_test.go)
        p["frontend→productcatalogservice"] = 0
    if variante == "cache_xiao":
        p["frontend→currencyservice"] = 16  # sin las 6 GetSupportedCurrencies; las 16 Convert siguen
    return {k: v for k, v in p.items() if v}


def tolerancia(variante):
    """Tolerancia por arista de la predicción: {arista: llamadas por viaje} (0 en las demás).

    Con la caché, cada clave del catálogo falla una vez tras fijar la bandera (10 claves: la lista y
    los nueve productos; GetSupportedCurrencies, una más) y dos peticiones simultáneas pueden fallar
    la misma clave: en un censo de 40 viajes, hasta 0,5 llamadas por viaje.
    """
    if variante in ("cache", "cache_xiao"):
        t = {"frontend→productcatalogservice": 0.5}
        if variante == "cache_xiao":
            t["frontend→currencyservice"] = 0.1
        return t
    return {}


def prediccion_metodos(variante):
    """Llamadas por viaje predichas por método en los spans, solo donde el tratamiento cambia el método."""
    if variante == "solo_ids":
        return {"recommendationservice→hipstershop.ProductCatalogService/ListProductIds": 5,
                "recommendationservice→hipstershop.ProductCatalogService/ListProducts": 0}
    if variante in BANDERAS:
        return {"recommendationservice→hipstershop.ProductCatalogService/ListProducts": 5,
                "recommendationservice→hipstershop.ProductCatalogService/ListProductIds": 0}
    return {}


def comparar_metodos(por_metodo, variante):
    """Discrepancias entre las llamadas por viaje por método de los spans y `prediccion_metodos`."""
    errores = []
    for metodo, esperado in prediccion_metodos(variante).items():
        o = (por_metodo.get(metodo) or {}).get("llamadas_por_viaje", 0)
        if abs(o - esperado) > 0:
            errores.append(f"{metodo}: observado {o}, predicho {esperado}")
    return errores


_FE_APAGADO = {"lote": False, "divisas_en_proceso": False, "cache_catalogo": False, "cache_divisas": False}
_CO_APAGADO = {"lote": False, "divisas_en_proceso": False}
_RE_APAGADO = {"solo_ids": False}


def _banderas(fe=None, co=None, re=None):
    return {"frontend": {**_FE_APAGADO, **(fe or {})}, "checkoutservice": {**_CO_APAGADO, **(co or {})},
            "recommendationservice": {**_RE_APAGADO, **(re or {})}}


# Banderas de cada variante por servicio (POST /admin/brazo en cada pod).
BANDERAS = {
    "base": _banderas(),
    "lote": _banderas({"lote": True}, {"lote": True}),
    "divisas": _banderas({"divisas_en_proceso": True}, {"divisas_en_proceso": True}),
    "lote_divisas": _banderas({"lote": True, "divisas_en_proceso": True}, {"lote": True, "divisas_en_proceso": True}),
    "cache": _banderas({"cache_catalogo": True}),
    "cache_xiao": _banderas({"cache_catalogo": True, "cache_divisas": True}),
    "solo_ids": _banderas(re={"solo_ids": True}),
}


# Puras ----------------------------------------------------------------------------------------

def servicio_destino(tags):
    """Despliegue de destino de un span cliente gRPC (Go: rpc.method completo; Python: rpc.service)."""
    metodo = tags.get("rpc.method", "")
    servicio = tags.get("rpc.service") or (metodo.split("/", 1)[0] if "/" in metodo else "")
    return servicio.rsplit(".", 1)[-1].lower() if servicio else None


def metodo_completo(tags):
    metodo = tags.get("rpc.method", "")
    if "/" in metodo:
        return metodo
    return f"{tags.get('rpc.service', '?')}/{metodo}"


def spans_cliente(trazas):
    """Spans cliente únicos de una lista de trazas de la API de Jaeger: [(origen, destino, método, tags)]."""
    vistos, out = set(), []
    for t in trazas:
        procesos = t.get("processes") or {}
        for s in t.get("spans") or []:
            if s["spanID"] in vistos:
                continue
            tags = {x["key"]: x["value"] for x in s.get("tags") or []}
            if tags.get("span.kind") != "client":
                continue
            vistos.add(s["spanID"])
            destino = servicio_destino(tags)
            if destino is None or destino in EXCLUIR:
                continue
            origen = procesos.get(s["processID"], {}).get("serviceName", "?")
            out.append((origen, destino, metodo_completo(tags), tags))
    return out


def resumen_spans(spans, viajes):
    """Llamadas por viaje y por arista, y tamaños medios por método."""
    aristas, metodos = {}, {}
    for origen, destino, metodo, tags in spans:
        clave = f"{origen}→{destino}"
        aristas[clave] = aristas.get(clave, 0) + 1
        m = metodos.setdefault(f"{origen}→{metodo}", {"n": 0, "peticion": 0, "respuesta": 0, "con_tamano": 0,
                                                       "respuestas_distintas": set()})
        m["n"] += 1
        if "rpc.request.size" in tags and "rpc.response.size" in tags:
            m["con_tamano"] += 1
            m["peticion"] += int(tags["rpc.request.size"])
            m["respuesta"] += int(tags["rpc.response.size"])
        if tags.get("rpc.response.hash"):
            m["respuestas_distintas"].add(tags["rpc.response.hash"])
    por_viaje = {k: round(v / viajes, 3) for k, v in sorted(aristas.items())}
    tamanos = {}
    for k, m in sorted(metodos.items()):
        c = m["con_tamano"]
        tamanos[k] = {"llamadas_por_viaje": round(m["n"] / viajes, 3), "con_tamano": c,
                      "peticion_media_B": round(m["peticion"] / c, 1) if c else None,
                      "respuesta_media_B": round(m["respuesta"] / c, 1) if c else None,
                      "respuestas_distintas": len(m["respuestas_distintas"])}
    total = round(sum(aristas.values()) / viajes, 3)
    return {"llamadas_por_viaje": total, "aristas": len(aristas), "por_arista": por_viaje, "por_metodo": tamanos}


def diferencias_contador(antes, despues, viajes):
    """Llamadas por viaje y por servicio de destino según los contadores de /admin/llamadas."""
    out = {}
    for origen in despues:
        a = (antes.get(origen) or {}).get("por_servicio") or {}
        d = (despues.get(origen) or {}).get("por_servicio") or {}
        for destino, n in d.items():
            if destino in EXCLUIR:
                continue
            delta = n - a.get(destino, 0)
            if delta:
                out[f"{origen}→{destino}"] = round(delta / viajes, 3)
    return dict(sorted(out.items()))


def comparar_prediccion(observado, esperado, tolerancia=0.0):
    """Lista de discrepancias entre llamadas por viaje observadas y predichas, arista a arista.

    `tolerancia` es un número (todas las aristas) o {arista: tolerancia} (0 en las que no nombra).
    """
    errores = []
    for arista in sorted(set(observado) | set(esperado)):
        o, e = observado.get(arista, 0), esperado.get(arista, 0)
        t = tolerancia.get(arista, 0.0) if isinstance(tolerancia, dict) else tolerancia
        if abs(o - e) > t:
            errores.append(f"{arista}: observado {o}, predicho {e}")
    return errores


_DINERO = re.compile(r"(?:€|&euro;|\$|¥|£|₺|CA\$|&#36;)\s*\d+\.\d{2}")
_TITULO = re.compile(r"<title>\s*(.*?)\s*</title>", re.S)


def hechos_pagina(paso):
    """Lo comparable de una página: estado, título, importes en orden y enlaces a productos."""
    cuerpo = paso.get("cuerpo") or ""
    titulo = _TITULO.search(cuerpo)
    return {"paso": paso["paso"], "estado": paso["estado"],
            "titulo": " ".join(titulo.group(1).split()) if titulo else None,
            "importes": _DINERO.findall(cuerpo),
            "enlaces_producto": cuerpo.count('href="/product/'),
            "total": paso.get("total")}


def comparar_hechos(referencia, otra):
    """Discrepancias viaje a viaje y página a página entre dos capturas."""
    errores = []
    if len(referencia) != len(otra):
        return [f"viajes: {len(referencia)} frente a {len(otra)}"]
    for i, (a, b) in enumerate(zip(referencia, otra)):
        if a["productos"] != b["productos"]:
            errores.append(f"viaje {i}: productos distintos")
            continue
        for pa, pb in zip(a["paginas"], b["paginas"]):
            for clave in ("paso", "estado", "titulo", "importes", "enlaces_producto", "total"):
                if pa[clave] != pb[clave]:
                    errores.append(f"viaje {i} {pa['paso']}: {clave} {pa[clave]!r} frente a {pb[clave]!r}")
    return errores


# Clúster ----------------------------------------------------------------------------------------

def _run(cmd, timeout=120):
    return subprocess.run(cmd, capture_output=True, text=True, check=True, timeout=timeout).stdout


def pods(ns, app):
    datos = json.loads(_run(["kubectl", "-n", ns, "get", "pods", "-l", f"app={app}", "-o", "json"]))
    return [p["status"]["podIP"] for p in datos["items"]
            if p["status"].get("phase") == "Running" and not p["metadata"].get("deletionTimestamp")]


def curl(url, metodo="GET", cuerpo=None, timeout=60):
    cmd = ["docker", "exec", NODO, "curl", "-s", "-m", str(timeout), "-X", metodo]
    if cuerpo is not None:
        cmd += ["-H", "Content-Type: application/json", "-d", json.dumps(cuerpo)]
    return _run(cmd + [url], timeout=timeout + 30)


def fijar_banderas(ns, banderas):
    """Fija {servicio: cuerpo} en cada pod y comprueba el estado leído; {servicio/ip: estado}."""
    out = {}
    for app, cuerpo in banderas.items():
        puerto = PUERTO_BANDERAS[app]
        for ip in pods(ns, app):
            curl(f"http://{ip}:{puerto}/admin/brazo", "POST", cuerpo)
            estado = json.loads(curl(f"http://{ip}:{puerto}/admin/estado"))
            if any(estado.get(k) != v for k, v in cuerpo.items()):
                raise RuntimeError(f"{app} {ip}: estado {estado}")
            out[f"{app}/{ip}"] = estado
    return out


def estados(ns):
    return {f"{app}/{ip}": json.loads(curl(f"http://{ip}:{puerto}/admin/estado"))
            for app, puerto in PUERTO_ADMIN.items() for ip in pods(ns, app)}


def contadores(ns):
    out = {}
    for app, puerto in PUERTO_ADMIN.items():
        ips = pods(ns, app)
        if len(ips) != 1:
            raise RuntimeError(f"{app}: {len(ips)} pods; el censo exige una réplica")
        out[app] = json.loads(curl(f"http://{ips[0]}:{puerto}/admin/llamadas"))
    return out


def trazas_jaeger(ns, desde_us, hasta_us):
    ip = pods(ns, "jaeger")[0]
    trazas = []
    for servicio in CLIENTES:
        texto = curl(f"http://{ip}:16686/api/traces?service={servicio}&start={desde_us}&end={hasta_us}&limit=20000", timeout=120)
        trazas += json.loads(texto).get("data") or []
    return trazas


def nodo_ip():
    return _run(["docker", "inspect", "-f", "{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}", NODO]).strip()


def censo(ns, nodeport, variante, viajes, espera_s=15):
    if variante == "sin_divisas":
        est = estados(ns)
        if not all(e.get("divisas_en_proceso") and e.get("divisas_fijas") for e in est.values()):
            raise RuntimeError(f"variante sin_divisas con estados {est}")
        if pods(ns, "currencyservice"):
            raise RuntimeError("currencyservice sigue desplegado")
        banderas = est
    else:
        banderas = fijar_banderas(ns, BANDERAS[variante])
    host = nodo_ip()
    c0 = contadores(ns)
    t0 = int(time.time() * 1e6)
    capturas = []
    base = int(time.time())
    for i in range(viajes):
        p1, p2 = vb.PRODUCTOS[i % 9], vb.PRODUCTOS[(i + 1) % 9]
        sesion = f"00000000-0000-4000-9000-{(base * 1000 + i) % 10**12:012d}"
        pasos = vb.viaje(host, nodeport, sesion, p1, p2, "EUR", cuerpos=True)
        capturas.append({"productos": [p1, p2], "admitido": vb.admitido(pasos),
                         "confirmacion": pasos[-1].get("confirmacion"),
                         "paginas": [hechos_pagina(p) for p in pasos]})
        time.sleep(0.2)
    time.sleep(1.0)
    c1 = contadores(ns)
    time.sleep(espera_s)  # lotes del SDK (5 s) y del colector antes de leer Jaeger
    t1 = int(time.time() * 1e6)
    spans = spans_cliente(trazas_jaeger(ns, t0, t1))
    traza = resumen_spans(spans, viajes)
    por_contador = diferencias_contador(c0, c1, viajes)
    esperado = prediccion(variante)
    esperado_contador = {k: v for k, v in esperado.items() if not k.startswith("recommendationservice")}
    errores = []
    if not all(c["admitido"] for c in capturas):
        errores.append("viajes no admitidos: " + str(sum(1 for c in capturas if not c["admitido"])))
    errores += ["traza: " + e for e in comparar_prediccion(traza["por_arista"], esperado, tolerancia(variante))]
    errores += ["traza: " + e for e in comparar_metodos(traza["por_metodo"], variante)]
    errores += ["contador: " + e for e in comparar_prediccion(por_contador, esperado_contador, tolerancia(variante))]
    return {
        "ns": ns, "variante": variante, "viajes": viajes, "banderas": banderas,
        "intervalo_us": [t0, t1],
        "prediccion": {"llamadas_por_viaje": sum(esperado.values()), "aristas": len(esperado), "por_arista": esperado},
        "traza": traza, "contador_por_arista": por_contador,
        "contador_llamadas_por_viaje": round(sum(por_contador.values()), 3),
        "capturas": capturas, "errores": errores, "ok": not errores,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="orden", required=True)
    c = sub.add_parser("censo")
    c.add_argument("--variante", choices=sorted(list(BANDERAS) + ["sin_divisas"]), required=True)
    c.add_argument("--viajes", type=int, default=20)
    q = sub.add_parser("equivalencia")
    q.add_argument("capturas", nargs="+")
    b = sub.add_parser("banderas")
    b.add_argument("--variante", choices=sorted(BANDERAS), required=True)
    for p in (c, q, b):
        p.add_argument("--ns", default=NS)
        p.add_argument("--nodeport", type=int, default=NODEPORT)
        p.add_argument("--salida")
    args = ap.parse_args(argv)
    if args.orden == "censo":
        out = censo(args.ns, args.nodeport, args.variante, args.viajes)
    elif args.orden == "banderas":
        out = {"estados": fijar_banderas(args.ns, BANDERAS[args.variante]), "ok": True}
    else:
        datos = [json.loads(Path(p).read_text()) for p in args.capturas]
        ref = datos[0]
        comparaciones = []
        for d in datos[1:]:
            errores = comparar_hechos(ref["capturas"], d["capturas"])
            comparaciones.append({"referencia": ref["variante"], "variante": d["variante"], "viajes": len(d["capturas"]),
                                  "errores": errores[:50], "n_errores": len(errores)})
        out = {"comparaciones": comparaciones, "ok": all(x["n_errores"] == 0 for x in comparaciones)}
    texto = json.dumps(out, indent=1, ensure_ascii=False)
    if args.salida:
        Path(args.salida).write_text(texto + "\n")
    else:
        print(texto)
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
