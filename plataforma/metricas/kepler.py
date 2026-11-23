"""Kepler pod energy counters, kept by zone.

package already includes core and uncore on this exporter. Summing the
zones would count that energy twice. The counter is an estimate of CPU
energy for the pod, not the joule of an edge and not a physical meter.
"""

if __package__:
    from .prometheus import muestras
else:
    from prometheus import muestras


def pod_energy_rows(query):
    rows = []
    for metric, value in muestras(query):
        rows.append(
            {
                "namespace": metric.get("pod_namespace"),
                "pod": metric.get("pod_name"),
                "node": metric.get("node_name"),
                "zone": metric.get("zone"),
                "joules_total": value,
                "origen": "kepler",
                "clase": "estimacion",
            }
        )
    return sorted(rows, key=lambda row: (row["namespace"] or "", row["pod"] or "", row["node"] or "", row["zone"] or ""))
