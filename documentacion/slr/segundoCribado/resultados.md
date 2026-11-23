# Acuerdo entre el primer y el segundo cribado

Generado por `kappa.py` según el análisis inscrito en `protocolo.md`. No editar a mano.

Entradas: `../registro/decisionesPrimerCribado.csv` (primer cribado) y `cribado2-muestraCalibracion30.md`, `cribado2-ola1-A.md`, `cribado2-ola1-B.md`, `cribado2-ola2-A.md`, `cribado2-ola2-B.md`, `cribado2-ola3-A.md`, `cribado2-ola3-B.md` (segundo cribado).

## Variable principal: pasa o no pasa a texto completo

| | Segundo: pasa | Segundo: no pasa | Total |
|---|---:|---:|---:|
| **Primero: pasa** | 110 | 8 | 118 |
| **Primero: no pasa** | 11 | 144 | 155 |
| **Total** | 121 | 152 | 273 |

| Medida | Valor |
|---|---:|
| Kappa de Cohen | 0,859 |
| IC 95 % (remuestreo, 10000 réplicas, semilla 20261114, percentiles) | [0,794; 0,916] |
| Acuerdo observado | 0,930 |
| Acuerdo positivo, 2a/(2a+b+c) | 0,921 |
| Acuerdo negativo, 2d/(2d+b+c) | 0,938 |
| PABAK, 2·Po − 1 | 0,861 |
| Discrepancias (b + c) | 19 |

## Kappa por paquete

| Paquete | n | a | b | c | d | Acuerdo observado | Kappa |
|---|---:|---:|---:|---:|---:|---:|---:|
| calibracion | 30 | 13 | 2 | 0 | 15 | 0,933 | 0,867 |
| ola1-A | 40 | 13 | 1 | 1 | 25 | 0,950 | 0,890 |
| ola1-B | 40 | 13 | 4 | 1 | 22 | 0,875 | 0,738 |
| ola2-A | 40 | 15 | 1 | 2 | 22 | 0,925 | 0,845 |
| ola2-B | 40 | 21 | 0 | 1 | 18 | 0,975 | 0,950 |
| ola3-A | 42 | 18 | 0 | 4 | 20 | 0,905 | 0,811 |
| ola3-B | 41 | 17 | 0 | 2 | 22 | 0,951 | 0,901 |

Kappa «no definido» significa que en ese paquete ambos cribados usaron una sola categoría (acuerdo esperado igual a 1).

## Acuerdo de código entre las exclusiones compartidas

Ambos excluyen: 144 registros. El primer cribado tiene código registrado en 37; en el resto el código original no se conservó y no entra en este cálculo. Del segundo cribado se toma el primer código que escribe.

| Medida | Valor |
|---|---:|
| Registros comparables | 37 |
| Mismo código | 29 |
| Proporción de acuerdo | 0,784 |
| Kappa de Cohen (nominal) | 0,680 |

| Código del primero | Código del segundo | Registros |
|---|---|---:|
| CE2 | CE2 | 3 |
| CE3 | CE3 | 17 |
| CE3 | no-CI3 | 2 |
| CE3 | no-CI4 | 1 |
| CE5 | CE5 | 1 |
| CE6 | CE6 | 1 |
| CE6 | CI4 | 2 |
| CE6 | no-CI4 | 1 |
| no-CI3 | no-CI3 | 1 |
| no-CI3 | no-CI4 | 1 |
| no-CI4 | CE3 | 1 |
| no-CI4 | no-CI4 | 6 |
