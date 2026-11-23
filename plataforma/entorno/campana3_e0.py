"""E0, parte D.1: el arnés de la campaña 3 sin cambios, con RAPL limitado a las zonas legibles.

    taskset -c 5,11 python3 plataforma/entorno/campana3_e0.py capturar --params plataforma/entorno/campana/e0-campana3.json

`campana2.Cluster.snapshot` lee RAPL con `lectores_host.read_rapl`, que exige poder leer todas las subzonas;
sin `sudo chmod a+r` sobre `intel-rapl:0:1` y `intel-rapl:0:2` (uncore y dram) la primera ventana termina
con `PermissionError`. El protocolo de E0, al inscribirse, fija que RAPL registra solo `package` y `core`.
Este lanzador sustituye ese lector por `campana.leer_rapl` (las mismas lecturas de las zonas legibles, con
las ilegibles listadas en `range._ilegibles`) y no cambia nada más: ventana, reglas, carga en lazo cerrado,
calentamiento y comprobación de equivalencia son los de `campana3.py`. `rapl_joules` ignora la clave
`range`, así que la energía de `package` y `core` se calcula igual; `rapl_dram` queda vacía.
"""

import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno import campana as c
from entorno import campana2 as c2
from entorno import campana3 as c3


def _inhibir(argv):
    """Como `campana3._inhibited`, pero reejecutando este lanzador (y no campana3.py) bajo systemd-inhibit."""
    if os.environ.get("CAMPANA3_INHIBITED") == "1" or not argv or argv[0] != "capturar":
        return
    env = dict(os.environ, CAMPANA3_INHIBITED="1", CAMPANA2_INHIBITED="1")
    cmd = ["systemd-inhibit", "--what=sleep:idle:handle-lid-switch", "--who=campana3-e0", "--why=E0 D.1", "--mode=block",
           sys.executable, str(Path(__file__).resolve()), *argv]
    raise SystemExit(subprocess.call(cmd, env=env))


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    _inhibir(argv)
    c2.read_rapl = c.leer_rapl
    return c3.main(argv)


if __name__ == "__main__":
    main()
