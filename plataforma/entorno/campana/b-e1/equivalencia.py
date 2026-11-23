"""Equivalencia funcional de B-E1 en las dos copias de Online Boutique (protocoloBE1.md §2).

    python3 plataforma/entorno/campana/b-e1/equivalencia.py [--viajes 18] [--salida E.json]

En cada copia (ob-a, NodePort 30111, y ob-b, 30112), `--viajes` viajes seguidos del generador
determinista (`viaje_boutique.viaje`, sesiones nuevas, productos en rotación, divisa EUR) con los
cuerpos de las páginas; de cada página se guardan los «hechos» de `refactor/boutique/comprobaciones.py`
(estado, título, importes en orden, número de enlaces a productos y total del pedido) y se comparan
viaje a viaje entre las dos copias con `comprobaciones.comparar_hechos`. No necesita trazado ni el
punto de control `/admin` (las imágenes de referencia no lo tienen). Termina con 0 si todos los viajes
se admiten en las dos copias y los hechos coinciden.
"""

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from entorno import campana2 as c2  # noqa: E402
from entorno import viaje_boutique as vb  # noqa: E402
from refactor.boutique import comprobaciones as cb  # noqa: E402

COPIAS = {"ob-a": 30111, "ob-b": 30112}


def capturas(host, puerto, viajes, prefijo):
    out = []
    for i in range(viajes):
        p1, p2 = vb.PRODUCTOS[i % 9], vb.PRODUCTOS[(i + 1) % 9]
        sesion = f"00000000-0000-4000-a000-{(prefijo * 1000 + i) % 10**12:012d}"
        pasos = vb.viaje(host, puerto, sesion, p1, p2, "EUR", cuerpos=True)
        out.append({"productos": [p1, p2], "admitido": vb.admitido(pasos), "paginas": [cb.hechos_pagina(p) for p in pasos]})
        time.sleep(0.2)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--viajes", type=int, default=18)
    ap.add_argument("--salida")
    args = ap.parse_args(argv)
    host = c2.node_ip()
    prefijo = int(time.time())
    datos = {ns: capturas(host, puerto, args.viajes, prefijo + k) for k, (ns, puerto) in enumerate(COPIAS.items())}
    errores = cb.comparar_hechos(datos["ob-a"], datos["ob-b"])
    no_admitidos = {ns: sum(1 for c in caps if not c["admitido"]) for ns, caps in datos.items()}
    out = {"viajes": args.viajes, "no_admitidos": no_admitidos, "errores": errores[:50], "n_errores": len(errores),
           "ok": not errores and not any(no_admitidos.values())}
    texto = json.dumps(out, indent=1, ensure_ascii=False)
    if args.salida:
        Path(args.salida).write_text(texto + "\n")
    print(texto)
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
