"""Registra las cuentas de carga (carga-01..NN, con dirección y tarjeta) en una copia de Sock Shop.

    python3 plataforma/entorno/sembrar_cuentas.py --plan plataforma/entorno/campana/s2.json --copia ss-x [--cuentas 40]

Es lo que hace `campana.py` al empezar una captura (`asegurar_cuentas`), separado para las comprobaciones que
se lanzan fuera del arnés (`plataforma/refactor/x/banderas.py comprobar`, `muestra`…): necesitan que exista
carga-01 con su dirección y su tarjeta, y una copia cuyo `user-db` se ha recreado (por ejemplo, tras escalarla a 0)
arranca vacía. Es idempotente: una cuenta que ya existe solo se completa con lo que le falte. Por omisión
registra tantas cuentas como usará la tasa más alta del plan (`generador_abierto.cuentas_para`), o las que diga
`cuentas` del plan.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno import campana as c
from entorno.generador_abierto import cuentas_para


def numero_de_cuentas(plan, minimo=None):
    n = plan.get("cuentas") or max((cuentas_para(nv["tasa"]) for nv in plan.get("niveles") or [] if not nv.get("sin_carga")),
                                   default=cuentas_para(1))
    return max(n, minimo or 0)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--plan", required=True)
    parser.add_argument("--copia", required=True)
    parser.add_argument("--cuentas", type=int, help="mínimo de cuentas (las de las comprobaciones, p. ej. 30 para `muestra`)")
    args = parser.parse_args(argv)
    plan = json.loads(Path(args.plan).read_text())
    if args.copia not in (plan.get("copias") or {}):
        parser.error(f"la copia {args.copia} no está en el plan")
    n = numero_de_cuentas(plan, args.cuentas)
    # Como el arnés al empezar: el Redis de sesiones debe aceptar escrituras (véase banderas.preparar_sesiones).
    c.preparar_copia(c.sistemas.perfil(plan), args.copia)
    c.asegurar_cuentas(plan, args.copia, n)
    print(json.dumps({"copia": args.copia, "frente": c.frente(plan, args.copia), "cuentas": f"carga-01..carga-{n:02d}"}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
