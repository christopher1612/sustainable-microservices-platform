# Protocolo de la búsqueda suplementaria en fuentes abiertas

**Estado:** inscrito el 2026-11-14, antes de ejecutar ninguna búsqueda. Lo que se cambie después se registra como enmienda fechada al final de este archivo.
**Relación con el protocolo principal:** la identificación canónica sigue siendo Scopus con la cadena congelada (§2.1 y §4.1 de `documentacion/protocoloRevisionSistematica.md`). Esta búsqueda no se suma a la caja de Scopus: tiene su propia caja y sus propios números (§8 y §11.2 del protocolo principal). Sirve para tres fines: (1) cubrir lo que Scopus no indexa; (2) actualizar la identificación del 2026-10-18 a la fecha de hoy, 2026-11-14, con fuentes abiertas, a la espera de reejecutar Scopus; (3) medir la sensibilidad de la cadena con un conjunto de referencia independiente (§6).

## 1. Fuentes

| Fuente | Qué se busca | Acceso |
|---|---|---|
| OpenAlex | Título y resumen (`title_and_abstract.search`) | Anónimo; presupuesto diario compartido por IP sin clave. |
| Semantic Scholar | Búsqueda masiva (`/graph/v1/paper/search/bulk`), título y resumen | Anónimo, con límite de frecuencia. |
| arXiv | API de consulta (`export.arxiv.org/api/query`), campos `ti` y `abs` | Anónimo; pausa de 3 s entre peticiones, según sus condiciones de uso. |
| DBLP | API de búsqueda de publicaciones (`dblp.org/search/publ/api`), solo título | Anónimo. |
| Crossref | No admite booleanos sobre título y resumen (`query.bibliographic` ordena por relevancia sobre todos los campos). Se usa para completar metadatos, resúmenes depositados y versiones publicadas de preprints, no como fuente de búsqueda. | Anónimo. |

**Alcance acotado.** Solo fuentes consultables por API abierta, sin sesión ni acceso institucional. IEEE Xplore, ACM Digital Library, Web of Science y la reejecución en Scopus quedan fuera de esta búsqueda y se declaran como límite. Si una fuente abierta limita las consultas, la búsqueda se cierra con lo obtenido y se declara qué faltó.

Cliente genérico (`generic-research-client/1.0`), sin nombre, correo ni proyecto. Fecha de consulta: 2026-11-14. Las respuestas crudas se guardan en `datos/`.

## 2. Traducción de la cadena congelada

Cadena de origen (Scopus, §4.1 del protocolo principal), tres facetas: población (P), ancla verde (V) y lente (L).

Diferencias de sintaxis que obligan a adaptar, y cómo se resuelven:

- **Truncamiento.** OpenAlex y Semantic Scholar aplican lematización a los términos sin comillas, y Semantic Scholar admite el sufijo `*`. arXiv y DBLP no truncan igual: DBLP hace coincidencia por prefijo; en arXiv se enumeran las variantes.
- **Proximidad `W/3`.** `sustainab* W/3 microservice*` se traduce, donde la fuente lo admite, con proximidad de frase (`"sustainable microservice"~3` en Semantic Scholar); donde no, con las frases `"sustainable microservice(s)"`, `"microservice(s) sustainability"` y `"sustainable micro-service(s)"`. Esto es más estrecho que `W/3`; se declara.
- **Idioma y años.** Años 2020–2027 donde la fuente permite filtrar; el idioma se controla en el prefiltro.

| Fuente | Cadena ejecutada |
|---|---|
| OpenAlex | P: `microservice OR microservices OR "micro-service" OR "micro-services"`. V: las frases de la cadena congelada más las frases de sostenibilidad de arriba. L: `architecture OR architectural OR refactoring OR refactor OR tactic OR tactics OR "design pattern" OR "design patterns" OR observability OR monitoring OR monitor OR metric OR metrics OR measurement OR measurements`. Consulta = `(P) AND (V) AND (L)`, filtro `publication_year:2020-2027`. |
| Semantic Scholar | `(microservice* \| "micro-service*") + (V con las mismas frases \| "sustainable microservice"~3 \| "sustainable microservices"~3) + (architectur* \| refactor* \| tactic* \| "design pattern*" \| observability \| monitor* \| metric* \| measurement*)`, `year=2020-2027`. |
| arXiv | `(ti:P OR abs:P) AND (ti:V OR abs:V) AND (ti:L OR abs:L)`, con las variantes enumeradas, y `submittedDate:[202001010000 TO 202611142359]`. |
| DBLP | Solo título, que no admite resumen: P y V por pares (`microservic energ`, `microservic power`, `microservic carbon`, `microservic green`, `microservic sustainab`, y lo mismo con `micro-servic`). La faceta L no se aplica porque casi nunca está en un título; se declara como adaptación. |

**Ruta de sensibilidad de la tercera faceta (S-L).** Además, en OpenAlex se ejecuta `(P) AND (V)` sin la faceta L. Los registros que aparecen solo en esta variante forman una ruta aparte, rotulada S-L, que se deduplica, prefiltra y criba igual, y se reporta separada. Mide lo que la tercera faceta recorta (auditoría 13, §5.2). Los autores deciden si esa ruta entra en la caja PRISMA o queda como análisis de sensibilidad.

## 3. Actualización a la fecha

- La exportación de Scopus es del 2026-10-18. Las fuentes de §1 se consultan el 2026-11-14 y devuelven también lo indexado después. En OpenAlex se marca cada registro con su `created_date`; los creados después del 2026-10-18 forman la subcaja «actualización».
- **No sustituye** a reejecutar Scopus. La reejecución de la cadena congelada en Scopus y el cotejo por EID contra el RIS requieren acceso institucional y quedan fuera de este alcance; se declaran como límite.

## 4. Deduplicación, prefiltro y cribado

- Deduplicación igual que en `../bolaDeNieve/protocolo.md` §4: por DOI normalizado y por título normalizado (razón ≥ 0,93, año ±1) contra los 273, luego entre fuentes, y luego contra los candidatos de la bola de nieve. Un registro ya identificado por la bola de nieve se cuenta como duplicado entre vías y no se vuelve a cribar; se anota la doble procedencia.
- Prefiltro P1–P4 idéntico al de `../bolaDeNieve/protocolo.md` §5.
- Cribado de título y resumen idéntico al de `../bolaDeNieve/protocolo.md` §6: mismos criterios, mismo formato de tabla y paquete ciego `paqueteCandidatos.md` para el segundo cribado.
- Texto completo de los que pasan, igual que en `../bolaDeNieve/protocolo.md` §7: solo versiones abiertas legales; sin versión abierta, «identificado, no recuperado», con motivo.
- Prefiltro estricto: incluye la regla de volumen P5 de `../bolaDeNieve/protocolo.md` §5, con el mismo umbral de 400 aplicado a esta búsqueda.

## 5. Contabilidad

`resumen.md` deja, por fuente y en total: registros devueltos, duplicados del corpus, duplicados entre fuentes, duplicados con la bola de nieve, descartes del prefiltro por código, cribados, excluidos por criterio, pasan, y la subcaja de actualización. La ruta S-L va aparte.

## 6. Validación de sensibilidad con un conjunto de referencia independiente

Responde a la auditoría 13, §5.2 y paquete (a9). Se fija antes de calcular nada.

1. **Revisiones fuente.** Estudios secundarios (revisión sistemática, mapeo, revisión rápida o terciaria) cuyo título nombra microservicios y cuyo objeto es la energía, el carbono o la sostenibilidad ambiental de esos sistemas, publicados de 2024 a 2026, con su lista de primarios legible en texto completo abierto o ya disponible en la biblioteca del proyecto. Lista fijada hoy:
   - O'Dea, Capuano, Avgeriou y Muccini (2026), arXiv:2608.04070.
   - Xiao (2024), revisión rápida, arXiv:2407.16706.
   - Araujo et al. (2024), IEEE Access, doi:10.1109/ACCESS.2024.3389064 (semilla `MP2NQLGA`).
   - Perdigão Batista et al. (2026), SEAA 2025, doi:10.1007/978-3-032-04200-2_28 (semilla `YIT7ZVC9`).
   - Vali et al. (2026), ACM Computing Surveys, doi:10.1145/3797911 (semilla `WAFLHJ86`).
   Si durante las búsquedas aparece otra revisión que cumpla la definición, se añade y la sensibilidad se informa con ella y sin ella.
2. **Miembros.** Los primarios de esas revisiones publicados de 2020 a 2027 que cumplen CI3 y CI4 en título y resumen según el mismo cribado de §4. Lo que no cumpla esos criterios no es un estudio que la cadena debiera recuperar y no entra en el denominador.
3. **Partición por independencia.** QGS-E: miembros que proceden de revisiones que **no** son semilla de la bola de nieve (O'Dea 2026, Xiao 2024). QGS-I: miembros que proceden solo de revisiones semilla. La bola de nieve hacia atrás recupera QGS-I por construcción, así que la sensibilidad del conjunto ampliado se informa sobre QGS-E como medida principal y sobre el total con esa advertencia.
4. **Medidas.** Para cada partición y para el total: sensibilidad de la cadena canónica = miembros presentes en los 273 / miembros; sensibilidad del conjunto ampliado = miembros presentes en los 273 o identificados por la bola de nieve o por esta búsqueda / miembros. Se informan numerador, denominador e intervalo de Wilson al 95 %. Se informa también, para los ausentes de los 273, si contienen las tres facetas en título y resumen según OpenAlex, para separar pérdida de la cadena de pérdida de cobertura.
5. **Límite que se declara.** Los primarios de una revisión dependen de su propia búsqueda; un conjunto así es un cuasi estándar de oro (Zhang, Babar y Tell 2011, doi:10.1016/j.infsof.2010.12.010), no la población completa.

## 7. Revisiones competidoras

Se leen a texto completo O'Dea et al. (2026), arXiv:2608.04070, y, si hay versión abierta, O'Dea (2025), doi:10.1109/ICSA-C65153.2025.00031. `revisionesCompetidoras.md` registra sus bases, cadena, periodo, número de primarios, el solapamiento con nuestros 273 y 41 (lista) y la diferencia de aporte, con página o sección para cada afirmación.

## 8. Orden de prioridad

Si los límites de las API obligan a recortar, se ejecuta en este orden: (1) revisiones competidoras y solapamiento (§7); (2) validación de sensibilidad (§6); (3) bola de nieve de un nivel (`../bolaDeNieve/protocolo.md`); (4) búsqueda de §1–5 y actualización. Lo que quede sin ejecutar se declara en `resumen.md`.

## 9. Enmiendas

Ninguna a la fecha de inscripción.
