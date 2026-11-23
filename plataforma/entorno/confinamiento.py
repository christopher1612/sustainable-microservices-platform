"""Reparto de CPU del anfitrión entre el clúster, el generador y el arnés.

    python3 plataforma/entorno/confinamiento.py plan
    python3 plataforma/entorno/confinamiento.py aplicar --estado material-local/tmp/entorno/cpuset.json
    python3 plataforma/entorno/confinamiento.py verificar [--generador PID] [--arnes PID]
    python3 plataforma/entorno/confinamiento.py revertir --estado material-local/tmp/entorno/cpuset.json

El reparto respeta los pares de hiperhilos: cada grupo recibe núcleos físicos completos, nunca
un hilo suelto, para que el generador no comparta unidades de ejecución con un servicio medido.
En el i7-9750H los pares son (0,6), (1,7), …, (5,11); se leen de
`/sys/devices/system/cpu/cpu*/topology/thread_siblings_list`, no se suponen. Por omisión:

- arnés y sistema: el primer núcleo (CPU 0 y 6);
- generador: el último núcleo (CPU 5 y 11);
- nodos del clúster: el resto (CPU 1-4 y 7-10).

Los nodos kind son contenedores de Docker, así que el confinamiento del clúster es
`docker update --cpuset-cpus` sobre los tres contenedores; los pods heredan el conjunto a través
de la jerarquía de cgroups. El generador se confina a sí mismo (`generador_abierto.py --cpus`) y
el arnés con `os.sched_setaffinity`. El escritorio y el resto de procesos del anfitrión no se
confinan (haría falta root); por eso el protocolo pide capturar sin uso interactivo, y la
verificación informa qué parte del CPU de los núcleos del generador no es del generador.

La aplicación guarda el cpuset previo de cada contenedor y la reversión lo restablece. Un
cpuset vacío (sin restricción, el estado de fábrica de kind) se restablece como la lista de
todas las CPU en línea, que es equivalente.
"""

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

NODOS = ("tesis-control-plane", "tesis-worker", "tesis-worker2")
CPU_BASE = "sys/devices/system/cpu"


# Listas de CPU ------------------------------------------------------------------------

def parse_lista(texto):
    """'1-4,7-10' -> [1, 2, 3, 4, 7, 8, 9, 10]."""
    out = set()
    for parte in (texto or "").strip().split(","):
        parte = parte.strip()
        if not parte:
            continue
        if "-" in parte:
            a, b = parte.split("-", 1)
            out.update(range(int(a), int(b) + 1))
        else:
            out.add(int(parte))
    return sorted(out)


def formato_lista(cpus):
    """[1, 2, 3, 4, 7, 8, 9, 10] -> '1-4,7-10'."""
    cpus = sorted(set(cpus))
    tramos = []
    for cpu in cpus:
        if tramos and cpu == tramos[-1][1] + 1:
            tramos[-1][1] = cpu
        else:
            tramos.append([cpu, cpu])
    return ",".join(f"{a}-{b}" if b > a else str(a) for a, b in tramos)


# Topología ---------------------------------------------------------------------------

def nucleos(root="/"):
    """Núcleos físicos como tuplas ordenadas de CPU hermanas, leídas de sysfs."""
    base = Path(root) / CPU_BASE
    vistos = set()
    for cpu in sorted(base.glob("cpu[0-9]*"), key=lambda p: int(p.name[3:])):
        archivo = cpu / "topology" / "thread_siblings_list"
        if archivo.is_file():
            vistos.add(tuple(parse_lista(archivo.read_text())))
    return sorted(vistos)


def plan(lista_nucleos, generador=1, arnes=1):
    """Grupos de CPU por núcleos completos: arnés al principio, generador al final."""
    if generador < 1 or arnes < 1 or generador + arnes >= len(lista_nucleos):
        raise ValueError("hacen falta núcleos para el arnés, el generador y al menos uno para el clúster")
    grupo_arnes = lista_nucleos[:arnes]
    grupo_gen = lista_nucleos[len(lista_nucleos) - generador:]
    grupo_nodos = lista_nucleos[arnes:len(lista_nucleos) - generador]

    def cpus(grupo):
        return sorted(c for nucleo in grupo for c in nucleo)

    return {
        "nodos": cpus(grupo_nodos),
        "generador": cpus(grupo_gen),
        "arnes": cpus(grupo_arnes),
        "nucleos": [list(n) for n in lista_nucleos],
    }


def pares_completos(cpus, lista_nucleos):
    """True si `cpus` es una unión de núcleos físicos completos."""
    conjunto = set(cpus)
    return all(set(n) <= conjunto or not (set(n) & conjunto) for n in lista_nucleos)


def comprobar_plan(p):
    """Errores de un plan: solapes, hilos sueltos o CPU fuera de la topología."""
    errores = []
    grupos = {k: set(p[k]) for k in ("nodos", "generador", "arnes")}
    todas = {c for n in p["nucleos"] for c in n}
    for a in grupos:
        for b in grupos:
            if a < b and grupos[a] & grupos[b]:
                errores.append(f"{a} y {b} comparten CPU {formato_lista(grupos[a] & grupos[b])}")
        if not grupos[a]:
            errores.append(f"{a} sin CPU")
        if grupos[a] - todas:
            errores.append(f"{a} usa CPU inexistentes {formato_lista(grupos[a] - todas)}")
        if not pares_completos(grupos[a], [tuple(n) for n in p["nucleos"]]):
            errores.append(f"{a} parte un par de hiperhilos")
    return errores


# Aplicación y reversión ------------------------------------------------------------------

def _run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, check=True).stdout


def cpuset_docker(nodo, run=_run):
    return run(["docker", "inspect", "-f", "{{.HostConfig.CpusetCpus}}", nodo]).strip()


def aplicar(p, ruta_estado, nodos=NODOS, run=_run):
    """docker update --cpuset-cpus en los nodos; guarda el estado previo para revertir."""
    errores = comprobar_plan(p)
    if errores:
        raise ValueError("; ".join(errores))
    ruta_estado = Path(ruta_estado)
    if ruta_estado.is_file():
        previo = json.loads(ruta_estado.read_text())["previo"]
    else:
        previo = {nodo: cpuset_docker(nodo, run) for nodo in nodos}
    ruta_estado.parent.mkdir(parents=True, exist_ok=True)
    ruta_estado.write_text(json.dumps({"previo": previo, "plan": p, "t": time.time()}, indent=1) + "\n")
    lista = formato_lista(p["nodos"])
    for nodo in nodos:
        run(["docker", "update", "--cpuset-cpus", lista, nodo])
    return previo


def revertir(ruta_estado, todas=None, run=_run):
    """Restablece el cpuset previo; uno vacío vuelve como la lista de todas las CPU."""
    estado = json.loads(Path(ruta_estado).read_text())
    todas = todas or formato_lista(c for n in estado["plan"]["nucleos"] for c in n)
    hecho = {}
    for nodo, valor in estado["previo"].items():
        destino = valor or todas
        run(["docker", "update", "--cpuset-cpus", destino, nodo])
        hecho[nodo] = destino
    return hecho


# Verificación ---------------------------------------------------------------------------

def parse_stat_por_cpu(texto):
    """{cpu: (ocupado, total)} en ticks, desde /proc/stat."""
    out = {}
    for linea in texto.splitlines():
        if linea.startswith("cpu") and linea[3:4].isdigit():
            partes = linea.split()
            v = [int(x) for x in partes[1:]] + [0] * 8
            user, nice, system, idle, iowait, irq, softirq, steal = v[:8]
            ocupado = user + nice + system + irq + softirq + steal
            out[int(partes[0][3:])] = (ocupado, ocupado + idle + iowait)
    return out


def uso_por_cpu(antes, despues):
    """Fracción ocupada de cada CPU entre dos lecturas de /proc/stat."""
    out = {}
    for cpu, (o1, t1) in despues.items():
        o0, t0 = antes.get(cpu, (o1, t1))
        out[cpu] = (o1 - o0) / (t1 - t0) if t1 > t0 else 0.0
    return out


def uso_por_grupo(uso, p):
    """Núcleos ocupados en cada grupo del plan (suma de fracciones por CPU)."""
    return {g: round(sum(uso.get(c, 0.0) for c in p[g]), 4) for g in ("nodos", "generador", "arnes")}


def cpuset_efectivo_nodo(id_nodo, root="/"):
    ruta = Path(root) / f"sys/fs/cgroup/system.slice/docker-{id_nodo}.scope/cpuset.cpus.effective"
    return parse_lista(ruta.read_text())


def cpusets_de_pods(id_nodo, root="/"):
    """{cgroup de pod: cpuset efectivo} bajo un nodo kind."""
    base = Path(root) / f"sys/fs/cgroup/system.slice/docker-{id_nodo}.scope/kubelet.slice/kubelet-kubepods.slice"
    out = {}
    for ruta in base.rglob("cpuset.cpus.effective"):
        if "-pod" in ruta.parent.name:
            out[ruta.parent.name] = parse_lista(ruta.read_text())
    return out


def afinidad(pid):
    try:
        return sorted(os.sched_getaffinity(pid))
    except (ProcessLookupError, PermissionError):
        return None


def verificar(p, ids_nodos, pids_generador=(), pids_arnes=(), root="/"):
    """Comprueba el reparto en vivo; devuelve {"ok": bool, "fallos": [...], ...}."""
    fallos = list(comprobar_plan(p))
    nodos = {}
    esperado = set(p["nodos"])
    for nodo, ident in ids_nodos.items():
        efectivo = cpuset_efectivo_nodo(ident, root)
        pods = cpusets_de_pods(ident, root)
        fuera = sorted(nombre for nombre, cpus in pods.items() if not set(cpus) <= esperado)
        nodos[nodo] = {"cpuset": formato_lista(efectivo), "pods": len(pods), "pods_fuera": fuera}
        if set(efectivo) != esperado:
            fallos.append(f"{nodo}: cpuset {formato_lista(efectivo)} y no {formato_lista(esperado)}")
        if fuera:
            fallos.append(f"{nodo}: {len(fuera)} pods fuera del cpuset")
    procesos = {}
    for rol, pids, grupo in (("generador", pids_generador, "generador"), ("arnes", pids_arnes, "arnes")):
        for pid in pids:
            cpus = afinidad(pid)
            procesos[f"{rol}:{pid}"] = formato_lista(cpus) if cpus else None
            if cpus is None:
                fallos.append(f"{rol} {pid}: no existe")
            elif not set(cpus) <= set(p[grupo]):
                fallos.append(f"{rol} {pid}: afinidad {formato_lista(cpus)} fuera de {formato_lista(p[grupo])}")
    return {"ok": not fallos, "fallos": fallos, "nodos": nodos, "procesos": procesos}


def muestra_uso(segundos=2.0, root="/"):
    ruta = Path(root) / "proc/stat"
    antes = parse_stat_por_cpu(ruta.read_text())
    time.sleep(segundos)
    return uso_por_cpu(antes, parse_stat_por_cpu(ruta.read_text()))


def ids_nodos(nodos=NODOS, run=_run):
    return {n: run(["docker", "inspect", "-f", "{{.Id}}", n]).strip() for n in nodos}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("orden", choices=("plan", "aplicar", "verificar", "revertir", "uso"))
    parser.add_argument("--estado", default="material-local/tmp/entorno/cpuset.json")
    parser.add_argument("--generador", type=int, action="append", default=[])
    parser.add_argument("--arnes", type=int, action="append", default=[])
    parser.add_argument("--nucleos-generador", type=int, default=1)
    parser.add_argument("--nucleos-arnes", type=int, default=1)
    args = parser.parse_args(argv)
    p = plan(nucleos(), args.nucleos_generador, args.nucleos_arnes)
    if args.orden == "plan":
        salida = {k: formato_lista(v) if k != "nucleos" else v for k, v in p.items()}
    elif args.orden == "aplicar":
        salida = {"previo": aplicar(p, args.estado), "nodos": formato_lista(p["nodos"])}
    elif args.orden == "revertir":
        salida = {"restablecido": revertir(args.estado)}
    elif args.orden == "uso":
        salida = uso_por_grupo(muestra_uso(), p)
    else:
        salida = verificar(p, ids_nodos(), args.generador, args.arnes)
    print(json.dumps(salida, indent=1))
    return 0 if salida.get("ok", True) else 1


if __name__ == "__main__":
    sys.exit(main())
