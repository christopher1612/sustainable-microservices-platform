"""Memoria por pod y por nodo kind (cgroup v2) y regla de validez por presión real.

    python3 plataforma/entorno/memoria_cgroup.py --ns ss-x --segundos 30

Se leen en los bordes de cada ventana, sin privilegios, del mismo directorio que ya resuelve
`lectores_host.find_pod_cgroup` (y del `docker-<id>.scope` de cada nodo):

- `memory.current` y `memory.swap.current` (muestra al cierre);
- `memory.stat`: `anon`, `file`, `pgfault`, `pgmajfault`, `workingset_refault_anon`,
  `workingset_refault_file`, `pswpin`, `pswpout` (contadores: se toma la diferencia);
- `memory.events`: `high`, `max`, `oom`, `oom_kill`;
- `memory.pressure` (PSI): microsegundos acumulados de bloqueo `some` y `full`.

Del anfitrión: `MemAvailable`, `pswpin`, `pswpout`, `pgmajfault`, `pgscan_kswapd`,
`pgscan_direct` de `/proc/vmstat` y `/proc/pressure/memory`.

Regla de memoria v2. Sustituye a la de las campañas 2 y 3 (`campana2.window_reasons`, regla de
intercambio relativa al reposo), que invalidó 53 ventanas por mover entre 1 y 3 MiB a zram con
más de 4,3 GiB disponibles y sin efecto en el costo por pedido (informe 07 §4, informe 10 §8.2).
Una ventana es inválida por memoria solo si hay evidencia de presión que pueda haber detenido a
un proceso medido:

1. bloqueo `full` de memoria del anfitrión (PSI) en la ventana por encima del 1 % de su duración;
2. bloqueo `full` de memoria de algún pod medido por encima del 1 % de la ventana;
3. lectura desde el intercambio (`pswpin` del anfitrión) por encima de 256 páginas (1 MiB);
4. fallos mayores del espacio de nombres medido por encima del umbral que fije el piloto
   (sin umbral, solo se informan);
5. `MemAvailable` por debajo de 1 GiB en algún momento de la ventana;
6. algún `oom_kill` nuevo en un pod medido o en un nodo.

El intercambio de salida (`pswpout`) y los eventos `max`/`high` se informan como descriptivos:
mover páginas frías a zram o reclamar en el límite del cgroup no detiene por sí solo a un
proceso, y si lo hace aparece en el PSI.
"""

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

CAMPOS_STAT = ("anon", "file", "pgfault", "pgmajfault", "workingset_refault_anon", "workingset_refault_file", "pswpin", "pswpout")
CONTADORES_STAT = ("pgfault", "pgmajfault", "workingset_refault_anon", "workingset_refault_file", "pswpin", "pswpout")
CAMPOS_EVENTOS = ("high", "max", "oom", "oom_kill")
CAMPOS_VMSTAT = ("pswpin", "pswpout", "pgmajfault", "pgscan_kswapd", "pgscan_direct")

PSI_FULL_MAX = 0.01
PSWPIN_MAX_PAGINAS = 256
MEM_DISPONIBLE_MIN = 2**30


# Lectores puros ----------------------------------------------------------------------------

def parse_claves(texto, campos=None):
    """'clave valor' por línea -> {clave: int}; con `campos`, solo esas claves."""
    out = {}
    for linea in texto.splitlines():
        partes = linea.split()
        if len(partes) == 2 and (campos is None or partes[0] in campos):
            try:
                out[partes[0]] = int(partes[1])
            except ValueError:
                continue
    return out


def parse_pressure(texto):
    """{"some": {"avg10", "avg60", "avg300", "total"}, "full": {...}} de un archivo PSI."""
    out = {}
    for linea in texto.splitlines():
        partes = linea.split()
        if not partes or partes[0] not in ("some", "full"):
            continue
        fila = {}
        for par in partes[1:]:
            clave, _, valor = par.partition("=")
            fila[clave] = int(valor) if clave == "total" else float(valor)
        out[partes[0]] = fila
    return out


def parse_meminfo_disponible(texto):
    for linea in texto.splitlines():
        if linea.startswith("MemAvailable:"):
            return int(linea.split()[1]) * 1024
    raise ValueError("MemAvailable no está en /proc/meminfo")


def _leer(ruta):
    try:
        return Path(ruta).read_text()
    except OSError:
        return None


def leer_cgroup(directorio):
    """Una lectura de memoria de un cgroup; None si el cgroup ya no existe."""
    d = Path(directorio)
    actual = _leer(d / "memory.current")
    if actual is None:
        return None
    presion = parse_pressure(_leer(d / "memory.pressure") or "")
    swap = _leer(d / "memory.swap.current")
    return {
        "current": int(actual),
        "swap_current": int(swap) if swap is not None else None,
        "stat": parse_claves(_leer(d / "memory.stat") or "", CAMPOS_STAT),
        "events": parse_claves(_leer(d / "memory.events") or "", CAMPOS_EVENTOS),
        "psi_some_us": (presion.get("some") or {}).get("total"),
        "psi_full_us": (presion.get("full") or {}).get("total"),
    }


def leer_host(root="/"):
    base = Path(root)
    presion = parse_pressure(_leer(base / "proc/pressure/memory") or "")
    return {
        "mem_available": parse_meminfo_disponible((base / "proc/meminfo").read_text()),
        "vmstat": parse_claves((base / "proc/vmstat").read_text(), CAMPOS_VMSTAT),
        "psi_some_us": (presion.get("some") or {}).get("total"),
        "psi_full_us": (presion.get("full") or {}).get("total"),
        "psi_some_avg60": (presion.get("some") or {}).get("avg60"),
    }


def nodo_cgroup(id_nodo, root="/"):
    return Path(root) / f"sys/fs/cgroup/system.slice/docker-{id_nodo}.scope"


class MemoriaCluster:
    """Lecturas de memoria de pods {nombre: {"servicio", "ruta"}} y nodos {nombre: id}."""

    def __init__(self, pods, ids_nodos, root="/"):
        self.pods = dict(pods)
        self.ids_nodos = dict(ids_nodos)
        self.root = root

    def actualizar(self, pods):
        self.pods = dict(pods)

    def leer(self):
        return {
            "t": time.time(),
            "pods": {n: {"servicio": i.get("servicio"), **(leer_cgroup(i["ruta"]) or {"ausente": True})} for n, i in self.pods.items()},
            "nodos": {n: leer_cgroup(nodo_cgroup(ident, self.root)) for n, ident in self.ids_nodos.items()},
            "host": leer_host(self.root),
        }


# Diferencias y regla -------------------------------------------------------------------------

def _resta(a, b, clave):
    if a is None or b is None or a.get(clave) is None or b.get(clave) is None:
        return None
    return b[clave] - a[clave]


def _delta_cgroup(a, b):
    if not a or not b or a.get("ausente") or b.get("ausente"):
        return None
    fila = {"current_fin": b["current"], "swap_current_fin": b.get("swap_current")}
    for campo in CONTADORES_STAT:
        fila[campo] = _resta(a["stat"], b["stat"], campo)
    for campo in CAMPOS_EVENTOS:
        fila[f"events_{campo}"] = _resta(a["events"], b["events"], campo)
    fila["psi_some_us"] = _resta(a, b, "psi_some_us")
    fila["psi_full_us"] = _resta(a, b, "psi_full_us")
    return fila


def _sumar(filas):
    out = {}
    for fila in filas:
        for clave, valor in fila.items():
            if valor is None:
                continue
            if clave.startswith("psi_"):
                out[clave] = max(out.get(clave, 0), valor)
            else:
                out[clave] = out.get(clave, 0) + valor
    return out


def delta(antes, despues):
    """Diferencias por pod, por servicio, del espacio de nombres, por nodo y del anfitrión.

    En el agregado por servicio y en el total, los contadores se suman y el PSI se toma como el
    máximo de los pods (los tiempos de bloqueo de pods distintos no son aditivos).
    """
    pods = {n: _delta_cgroup(a, despues["pods"].get(n)) for n, a in antes["pods"].items()}
    faltan = sorted(n for n, fila in pods.items() if fila is None)
    por_servicio = {}
    for nombre, fila in pods.items():
        if fila is not None:
            por_servicio.setdefault(antes["pods"][nombre].get("servicio"), []).append(fila)
    host = {
        "mem_available_fin": despues["host"]["mem_available"],
        "psi_some_us": _resta(antes["host"], despues["host"], "psi_some_us"),
        "psi_full_us": _resta(antes["host"], despues["host"], "psi_full_us"),
    }
    for campo in CAMPOS_VMSTAT:
        host[campo] = _resta(antes["host"]["vmstat"], despues["host"]["vmstat"], campo)
    return {
        "duracion_s": despues["t"] - antes["t"],
        "pods": {n: f for n, f in pods.items() if f is not None},
        "faltan": faltan,
        "por_servicio": {s: _sumar(f) for s, f in por_servicio.items()},
        "total": _sumar([f for f in pods.values() if f is not None]),
        "nodos": {n: _delta_cgroup(a, despues["nodos"].get(n)) for n, a in antes["nodos"].items()},
        "host": host,
    }


def razones_memoria(d, mem_disponible_min=None, umbral_majfault=None):
    """Regla de memoria v2 sobre un `delta`. Lista vacía: sin evidencia de presión."""
    razones = []
    duracion = d["duracion_s"]
    limite_us = PSI_FULL_MAX * duracion * 1_000_000
    full_host = d["host"].get("psi_full_us")
    if full_host is not None and full_host > limite_us:
        razones.append(f"memoria: PSI full del anfitrión {full_host / 1e6:.2f} s en {duracion:.0f} s")
    for pod, fila in sorted(d["pods"].items()):
        if fila.get("psi_full_us") is not None and fila["psi_full_us"] > limite_us:
            razones.append(f"memoria: PSI full de {pod} {fila['psi_full_us'] / 1e6:.2f} s")
    pswpin = d["host"].get("pswpin")
    if pswpin is not None and pswpin > PSWPIN_MAX_PAGINAS:
        razones.append(f"memoria: pswpin +{pswpin} páginas")
    majfault = d["total"].get("pgmajfault")
    if umbral_majfault is not None and majfault is not None and majfault > umbral_majfault:
        razones.append(f"memoria: {majfault} fallos mayores en el espacio de nombres")
    minimo = mem_disponible_min if mem_disponible_min is not None else d["host"].get("mem_available_fin")
    if minimo is not None and minimo < MEM_DISPONIBLE_MIN:
        razones.append(f"memoria: MemAvailable {minimo / 2**30:.2f} GiB")
    for pod, fila in sorted(d["pods"].items()):
        if fila.get("events_oom_kill"):
            razones.append(f"memoria: oom_kill en {pod}")
    for nodo, fila in sorted((d.get("nodos") or {}).items()):
        if fila and fila.get("events_oom_kill"):
            razones.append(f"memoria: oom_kill en el nodo {nodo}")
    return razones


def descriptivos(d):
    """Lo que la regla v2 no usa para invalidar pero se informa."""
    return {
        "pswpout_host": d["host"].get("pswpout"),
        "pgmajfault_host": d["host"].get("pgmajfault"),
        "pgscan_direct_host": d["host"].get("pgscan_direct"),
        "pswpout_ns": d["total"].get("pswpout"),
        "pgmajfault_ns": d["total"].get("pgmajfault"),
        "events_max_ns": d["total"].get("events_max"),
        "events_high_ns": d["total"].get("events_high"),
        "psi_some_host_us": d["host"].get("psi_some_us"),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--ns", required=True)
    parser.add_argument("--segundos", type=float, default=10)
    args = parser.parse_args(argv)
    if __package__ and "." in __package__:
        from .contadores_perf import pods_de_ns
    else:
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        from entorno.contadores_perf import pods_de_ns
    nodos = ("tesis-control-plane", "tesis-worker", "tesis-worker2")
    ids = {n: subprocess.run(["docker", "inspect", "-f", "{{.Id}}", n], capture_output=True, text=True, check=True).stdout.strip() for n in nodos}
    mem = MemoriaCluster(pods_de_ns(args.ns, ids), ids)
    a = mem.leer()
    time.sleep(args.segundos)
    d = delta(a, mem.leer())
    salida = {"razones": razones_memoria(d), "descriptivos": descriptivos(d), "total": d["total"], "host": d["host"],
              "nodos": d["nodos"], "por_servicio_current_mib": {s: round(f.get("current_fin", 0) / 2**20, 1) for s, f in d["por_servicio"].items()}}
    print(json.dumps(salida, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
