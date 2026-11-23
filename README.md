# Plataforma de apoyo al diseño de microservicios sostenibles

Repositorio de artefactos, plataforma de análisis y material de reproducibilidad del trabajo de titulación:

> **Plataforma de apoyo al diseño de microservicios sostenibles: un enfoque basado en métricas verdes y reglas de refactorización arquitectónica**  
> Christopher Timbi y Darwin Chuqui — Universidad de Cuenca

## Contenido del repositorio

- `plataforma/`: paquete de Python 3 (únicamente biblioteca estándar) que implementa las cinco etapas de la plataforma (`recolectar`, `diagnosticar`, `priorizar`, `comparar`, `presentar`), el catálogo declarativo de cinco reglas (`R1`–`R5`), las guardas de evidencia (`G1a`, `G1b`, `G3`, `G4`, `G5` y control del anfitrión), el visor HTML autocontenido, los arneses experimentales y 1 168 pruebas unitarias.
- `documentacion/solucion/`: protocolos preinscritos y registros de las campañas experimentales en Sock Shop y Online Boutique, diagnósticos y validaciones.
- `documentacion/mejora/especificacion/`: especificación formal del catálogo de reglas (`02-catalogo.md` con sus enmiendas), modelo de datos (`05-modelo-de-datos.md`) y diseño de validación (`07-validacion-prevista.md`).
- `documentacion/protocoloRevisionSistematica.md` y `documentacion/slr/`: protocolo, búsquedas, cribado doble, extracción, evaluación de calidad y síntesis de la revisión sistemática (PRISMA 2020).
- `tesis/tablas/`: tablas LaTeX generadas directamente desde el catálogo de la plataforma para verificación cruzada con el manuscrito.

## Uso rápido

Todas las órdenes se ejecutan desde la raíz del repositorio con Python 3 (sin dependencias externas):

```bash
python3 -m plataforma --help
```

### Ejemplo mínimo (diagnóstico, sensibilidad y visor)

```bash
python3 -m plataforma recolectar archivos --salida /tmp/ejemplo \
  --declaraciones plataforma/entorno/campana/declaraciones/online-boutique.json \
  --jaeger plataforma/recoleccion/datos/boutique-factibilidad-recorte.json.gz
python3 -m plataforma validar /tmp/ejemplo/observacion.json
python3 -m plataforma diagnosticar /tmp/ejemplo/observacion.json --salida /tmp/informe.json
python3 -m plataforma sensibilidad /tmp/ejemplo/observacion.json --solo N_min
python3 -m plataforma visor plataforma/visor/casos/minimo.json --salida /tmp/minimo.html
```

### Ejemplo de comparación en lazo cerrado

```bash
D=plataforma/comparacion/datos/lazo-r2
python3 -m plataforma comparar $D/antes/observacion.json $D/despues/observacion.json \
  --registro documentacion/solucion/campana3.json \
  --estimador diferencia --metrica-principal cpu_par \
  --declarar "sin_politicas_operacionales=una replica por despliegue, sin autoescalado" \
  --declarar "asignacion_fija=nodeSelector por servicio"
```

## Reproducción y verificación sin clúster

Ninguna verificación numérica requiere desplegar el clúster Kubernetes. Desde la raíz del repositorio:

```bash
bash plataforma/verificar.sh
python3 -m plataforma.catalogo.tablas --comprobar-manuscrito
```

La primera orden ejecuta las pruebas unitarias, verifica instantáneas de diagnóstico, recolección, comparación y visor, recalcula los registros de evidencia y compara byte a byte los resultados regenerados con los versionados. La segunda comprueba la correspondencia exacta entre el catálogo de la plataforma y las tablas del manuscrito.
