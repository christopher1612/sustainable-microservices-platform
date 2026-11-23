"""Comprobaciones previas a cada bloque: si el anfitrión no está como se inscribió, no se mide.

    python3 plataforma/entorno/precondiciones.py [--perfil campana|humo] [--segundos 3]

Cada comprobación devuelve su valor, si pasa y, cuando no, qué hacer. Las que requieren root
traen el comando exacto, porque el arnés no tiene sudo y no lo intenta:

- RAPL legible (`intel-rapl:0` y `intel-rapl:0:0`);
- `kernel.perf_event_paranoid` <= 0 (contadores por cgroup);
- `vm.swappiness` <= el máximo del perfil;
- sin intercambio activo: lectura desde el intercambio (`pswpin`) durante la muestra, PSI de
  memoria (`some avg60`) y `MemAvailable` mínima;
- gobernador, EPP, `no_turbo` y frecuencia media;
- temperatura del paquete, si es legible;
- batería llena o sin cargar (la potencia del paquete no debe incluir la carga);
- procesos ajenos al clúster y al arnés con CPU alto durante la muestra;
- informativas (siempre pasan, quedan con su valor en el registro): `kernel.nmi_watchdog`,
  versión del núcleo (`uname -r`) y modelo de CPU (`/proc/cpuinfo`).

Los ajustes del anfitrión que hizo el dueño del equipo (RAPL legible, `perf_event_paranoid=-1`,
`swappiness=1`) no sobreviven a un reinicio; esta comprobación es la que lo detecta.
"""

import argparse
import json
import os
import sys
import time
from pathlib import Path

PERFILES = {
    # Captura formal: equipo dedicado, frecuencia fija como en las campañas 2 y 3.
    "campana": {
        "paranoid_max": 0,
        "swappiness_max": 1,
        "epp": ["performance"],
        "no_turbo": 1,
        "temp_max_c": 70.0,
        "bateria": ["Full", "Not charging"],
        "mem_disponible_min_gib": 6.0,
        "psi_some_avg60_max": 0.10,
        "pswpin_max_por_s": 1.0,
        "proceso_ajeno_max_nucleos": 0.25,
        "ajenos_total_max_nucleos": 0.50,
    },
    # Pruebas de humo: registra el estado de frecuencia sin exigirlo y tolera el escritorio.
    "humo": {
        "paranoid_max": 0,
        "swappiness_max": 10,
        "epp": None,
        "no_turbo": None,
        "temp_max_c": 85.0,
        "bateria": ["Full", "Not charging", "Charging"],
        "mem_disponible_min_gib": 3.0,
        "psi_some_avg60_max": 1.0,
        "pswpin_max_por_s": 10.0,
        "proceso_ajeno_max_nucleos": 0.75,
        "ajenos_total_max_nucleos": 2.0,
    },
}

RAPL = ("sys/class/powercap/intel-rapl:0/energy_uj", "sys/class/powercap/intel-rapl:0:0/energy_uj")


class PrecondicionFallida(RuntimeError):
    pass


def _texto(ruta):
    try:
        return Path(ruta).read_text().strip()
    except OSError:
        return None


def _entero(ruta):
    valor = _texto(ruta)
    try:
        return None if valor is None else int(valor)
    except ValueError:
        return None


def _fila(nombre, ok, valor, mensaje="", comando=None):
    fila = {"nombre": nombre, "ok": bool(ok), "valor": valor}
    if not ok:
        fila["mensaje"] = mensaje
        if comando:
            fila["comando"] = comando
    return fila


# Comprobaciones puras (reciben la raíz del sistema de archivos) -----------------------------

def rapl(root="/"):
    filas = []
    for rel in RAPL:
        valor = _entero(Path(root) / rel)
        filas.append(_fila(f"rapl:{rel.split('/')[3]}", valor is not None, valor,
                           f"{rel} no se puede leer", f"sudo chmod a+r /{rel}"))
    return filas


def paranoid(perfil, root="/"):
    valor = _entero(Path(root) / "proc/sys/kernel/perf_event_paranoid")
    return _fila("perf_event_paranoid", valor is not None and valor <= perfil["paranoid_max"], valor,
                 f"vale {valor}; los contadores por cgroup exigen <= {perfil['paranoid_max']}",
                 "sudo sysctl kernel.perf_event_paranoid=-1")


def swappiness(perfil, root="/"):
    valor = _entero(Path(root) / "proc/sys/vm/swappiness")
    return _fila("swappiness", valor is not None and valor <= perfil["swappiness_max"], valor,
                 f"vale {valor}; el máximo inscrito es {perfil['swappiness_max']}", "sudo sysctl vm.swappiness=1")


def _vmstat(root):
    out = {}
    for linea in (Path(root) / "proc/vmstat").read_text().splitlines():
        partes = linea.split()
        if len(partes) == 2 and partes[0] in ("pswpin", "pswpout"):
            out[partes[0]] = int(partes[1])
    return out


def _psi_some_avg60(root):
    for linea in (_texto(Path(root) / "proc/pressure/memory") or "").splitlines():
        if linea.startswith("some"):
            for par in linea.split()[1:]:
                if par.startswith("avg60="):
                    return float(par[6:])
    return None


def _disponible(root):
    for linea in (Path(root) / "proc/meminfo").read_text().splitlines():
        if linea.startswith("MemAvailable:"):
            return int(linea.split()[1]) * 1024
    return None


def intercambio(perfil, antes, despues, segundos, root="/"):
    filas = []
    tasa = (despues["pswpin"] - antes["pswpin"]) / segundos if segundos > 0 else 0.0
    filas.append(_fila("pswpin_por_s", tasa <= perfil["pswpin_max_por_s"], round(tasa, 2),
                       f"{tasa:.1f} páginas/s leídas desde el intercambio: hay presión activa; esperar o liberar memoria"))
    psi = _psi_some_avg60(root)
    filas.append(_fila("psi_memoria_some_avg60", psi is None or psi <= perfil["psi_some_avg60_max"], psi,
                       f"PSI de memoria {psi} por encima de {perfil['psi_some_avg60_max']}"))
    disponible = _disponible(root)
    minimo = perfil["mem_disponible_min_gib"] * 2**30
    filas.append(_fila("mem_disponible_gib", disponible is not None and disponible >= minimo,
                       None if disponible is None else round(disponible / 2**30, 2),
                       f"menos de {perfil['mem_disponible_min_gib']} GiB disponibles; cerrar aplicaciones o retirar copias"))
    filas.append(_fila("pswpout_por_s", True, round((despues["pswpout"] - antes["pswpout"]) / segundos, 2) if segundos > 0 else 0.0))
    return filas


def frecuencia(perfil, root="/"):
    base = Path(root) / "sys/devices/system/cpu"
    cpus = sorted(base.glob("cpu[0-9]*"))
    gobernadores = sorted({_texto(c / "cpufreq/scaling_governor") for c in cpus} - {None})
    epp = sorted({_texto(c / "cpufreq/energy_performance_preference") for c in cpus} - {None})
    freqs = [f for f in (_entero(c / "cpufreq/scaling_cur_freq") for c in cpus) if f is not None]
    no_turbo = _entero(base / "intel_pstate/no_turbo")
    filas = [_fila("gobernador", True, gobernadores),
             _fila("frecuencia_media_mhz", True, round(sum(freqs) / len(freqs) / 1000) if freqs else None)]
    if perfil["epp"] is not None:
        filas.append(_fila("epp", epp == perfil["epp"], epp, f"EPP {epp} y no {perfil['epp']}", "powerprofilesctl set performance"))
    else:
        filas.append(_fila("epp", True, epp))
    if perfil["no_turbo"] is not None:
        filas.append(_fila("no_turbo", no_turbo == perfil["no_turbo"], no_turbo,
                           f"no_turbo={no_turbo}; las campañas fijan {perfil['no_turbo']} (frecuencia nominal)",
                           f"echo {perfil['no_turbo']} | sudo tee /sys/devices/system/cpu/intel_pstate/no_turbo"))
    else:
        filas.append(_fila("no_turbo", True, no_turbo))
    return filas


def leer_temperatura(root="/"):
    for zona in sorted((Path(root) / "sys/class/thermal").glob("thermal_zone*")):
        if _texto(zona / "type") == "x86_pkg_temp":
            valor = _entero(zona / "temp")
            return None if valor is None else valor / 1000
    return None


def temperatura(perfil, root="/", muestras=None):
    """Mediana de las muestras tomadas durante la comprobación (una lectura suelta oscila mucho)."""
    validas = sorted(m for m in (muestras or [leer_temperatura(root)]) if m is not None)
    if not validas:
        return _fila("temperatura_paquete_c", True, None)
    grados = validas[len(validas) // 2]
    return _fila("temperatura_paquete_c", grados <= perfil["temp_max_c"], grados,
                 f"mediana de {grados} °C por encima de {perfil['temp_max_c']} °C; esperar a que enfríe")


def perfil_de(perfil):
    """Un nombre de perfil, o un dict {"base": nombre, …ajustes} que modifica uno inscrito."""
    if isinstance(perfil, str):
        return PERFILES[perfil], perfil
    base = dict(PERFILES[perfil.get("base", "campana")])
    base.update({k: v for k, v in perfil.items() if k != "base"})
    return base, f"{perfil.get('base', 'campana')} ajustado"


def bateria(perfil, root="/"):
    estados = {}
    red = None
    for fuente in sorted((Path(root) / "sys/class/power_supply").glob("*")):
        tipo = _texto(fuente / "type")
        if tipo == "Battery":
            estados[fuente.name] = _texto(fuente / "status")
        elif tipo == "Mains":
            red = _entero(fuente / "online") == 1
    ok = all(e in perfil["bateria"] for e in estados.values()) and red is not False
    return _fila("bateria", ok, {"baterias": estados, "red": red},
                 f"batería {estados} (se admite {perfil['bateria']}); conectar el cargador y esperar a carga completa")


def informativas(root="/"):
    """nmi_watchdog, núcleo y modelo de CPU: no deciden, pero el registro los necesita (anfitrión)."""
    modelo = None
    for linea in (_texto(Path(root) / "proc/cpuinfo") or "").splitlines():
        if linea.startswith("model name"):
            modelo = linea.split(":", 1)[1].strip()
            break
    kernel = _texto(Path(root) / "proc/sys/kernel/osrelease")
    if kernel is None and str(root) == "/":
        kernel = os.uname().release
    return [_fila("nmi_watchdog", True, _entero(Path(root) / "proc/sys/kernel/nmi_watchdog")),
            _fila("kernel", True, kernel), _fila("modelo", True, modelo)]


# Procesos ajenos ------------------------------------------------------------------------------

def parse_stat_proceso(texto):
    """(comm, ticks de usuario + sistema) de /proc/<pid>/stat."""
    cierre = texto.rindex(")")
    comm = texto[texto.index("(") + 1:cierre]
    campos = texto[cierre + 2:].split()
    return comm, int(campos[11]) + int(campos[12])


def es_del_cluster(texto_cgroup, ids_nodos):
    return any(f"docker-{ident}.scope" in texto_cgroup for ident in ids_nodos)


def _procesos(root):
    out = {}
    for d in Path(root, "proc").iterdir():
        if not d.name.isdigit():
            continue
        try:
            comm, ticks = parse_stat_proceso((d / "stat").read_text())
            cgroup = (d / "cgroup").read_text()
        except (OSError, ValueError):
            continue
        out[int(d.name)] = (comm, ticks, cgroup)
    return out


def ajenos(perfil, antes, despues, segundos, ids_nodos=(), excluir=(), hz=None):
    """Procesos fuera del clúster y del arnés con su consumo en núcleos durante la muestra."""
    hz = hz or os.sysconf("SC_CLK_TCK")
    filas = []
    for pid, (comm, ticks, cgroup) in despues.items():
        if pid in excluir or es_del_cluster(cgroup, ids_nodos) or pid not in antes:
            continue
        nucleos = (ticks - antes[pid][1]) / hz / segundos if segundos > 0 else 0.0
        if nucleos > 0.01:
            filas.append({"pid": pid, "comm": comm, "nucleos": round(nucleos, 3)})
    filas.sort(key=lambda f: -f["nucleos"])
    total = round(sum(f["nucleos"] for f in filas), 3)
    altos = [f for f in filas if f["nucleos"] > perfil["proceso_ajeno_max_nucleos"]]
    ok = not altos and total <= perfil["ajenos_total_max_nucleos"]
    return _fila("procesos_ajenos", ok, {"total_nucleos": total, "mayores": filas[:8]},
                 f"fuera del clúster se usan {total} núcleos; por encima del límite: "
                 + ", ".join(f"{f['comm']}({f['pid']}) {f['nucleos']}" for f in altos[:5])
                 + "; cerrar esas aplicaciones antes de medir")


# Conjunto -----------------------------------------------------------------------------------

def comprobar(perfil="campana", segundos=3.0, ids_nodos=(), excluir=(), root="/"):
    p, nombre = perfil_de(perfil)
    excluir = set(excluir) | {os.getpid(), os.getppid()}
    vm0, pr0, t0 = _vmstat(root), _procesos(root), time.monotonic()
    temps = [leer_temperatura(root)]
    while time.monotonic() - t0 < segundos:
        time.sleep(min(0.25, max(0.0, segundos - (time.monotonic() - t0))))
        temps.append(leer_temperatura(root))
    vm1, pr1, dt = _vmstat(root), _procesos(root), time.monotonic() - t0
    filas = rapl(root) + [paranoid(p, root), swappiness(p, root)]
    filas += intercambio(p, vm0, vm1, dt, root)
    filas += frecuencia(p, root) + [temperatura(p, root, temps), bateria(p, root)]
    filas.append(ajenos(p, pr0, pr1, dt, ids_nodos, excluir))
    filas += informativas(root)
    return {"ok": all(f["ok"] for f in filas), "perfil": nombre,
            "t": time.time(), "comprobaciones": filas}


def mensaje(resultado):
    fallos = [f for f in resultado["comprobaciones"] if not f["ok"]]
    lineas = [f"precondiciones ({resultado['perfil']}): {len(fallos)} fallos"]
    for f in fallos:
        lineas.append(f"  - {f['nombre']}: {f['mensaje']}" + (f"\n      comando: {f['comando']}" if f.get("comando") else ""))
    return "\n".join(lineas)


def exigir(perfil="campana", **kw):
    resultado = comprobar(perfil, **kw)
    if not resultado["ok"]:
        raise PrecondicionFallida(mensaje(resultado))
    return resultado


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--perfil", choices=sorted(PERFILES), default="campana")
    parser.add_argument("--segundos", type=float, default=3.0)
    args = parser.parse_args(argv)
    import subprocess
    ids = []
    for nodo in ("tesis-control-plane", "tesis-worker", "tesis-worker2"):
        r = subprocess.run(["docker", "inspect", "-f", "{{.Id}}", nodo], capture_output=True, text=True)
        if r.returncode == 0:
            ids.append(r.stdout.strip())
    resultado = comprobar(args.perfil, args.segundos, ids)
    print(json.dumps(resultado, indent=1, ensure_ascii=False))
    if not resultado["ok"]:
        print(mensaje(resultado), file=sys.stderr)
    return 0 if resultado["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
