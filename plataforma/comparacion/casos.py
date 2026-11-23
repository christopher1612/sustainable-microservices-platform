#!/usr/bin/env python3
"""El lazo cerrado real de R2 en Sock Shop, con los datos guardados en el repositorio.

- Observaciones: las que el adaptador heredado produce de la cobertura de Sock Shop
  (``operaciones.relectura.sock_shop``: condición original y condición R2 a 10 usuarios, con las
  declaraciones de la relectura), más tres declaraciones del sistema tomadas del archivo versionado
  ``entorno/campana/declaraciones/sock-shop.json``: la unidad funcional (pedido), los almacenes de cada
  proveedor (para ``A(ρ) = {u, v} ∪ Alm(v)``) y el factor de emisión.
- Efecto: los registros de la campaña 2 (R2 con adaptador) y de la campaña 3 (R2 nativa), con el
  estimador inscrito en esas campañas (diferencia por bloque) y su métrica principal (CPU del par).
- Controles: el registro guarda el turbo, el gobernador y el EPP por ventana; no guarda réplicas ni la
  asignación de pods a nodos, que se declaran con su evidencia en los manifiestos y los protocolos.

    python3 plataforma/comparacion/casos.py --escribir DIR   # escribe DIR/antes y DIR/despues

Con ese directorio, el mismo resultado sale de la línea de comandos (f4-cierre, §2). Una copia versionada
de las dos observaciones está en ``plataforma/comparacion/datos/lazo-r2/`` (una prueba exige que coincida con
lo que escribe este módulo), de modo que la orden se puede dar sin generarlas antes::

    python3 -m plataforma comparar plataforma/comparacion/datos/lazo-r2/antes/observacion.json \
        plataforma/comparacion/datos/lazo-r2/despues/observacion.json --registro documentacion/solucion/campana3.json \
        --estimador diferencia --metrica-principal cpu_par \
        --declarar "sin_politicas_operacionales=replicas: 1 en los 14 despliegues; sin HPA, ScaledObject ni VPA" \
        --declarar "asignacion_fija=nodeSelector por servicio (protocoloCampana3.md)"
"""

import json
import sys
import tempfile
from dataclasses import replace
from pathlib import Path

if __package__ and "." in __package__:
    from ..catalogo import cargar_catalogo
    from ..modelo.observacion import (
        ClasificacionServicios,
        Declaraciones,
        FactorEmision,
        OperacionUF,
        UnidadFuncional,
        escribir_observacion,
    )
    from ..operaciones import relectura
    from .comparar import comparar
    from .registro import Registro
else:
    RAIZ_PAQUETE = Path(__file__).resolve().parents[2]
    if str(RAIZ_PAQUETE) not in sys.path:
        sys.path.insert(0, str(RAIZ_PAQUETE))
    from plataforma.catalogo import cargar_catalogo
    from plataforma.comparacion.comparar import comparar
    from plataforma.comparacion.registro import Registro
    from plataforma.modelo.observacion import (
        ClasificacionServicios,
        Declaraciones,
        FactorEmision,
        OperacionUF,
        UnidadFuncional,
        escribir_observacion,
    )
    from plataforma.operaciones import relectura

RAIZ = Path(__file__).resolve().parents[2]
SOLUCION = RAIZ / "documentacion" / "solucion"
DECLARACIONES = RAIZ / "plataforma" / "entorno" / "campana" / "declaraciones" / "sock-shop.json"
CAMPANAS = {"campana2": SOLUCION / "campana2.json", "campana3": SOLUCION / "campana3.json"}
TRATADA = "R2|POST /orders|orders->user"
CONTROLES = {
    "sin_politicas_operacionales": (
        "plataforma/entorno/campana2/base/sock-shop.yaml: replicas: 1 en los 14 despliegues; ningún "
        "HorizontalPodAutoscaler, ScaledObject ni VerticalPodAutoscaler en el repositorio (02 §2.8)"
    ),
    "asignacion_fija": (
        "documentacion/solucion/protocoloCampana2.md: cada servicio y su gemelo fijados al mismo nodo por "
        "nodeSelector (plataforma/entorno/campana2/componente/kustomization.yaml); protocoloCampana3.md: las dos "
        "copias comparten la base y el componente y difieren solo en el namespace, el NodePort y las imágenes"
    ),
}


def _con_declaraciones_del_sistema(documento):
    """Unidad funcional, almacenes y factor de emisión del archivo de declaraciones de Sock Shop."""
    datos = json.loads(DECLARACIONES.read_text(encoding="utf-8"))
    uf = datos["unidad_funcional"]
    unidad = UnidadFuncional(
        nombre=uf["nombre"],
        operacion=OperacionUF(**uf["operacion"]),
        criterio_exito=uf["criterio_exito"],
        conteo_externo=list(documento.unidad_funcional.conteo_externo),
    )
    clasificacion = replace(documento.clasificacion_servicios, almacenes_de={k: list(v) for k, v in datos["clasificacion_servicios"]["almacenes_de"].items()})
    f = datos["declaraciones"]["factor_emision"]
    factor = FactorEmision(
        valor_g_kwh=f["valor_g_kwh"],
        tipo=f["tipo"],
        fuente=f["fuente"],
        anio=f["anio"],
        url=f["url"],
        origen=f.get("origen", "operador"),
        evidencia=f.get("evidencia"),
    )
    declaraciones = replace(documento.declaraciones or Declaraciones(), factor_emision=factor)
    assert isinstance(clasificacion, ClasificacionServicios)
    return replace(documento, unidad_funcional=unidad, clasificacion_servicios=clasificacion, declaraciones=declaraciones)


def observaciones():
    """{"antes": (documento, spans), "despues": (documento, spans)}: original y R2 a 10 usuarios."""
    celdas = {clave: (documento, spans) for clave, documento, spans in relectura.sock_shop()}
    salida = {}
    for lado, clave in (("antes", "original/10"), ("despues", "r2/10")):
        documento, spans = celdas[clave]
        salida[lado] = (_con_declaraciones_del_sistema(documento), spans)
    return salida


def escribir(directorio):
    """Escribe las dos observaciones en directorio/antes y directorio/despues; devuelve las leídas."""
    directorio = Path(directorio)
    obs = observaciones()
    return {lado: escribir_observacion(directorio / lado, *obs[lado]) for lado in ("antes", "despues")}


def lazo_real(campana, controles=True, estimador="diferencia", metrica_principal="cpu_par", commit=None):
    """Comparación del lazo cerrado real de R2 con el registro de la campaña dada."""
    with tempfile.TemporaryDirectory() as carpeta:
        leidas = escribir(carpeta)
    return comparar(
        leidas["antes"],
        leidas["despues"],
        catalogo=cargar_catalogo(),
        registro=Registro(CAMPANAS[campana]),
        tratadas=[TRATADA],
        metrica_principal=metrica_principal,
        estimador=estimador,
        declaraciones=CONTROLES if controles else {},
        commit=commit,
    )


def main(argv):
    if len(argv) != 2 or argv[0] != "--escribir":
        print("uso: casos.py --escribir DIR", file=sys.stderr)
        return 2
    escribir(argv[1])
    print(f"escritas {argv[1]}/antes/observacion.json y {argv[1]}/despues/observacion.json")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
