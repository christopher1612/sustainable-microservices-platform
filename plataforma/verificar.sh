#!/usr/bin/env bash
# Verificación de la plataforma, sin clúster: pruebas (con las instantáneas
# del motor, el informe, la comparación, la línea de comandos y el visor) y recálculo de los registros
# que respaldan cifras del manuscrito. Termina con código distinto de cero si
# una prueba falla o si un recálculo difiere del registro versionado.
#
#   bash plataforma/verificar.sh
#
# Los registros se regeneran en un directorio temporal y se comparan byte a
# byte con los versionados; no se escribe nada en el repositorio.
set -uo pipefail

cd "$(dirname "$0")/.."
export PYTHONDONTWRITEBYTECODE=1
PY="${PYTHON:-python3}"
E=plataforma/entorno
S=documentacion/solucion
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
fallos=()

paso() {
  # paso <nombre> <orden...>: ejecuta la orden, guarda su salida y la muestra si falla.
  local nombre="$1"
  shift
  if "$@" >"$TMP/$nombre.log" 2>&1; then
    echo "ok     $nombre"
  else
    echo "FALLA  $nombre (código $?)"
    tail -n 40 "$TMP/$nombre.log" | sed 's/^/       /'
    fallos+=("$nombre")
  fi
}

igual() {
  # igual <nombre> <generado> <versionado>: compara dos archivos byte a byte.
  if cmp -s "$2" "$3"; then
    echo "ok     $1"
  else
    echo "FALLA  $1: $2 difiere de $3"
    fallos+=("$1")
  fi
}

echo "== Pruebas"
paso pruebas "$PY" -W error::ResourceWarning -m unittest discover -s plataforma -p "test_*.py"

echo "== Recálculos de evidencia"
paso recalcular_cobertura "$PY" "$E/recalcular_cobertura.py"
paso recalcular_boutique "$PY" "$E/recalcular_boutique.py"
paso recalcular_campana2 "$PY" "$E/recalcular_campana2.py" --check
paso recalcular_campana3 "$PY" "$E/recalcular_campana3.py" --check
paso sensibilidad_k "$PY" "$E/sensibilidad_k.py" --check
paso balance_campanas "$PY" "$E/balance_campanas.py" --check

echo "== Instantáneas del motor por operación (informe 1.0.0 sobre la relectura)"
paso instantaneas_diagnostico "$PY" plataforma/operaciones/instantaneas.py --check

echo "== Instantáneas de la recolección (censo del front-end y registro del arnés)"
paso instantaneas_recoleccion "$PY" plataforma/recoleccion/instantaneas.py --check

echo "== Instantáneas de la comparación y de la sensibilidad (lazo cerrado real de R2)"
paso instantaneas_comparacion "$PY" plataforma/comparacion/instantaneas.py --check

echo "== Visor (HTML del caso sintético mínimo frente a su instantánea; casos reales con sus huellas)"
paso visor_minimo "$PY" -m plataforma visor plataforma/visor/casos/minimo.json --salida "$TMP/visor-minimo.html"
igual visor/instantaneas/minimo.html "$TMP/visor-minimo.html" plataforma/visor/instantaneas/minimo.html
paso visor_sock_shop "$PY" -m plataforma visor plataforma/visor/casos/sock-shop.json --salida "$TMP/visor-sock-shop.html"
paso visor_online_boutique "$PY" -m plataforma visor plataforma/visor/casos/online-boutique.json --salida "$TMP/visor-online-boutique.html"

echo "== Registros regenerados frente a los versionados"
paso escribir_sensibilidad "$PY" "$E/sensibilidad_k.py" --output "$TMP/sensibilidadK.json"
igual sensibilidadK.json "$TMP/sensibilidadK.json" "$S/sensibilidadK.json"
mkdir -p "$TMP/ejemplos"
paso escribir_balance "$PY" "$E/balance_campanas.py" --escribir --salida "$TMP/balanceCampanas.json" --ejemplos "$TMP/ejemplos"
igual balanceCampanas.json "$TMP/balanceCampanas.json" "$S/balanceCampanas.json"
for archivo in campana2/antes.json campana2/despues.json campana3/antes.json campana3/despues.json; do
  igual "ejemplos/balance/$archivo" "$TMP/ejemplos/$archivo" "plataforma/ejemplos/balance/$archivo"
done
paso escribir_campana2 "$PY" "$E/recalcular_campana2.py" --escribir "$S/campana2.json" "$TMP/campana2Resultados.json"
igual campana2Resultados.json "$TMP/campana2Resultados.json" "$S/campana2Resultados.json"
paso escribir_campana3 "$PY" "$E/recalcular_campana3.py" --escribir "$S/campana3.json" "$TMP/campana3Resultados.json"
igual campana3Resultados.json "$TMP/campana3Resultados.json" "$S/campana3Resultados.json"

echo
if [ "${#fallos[@]}" -eq 0 ]; then
  echo "Verificación completa: todo coincide."
  exit 0
fi
echo "Verificación fallida: ${fallos[*]}"
exit 1
