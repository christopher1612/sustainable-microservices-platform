# 2. Catálogo de reglas, guardas y parámetros

Especificación del catálogo, versión 1.0. Fecha: 2026-11-14. Usa la notación y las magnitudes de
`01-modelo-y-predicados.md` (citado como §1.x). Marcas: **[V]** comprobado al redactar; **[I-nn]** informe
`../investigacion/nn-*.md`; **[P]** decisión de esta especificación.

**Inscripción.** Los valores de la tabla de parámetros (§2.9) quedan inscritos con el commit que introduce
este archivo, antes de la relectura exploratoria (`06-relectura-exploratoria.md`, confirmada después) y
antes de cualquier captura de las campañas E0, E1, S1–S6, B0–B6 y V1–V3. Cambiarlos después exige una
enmienda numerada, un cambio de versión del catálogo y el informe de ambos resultados.

## 2.0 Estructura común de una regla

Cada regla tiene los cuatro componentes del capítulo 4 —transformación `A → B`, predicado, compromisos y
alcance metrológico— y además:

- **Alcance**: la unidad sobre la que se emite (una operación y una arista, o un punto de acceso).
- **Datos necesarios** y **requisitos**: lo que debe estar en la observación; si falta, el estado es
  `abstenida` con el requisito nombrado.
- **Guardas**: condiciones que, con el predicado satisfecho, impiden emitir (`bloqueada`).
- **Calificadores**: información que acompaña a la emisión sin decidirla.
- **Postcondición**: lo que `comparar` comprueba en una observación posterior a la transformación. Es
  estructural (llamadas, bytes, aristas) y no incluye el efecto en recursos, que se mide aparte
  (`04-marco-taxonomico.md` §4.5). Cuando pide que `R_t` por transacción sea «igual al previo», se
  compara, para cada operación y cada arista, la **mediana superior** de `R_t` sobre las transacciones
  nominales de cada observación, porque las transacciones de dos observaciones no se pueden emparejar;
  una arista que aparece o desaparece cuenta como cambio y las que la intervención declara como efecto
  lateral quedan fuera (enmienda E12).
- **Relación** con las demás reglas, **ancla** en la literatura y en la Green Software Foundation (GSF),
  y **estado de la evidencia**.

**Principio de diseño del catálogo.** Lo observable dispara; lo semántico se declara; el CPU y la energía
nunca disparan. Una regla solo puede emitirse por magnitudes de comunicación (llamadas, lecturas, bytes,
tasas); los hechos que la telemetría no ve (si un proveedor tiene estado, si un dato tolera estar
desactualizado, qué campos usa el receptor) entran como declaraciones del operador, verificables o
refutables cuando la telemetría lo permite. El CPU solo puede bloquear R1 (saturación, G1) y ordenar las
recomendaciones ya emitidas (`03-priorizacion.md`).

## 2.1 R1. Consolidar un proveedor en su consumidor

**Transformación.** Dos variantes:

- *R1-fusión*: el código de `v` pasa a ejecutarse en el proceso de `u`; las llamadas `u → v` pasan a
  llamadas en proceso y el despliegue de `v` se retira. Exige que `u` sea el único consumidor de `v`.
- *R1-biblioteca*: `v`, sin estado, pasa a ser una biblioteca incorporada en **cada** consumidor
  `x ∈ Cons(v)`; las llamadas `x → v` pasan a llamadas en proceso y el despliegue de `v` se retira. Si solo
  algunos consumidores la incorporan, la variante es *parcial*: `v` sigue desplegado y no hay ahorro
  estático.

No es empaquetar procesos en un mismo contenedor ni emplazarlos en el mismo nodo (operacional, G4).

**Alcance.** El par `u → v`, con la lista de operaciones que lo justifican.

**Predicado.** R1 se satisface sobre `u → v` si:

1. existe una operación `o` tal que `f_tx(o, u → v; m_min) ≥ φ_rep` (equivale a
   `m̃_T(o, u → v) ≥ m_min`: en al menos la mitad de las transacciones de `o`, `u` llama a `v` al menos
   `m_min` veces); `N_o ≥ N_min` y la calidad son requisitos de cada operación (enmienda E5): una
   operación que no los cumple da un término desconocido, no deja de ser testigo. Sin ninguna operación
   testigo y con algún término desconocido, la existencia es desconocida y el resultado es `abstenida`
   (enmienda E7); **y**
2. o bien `Cons(v) = {u}` (`ex(u, v) = 1`, variante fusión), o bien `v` está declarado sin estado y la
   declaración no está refutada (`Alm(v) = ∅`, variante biblioteca). Si se cumplen las dos, se informa la
   fusión.

**Requisitos.** Spans servidor de `v` con `cob(v)` dentro de `1 ± ε_cob` (sin ellos `ex` y `Cons(v)` no son
verificables); para la variante biblioteca, la declaración `sin_estado`; lectura de `cpu.stat` de `u` y `v`
(para G1); evidencia operacional para G4 (§2.8).

**Guardas.** G1 (saturación de `u` o de `v`) y G4 (política operacional sobre `u` o `v`).

**Calificadores.** Variante; `ex(u, v)` y `Cons(v)`; clase temporal de las llamadas; para la biblioteca, el
número de consumidores que recibirían la copia.

**Compromisos.** Pérdida del despliegue y del escalado independientes, del aislamiento de fallos y de la
heterogeneidad tecnológica; más memoria en `u`; en la variante biblioteca, duplicación de código y datos en
cada consumidor, con riesgo de deriva, y la exigencia de equivalencia numérica si el lenguaje cambia (en
Online Boutique, aritmética de dobles de Node portada a Go, con un oráculo [I-11] §3.2); riesgo de saturar
el proceso resultante.

**Alcance metrológico.** El efecto se mide en el espacio de nombres y no en el par, porque `v` desaparece:
tiempo de CPU por unidad funcional, instrucciones por unidad funcional y energía del paquete por unidad
funcional; el ahorro estático (CPU y memoria en reposo del pod retirado) se mide en ventanas de reposo. Las
llamadas eliminadas no se convierten en julios.

**Postcondición.** En la observación posterior: `c(u → v) = 0` en todas las ventanas; en la fusión y en la
biblioteca completa, `v` no emite spans ni figura en el volcado de manifiestos; para toda arista ajena a
`v`, `R_t` por transacción es igual al de la observación previa en cada operación (por mediana superior,
§2.0, E12); el conjunto de operaciones y la definición de `U` no cambian.

**Relación.** Con R2 es alternativa sobre la misma arista (§2.7). Con R5, en un proveedor sin estado de
datos estáticos, también: las dos eliminan llamadas, R5 conservando al proveedor como autoridad y R1
retirándolo.

**Ancla.** Zhao, De Matteis y Bogner 2025: en Train Ticket la granularidad fina gasta más energía que la
gruesa (`p < 0,001`), con efecto del 4 % en el sistema pequeño [I-02] §2.1. Cortellessa, Di Pompeo y Tucci
2024 sugieren fusionar un componente con «the only node that communicates» con él [I-01] §4.1. Taibi,
Lenarduzzi y Pahl 2019, *Inappropriate Service Intimacy*: «Consider merging the microservices» [I-05] §4.1.
Xiao, Gao y Bogner 2025, T2 (empaquetar en un contenedor, no fusionar): −3,3 % y −4,0 % de potencia en
carga media y alta [I-02] §2.1. GSF, *Scale logical components independently*, consideración:
«microservices should not be made too small» [V, repositorio del catálogo en
`material-local/…/patterns`, commit `36ccf75`]. Azure, «Assess monolith versus microservice tradeoffs
carefully»; AWS SUS03-BP02 [I-04] §4. Contraevidencia de alcance: Berry et al. 2024 estudian la partición
contraria y sin normalizar por trabajo [I-02] §2.2.

**Evidencia.** Ninguna propia: R1 no se ha aplicado nunca. Campaña prevista: B3 (conversión de divisas en
proceso en `frontend` y `checkoutservice`, variante biblioteca) y, como ampliación, B6. En Sock Shop no se
propone: el único par candidato mezcla Java y Go y confundiría el efecto con el cambio de entorno de
ejecución [I-10] §6.

## 2.2 R2. Agregar peticiones

**Transformación.** Varias llamadas de una misma activación de `u` a `v` pasan a una:

- *R2-lote*: llamadas al mismo punto de acceso con claves distintas pasan a una llamada a un punto de
  acceso por lotes (`GetProducts(ids)` en lugar de `GetProduct(id)` por elemento [I-11] §3.1);
- *R2-composición*: llamadas a puntos de acceso distintos pasan a un punto de acceso compuesto (en Sock
  Shop, cliente, dirección y tarjeta en una sola lectura).

Los servicios y su despliegue no cambian. **Condición de realización** (parte de la prescripción): el
proveedor compone la respuesta agregada desde su almacén, sin repetir el trabajo que la agregación
sustituye. Realizada con un adaptador delante del proveedor original, la carga se desplazó al proveedor
(+16,1 % de CPU del par en Sock Shop) [V] `documentacion/solucion/fichasRegla.md`.

**Alcance.** `(o, u → v)`.

**Predicado.** `f_rep(o, u → v; m_min) ≥ φ_rep` (equivale a `m̃(o, u → v) ≥ m_min`).

**Requisitos.** `N_o ≥ N_min` y calidad de trazas (`pocas_trazas`, `calidad_de_trazas`, `propagacion_rota`;
enmienda E5: con pocas trazas el resultado es `abstenida`, no `no_emitida`); activaciones observables (referencia al padre) o la declaración `activacion_unica` para `u`
en `o` (resultado rotulado `por_declaracion`, §1.2.6).

**Guardas.** Ninguna. G1 no aplica (R2 no cambia la granularidad); G4 no aplica a la detección (el número
de llamadas por activación no depende de las réplicas).

**Calificadores.** Variante (lote, composición, mixta); clase temporal predominante (secuencial, paralela,
variable); lecturas idénticas dentro de la activación; trazas huérfanas que contienen la arista;
`incluye_escritura` cuando alguna de las llamadas agregables usa un método que no es de lectura (el mismo
criterio que `W` en §1.4.4). Una emisión con ese calificador se presenta como composición con escritura:
agregar una lectura y una escritura cambia la semántica ante fallos y exige una decisión de diseño que la
telemetría no puede tomar.

**Compromisos.** Contrato compuesto o por lotes; pérdida de la semántica de fallo parcial de las lecturas
individuales; respuesta más grande y mayor memoria pico en el proveedor; la latencia de la llamada
agregada sube y la espera por transacción baja si las llamadas eran secuenciales (en Sock Shop, la arista
pasa de 1 a 3 ms de mediana con R2 [I-06] §2.1); puede cambiar el tamaño de otros mensajes (en Sock Shop,
el cuerpo hacia `payment` sube de 304 a 370 B por pedido [V] `coberturaR1R4.md`).

**Alcance metrológico.** Tiempo de CPU por unidad funcional del par y del espacio de nombres, con el
veredicto de balance que distingue optimización neta de desplazamiento; instrucciones por unidad
funcional; energía del paquete por unidad funcional; latencia de extremo a extremo como compromiso.

**Postcondición.** La intervención declara la multiplicidad esperada después, `m_desp` (por defecto 1). En
la observación posterior: `M_t(u → v) ≤ m_desp` en toda transacción nominal de `o`; `R_t` por transacción
de las aristas ajenas a `u → v` igual al previo (por mediana superior, §2.0, E12), salvo los efectos
laterales que la intervención declare.
Ejemplo: en `GET /product/{id}` de Online Boutique, el tratamiento por lotes deja `GetProduct` del producto
principal más un lote de recomendaciones, `m_desp = 2` [I-11] §3.1; R2 seguirá emitiéndose sobre esa
operación como composición de dos llamadas, y el informe lo mostrará.

**Relación.** Alternativa a R1 (§2.7). Complementaria a R5: tras un lote, la clave de lectura pasa a ser el
conjunto de identificadores y la tasa de acierto de R5 cambia; se rediagnostica. Puede hacer que R4
dispare (respuestas más grandes).

**Ancla.** *Empty Semi Trucks* (muchos mensajes pequeños), de Smith y Williams 2003; la referencia procede
de Arcelli, Cortellessa y Trubiani 2013 y **no está verificada directamente** [I-05] §4.2. Chen et al. 2014
(ICSE), accesos ORM redundantes y repetidos [I-05] §4.2. Detectores N+1 de Sentry: recuento mínimo dentro
de una transacción y distinción secuencial/paralelo (literatura gris) [I-05] §4.2. Cruz y Abreu 2019,
*Batch Operations* (móvil) [I-05] §3. GSF, *Keep request counts low* (web) y *Optimize agent orchestration
to reduce unnecessary model calls* (IA: «Implement thought/action batching»), análogos de otro dominio
[V, repositorio del catálogo]. Google, «consolidated API calls»; Azure, «reducing chatty interactions»
[I-04] §4. El nombre de R2 **no** procede del *Request Bundle* de Xiao et al., que agrupa peticiones del
cliente al *front-end* y cambia la carga entre brazos [I-01] §2.1, [I-11] §4.

**Evidencia.** Sock Shop, realización nativa: −19,1 % y −18,8 % del CPU del par por pedido a 10 y 20
usuarios; con adaptador, +16,1 % [V] `fichasRegla.md`, [I-07]. Parte del efecto nativo procede de omitir una
lectura descartada en `user` [I-10] §3.3; S2 lo descompone. Online Boutique: B2 (`GetProducts`) prevista.

## 2.3 R3. Sustituir sondeo por notificación

**Transformación.** Las llamadas periódicas de `u` a `v` en el punto de acceso `ep` (consulta de estado)
pasan a avisos de `v` a `u` cuando el estado cambia (eventos por un intermediario existente o una llamada
de vuelta); `u` retira el temporizador.

**Alcance.** `(u, v, ep)`, con `ep` distinto de las rutas de salud y de telemetría.

**Predicado.** Con una ventana de silencio de duración `D_s ≥ D_s,min` posterior a la meseta:
`n_s ≥ n_s,min` y `q̂ ≥ q_min` (incluido `q̂ = +∞` cuando `n_m = 0`, §1.4.5).

**Requisitos.** Ventana de silencio con su duración medida (`sin_silencio`, `silencio_corto`); evidencia
operacional para G4.

**Guardas.** G4: el emisor o el destino está bajo una política operacional (escalado a cero, sonda,
exportador) o el operador declara operacional el patrón.

**Calificadores.** `λ_s` en llamadas por segundo (periodo de sondeo), `φ_nc` en silencio y en meseta,
regularidad de los intervalos.

**Compromisos.** Contrato de eventos; riesgo de avisos perdidos si no hay garantías de entrega o
reconciliación; bajo carga, con cambios frecuentes, el aviso puede costar más que el sondeo (punto de
cruce `λ* ≈ c_sondeo · f / c_aviso` [I-10] §5.3); el consumidor de avisos tiene un costo en reposo
(latidos del intermediario); la obsolescencia pasa de unos `T/2` a milisegundos.

**Alcance metrológico.** CPU en reposo de `u`, de `v` y del espacio de nombres; bajo carga, CPU por unidad
funcional como compromiso. La energía en reposo solo puede modelarse a partir del CPU: el efecto esperado
(unos 4 mW a 1 Hz) está por debajo de lo que RAPL resuelve [I-10] §5.3. En `comparar` (enmienda E17), el
efecto se mide en las ventanas sin carga (tramos `reposo` o `silencio` de las observaciones; niveles
`sin_carga` de un registro de campaña) como CPU por segundo de `u`, de `v`, del par, de los servicios
afectados y del espacio de nombres, con su balance por servicio; la métrica principal es el CPU del
espacio de nombres en reposo. La energía en reposo se informa como `α · CPU` del espacio de nombres, de
clase modelada, con el `α` declarado y calibrado fuera de muestra, nunca como medida; sin `α`, se abstiene.
Bajo carga, el CPU por unidad funcional se informa con el rol de compromiso y no decide el veredicto.

**Postcondición.** `n_s = 0` en el alcance; la arista de aviso `v ⇒ u` aparece o la intervención declara
que no es visible (mensajería no trazada [I-10] §5.4).

**Relación.** Tiene precedencia sobre R5 en el mismo alcance (§2.7).

**Ancla.** Cruz y Abreu 2019, *Push Over Poll* [I-05] §3. Kim et al. 2026 distinguen latidos de baja
frecuencia de consultas de estado de alta frecuencia (p. 3) [I-01] §4.3. AWS SUS03-BP01, «replace [polling]
with events»; Google, «replace polling with event-driven logic»; W3C WSG 4.7 [I-04] §4. Danushi et al.
2026, *Excessive event rate → push over pull* [I-05] §3. Compromiso: Burgstahler, el sondeo puede ganar con
intervalos largos o cargas útiles grandes [I-05] §6.1. **No existe patrón GSF equivalente**: una búsqueda
de «poll» en el repositorio del catálogo no devuelve ningún patrón [V].

**Evidencia.** Mecanismo verificado sobre un componente mínimo (`q̂ = 1,00` con sondeo, 0 con aviso) [V]
`documentacion/solucion/verificacionR3.md`. Ni Sock Shop ni Online Boutique tienen sondeo entre servicios de
aplicación [I-10] §5.1, [I-11] §3.4. Campaña prevista: S4, caso construido y declarado como tal.

## 2.4 R4. No transferir datos que el receptor no usa

**Transformación.** En el alcance `(u → v, ep, respuesta)`, el proveedor devuelve solo los campos que el
consumidor declara (proyección, máscara de campos o vista reducida); los demás consumidores reciben la
respuesta completa. Variante `petición`: el consumidor envía solo los campos que el proveedor usa. **La
compresión no es una realización de R4**: reduce los bytes en el cable y añade CPU, que es la magnitud que
el catálogo mide; la propia GSF reconoce ese costo en *Compress transmitted data* [I-04] §3.2.

**Alcance.** `(u → v, ep, dir)`.

**Predicado.** `β(u → v, ep, dir) ≥ β_min` **y** `u_frac(u → v, ep, dir) ≥ u_min`.

**Requisitos.** Tamaño de carga útil sin comprimir en todas las llamadas del alcance
(`tamanos_incompletos`); proyección declarada con una muestra de al menos `S_min` cuerpos, o `bytes_usados`
medidos con método declarado (`proyeccion_no_declarada`, `muestra_de_cuerpos`).

**Guardas.** Ninguna.

**Calificadores.** `B(o, u → v)` por operación; `β` de la dirección contraria.

**Compromisos.** Un parámetro o una vista nueva en el contrato; vistas por consumidor que complican al
proveedor; costo de correlación si después faltan campos (consideración de la GSF en *Reduce transmitted
data* [I-04] §3.1); riesgo de que el consumidor necesite más tarde un campo podado.

**Alcance metrológico.** Bytes por llamada (verificación estructural); CPU de serialización y
deserialización por unidad funcional en `u` y `v`. **Los bytes no se convierten en julios**: la única vía de
la GSF es un coeficiente de borrador de 0,001 kWh/GB pensado para tráfico de área amplia, no aplicable a
una arista dentro del anfitrión [I-04] §5.2.

**Postcondición.** `β_desp ≤ β_antes · (1 − u_frac) + δ_post · β_antes`; `R_t` por transacción igual en
todas las aristas (censo invariante; por mediana superior, §2.0, E12); los tamaños siguen siendo de carga
útil sin comprimir.

**Relación.** Independiente de R5. R2 puede aumentar los bytes por llamada y hacer que R4 dispare.

**Ancla.** GSF, *Reduce transmitted data*: «Minimize the size of data transmitted by only sending
properties or values deemed necessary» [V, repositorio del catálogo]. AWS SUS04-BP07 («Reduce API responses
to only relevant data»), Google y Azure [I-04] §0, §4. Vos et al. 2022, táctica T11 (transportar menos
datos) [I-05] §3. Patrones *Wish List* y *Wish Template* de Microservice API Patterns [I-01] §3.6. Danushi et
al. 2026, *Inefficient transmission → reduce payload* [I-05] §3. Ninguna evidencia energética en el corpus
[I-01] §4.4.

**Evidencia.** Sock Shop: la proyección redujo los bytes de `orders → user` un 51,4 % con el censo invariante
[V] `coberturaR1R4.md`; sin evidencia de recursos. Con la carga útil real (291 B por respuesta de media
[V], 131 100 B / 450 llamadas) el ahorro esperado es del 0,1 al 0,4 % del CPU del par, por debajo de lo
detectable [I-10] §4.3; con `β_min` esa arista no satisface el predicado, coherente con ese cálculo.
Campañas previstas: S3 (dosis–respuesta con relleno) y B5.

## 2.5 R5. Cachear lecturas repetidas

**Transformación.** El consumidor `u` guarda en memoria del proceso, con caducidad `τ` (la tolerancia
declarada en G5), las respuestas de `v` en el punto de acceso de lectura `ep`, indexadas por la clave de
lectura; invalida explícitamente cuando existe una vía de escritura observable. La caché es local al
proceso: una caché externa crea una arista nueva y su costo entra en la frontera (consideración de la GSF
en *Cache static data* [I-04] §3.3).

**Alcance.** `(u → v, ep)` con `ep` de lectura.

**Predicado.** `h_inter(u → v, ep; τ) ≥ h_min`, `δ ≤ ε_var` y `W = 0` (§1.4.4).

**Requisitos.** Al menos `N_min,5` lecturas; clave de lectura en todas las lecturas del alcance; huella de
respuesta de tipo `hash` o `tamaño`; instancia del consumidor si tiene más de una réplica; `cob(v)`
verificada (para que `W = 0` signifique ausencia de escrituras); declaración G5 presente; evidencia
operacional para G4.

**Guardas.** G5 (el recurso no tolera datos obsoletos, o la clave observada no determina la respuesta) y G4
(réplicas de `u` variables o bajo autoescalado: cambian las cachés por réplica).

**Calificadores.** `h` total y `h_inter`; aciertos intra-transacción; claves distintas; tipo de huella (con
`tamaño` el informe dice «estabilidad no refutada», no «verificada»).

**Compromisos.** Datos obsoletos hasta `τ`; incoherencia entre réplicas del consumidor; memoria de `u`;
complejidad; efecto nulo con carga baja (en Xiao et al., P3 no cambia la energía en carga baja [I-01] §2.1);
la tasa de acierto depende de la distribución de claves de la carga, que debe ser representativa (§2.10).

**Alcance metrológico.** Llamadas por unidad funcional en el alcance; CPU de `v` y del espacio de nombres
por unidad funcional; memoria de `u` como compromiso; energía del paquete por unidad funcional.

**Postcondición.** Llamadas por unidad funcional en el alcance `≤ (1 − h_inter + δ_post)` veces las
previas; en la observación posterior, R5 no se satisface en el alcance.

**Relación.** R3 tiene precedencia en el mismo alcance; complementaria a R2; alternativa a R1-biblioteca
para proveedores sin estado de datos estáticos (§2.7).

**Ancla.** GSF, *Cache static data* [V, repositorio del catálogo]. Google, «Use backend caching»; Azure,
*response caching*; AWS SUS03-BP05 [I-04] §4. Xiao, Gao y Bogner 2025, P3: −3,3 % y −4,2 % de potencia
del sistema en carga media y alta, y −14 % y −28 % por petición (derivado de sus datos) [I-01] §2.1. Cruz y
Abreu 2019, *Cache* [I-05] §3. Danushi et al. 2026, *Repeated computation → caching* [I-05] §3.
Contraevidencia: Malavolta et al. 2017, sin efecto significativo [I-05] §6.3.

**Evidencia.** Ninguna propia. Campañas previstas: S5 (catálogo en el *front-end* de Sock Shop) y B4
(réplica de P3 de Xiao et al. con diseño pareado).

## 2.6 Lo que el catálogo no contiene

Se mantiene la exclusión de BFF, agrupación cliente→pasarela, empaquetado de procesos, tipo de intercambio
de mensajería, compresión, HTTP/2, retirada de la malla, muestreo de trazas, paralelizar llamadas y cambios
de topología [I-01] §3, [I-05] §6.3. La memoización dentro de una transacción y el corte de llamadas a un
proveedor en error (GSF *Use circuit breaker patterns*) quedan especificadas como candidatas sin evidencia
propia y solo entran con una medición [I-01] §3.2, [I-04] §8.1. Ninguna regla cambia el estilo
arquitectónico global (§2.8, G2).

## 2.7 Relaciones entre reglas sobre el mismo alcance

| Par | Relación | Criterio |
|---|---|---|
| R1 – R2 | Alternativas sobre `u → v` | R2 exige repetición **en una activación** (`M_t`); R1 exige repetición **en la transacción** (`R_t`) más exclusividad o ausencia de estado. Solo R2: `v` tiene otros consumidores y estado (Sock Shop, `orders → user`). Solo R1: `u` es invocado varias veces por transacción y cada activación llama una vez a `v` (`M_t = 1`, `R_t ≥ 2`): agregar dentro de `u` no tiene objeto. Ambas: se emiten las dos con la preferencia declarada |
| R2 – R5 | Complementarias | R2 actúa dentro de una transacción; R5 entre transacciones a lo largo del tiempo. Aplicar una cambia el predicado de la otra; se rediagnostica tras cada intervención |
| R2 – R4 | Interacción | La agregación puede aumentar `β` y hacer que R4 dispare; se informa como compromiso de R2 |
| R3 – R5 | Exclusión | Si `(u, v, ep)` satisface R3, R5 en ese alcance queda `no_emitida` con motivo `alcance_de_R3`: cachear la respuesta de un sondeo no elimina el sondeo |
| R1 – R5 | Alternativas para proveedores sin estado | R5 conserva al proveedor; R1-biblioteca lo retira |
| R4 – R5 | Independientes | R4 reduce bytes por llamada; R5 elimina llamadas |

**Preferencia declarada** entre alternativas emitidas: primero las que conservan las fronteras entre
servicios (R2, R5) y después las que las eliminan (R1). La preferencia ordena la presentación; nunca
suprime una emisión. **[P]**

## 2.8 Guardas y requisitos

**Distinción.** Un **requisito** es un dato o una declaración sin el que la magnitud no puede calcularse:
si falta, el resultado es `abstenida` y nombra el requisito. Una **guarda** es una condición evidenciada o
declarada que, con el predicado satisfecho, impide emitir: el resultado es `bloqueada` y nombra la guarda,
su origen y su evidencia. La única guarda que decide sin evaluar el predicado es G5 `no_tolera`, porque sin
tolerancia no hay `τ` con que calcularlo; el informe da entonces el predicado como no evaluado (enmienda E8). Una declaración ausente es un requisito; una declaración que dice «no» es una
guarda.

### G1. Saturación (reformulada): solo bloquea R1

- **G1a, por construcción.** Al cargar el catálogo se verifica que ningún predicado usa una magnitud de
  CPU, energía, memoria, contadores de rendimiento o carbono. El informe la da como `satisfecha por
  construcción (catálogo vX)`. Sustituye a la bandera declarada `--senal-principal` [I-08] §7.e.
- **G1b, evidenciada.** `sat(s) ⟺ θ(s) = Δnr_throttled / Δnr_periods ≥ θ_sat` en alguna ventana de meseta
  (contadores de `cpu.stat` del cgroup del pod). Si `sat(u)` o `sat(v)`, R1 queda `bloqueada`: fusionar dos
  servicios que ya agotan su cuota crea uno sobrecargado (Zhao p. 9; Xiao T2 p. 6; Berry pp. 3 y 10)
  [I-02] §5.2. Si el contenedor no tiene límite de CPU, `θ` no está definido y G1b se informa como
  `no aplicable (sin límite)`. Sin `cpu.stat`, requisito `saturacion_no_observada`.
- **Lo que deja de ser G1.** La versión actual bloquea todas las reglas [I-02] §5.1; G1 solo concierne a la
  granularidad, y R2–R5 no la cambian. La tercera condición de la propuesta («una sola corrida o una energía
  que solo sigue al CPU no cuenta») no es una condición de detección sino de evidencia de efecto: pasa a las
  reglas de `comparar` (`04-marco-taxonomico.md` §4.5).

### G2. Retirada

G2 («no prescribir el estilo global a partir de una métrica aislada») se cumple por construcción del
catálogo: ninguna regla cambia el estilo. Una condición que no puede activarse nunca no es una guarda: no
cambia ningún resultado y su prueba unitaria sería vacía [I-02] §5.3. Se retira de la lista de guardas y
pasa a ser una **delimitación del catálogo** (§2.6), verificada al cargarlo (ninguna regla de clase
`cambio_de_estilo`).

Se consideró convertirla en un control de fusiones encadenadas (bloquear un conjunto de R1 que fusionara
más de una fracción de los servicios) [I-02] §5.3, opción 2. Se descarta: la plataforma funciona en lazo
cerrado, una transformación cada vez con rediagnóstico, de modo que ningún informe prescribe un conjunto
de fusiones; el control nunca se activaría en ese uso y añadiría un parámetro (la fracción) sin principio.

### G3. Factor de red: guarda de `comparar`

Ninguna regla usa el factor de emisión `I`, así que G3 no interviene en la detección. En `comparar`, si `I`,
su fuente, su año o la región (etiquetas `topology.kubernetes.io/region` y `zone` de los nodos) difieren
entre antes y después, el cambio de carbono por unidad funcional queda `bloqueado` como atribución de diseño
y se informa como variación operacional. Los cambios de energía y CPU se siguen informando [I-08] §7.e.

### G4. Política operacional, evidenciada desde manifiestos

**Evidencia.** Un volcado de manifiestos de la ventana (`kubectl get hpa,scaledobject,vpa,deploy -o json`
o equivalente, con su huella) y la serie de réplicas por despliegue. G4 se activa para un servicio `s` si:
(i) un objeto de autoescalado (HPA, `ScaledObject` de KEDA o VPA) apunta a su despliegue; (ii) el número de
réplicas de `s` varía dentro de la ventana; o (iii) el operador declara operacional el patrón del alcance.

**Alcance por regla.** En `informe` bloquea R1 (el ahorro estático y la saturación dependen de las
réplicas), R3 (escalado a cero, sondas) y R5 (cachés por réplica) cuando el servicio afectado está en el
alcance. No bloquea R2 ni R4, cuyas magnitudes son por transacción o por llamada y no dependen de las
réplicas. En `comparar` bloquea el veredicto de efecto (y el de carbono) si hay un objeto de autoescalado, si las
réplicas de cualquier servicio del espacio de nombres difieren entre antes y después o varían en alguna
ventana, o si la asignación de pods a nodos difiere: la migración de un pod a otro nodo cambia la potencia
sin cambiar las réplicas ni el diseño (3E8M7XQT, ficha de extracción de la revisión). Un aspecto **sin
evidencia** en algún lado (sin volcado de manifiestos, réplicas o asignación no registradas) también impide
atribuir el efecto, salvo declaración explícita (`sin_politicas_operacionales`, o la declaración
`operacional` de las dos observaciones, para autoescalado y réplicas; `asignacion_fija` para la
asignación; 05 §5.3); una evidencia de cambio prevalece sobre la declaración (conflicto: se bloquea)
(enmienda E13).

**Combinación.** Origen `declarada`, `evidenciada` o `ambas`. Si la declaración dice «no» y la evidencia
dice «sí», hay `conflicto`: se bloquea y se informa. Sin volcado ni declaración, R1, R3 y R5 se abstienen
con el requisito `evidencia_operacional`; la declaración explícita «sin políticas operacionales» basta
como respaldo. El volcado también basta por sí solo si trae la serie de réplicas: con el volcado y la serie
de réplicas de cada despliegue de los servicios del alcance en todas las ventanas de meseta, sin objetos de
autoescalado ni variación de réplicas y sin declaración `operacional`, la condición (iii) es falsa (el
patrón no está declarado operacional), no desconocida, y G4 queda inactiva con origen `evidenciada`. Si
falta el volcado, la serie de réplicas de alguna de esas ventanas o el despliegue de algún servicio del
alcance, G4 sigue sin evaluarse salvo declaración (enmienda E22). En el repositorio no hay ningún HPA ni `ScaledObject` [I-08] §7.e: la evidencia de G4 en los
casos de estudio será «ninguno encontrado».

### Control del anfitrión: guarda de `comparar`

Identificador `anfitrion` en el documento de comparación (enmienda E13) y en la lista de guardas del
catálogo (ámbito `comparar`, sin reglas a las que aplique; catálogo 1.1.0). Compara entre antes y después el
estado del anfitrión en las ventanas del efecto: turbo (`no_turbo`), gobernador de frecuencia, perfil de
energía (EPP, si se registra) y el conjunto de CPU del generador de carga. Si alguno difiere, el veredicto
de efecto y el de carbono quedan bloqueados: la frecuencia de la CPU cambia la energía sin que cambie el
diseño. Como en G4, un aspecto sin evidencia en algún lado impide atribuir el efecto salvo la declaración
`anfitrion_fijo` (05 §5.3), y una evidencia de cambio prevalece sobre la declaración. El conjunto de CPU
del generador solo bloquea si consta en los dos lados y difiere: con carga abierta el trabajo del generador
es igual en los dos brazos y se cancela en la diferencia pareada (`04-marco-taxonomico.md` §4.3).

**Ancla.** Dos fichas de extracción de la revisión sistemática (`documentacion/slr/extraccion/`).
`3E8M7XQT` (Rodríguez et al. 2026): un orquestador para clústeres edge migra contenedores entre dos nodos
sin cambiar el número de instancias, y la reubicación altera la potencia por nodo (PDF p. 11 y 13, según
la ficha); la ficha anota que los criterios evidenciados de G4 no detectan ese cambio y que la potencia
del estudio es modelada a partir de la CPU, no medida. `CENJINRU` (Kontos et al. 2025): la frecuencia
por núcleo (DVFS) cambia la energía sin cambio de diseño (PDF p. 3 y 11, según la ficha), en un modelo
simulado; la ficha concluye que la comparación antes y después debería fijar o declarar el gobernador de
frecuencia. La exclusión de `CENJINRU` de la revisión está propuesta (CE4 (a), pendiente de confirmar) y,
mientras lo esté, la ficha no se usa como evidencia: el control de la frecuencia descansa también en el
protocolo de las campañas, que fija `no_turbo` (`04-marco-taxonomico.md` §4.4) y comprueba el perfil de
energía en cada ventana.

### G5. Tolerancia a datos obsoletos (nueva): condición de R5

Declaración por `(v, ep)`:

| Declaración | Resultado para R5 |
|---|---|
| `{tolerancia_s: τ, clave_completa: verdadero}` | Pasa; `τ` es la caducidad de la simulación de `h` |
| `{no_tolera}` | `bloqueada` (G5), con el predicado informado como no evaluado: sin `τ` no hay `h_inter` (enmienda E8) |
| `clave_completa: falso` | `bloqueada` (G5) si el predicado se satisface con `τ` |
| Ausente | `abstenida`, requisito `tolerancia_no_declarada` |

`clave_completa` afirma que la respuesta depende solo de lo que la clave observada contiene (no de la
sesión ni de cabeceras de usuario). Con esto, el disparo es observable y solo la admisibilidad se declara
[I-01] §3.1.

### Resumen de requisitos y guardas por regla

| Regla | Requisitos (si faltan: `abstenida`) | Guardas (si se activan: `bloqueada`) |
|---|---|---|
| R1 | Calidad y `N_min`; spans servidor y `cob(v)`; `sin_estado` (biblioteca); `cpu.stat`; evidencia operacional | G1b, G4 |
| R2 | Calidad y `N_min`; activaciones o `activacion_unica` | — |
| R3 | Silencio de `D_s ≥ D_s,min`; evidencia operacional | G4 |
| R4 | Tamaños completos; proyección o `bytes_usados`; muestra de cuerpos | — |
| R5 | `N_min,5` lecturas; clave; huella; instancia; `cob(v)`; declaración G5; evidencia operacional | G5, G4 |
| Todas | Muestreo admisible; fuente no truncada | — |

## 2.9 Parámetros

Todos son racionales y se comparan con el comparador de su término (`≥`, `≤` o `=`; la igualdad satisface
el umbral, §1.0, enmienda E6). El estado «inscrito» significa fijado por el commit de este archivo.

| Símbolo | Valor | Reglas | Principio | Sensibilidad que se informará |
|---|---|---|---|---|
| `m_min` | 2 | R1, R2 | Mínimo de definición: más de una llamada puede reducirse a una | {2, 3, 4} |
| `φ_rep` | 1/2 | R1, R2 | Mayoría: el patrón es de la transacción típica, no de una rama | {1/4, 1/2, 3/4, 9/10} |
| `N_min` | 30 trazas | R1, R2 | Con `f_rep ∈ {0, 1}`, el intervalo de Wilson al 95 % con `N = 30` deja la frontera `1/2` a más de 0,38 (cota 0,886 o 0,114); con `N = 10` la cota es 0,72 | {10, 30, 100} |
| `ε_cal` | 1/20 | R1, R2 | Robustez ante datos perdidos: si las trazas excluidas tuvieran el resultado contrario, `f_rep` se movería a lo sumo `inc_o`; con `inc_o ≤ 0,05`, una decisión con margen mayor que 0,05 no depende de la exclusión | {1/100, 1/20, 1/10} |
| `ε_cob` | 1/50 | R1, R5 | Tolera desajustes de borde de ventana entre el span cliente y el servidor de una misma llamada; mayor desajuste indica llamadores sin trazar | {1/100, 1/50, 1/20} |
| `θ_sat` | 1/20 | R1 (G1b) | Estrangulamiento en al menos el 5 % de los periodos de CFS: la cuota limita de forma sistemática, no por ráfagas aisladas. Convención declarada | {1/100, 1/20, 1/10} |
| `D_s,min` | 60 s | R3 | Duración de silencio de todos los protocolos previos | — |
| `n_s,min` | 2 llamadas | R3 | Dos llamadas son el mínimo que muestra periodicidad; con `D_s = 60 s` implica un periodo de 30 s o menos y excluye latidos lentos (distinción de Kim et al. [I-01] §4.3) | {2, 4} |
| `q_min` | 1/2 | R3 | Mayoría: al menos la mitad del tráfico del punto de acceso en meseta persiste sin carga | {1/4, 1/2, 1} |
| `N_min,5` | 30 lecturas | R5 | Igual que `N_min` | {10, 30, 100} |
| `h_min` | 1/2 | R5 | Mayoría: la caché elimina la mayor parte de las llamadas del alcance; con menos, el costo (memoria, obsolescencia) es por un beneficio minoritario | {1/4, 1/2, 3/4, 9/10}, y `h` con `τ/4`, `τ`, `4τ` |
| `ε_var` | 1/20 | R5 | Misma tolerancia que `ε_cal`: a lo sumo 1 de cada 20 aciertos serviría una respuesta distinta | {0, 1/20, 1/5} |
| `β_min` | 1448 B | R4 | Un segmento TCP con MTU de 1500 B y marcas de tiempo (1500 − 20 − 20 − 12): un mensaje que cabe en un segmento sigue siendo un paquete tras podarlo, y por debajo de ese tamaño los costos fijos por mensaje dominan. Es el parámetro con el principio más débil del catálogo; se declara así | {512, 1448, 4096, 16 384} |
| `u_min` | 1/2 | R4 | Mayoría: la mayor parte de la carga útil no se usa | {1/4, 1/2, 3/4} |
| `S_min` | 30 cuerpos | R4 | Igual que `N_min` | — |
| `δ_post` | 1/20 | Postcondiciones R4, R5 | Tolerancia de la verificación estructural | {1/100, 1/20} |
| `k` (línea base) | {2, 4, 8} | `k/n` | Inscrito en el protocolo original; se conserva para comparar | 1 a 10 en pasos de 1/4 (como `sensibilidadK.json`) |
| `q` (línea base R3 por arista) | {1/4, 1/2, 1} | R3 actual | Inscrito en el protocolo original | — |

Parámetros de presentación (no deciden): umbral de clase temporal predominante 9/10; regla de resolución
temporal 99 % de múltiplos de 1000 µs; intervalo de Wilson al 95 % para `f_rep`, con la marca
`frontera_incierta` si contiene `φ_rep`.

**Uniformidad.** Cuatro umbrales (`φ_rep`, `q_min`, `h_min`, `u_min`) aplican el mismo principio de mayoría
en lugar de cuatro valores ajustados por separado; dos tolerancias (`ε_cal`, `ε_var`) comparten el 5 %.
Esa uniformidad es deliberada: reduce los grados de libertad que un examinador puede atribuir a un ajuste.

**Lo que no se ajusta.** El informe da distancias a los umbrales, nunca sugiere relajar uno. La sensibilidad
se informa en todas las campañas con las rejillas de la tabla; ninguna rejilla se usa para elegir un valor.

## 2.10 Límites declarados del catálogo

- **Representatividad de la carga.** `f_rep`, `h` y `q̂` describen el sistema bajo la carga observada. Una
  carga con pocas cuentas hace parecer cacheable lo que en producción no lo es (Sock Shop con 10 cuentas de
  prueba [I-10] §7.4). Cada observación declara la cardinalidad de sus claves de carga (cuentas, productos)
  y el informe la muestra junto a todo resultado de R5.
- **Trabajo desperdiciado dentro de un proveedor** (lecturas cuyo resultado no se serializa, como
  `GetUserAttributes` en `user` [I-10] §3.3) no es observable en trazas de llamadas entre servicios. El
  catálogo no lo detecta; la campaña S2 lo separa del efecto de R2.
- **Mensajería no trazada.** Las aristas asíncronas que no generan spans no entran en la exclusividad; si el
  sistema las tiene, la observación debe declararlas.

## 2.11 Registro de enmiendas

Toda modificación posterior a la inscripción se numera aquí, con lo que se vio antes de hacerla y su efecto
sobre las decisiones. Una enmienda que cambie el conjunto de emisiones obliga a informar los resultados con
y sin ella.

| Id | Fecha | Qué cambia | Cuándo y por qué | Efecto sobre las decisiones |
|---|---|---|---|---|
| E1 | 2026-11-14 | La regla de resolución temporal por defecto mira solo los inicios de los spans (01, §1.3.1) | Al ejecutar la relectura exploratoria: los 237 spans de 0 ms que el conversor Zipkin lleva a 1 µs hacían inferir 1 µs en Sock Shop, cuya resolución real es 1 ms | Ninguno: la resolución solo interviene en el calificador temporal |
| E3 | 2026-11-14 | Calificador `incluye_escritura` en R2 (§2.2) | Tras la relectura exploratoria, que mostró emisiones de R2-composición sobre pares lectura y escritura en `checkoutservice` (`GetCart` con `EmptyCart`, `GetQuote` con `ShipOrder`). Se descarta restringir R2 a lecturas: los lotes de escrituras son una agregación legítima y el predicado no debe decidir sobre semántica | Ninguno: el conjunto de emisiones no cambia; cambia su presentación y, en V1, esos disparos se adjudican con la rúbrica como cualquier otro |
| E2 | 2026-11-14 | Evaluación trivalente de los predicados (01, §1.5): un término falso decide `no_emitida` aunque falten datos de otros términos | Al implementar R1 en la relectura: el orden «requisitos → predicado» abstenía candidatos cuyo predicado ya era falso por una parte observable | Ninguno sobre `emitida` ni `bloqueada`; algunos `abstenida` pasan a `no_emitida` |
| E4 | 2026-11-14 | Códigos de salida (05 §5.5): se mantiene en toda la línea de comandos el contrato 0/1/2 (0 informe, también con abstenciones o sin recomendaciones; 1 error interno; 2 entrada rechazada, incluida la observación no evaluable). La categoría del error (`formato`, `version`, `dato`, `identidad`, `huella`) va en el mensaje y en la salida estructurada, no en el código | Al implementar el subcomando `diagnosticar`: la plataforma ya usaba 0/1/2 desde F0 y la tabla inscrita de 05 §5.5 reservaba 3, 4 y 5 | Ninguno sobre los estados; cambia el código con que termina una entrada rechazada |
| E5 | 2026-11-14 | `N_o ≥ N_min` es un requisito, no un término del predicado de R1 y R2 (02 §2.1, §2.2; ejemplo de 05 §5.4.1): con pocas trazas el resultado es `abstenida` (`pocas_trazas`) | Al implementar el motor: 02 §2.1–§2.2 y el ejemplo de 05 lo ponían en el predicado, y 01 §1.2.5 y la tabla de 02 §2.8 lo trataban como requisito | Ninguno sobre `emitida` ni `bloqueada`; un candidato con pocas trazas que como término habría sido `no_emitida` queda `abstenida` |
| E6 | 2026-11-14 | Comparadores admitidos `≥`, `≤` y `=`, con el margen definido para los tres (01 §1.0): `valor − umbral`, `umbral − valor` y `−\|valor − umbral\|` | Al implementar el intérprete de predicados: 01 §1.0 decía «siempre `≥`», pero R1 (`ex = 1`, `Alm(v) = ∅`) y R5 (`δ ≤ ε_var`, `W = 0`) usan los otros dos | Ninguno: los umbrales y las decisiones no cambian; se fija el margen que el informe da |
| E7 | 2026-11-14 | R1, `existe una operación` (§2.1): una operación por debajo de `N_min` o de la calidad mínima da un término desconocido, no «no testigo». Sin ninguna operación testigo y con algún término desconocido, el resultado es `abstenida` (`pocas_trazas`, `calidad_de_trazas`), no `no_emitida` | Al implementar el motor por operación (f2f3-cierre, decisión 1): la relectura descartaba las operaciones con pocas trazas y afirmaba `no_emitida` | Ninguno sobre `emitida` ni `bloqueada`; en la factibilidad de Online Boutique cuatro aristas de R1 quedan `abstenida` en lugar de `no_emitida` |
| E8 | 2026-11-14 | G5 `no_tolera` (§2.8): con esa declaración el resultado de R5 es `bloqueada` y el predicado se informa como no evaluado (sin `τ` no hay `h` ni `h_inter`). 01 §1.5 se precisa: «bloqueada» significa que una guarda impide emitir, y el predicado se informa como satisfecho o como no evaluado | Al implementar G5 (f2f3-cierre, decisión 2): «bloqueada significa siempre habría disparado» no puede cumplirse sin `τ`, y la tabla de V1 espera `bloqueada` | Un R5 con `no_tolera` que antes salía `no_emitida` (otro término falso) o `abstenida` (otro requisito ausente) sale `bloqueada`; ninguna emisión cambia |
| E9 | 2026-11-14 | P7 (01 §1.6) no cubre `h` ni `h_inter`: la simulación de caché fija la caducidad en `t1(c) + τ` y depende del tiempo por definición, también de la duración del span que llena la caché | Al probar P7 con perturbaciones de la latencia (f2f3-cierre, propuesta 3) | Ninguno: se acota lo que la propiedad afirma; las decisiones no cambian |
| E10 | 2026-11-14 | Candidatos sin operación (01 §1.5): una arista con llamadas que solo aparecen en trazas huérfanas o ambiguas, o en una observación plana sin firma que coincida, produce un candidato R1 y otro R2 sin operación, `abstenida` con su motivo (`propagacion_rota`, `referencia_al_padre`, `calidad_de_trazas`) | Al implementar el motor (f2f3-cierre, decisión 3): 01 §1.5 no los definía y su ausencia habría sido silenciosa, en contra de P9 | Ninguno sobre `emitida`, `no_emitida` ni `bloqueada`; aparecen candidatos `abstenida` que antes no se listaban |
| E11 | 2026-11-14 | Documento de comparación `plataforma/comparacion` 1.1.0 definido en 05 (§5.7) con la forma que implementa `plataforma.modelo`: entradas con sus huellas, registro de campaña, comparabilidad, postcondiciones por término, lazo, controles, efecto y veredictos. Una ventana se identifica por su observación y su intervalo: un mismo identificador en dos observaciones solo se admite con los intervalos de los dos lados, que no deben solaparse | Al implementar `comparar` (f4-cierre, decisión 1): 05 solo nombraba el esquema | Ninguno sobre la detección; un documento 1.0.0 sigue siendo válido |
| E12 | 2026-11-14 | «`R_t` por transacción igual al previo» (§2.0, §2.1, §2.2, §2.4) se compara por la mediana superior de `R_t` sobre las transacciones nominales, para cada operación y arista; una arista que aparece o desaparece cuenta como cambio; las declaradas como efecto lateral quedan fuera | Al implementar las postcondiciones (f4-cierre, decisión 3): las transacciones de dos observaciones no se pueden emparejar | Ninguno sobre la detección; fija cómo se decide ese término de la postcondición |
| E13 | 2026-11-14 | En `comparar`, G4 (autoescalado, réplicas y asignación de pods a nodos) y el control del anfitrión (turbo, gobernador, perfil de energía, conjunto de CPU del generador) bloquean el veredicto de efecto y el de carbono; un aspecto sin evidencia en algún lado también los bloquea, salvo declaración, y una evidencia de cambio prevalece sobre la declaración. El control del anfitrión pasa a ser una guarda de `comparar` con nombre propio (§2.8). Se añaden a 05 §5.3 las declaraciones `asignacion_fija` y `anfitrion_fijo` | Al implementar las guardas de `comparar` (f4-cierre, decisión 13): §2.8 solo nombraba las réplicas, y dos fichas de la revisión (3E8M7XQT, CENJINRU) muestran la migración de pods y la frecuencia de CPU como variables que cambian la energía sin tocar el diseño | Ninguno sobre la detección; en `comparar`, un aspecto sin evidencia ni declaración deja el efecto `no_atribuible` |
| E14 | 2026-11-14 | Regla de veredicto de efecto (04 §4.5): nivel 0,05; corrección de Holm entre niveles de carga solo para la métrica principal; «corroborado» exige que la métrica principal baje en todos los niveles y que el balance sea optimización neta en todos; métrica principal por defecto, el CPU del espacio de nombres por unidad funcional; las campañas 2 y 3 se informan con la que tenían inscrita (CPU del par). Con una sola pareja de observaciones el efecto es descriptivo y nunca «corroborado» | Al implementar el veredicto de `comparar` (f4-cierre, decisiones 16 y 17): 04 §4.5 exigía el diseño inscrito sin fijar las categorías | Ninguno sobre la detección; los veredictos de las campañas 2 y 3 (contrario y corroborado) coinciden con lo publicado |
| E15 | 2026-11-14 | Declaración opcional del carbono incorporado `M` (05 §5.3). Si no se declara, el término queda ausente con su motivo y el SCI se informa solo con el término operacional, dicho así (04 §4.4) | Al implementar el carbono operacional (f4-cierre, decisión 18): la observación no tenía dónde declarar `M` | Ninguno: ningún valor publicado incluía `M` |
| E16 | 2026-11-14 | Los dos márgenes combinados del informe del factor de emisión del S.N.I. del Ecuador (2024) reciben nombre en 04 §4.4: 0,4922 t CO2/MWh, «FE de la red para proyectos eólicos y solares», y 0,3353 t CO2-eq/MWh, «FE de la red para otros proyectos» (p. 9 del PDF) | Al implementar la sensibilidad al factor (f4-cierre, decisión 18): 04 citaba el de 0,4922 sin nombre | Ninguno: los factores de la sensibilidad no cambian |
| E17 | 2026-11-14 | Efecto de R3 en reposo en `comparar` (§2.3, 04 §4.5): CPU por segundo de `u`, de `v`, del par, de los servicios afectados y del espacio de nombres en las ventanas sin carga (tramos `reposo` o `silencio`; niveles `sin_carga` de un registro), con balance por servicio; métrica principal, el CPU del espacio de nombres en reposo; la energía en reposo, `α · CPU`, de clase modelada; bajo carga, el CPU por unidad funcional como compromiso. Con una sola pareja, descriptivo; con un registro, el análisis inscrito por bloque | Al cerrar `comparar`: el veredicto de R3 quedaba `sin_datos` porque su efecto esperado está en reposo (f4-cierre, propuesta 7) | Ninguno sobre la detección; un R3 tratado deja de ser `sin_datos` cuando hay ventanas sin carga |
| E18 | 2026-11-15 | Observación 1.2.0 y archivo de declaraciones del sistema 1.1.0 inscritos en 05 §5.2–§5.3 tal como los implementa `plataforma.modelo`: estado completo del anfitrión (EPP, perfiles de energía, SMT, CPU en línea, frecuencias límite, cpuset de cada nodo, afinidad del arnés), registro del generador con su huella en `conteo_externo`, `huella_respuesta.forma` (bytes o forma canónica), `archivo_declaraciones` con su huella; en el archivo de declaraciones, `huellas_respuesta`. Todos los campos son opcionales (MENOR) | Al cerrar la recolección de la captura completa (recoleccion-cierre, segunda parte): los campos estaban implementados y no inscritos | Ninguno sobre la detección; con la forma canónica declarada, R5 en `catalogue` se evalúa con la huella que no depende del orden de las etiquetas |
| E19 | 2026-11-15 | (a) Efecto de R1 en reposo en `comparar` (04 §4.5–§4.6): CPU por segundo y `memory.current` del espacio de nombres en las ventanas sin carga (las de R3), como ahorro estático del despliegue retirado; se informa y no decide. (b) Peso de R1-biblioteca en la prioridad (03 §3.2): la fórmula general con el alcance de todas las llamadas síncronas a `v` desde `Cons(v)`, `γ_x = c(x → v) / salientes(x)` por consumidor y `γ_v = 1` | Al cerrar los pendientes de la plataforma: la tabla de 04 §4.6 esperaba el ahorro en reposo de R1 y `comparar` no lo medía; 03 §3.2 dejaba el peso de R1-biblioteca pendiente antes de la campaña B3 | Ninguno sobre la detección; (a) añade métricas descriptivas al efecto de R1 sin cambiar su veredicto; (b) fija el peso que la implementación ya calculaba (f2f3-cierre, decisión 15), sin cambiar ningún orden |
| E20 | 2026-11-15 | Informes 1.1.0 y 1.2.0 inscritos en 05 §5.4 tal como los implementa `plataforma.modelo`: el bloque opcional `carbono` (energía medida del paquete y de la DRAM por unidad funcional con su potencia y su productividad, carbono operacional modelado con el factor declarado, `M` declarado aparte, SCI con y sin `M`, sensibilidad a los factores de 04 §4.4, frontera y motivos) y el bloque opcional `sensibilidad` (la rejilla del catálogo sobre la misma observación, `diagnosticar --sensibilidad`); `en_rejilla` en los parámetros efectivos. Campos opcionales (MENOR) | Al cerrar la segunda tanda de remates de la plataforma: 05 §5.4 seguía describiendo el informe 1.0.0 y los dos bloques estaban implementados y no inscritos | Ninguno sobre la detección ni sobre el orden; inscribe lo que el informe ya emitía |
| E21 | 2026-11-15 | Observación 1.4.0 inscrita en 05 §5.2: `fuentes[].consultas` (cada consulta de una fuente que funde varias, por separado, con `consulta` nula) y, en `carga`, el arranque del generador antes de la meseta del censo (`arranque_s`, `viajes_arranque`). Campos opcionales (MENOR) | Al leer con la recolección el censo de Online Boutique: consulta Jaeger por servicio y tiene arranque, y la observación solo podía guardar un texto unido y perdía el arranque | Ninguno sobre la detección; el arranque no entra en la unidad funcional |
| E22 | 2026-11-15 | G4 en `informe` (§2.8, «Combinación»): con volcado de manifiestos y serie de réplicas de cada despliegue del alcance en todas las ventanas de meseta, sin objetos de autoescalado ni variación de réplicas y sin declaración `operacional`, la condición (iii) es falsa y G4 queda inactiva con origen `evidenciada`; sin volcado, sin la serie o sin el despliegue de algún servicio del alcance sigue `no_evaluada` salvo declaración. Enmienda aclaratoria | Al preparar V1: con volcados que no muestran autoescalado ni cambio de réplicas pero sin la declaración `operacional`, el motor dejaba (iii) desconocida y G4 `no_evaluada`, y R1, R3 y R5 se abstenían, en contra de «sin volcado ni declaración» del párrafo «Combinación», que da el volcado como evidencia suficiente | Algunos `abstenida` (requisito `evidencia_operacional`) pasan a `emitida` o `no_emitida` cuando hay volcado y serie; ninguno de los candidatos de control de V1 (65 de Sock Shop y 107 de Online Boutique) ni ninguna instantánea del motor cambia de estado |
| E23 | 2026-11-15 | Bloque de carbono del efecto de la comparación inscrito en 05 §5.7.1 tal como lo emite `comparacion/efecto.py`: estado, factor, niveles con la energía, `O/R` y su sensibilidad por nivel y lado y, con la misma declaración `carbono_incorporado` en los dos lados, `M/R` y el SCI con `M` por nivel y lado (`incorporado_ug_uf_antes`, `incorporado_ug_uf_despues`, `delta_incorporado_ug_uf`, `sci_ug_uf_antes`, `sci_ug_uf_despues`, `delta_sci_ug_uf`) y la declaración (`incorporado`). Sin cambio de versión: claves de un diccionario libre del documento 1.1.0 | Al cerrar la tercera tanda de remates: el carbono incorporado se añadió a `comparar` en la segunda y 05 §5.7 describía `efecto.carbono` sin detallar sus campos | Ninguno sobre la detección ni sobre los veredictos; inscribe lo que la comparación ya emitía |
