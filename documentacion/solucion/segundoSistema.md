# Diagnóstico en un segundo sistema: Online Boutique v0.10.7

2026-11-07, de 22:40 a 23:41 UTC. Captura según `protocoloSegundoSistema.md`, inscrito antes de cualquier captura. Sin energía. No se aplicó ningún tratamiento ni se eligió ningún k.

- **Sistema:** Google Online Boutique `v0.10.7`, `release/kubernetes-manifests.yaml` del tag, descargado en la ejecución. Su SHA-256 coincide con el inscrito (`ae3c2018…2f2744`). Colector otelcol-contrib 0.160.0 hacia Jaeger all-in-one 1.22.0. Namespace `boutique`, una réplica por servicio, clúster kind `tesis`. Sock Shop siguió desplegado y no se tocó.
- **Carga:** el `loadgenerator` del tag, con `USERS` = nivel y `RATE=1`. Orden de captura: 1/1, 1/2, 5/1, 5/2, 10/1, 10/2 (usuarios/repetición).
- **Ventanas medidas:** arranque de 60,0 s, meseta de 300,06 a 300,10 s y silencio de 60,0 s en todas las celdas. El pod del generador desapareció entre 1,23 y 1,24 s después de escalarlo a cero; el drenaje total midió de 11,23 a 11,24 s.
- **Lectura:** una consulta a Jaeger por servicio con spans (siete servicios), con límite de 20 000 trazas cada una, deduplicada por traza y partida por la hora de inicio de cada span.
- **Datos crudos:** cada span cliente se guarda con todas sus etiquetas en `segundoSistemaSpans.jsonl.gz`. `python3 plataforma/entorno/recalcular_boutique.py` reconstruye n, las llamadas, p(e), el silencio por arista y la salida del motor sin el clúster, y comprueba que coinciden con `segundoSistema.json`. Coincide en las seis celdas.
- **Arnés:** `plataforma/entorno/diagnostico_boutique.py`.

## Celdas

| Usuarios | Repetición | Meseta (UTC) | n | Llamadas | Peticiones del frontend (200/302/500) | Trazas leídas | Completa |
|---|---|---|---|---|---|---|---|
| 1 | 1 | 22:41:07–22:46:07 | 14 | 791 | 117/15/1 | 1 010 | no: 1 span servidor del frontend con HTTP ≥ 500 |
| 1 | 2 | 22:48:36–22:53:36 | 14 | 839 | 125/11/0 | 1 004 | sí |
| 5 | 1 | 22:56:05–23:01:05 | 14 | 4 579 | 401/77/0 | 1 397 | sí |
| 5 | 2 | 23:11:58–23:16:58 | 14 | 4 430 | 392/75/0 | 1 380 | sí |
| 10 | 1 | 23:19:29–23:24:29 | 14 | 8 858 | 713/140/0 | 1 818 | sí |
| 10 | 2 | 23:35:03–23:40:03 | 14 | 8 502 | 676/132/0 | 1 718 | sí |

- **Condición 1:** 31 sondeos de los Deployment por meseta. Ningún Deployment quedó sin réplica disponible y ningún pod se reinició ni se reemplazó durante la meseta, en ninguna celda.
- **Condición 2:** en la celda 1/1, una petición `POST /cart/checkout` terminó en HTTP 500. La cadena registrada en Jaeger: `paymentservice` rechazó la tarjeta («Sorry, we cannot process visa_electron credit cards. Only VISA or MasterCard is accepted.», código gRPC 400), `checkoutservice` devolvió el error en `PlaceOrder` y el frontend respondió 500. El tipo de tarjeta lo genera el propio loadgenerator. La celda se informa como incompleta y el motor se abstiene. No se repitió. En las otras cinco celdas no hubo respuestas ≥ 500.
- **Condición 3:** la consulta más grande devolvió 945 trazas (frontend, 10/1), por debajo del límite de 20 000. Ninguna lectura se truncó.
- El colector no registró líneas de error en ninguna celda. El drenaje no tuvo llamadas en ninguna celda.

## Llamadas y p(e) por arista

Llamadas en la meseta y, entre paréntesis, p(e). n = 14 en las seis celdas, con las mismas 14 aristas de la sonda. Ninguna arista trae bytes.

| Arista | 1/1 | 1/2 | 5/1 | 5/2 | 10/1 | 10/2 |
|---|---|---|---|---|---|---|
| frontend → productcatalogservice | 323 (0,408) | 357 (0,425) | 1 888 (0,412) | 1 800 (0,406) | 3 731 (0,421) | 3 628 (0,427) |
| frontend → currencyservice | 222 (0,281) | 212 (0,253) | 1 193 (0,261) | 1 213 (0,274) | 2 233 (0,252) | 2 332 (0,274) |
| frontend → cartservice | 65 (0,082) | 69 (0,082) | 367 (0,080) | 358 (0,081) | 710 (0,080) | 683 (0,080) |
| recommendationservice → productcatalogservice | 48 (0,061) | 57 (0,068) | 293 (0,064) | 278 (0,063) | 576 (0,065) | 540 (0,064) |
| frontend → recommendationservice | 48 (0,061) | 57 (0,068) | 293 (0,064) | 278 (0,063) | 576 (0,065) | 540 (0,064) |
| frontend → adservice | 40 (0,051) | 46 (0,055) | 235 (0,051) | 237 (0,053) | 436 (0,049) | 442 (0,052) |
| frontend → shippingservice | 16 (0,020) | 17 (0,020) | 88 (0,019) | 80 (0,018) | 184 (0,021) | 161 (0,019) |
| checkoutservice → currencyservice | 10 (0,013) | 6 (0,007) | 57 (0,012) | 48 (0,011) | 107 (0,012) | 49 (0,006) |
| checkoutservice → productcatalogservice | 8 (0,010) | 4 (0,005) | 39 (0,009) | 33 (0,007) | 74 (0,008) | 36 (0,004) |
| checkoutservice → shippingservice | 3 (0,004) | 4 (0,005) | 36 (0,008) | 30 (0,007) | 66 (0,007) | 26 (0,003) |
| checkoutservice → cartservice | 3 (0,004) | 4 (0,005) | 36 (0,008) | 30 (0,007) | 66 (0,007) | 26 (0,003) |
| frontend → checkoutservice | 2 (0,003) | 2 (0,002) | 18 (0,004) | 15 (0,003) | 33 (0,004) | 13 (0,002) |
| checkoutservice → paymentservice | 2 (0,003) | 2 (0,002) | 18 (0,004) | 15 (0,003) | 33 (0,004) | 13 (0,002) |
| checkoutservice → emailservice | 1 (0,001) | 2 (0,002) | 18 (0,004) | 15 (0,003) | 33 (0,004) | 13 (0,002) |
| Total | 791 | 839 | 4 579 | 4 430 | 8 858 | 8 502 |

Con n = 14, k/n vale 2/14 = 0,143, 4/14 = 0,286 y 8/14 = 0,571.

## Qué emite el motor

| Celda | R1/R2 | R3 | R4 |
|---|---|---|---|
| 1/1 | se abstiene: `grafo_incompleto` | se abstiene | se abstiene |
| 1/2 | k = 2 y 4 sobre frontend → productcatalogservice; k = 2 sobre frontend → currencyservice | no dispara | no dispara: `r4_sin_bytes_de_arista` |
| 5/1 | igual que 1/2 | no dispara | no dispara: `r4_sin_bytes_de_arista` |
| 5/2 | igual que 1/2 | no dispara | no dispara: `r4_sin_bytes_de_arista` |
| 10/1 | igual que 1/2 | no dispara | no dispara: `r4_sin_bytes_de_arista` |
| 10/2 | igual que 1/2 | no dispara | no dispara: `r4_sin_bytes_de_arista` |

- **R1 y R2** se emiten juntas, como alternativas, sobre las mismas dos aristas y con los mismos k en las cinco celdas completas. k = 8 no se supera en ninguna celda. Ninguna otra arista supera 2/14.
- **R4** se abstiene en las cinco celdas completas: ninguna span gRPC trae etiquetas de tamaño, así que ninguna arista tiene b(e). Es el resultado previsto por el protocolo.
- **R3:** en la ventana de silencio de 60 s, las 14 aristas registraron 0 llamadas en las seis celdas. R3 exige al menos dos llamadas en el silencio y no dispara.

## Distancia a la frontera k/n más cercana

| Celda | frontend → productcatalogservice: p − 4/14 | 8/14 − p | frontend → currencyservice: 4/14 − p | p − 2/14 |
|---|---|---|---|---|
| 1/2 | 0,140 | 0,146 | 0,033 | 0,110 |
| 5/1 | 0,127 | 0,159 | 0,025 | 0,118 |
| 5/2 | 0,121 | 0,165 | 0,012 | 0,131 |
| 10/1 | 0,135 | 0,150 | 0,034 | 0,109 |
| 10/2 | 0,141 | 0,145 | 0,011 | 0,131 |

- La frontera más cercana de frontend → productcatalogservice es 4/14 en las cinco celdas, entre 0,121 y 0,141 por encima.
- La frontera más cercana de frontend → currencyservice es 4/14, que no supera: queda entre 0,011 y 0,034 por debajo. Supera 2/14 con un margen de 0,109 a 0,131.
- La arista sin disparo más cercana a una frontera es frontend → cartservice, entre 0,061 y 0,063 por debajo de 2/14.
- En la celda incompleta 1/1, frontend → currencyservice tuvo p = 0,281, 0,005 por debajo de 4/14. El motor no la evaluó.

## Desviaciones

- **Jaeger se reinició dos veces por memoria.** El pod de Jaeger (almacenamiento en memoria, límite de 512 Mi) terminó con `OOMKilled` durante la lectura de la celda 5/2 (23:10:04 UTC) y durante la lectura de la celda 10/2 (23:33:28 UTC). En los dos casos la consulta se cortó, el arnés detectó el cambio del pod de Jaeger y se detuvo sin registrar la celda ni sus filas crudas. Ninguna de las dos lecturas produjo un resultado. Cada celda se repitió una vez desde el arranque: 5/2 a las 23:10:56 y 10/2 a las 23:34:01 UTC. Las dos repeticiones completaron su lectura. Ninguna otra celda se repitió. El reinicio vació el almacén de Jaeger: las trazas de las celdas anteriores ya no están en Jaeger, pero sus spans cliente están en `segundoSistemaSpans.jsonl.gz`.
- La celda 1/1 se informa como incompleta tal como se capturó. No es una falla operacional y no se repitió.
