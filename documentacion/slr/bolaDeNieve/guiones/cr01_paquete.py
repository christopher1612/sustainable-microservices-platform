"""Genera el paquete ciego de cribado (formato de documentacion/slr/ola1-A.md).

Fecha: 2026-11-14. Solo biblioteca estándar.
Uso: python3 cr01_paquete.py <candidatos.json> <prefijo_id> <titulo_paquete> <salida.md> [<ids.json>]
Toma los candidatos con estado 'a_cribado', ordenados por clave (DOI o identificador), y
les asigna un id secuencial <prefijo>NNN. Escribe <ids.json> con la tabla id -> clave para
que el cribado y el paquete usen los mismos identificadores. El paquete no contiene
decisiones, procedencia ni semilla: solo título, año, autores, DOI y resumen.
"""
import json
import sys

cand_path, pref, titulo, sal = sys.argv[1:5]
ids_path = sys.argv[5] if len(sys.argv) > 5 else sal.replace(".md", "_ids.json")
cand = [c for c in json.load(open(cand_path)) if c["estado"] == "a_cribado"]
cand.sort(key=lambda c: c["id"])
REGLAS = """Reglas confirmadas. Título y abstract solamente. No usar conocimiento externo ni PDF.

- Incluir solo si el objeto son microservicios y hay un aporte de métrica, táctica o herramienta sobre energía, carbono o un atributo verde.
- Scheduling energético de microservicios en clúster o edge genérico: incluir, clase operacional.
- Si la infraestructura de dominio domina (satélite, UAV, red eléctrica, hogar, almacén, smart city, incendio): excluir CE3, aunque programe microservicios.
- Energía o low power solo como requisito, desafío o beneficio lateral: excluir no-CI4. No pasar a texto completo.
- CE6 solo si el abstract no nombra energía ni carbono.
- El abstract no establece microservicios como objeto: excluir no-CI3. No recodificar como CE3.
- CE4 si el aporte es placement, scheduling u orquestación del continuo edge-fog-cloud sin decisión sobre el diseño del microservicio; un estudio de microservicios que evalúe autoscaling, scale-to-zero o desplazamiento de carga entra como operacional.
- CE5 solo si el aporte es seguridad y se mide su costo energético. Watts de una máquina industrial son CE3.
- CE1 si es un volumen de actas, editorial, carta, nota o resumen sin método.
- Frontera solo si dos códigos siguen siendo honestamente posibles después de aplicar estas reglas.
- Si el registro dice «sin resumen disponible», decidir con el título: frontera si el título permite ambas lecturas.
- Devolver una tabla markdown: id, key, decision, criterion, class, evidence, note. evidence es una frase copiada del abstract (o del título si no hay abstract). key es el DOI o identificador que figura en el registro.
- Criterios completos: `documentacion/protocoloRevisionSistematica.md` §6 y §7. Clases: arquitectónica, mixta, medición, operacional, plataforma, revisión.
"""
lineas = [f"# {titulo}", "", REGLAS, "", f"Registros: {len(cand)}.", "", "## Registros", ""]
ids = {}
for i, c in enumerate(cand, 1):
    rid = f"{pref}{i:03d}"
    ids[rid] = c["id"]
    doi = c["dois"][0] if c.get("dois") else "sin DOI"
    lineas += [f"## {rid} · `{c['id']}`", "",
               f"- **Título:** {c.get('titulo') or '(sin título)'}",
               f"- **Año:** {c.get('anio') or 'no consta'}",
               f"- **Autores:** {c.get('autores') or 'no constan'}",
               f"- **DOI:** {doi}", "",
               (c.get("resumen") or "(sin resumen disponible en OpenAlex, Semantic Scholar ni Crossref)").strip(), ""]
open(sal, "w", encoding="utf-8").write("\n".join(lineas))
json.dump(ids, open(ids_path, "w"), ensure_ascii=False, indent=1)
print(sal, len(cand))
