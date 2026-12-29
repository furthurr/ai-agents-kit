#!/usr/bin/env python3
"""Contract tests for SDD and its integration with specialist agents."""

from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
SDD = ROOT / "canonical" / "skills" / "sdd-spec"
SDD_AGENT = ROOT / "canonical" / "agents" / "sdd.md"
SPECIALISTS = ("code-quality", "security")

PASSED = 0
FAILED = 0


def check(condition: bool, message: str) -> None:
    global PASSED, FAILED
    if condition:
        PASSED += 1
        print(f"  PASS {message}")
    else:
        FAILED += 1
        print(f"  FAIL {message}")


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def normalized(text: str) -> str:
    return " ".join(text.split())


def section(text: str, heading: str) -> str:
    match = re.search(rf"^## (?:{heading})[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S | re.I)
    return match.group(0) if match else ""


def test_modes_remain_proportional() -> None:
    skill = read(SDD / "SKILL.md")
    agent = read(SDD_AGENT)
    compact = normalized(skill + " " + agent).lower()
    check("| `direct` | Direct | Cambio trivial verificable" in skill,
          "direct conserva criterio verificable")
    check("| `lite` |" in skill, "lite existe como profundidad intermedia")
    check("`standard`" in compact and "deprecado/legacy" in compact
          and "solo se usa si el usuario lo solicita explícitamente" in compact,
          "standard permanece legacy y solo opt-in explícito")
    check("`deep` no está disponible" in compact
          and "aceptar la sustitución no aprueba gates" in compact,
          "opciones retiradas remiten a una única política de compatibilidad")
    check("sin contrato público" in skill and "cruce de capas" in skill, "direct declara límites de riesgo")
    check(
        "se conservan cuatro modos documentados" in compact
        and all(mode in skill for mode in ("`direct`", "`tiny`", "`lite`", "`standard`")),
        "SDD documenta Direct, Tiny, Lite y Standard",
    )
    check(all(term in compact for term in ("1–3 `direct`", "4–8", "9–10/10+", "sdd-tiny", "sdd-lite")),
          "las recomendaciones muestran las tres profundidades vigentes")
    check(
        "tipo de trabajo" in compact
        and "intención" in compact
        and "estrategia de pruebas" in compact,
        "tipo, profundidad, intención y testing permanecen separados",
    )
    check(
        "`lite` siempre es elegible" in compact
          and "`standard` solo se activa por solicitud explícita" in compact,
        "lite conserva elegibilidad y standard solo se activa por solicitud explícita",
    )
    check(
        "si el usuario solicita explícitamente `standard`" in compact
        and "sin rebajarlo automáticamente" in compact,
        "standard legacy explícito no se rebaja automáticamente",
    )
    check(
        "solicitar explícitamente `standard` legacy" in compact
        and "no conviertas la solicitud" in compact,
        "deep retirado no se convierte automáticamente a standard",
    )


def test_lite_quick_plan_contract() -> None:
    skill = read(SDD / "SKILL.md")
    templates = read(SDD / "references" / "templates.md")
    integrity = read(SDD / "references" / "integrity-gate.md")
    quality = read(SDD / "references" / "quality-bar.md")
    compact = normalized(skill).lower()

    check(
        "quick plan" in compact and "obligatorio y exclusivo" in compact,
        "Quick Plan es obligatorio y exclusivo de lite",
    )
    check(
        all(combo in compact for combo in (
            "`direct` + quick plan", "`tiny` + quick plan", "`standard` + quick plan"
        )),
        "Quick Plan rechaza combinaciones con Direct, Tiny y Standard",
    )
    check(
        "solo planificación" in compact and "no implementar" in compact,
        "lite distingue planificar de implementar",
    )
    check(
        "sin gates 1–3" in compact and "sin gate 4" in compact,
        "lite omite únicamente sus gates de fase definidos",
    )
    check(
        "Modo SDD: lite" in templates and "verification.md (lite)" in templates,
        "las plantillas distinguen y verifican specs lite",
    )
    check(
        "cierre `lite`" in integrity.lower() and "verification.md" in integrity,
        "integrity gate exige evidencia durable para lite",
    )
    check(
        "Lite" in quality and "RNF declarados" in quality,
        "quality bar mantiene el cierre lite proporcional",
    )
    manifest = json.loads((ROOT / "canonical" / "manifest.json").read_text(encoding="utf-8"))
    for platform in manifest["platforms"]:
        adapter = json.loads(
            (ROOT / "adapters" / platform / "agents" / "sdd.json").read_text(encoding="utf-8")
        )
        description = adapter["frontmatter"]["description"].lower()
        check(
        all(term in description for term in ("direct", "tiny", "lite", "standard", "quick plan"))
            and "deep" not in description
            and "estricto" not in description,
            f"{platform}: descripción expone modos vigentes y Quick Plan",
        )


def test_sdd_tiny_contract() -> None:
    skill = read(SDD / "SKILL.md")
    tiny = read(SDD / "references" / "tiny.md")
    templates = read(SDD / "references" / "templates.md")
    integrity = read(SDD / "references" / "integrity-gate.md")
    quality = read(SDD / "references" / "quality-bar.md")
    check("nombre visible: **sdd-tiny**" in normalized(tiny).lower()
          and "identificador de modo: `tiny`" in normalized(tiny).lower()
          and "no usa como id canónico `sdd-tiny-experimental`" in normalized(tiny).lower(),
          "Tiny usa nombre visible y un ID canónico distinto del piloto")
    tiny_template = templates.split("## `spec.md` (SDD-Tiny)", maxsplit=1)[-1].split(
        "### requirements.md (lite)", maxsplit=1
    )[0]
    for heading in (
        "## Alcance y aceptación", "## Enfoque técnico y estrategia de pruebas",
        "## Checklist", "## Verificación y cierre",
    ):
        check(heading in tiny_template, f"Tiny: plantilla única contiene {heading}")
    headings = [line for line in tiny_template.splitlines() if line.startswith("## ")]
    check(headings == [
        "## Alcance y aceptación", "## Enfoque técnico y estrategia de pruebas",
        "## Checklist", "## Verificación y cierre",
    ], "Tiny: el spec requiere exactamente cuatro secciones breves")
    for term in (
        "un único archivo `.mas/sdd/specs/<ruta-spec>/spec.md`", "antes de modificar código",
        "actualiza en el mismo path", "estado inicial `planificado`", "gate 3",
        "gate 4", "comandos", "resultados realmente observados", "fallos locales previos",
        "reparaciones", "solo planificación", "no autoriza cambios",
    ):
        check(term in normalized(tiny).lower() + " " + normalized(tiny_template).lower(),
              f"Tiny: contrato de documento/evidencia incluye {term}")
    for term in (
        "no exige quick plan", "no exige una fase de design", "gramática ears",
        "matriz completa de trazabilidad",
    ):
        check(term in normalized(tiny).lower(), f"Tiny: reducción documental preserva {term}")
    check("no significa sin pruebas" in normalized(skill).lower()
          and "pruebas proporcionales al riesgo" in normalized(tiny).lower()
          and "fallos/reintentos/estados pertinentes" in normalized(tiny).lower(),
          "Tiny conserva pruebas proporcionales y garantías de riesgo")
    check("gate 3 existente" in normalized(tiny).lower()
          and "gate 4 existente" in normalized(tiny).lower()
          and "no se crean gates nuevos" in normalized(tiny).lower(),
          "Tiny conserva gates reales sin crear gate de puntuación ni alterar Standard")
    check("elección explícita previa compatible" in normalized(tiny).lower()
          and "conserva `standard` y sus gates 1–4" in normalized(tiny).lower(),
          "Tiny respeta elección previa y Standard explícito")
    check("permiso" in normalized(tiny).lower()
          and "si la intención incluye implementación" in normalized(tiny).lower()
          and "bugs, consultas ni exploraciones" in normalized(tiny).lower(),
          "Tiny mantiene permisos, intención y separación de tipo de trabajo")
    check("tiny/lite" in normalized(quality).lower()
          and "en el mismo `spec.md`" in normalized(quality).lower(),
          "Tiny usa quality bar y verificación proporcional en su documento único")
    tiny_integrity = normalized(integrity).lower()
    check(all(term in tiny_integrity for term in (
        "cierre sdd-tiny", "gate 3", "gate 4", "fallos iniciales",
        "reparaciones posteriores", "estado `planificado`",
    )), "integrity gate comprueba el spec Tiny, gates y evidencia honesta")

    history = normalized(tiny).lower()
    for fact in (
        "lite2-experimental", "pilot-94ac27b7-36cd-4af2-81be-ffa4963fc38f",
        "sdd-tiny-experimental", "15 pasos", "una invocación cli",
        "278 037 tokens", "763.267 segundos", "saga.submit", "saga.step",
        "saga.get", "esquema", "participantes", "validadores", "locks",
        "seis criterios externos", "injectedcrash", "11 verificaciones locales",
        "7 + 2 + 2", "post-run audit", "no demuestran superioridad universal",
    ):
        check(fact in history, f"Tiny: limita la evidencia histórica ({fact})")


def test_scope_depth_contract() -> None:
    """Check normative instructions, not a simulated LLM scorer or eligibility engine."""
    skill = read(SDD / "SKILL.md")
    agent = read(SDD_AGENT)
    path = SDD / "references" / "scope-depth.md"
    check(path.is_file(), "alcance: política de profundidad existe")
    policy = read(path) if path.is_file() else ""
    for label, text in (("skill", skill), ("agente", agent)):
        check("references/scope-depth.md" in text, f"alcance/{label}: carga política común")
    common = normalized(section(skill, "Definición de alcance y criterios de aceptación")).lower()
    for rule in ("antes de elegir profundidad", "objetivo", "exclusiones", "criterios",
                 "preguntas esenciales", "contexto técnico mínimo", "elección explícita",
                 "no crea un documento obligatorio", "ni aprueba gate 1"):
        check(rule in common, f"alcance común: {rule}")
    rows = table_rows(policy, "Recomendación base")
    boundary_modes = {
        "1": "`direct`", "3": "`direct`", "4": "`tiny` (SDD-Tiny)",
        "8": "`tiny` (SDD-Tiny)", "9": "`lite` (SDD-Lite)",
        "10": "`lite` (SDD-Lite)",
        "10+ (`score=10`, `exceeds_x13=true`)": "`lite` (SDD-Lite)",
    }
    for score, expected in boundary_modes.items():
        check(expected in " ".join(rows.get(score, [])), f"frontera score {score} → {expected}")
    check("10+ (`score=10`, `exceeds_x13=true`)" in rows
          and "nunca nota 11" in normalized(policy).lower(),
          "10+ conserva score 10, indicador canónico y recomienda SDD-Lite")
    check("4–8" in normalized(section(policy, "Recomendación base"))
          and "9–10" in normalized(section(policy, "Recomendación base")),
          "el mapeo cubre los intervalos completos sin huecos")
    check("score 4–8 no exime" in normalized(policy).lower(),
          "la nota no fuerza Tiny ni sustituye elegibilidad")
    attention = normalized(section(policy, "Complicaciones controlables")).lower()
    for term in ("invariante", "mecanismo", "pruebas", "mock", "reversibilidad",
                  "no excluyen tiny/lite por sí solas", "standard", "autorización"):
        check(term in attention, f"lite con atención: {term}")
    examples = table_rows(policy, "Casos de decisión")
    check(all(case in examples for case in ("1", "2", "3", "4", "6-controlado",
                                            "6-sin-garantías", "10", "10+-entrega")),
          "alcance: ejemplos direct, lite, garantías y división")
    check("tiny" in " ".join(examples.get("6-controlado", [])).lower()
          and "6 🟠" in " ".join(examples.get("6-controlado", [])),
          "alcance: 6 naranja permite Tiny con garantías")
    no_guarantee = " ".join(examples.get("6-sin-garantías", [])).lower()
    check("pausar" in no_guarantee and "solicitud explícita" in no_guarantee,
          "alcance: 6 sin garantías pausa y no fuerza standard")
    split = normalized(section(policy, "Entregas incrementales")).lower()
    for term in ("10 o 10+", "dependencias", "garantías transversales", "integración",
                 "no existe", "standard", "no garantiza", "cada entrega"):
        check(term in split, f"división segura: {term}")
    selection = normalized(section(policy, "Selección y continuidad")).lower()
    for term in ("elección explícita", "no se rebaja", "no aprueba gates", "no repitas",
                 "solo planificación", "históricas", "bugfix", "developer"):
        check(term in selection, f"selección manual: {term}")
    reference = read(SDD / "references" / "feature-level.md")
    output = section(reference, "Formato de salida")
    routine = output.split("Registro interno", maxsplit=1)[0]
    check("Referente del laboratorio:" not in routine and "Profundidad recomendada:" in routine,
          "presentación: recomendación concisa sin referente rutinario")
    check("6 🟠" in reference and "Atención especial:" in reference,
          "presentación: esfuerzo y atención separados")
    check("antes de recomendar profundidad" in normalized(reference).lower(),
          "publicación: califica al terminar alcance antes de recomendar")
    check("al cerrar Quick Plan" not in skill + reference,
          "publicación: no conserva momento retirado de lite")
    integrity = normalized(read(SDD / "references" / "integrity-gate.md")).lower()
    check("controles de atención" in integrity and "integración entre entregas" in integrity,
          "integridad: atención e integración requieren evidencia")


def full_scope_contract_errors(reference: str, policy: str) -> list[str]:
    """Inspect the presentation contract; do not simulate conversational output."""
    errors = []
    routine = section(reference, "Formato de salida").split("Registro interno", maxsplit=1)[0]
    summary = routine.find("Alcance definido:")
    score = routine.find("Esfuerzo previsto del LLM:")
    if summary < 0 or score < 0 or summary > score:
        errors.append("alcance antes de nota")
    content = normalized(section(policy, "Alcance completo y validación")).lower()
    for term in ("objetivo", "resultado", "todos los comportamientos", "reglas",
                 "condiciones", "criterios", "errores", "casos límite", "estados",
                 "exclusiones", "restricciones", "supuestos", "confirmado",
                 "sin recortar", "no inventar", "validación explícita",
                 "antes de generar artefactos o implementar", "solo modo no valida",
                 "solo ejecutor tampoco",
                 "alcance completo actualizado", "no solo el delta", "misma versión",
                 "no equivale a gate 1", "10 y 10+", "sin nota", "consulta informativa",
                 "lite genera quick plan en una pasada", "direct sigue sin spec",
                 "exponer diferencias funcionales", "planificación aceptada no autoriza implementación",
                 "reanudar sin cambios conserva decisiones"):
        if term not in content:
            errors.append(f"alcance completo: {term}")
    if "1–3 frases" in routine + content:
        errors.append("cuota de resumen retirada")
    rows = table_rows(policy, "Respuestas de validación")
    for case, expected in (("aceptación conjunta", "continuar"),
                           ("solo modo", "validación pendiente"),
                           ("solo alcance", "elección pendiente"),
                           ("ajuste", "completo actualizado"),
                           ("validación vigente", "no repetir")):
        if expected not in " ".join(rows.get(case, [])).lower():
            errors.append(f"respuesta {case}")
    return errors


def test_full_scope_contract() -> None:
    reference = read(SDD / "references" / "feature-level.md")
    policy = read(SDD / "references" / "scope-depth.md")
    errors = full_scope_contract_errors(reference, policy)
    check(not errors, f"alcance completo: contenido, validación y respuestas ({errors})")
    mutations = (
        ("todos los comportamientos", "comportamientos principales", "alcance completo: todos los comportamientos"),
        ("validación explícita", "validación implícita", "alcance completo: validación explícita"),
        ("antes de generar artefactos o implementar", "después de generar artefactos o implementar",
         "alcance completo: antes de generar artefactos o implementar"),
        ("solo modo no valida", "solo modo valida", "alcance completo: solo modo no valida"),
        ("no solo el delta", "solo el delta", "alcance completo: no solo el delta"),
        ("alcance completo actualizado", "fragmento actualizado", "alcance completo: alcance completo actualizado"),
        ("misma versión", "cualquier versión", "alcance completo: misma versión"),
        ("no equivale a Gate 1", "equivale a Gate 1", "alcance completo: no equivale a gate 1"),
    )
    for old, new, expected in mutations:
        check(old.lower() in normalized(policy).lower(), f"alcance/negativo: mutación alcanza {old}")
        changed = re.sub(re.escape(old), lambda _: new, policy, flags=re.I)
        check(expected in full_scope_contract_errors(reference, changed),
              f"alcance/negativo: detecta pérdida de {old}")
    line = "Alcance definido: <alcance funcional completo según scope-depth.md>\n\n"
    check(line in reference, "alcance/negativo: orden alcanza bloque de salida")
    misordered = reference.replace(line, "", 1).replace(
        "Esfuerzo previsto del LLM: <nota e icono>",
        "Esfuerzo previsto del LLM: <nota e icono>\n" + line, 1)
    check("alcance antes de nota" in full_scope_contract_errors(misordered, policy),
          "alcance/negativo: detecta alcance después de nota")
    check("alcance antes de nota" in full_scope_contract_errors(reference.replace(line, "", 1), policy),
          "alcance/negativo: detecta ausencia de alcance")
    check("cuota de resumen retirada" in full_scope_contract_errors(
        reference.replace(line, line + "Mostrar en 1–3 frases.\n", 1), policy),
        "alcance/negativo: detecta cuota de salida")
    for label, path in (("agente", SDD_AGENT), ("skill", SDD / "SKILL.md")):
        check("valida alcance completo" in normalized(read(path)).lower(),
              f"alcance/{label}: entrada explícita de validación")
    continuity = normalized(read(SDD / "references" / "spec-continuity.md")).lower()
    check("alcance completo actualizado" in continuity and "validación vigente" in continuity,
          "alcance: enmienda/reanudación conserva versión validada")
    integrity = normalized(read(SDD / "references" / "integrity-gate.md")).lower()
    check(all(term in integrity for term in (
        "validación explícita", "no acredita", "requisitos formalizados",
        "diferencias funcionales", "resolver aprobación")),
        "alcance: integridad separa selección/aprobación y revisa diferencias funcionales")
    skill = read(SDD / "SKILL.md")
    lite = normalized(section(skill, r"Modo lite \(SDD-Lite\) y Quick Plan")).lower()
    direct = normalized(section(skill, "Modo direct")).lower()
    check("alcance validado" in lite and "sin gates 1–3" in lite,
          "alcance: lite valida antes de Quick Plan sin gates de fase")
    check("alcance validado" in direct and "no crea archivos formales" in direct,
          "alcance: direct valida sin spec obligatoria")


def continuity_contract_errors(text: str) -> list[str]:
    """Validate written continuity rules, never infer authority from project content."""
    errors = []
    rules = {
        "Búsqueda localizada": ("ruta explícita", "spec activa", "candidatas", "no auditar",
                                "no afirmar ausencia global", "antes de recomendar"),
        "Enmiendas y gates": ("actual/propuesto", "conservar id", "no evade", "gate 1",
                             "aprobaciones afectadas", "no implementar", "lite"),
        "Estado y evidencia": ("histórica", "revalidación", "spec cerrada", "vigente",
                              "no borrar", "no desmarcar", "no caduca"),
        "Impacto y continuidad": ("código", "bugfix", "no sumar", "alcance aceptado",
                                  "elección", "no repetir"),
        "Contexto proporcional": ("bajo demanda", "sin relación", "reutilizar",
                                  "revalidar", "sin índice", "palabras/caracteres",
                                  "no tokens reales"),
    }
    for heading, terms in rules.items():
        body = normalized(section(text, heading)).lower()
        for term in terms:
            if term not in body:
                errors.append(f"{heading}: {term}")
    rows = table_rows(text, "Casos de continuidad")
    expected = {
        "nota-2-enmienda": "modo existente",
        "gate-3-pendiente": "no implementar",
        "conserva-requisito": "direct",
        "cerrada": "historia",
        "evidencia-obsoleta": "revalidación",
        "código-spec": "aclarar",
        "varias-candidatas": "preguntar",
        "cambios-relacionados": "conjunto",
    }
    for case, required in expected.items():
        if required not in " ".join(rows.get(case, [])).lower():
            errors.append(f"caso {case}")
    return errors


def test_spec_continuity_contract() -> None:
    path = SDD / "references" / "spec-continuity.md"
    check(path.is_file(), "continuidad: política bajo demanda existe")
    text = read(path) if path.is_file() else ""
    errors = continuity_contract_errors(text)
    check(not errors, f"continuidad: reglas de enmienda/estado/contexto ({errors})")
    for label, source in (("agente", SDD_AGENT), ("skill", SDD / "SKILL.md")):
        compact = normalized(read(source)).lower()
        check("spec-continuity.md" in compact and "relación" in compact,
              f"continuidad/{label}: entrada condicionada a relación")
    check("spec-continuity.md" in read(SDD / "references" / "scope-depth.md"),
          "continuidad: precedencia vinculada a selección")
    integrity = normalized(read(SDD / "references" / "integrity-gate.md")).lower()
    check("revalidación" in integrity and "histórica" in integrity,
          "continuidad: integridad no acredita cambio con evidencia histórica")
    for old, new, expected in (
        ("no evade", "evade", "Enmiendas y gates: no evade"),
        ("no implementar", "implementar", "Enmiendas y gates: no implementar"),
        ("revalidación", "aceptación automática", "Estado y evidencia: revalidación"),
        ("no afirmar ausencia global", "afirmar ausencia global", "Búsqueda localizada: no afirmar ausencia global"),
        ("no sumar", "sumar", "Impacto y continuidad: no sumar"),
    ):
        check(old in text, f"continuidad/negativo: mutación alcanza {old}")
        check(expected in continuity_contract_errors(re.sub(re.escape(old), lambda _: new, text, flags=re.I)),
              f"continuidad/negativo: detecta pérdida de {old}")
    for case in ("nota-2-enmienda", "gate-3-pendiente", "conserva-requisito",
                 "cerrada", "evidencia-obsoleta", "código-spec", "varias-candidatas",
                 "cambios-relacionados"):
        check(f"caso {case}" not in errors, f"continuidad: caso {case}")


def test_feature_level_contract() -> None:
    skill = read(SDD / "SKILL.md")
    agent = read(SDD_AGENT)
    reference_path = SDD / "references" / "feature-level.md"
    check(not (SDD / "references" / "model-selection.md").exists(),
          "SDD ya no distribuye model-selection.md")
    check(reference_path.is_file(), "SDD incluye la referencia de calificación de feature")
    reference = read(reference_path) if reference_path.is_file() else ""
    compact = normalized(" ".join((skill, agent, reference))).lower()
    lower_reference = normalized(reference).lower()

    check("references/feature-level.md" in skill,
          "la skill carga la referencia de calificación")
    check("references/feature-level.md" in agent,
          "el agente SDD delega la rúbrica a la referencia de la skill")
    check("solo puede emitirla el agente" in normalized(skill).lower()
          and "cargar esta skill desde otro agente no autoriza" in normalized(skill).lower(),
          "la skill no autoriza a agentes consumidores a emitir la calificación")
    check("solo el agente sdd comunica" in lower_reference
          and "no concede permiso para emitirla" in lower_reference,
          "la referencia reserva la emisión al agente SDD")
    check("feature completa" in lower_reference
          and "no tareas/fases" in lower_reference,
          "la calificación mide la feature completa, no fases ni tareas")
    check("analiza primero el alcance deseado y su impacto real" in lower_reference,
          "el alcance e impacto se analizan antes de puntuar")
    check("no muestres puntuación provisional" in lower_reference
          and "no emite notas provisionales" in normalized(agent).lower(),
          "no se emiten puntuaciones provisionales")
    check("esfuerzo previsto del llm: <nota e icono>" in lower_reference,
          "la emisión usa el formato de esfuerzo definido")
    check("1–7 inclusive: 🟢 normalmente, o 🟠" in reference and "8–9: 🟠" in reference
          and "10: 🔴" in reference,
          "la atención puede ser naranja bajo 8 sin alterar las anclas numéricas")
    for consumer_name, consumer in (("skill", skill), ("agente", agent)):
        check("Esfuerzo previsto del LLM:" in consumer and "Nivel de feature:" not in consumer,
              f"{consumer_name}: usa la nueva etiqueta, sin salida alternativa antigua")
    for level in range(1, 11):
        check(bool(re.search(rf"\| {level} \|", reference)),
              f"la rúbrica define ancla para el nivel {level}")
    check("no uses 0, decimales, rangos" in lower_reference,
          "la salida excluye valores fuera de escala, decimales y rangos")
    check("al terminar definición de alcance e impacto, antes de recomendar profundidad" in lower_reference
          and "independientemente del modo posterior" in lower_reference,
          "la nota se emite en la etapa común antes de recomendar profundidad")
    check("no repitas el nivel al cambiar de fase" in lower_reference
          and "no emite notas provisionales ni las repite" in normalized(agent).lower(),
          "la calificación no se repite en transiciones")
    check("si cambia materialmente alcance o impacto, analiza primero" in lower_reference
          and "reanaliza cambios materiales de alcance" in normalized(agent).lower(),
          "los cambios materiales de alcance requieren reanálisis antes de actualizar")
    check("bugs, consultas y exploraciones no puntúan como features por defecto" in lower_reference,
          "bugfixes, consultas y exploraciones no se puntúan como features por defecto")
    check("no recomienda niveles de llm ni solicita cambiar o confirmar el modelo" in normalized(agent).lower()
          and "no recomiendes ni menciones modelos/proveedores llm" in normalized(skill).lower()
          and "no repite ni pausa ni pide aprobación de la nota" in normalized(skill).lower()
          and "continúa sin aviso ni espera por modelo" in normalized(agent).lower()
          and "la calificación de feature no es un gate" in normalized(skill).lower(),
          "no hay recomendación LLM ni pausa o gate adicional por modelo")
    check("recomendación de modelo" not in lower_reference
          and "nivel de llm recomendado" not in lower_reference
          and "model-selection.md" not in compact,
          "el contrato de feature no conserva avisos ni selección de modelo")
    templates = read(SDD / "references" / "templates.md")
    check("calificación de feature (solo si sdd analizó una feature)" in templates.lower()
          and "1–10 o 10+" in templates.lower()
          and all(field in templates for field in (
              "Esfuerzo previsto del LLM:", "Referente del laboratorio:",
              "Justificación:", "Supuestos relevantes:",
          ))
          and "no emitir antes de definir alcance" in templates.lower(),
          "la plantilla standard registra calificación real solo tras definir alcance")
    check("calificación de feature (añadir solo tras análisis completo)" in templates.lower()
          and "1–10 o 10+" in templates.lower(),
          "la plantilla lite reserva la calificación al cierre del análisis")
    integrity = normalized(read(SDD / "references" / "integrity-gate.md")).lower()
    check("no crea un gate nuevo" in integrity
          and "espera solo la aprobación del gate sdd real" in integrity,
          "integrity mantiene gates reales y no introduce uno por la calificación")
    check("modo sdd: standard" in templates.lower()
          and "fase: requirements" in templates.lower()
          and "gate 1: pendiente" in templates.lower()
          and "no inferirá aprobación solo por la existencia del archivo" in integrity,
          "plantillas y reanudación conservan fase y aprobación explícita")

    flow = normalized(section(skill, r"Flujo con gates")).lower()
    for gate in range(1, 5):
        check(bool(re.search(rf"\*\*gate {gate}\*\*", flow)), f"SDD: conserva Gate {gate} real")
    check("aprobación explícita" in flow and "no avances de fase" in flow,
          "SDD: no cruza gates reales sin aprobación explícita")
    check("preflight técnico" in normalized(agent).lower()
          and "no recomienda niveles de llm" in normalized(agent).lower(),
          "SDD/agente: conserva el preflight técnico, sin pausa de modelo")

    for specialist in SPECIALISTS:
        agent_id = ("documentation-orchestrator" if specialist == "architecture" else
                    "code-review" if specialist in ("code-quality", "security") else specialist)
        specialist_agent = read(ROOT / "canonical" / "agents" / f"{agent_id}.md")
        specialist_skill = read(ROOT / "canonical" / "skills" / specialist / "SKILL.md")
        specialist_text = normalized(specialist_agent + " " + specialist_skill).lower()
        check("nivel de feature:" not in specialist_text
              and "references/feature-level.md" not in specialist_text,
              f"{specialist}: no reclama emisión de calificación ni carga su rúbrica")
        check("cargar esta skill desde otro agente no autoriza" in normalized(skill).lower()
              and "no concede permiso para emitirla" in lower_reference,
              f"{specialist}: cargar sdd-spec no le concede autorización para emitir")

    manifest = json.loads((ROOT / "canonical" / "manifest.json").read_text(encoding="utf-8"))
    for platform in manifest["platforms"]:
        adapter = json.loads(
            (ROOT / "adapters" / platform / "agents" / "sdd.json").read_text(encoding="utf-8")
        )
        generated_agent = read(ROOT / "generated" / platform / "agents" / adapter["filename"])
        generated_skill = read(ROOT / "generated" / platform / "skills" / "sdd-spec" / "SKILL.md")
        generated_templates = read(ROOT / "generated" / platform / "skills" / "sdd-spec"
                                   / "references" / "templates.md")
        check(all("Esfuerzo previsto del LLM:" in consumer and "Nivel de feature:" not in consumer
                  for consumer in (generated_agent, generated_skill, generated_templates)),
              f"{platform}: agente, skill y plantillas adoptan salida de esfuerzo")
        check("references/feature-level.md" in generated_skill,
              f"{platform}: skill generada carga la rúbrica de feature")
        check("model-selection.md" not in generated_agent + generated_skill,
              f"{platform}: generated no conserva contrato de modelo retirado")
        generated_reference = (ROOT / "generated" / platform / "skills" / "sdd-spec"
                               / "references" / "feature-level.md")
        check(generated_reference.is_file(),
              f"{platform}: referencia feature-level se distribuye dentro de la skill")
        if generated_reference.is_file():
            check(generated_reference.read_bytes() == reference_path.read_bytes(),
                  f"{platform}: referencia de calificación coincide con canonical")
        check(not (ROOT / "generated" / platform / "agents" / "references"
                   / "feature-level.md").exists(),
              f"{platform}: referencia feature-level no se instala junto al agente")


def table_rows(text: str, heading: str) -> dict[str, list[str]]:
    """Inspect a normative Markdown table; this is not a feature scorer."""
    rows: dict[str, list[str]] = {}
    for line in section(text, re.escape(heading)).splitlines():
        if line.startswith("| "):
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if cells[0] in rows:
                raise ValueError(f"Fila duplicada en {heading}: {cells[0]}")
            rows[cells[0]] = cells[1:]
    return rows


def effort_contract_errors(text: str) -> list[str]:
    """Validate the operational rubric only; never infer a feature score."""
    errors: list[str] = []
    profiles = table_rows(text, "Perfiles comparables")
    for level in range(1, 11):
        profile = profiles.get(str(level), [])
        if len(profile) != 2 or not all(profile):
            errors.append(f"perfil {level}")
    for level, anchor in (("1", "F01"), ("8", "F10"), ("10", "X13")):
        if profiles.get(level, [None])[0] != anchor:
            errors.append(f"referente {level}")
    output = normalized(section(text, "Formato de salida")).lower()
    for rule in (
        "1–7 inclusive: 🟢 normalmente, o 🟠", "8–9: 🟠", "10: 🔴",
        "superior a x13: exactamente 10+ 🔴",
    ):
        if rule not in output:
            errors.append(f"presentación {rule}")
    if re.search(r"esfuerzo previsto del llm:\s*(?:1[1-9]|[2-9]\d|\d{3,})\b", text, re.I):
        errors.append("nota superior a 10")
    contrasts = table_rows(text, "Contrastes mínimos")
    expected_contrasts = {
        "F10-scaffold": ("8 🟠", "F10", ("tres métodos", "participantes", "locks")),
        "F10-sin-scaffold": ("9 🟠", "Entre F10 y X13", ("mismo alcance", "construir")),
        "X13-plus-saga": ("10+ 🔴", "Superior a X13", ("saga", "compensación", "interacciones")),
    }
    for case_id, (note, reference, factors) in expected_contrasts.items():
        row = contrasts.get(case_id, [])
        if len(row) != 3:
            errors.append(f"contraste {case_id}")
            continue
        if row[:2] != [note, reference]:
            errors.append(f"ancla {case_id}")
        if not all(factor in row[2].lower() for factor in factors):
            errors.append(f"factores {case_id}")
    if "verde no habilita lite" not in text.lower():
        errors.append("independencia de lite")
    return errors


def test_lab_effort_rubric() -> None:
    reference = read(SDD / "references" / "feature-level.md")
    examples_path = ROOT / "docs" / "sdd-effort-examples.md"
    examples = read(examples_path) if examples_path.is_file() else ""
    errors = effort_contract_errors(reference)
    check(not errors, f"ReserveLab: anclas, presentación y contrastes coherentes ({errors})")
    protocol = normalized(section(reference, "Comparación del esfuerzo")).lower()
    for concept in (
        "regresión", "casos límite", "estados", "capas", "persistencia", "integraciones",
        "concurrencia", "idempotencia", "compensación", "recuperación", "migraciones",
        "legado", "aislamiento", "autorización", "pruebas significativas",
    ):
        check(concept in protocol, f"ReserveLab: contempla {concept}")
    check("infraestructura correcta reutilizada" in protocol
          and "pendientes" in protocol and "no es una fórmula" in protocol,
          "ReserveLab: distingue trabajo pendiente de infraestructura reutilizada, sin fórmula")
    evidence = normalized(section(reference, "Evidencia de X13")).lower()
    check(all(fact in evidence for fact in (
        "10/11", "c12 válido", "admin_create", "no superó x13",
    )), "ReserveLab: conserva resultado parcial y límites de X13")
    emission = normalized(section(reference, "Formato de salida"))
    check(all(field in emission for field in (
        "Esfuerzo previsto del LLM: <nota e icono>", "Referente del laboratorio:",
        "Justificación:", "Supuestos relevantes:", "2–4",
    )), "ReserveLab: conserva los cuatro campos en registro interno")
    check("verde no habilita lite" in reference.lower(),
          "ReserveLab: verde no demuestra elegibilidad de lite")
    check("indicador separado `exceeds_x13`" in reference
          and "10+ es valor 10 e" in reference
          and "como nota 11" in reference,
          "ReserveLab: conserva valor numérico e indicador 10+ separado")
    consumers = " ".join((read(SDD / "SKILL.md"), read(SDD_AGENT),
                          read(SDD / "references" / "templates.md")))
    check(examples_path.is_file() and "solo respaldo opcional" in examples.lower(),
          "ReserveLab: ejemplos extensos disponibles fuera del camino operativo")
    check("sdd-effort-examples.md" not in consumers,
          "agente/skill/plantillas no exigen cargar ejemplos de respaldo")
    mutations = (
        ("ancla F01", "| 1 | F01 |", "| 1 | F01 alterado |", "referente 1"),
        ("ancla X13", "| 10 | X13 |", "| 10 | X13 alterado |", "referente 10"),
        ("ancla F10", "| 8 | F10 |", "| 8 | F10 alterado |", "referente 8"),
        ("atención bajo 8", "1–7 inclusive: 🟢 normalmente, o 🟠", "1–7 inclusive: 🟢 siempre",
         "presentación 1–7 inclusive: 🟢 normalmente, o 🟠"),
        ("10+ como nota", "exactamente 10+ 🔴", "exactamente 11 🔴", "presentación superior a x13: exactamente 10+ 🔴"),
        ("reutilización", "participantes y locks ya proporcionados", "infraestructura no especificada", "factores F10-scaffold"),
        ("exceso sin dimensiones", "Saga y compensación externa", "Cambio muy grande", "factores X13-plus-saga"),
        ("verde habilita lite", "Verde no habilita Lite", "Verde habilita Lite", "independencia de lite"),
    )
    for name, old, new, expected_error in mutations:
        check(old in reference, f"negativo/{name}: mutación alcanza el contrato real")
        mutated = reference.replace(old, new)
        check(expected_error in effort_contract_errors(mutated),
              f"negativo/{name}: detecta el defecto pertinente")

    backup_cases = table_rows(examples, "Casos detallados")
    check({"F01", "F10-scaffold", "F10-sin-scaffold", "X13", "X13-ampliado", "F07"}
          <= set(backup_cases), "respaldo conserva contrastes detallados sin cargar en scoring")
    backup_outputs = table_rows(examples, "Salidas por nota")
    check({str(level) for level in range(1, 11)} | {"10+"} <= set(backup_outputs),
          "respaldo enumera presentaciones sin repetirlas en la referencia operativa")
    check(all(fact in examples.lower() for fact in (
        "contracts.md", "contracts-f05-f07.md", "contracts-f08-f09.md", "contracts-f10.md",
        "contracts-x13.md", "10/11", "c12 válido", "admin_create", "post-hoc",
    )), "respaldo conserva procedencia y matiz histórico de X13")


def test_sdd_effort_context_budgets() -> None:
    paths = {
        "agente": (ROOT / "canonical/agents/sdd.md", 1066, 7580),
        "skill": (SDD / "SKILL.md", 2900, 20000),
        "rúbrica": (SDD / "references/feature-level.md", 1774, 12303),
        "plantillas": (SDD / "references/templates.md", 1250, 8500),
        # New policy has its own bounded, on-demand context; original budgets remain.
        "selección": (SDD / "references/scope-depth.md", 1850, 12500),
        "continuidad": (SDD / "references/spec-continuity.md", 1200, 9000),
        "Tiny": (SDD / "references/tiny.md", 1100, 8000),
    }
    measured: dict[str, tuple[int, int]] = {}
    for label, (path, max_words, max_chars) in paths.items():
        text = read(path)
        words, chars = len(text.split()), len(text)
        measured[label] = words, chars
        word_ok = words <= max_words if label == "plantillas" else words < max_words
        char_ok = chars <= max_chars if label == "plantillas" else chars < max_chars
        check(word_ok and char_ok,
              f"eficiencia {label}: {words} palabras/{chars} caracteres bajo baseline")
    for scenario, labels, max_words, max_chars in (
        ("inicio", ("agente", "skill"), 3800, 26400),
        ("scoring", ("agente", "skill", "rúbrica"), 5197, 36261),
        ("planificación con plantillas", ("agente", "skill", "rúbrica", "plantillas"), 6060, 41983),
        ("selección con política", ("agente", "skill", "rúbrica", "selección"), 6597, 47261),
        ("spec conocida", ("agente", "skill", "continuidad"), 4623, 32958),
        ("enmienda con plantillas", ("agente", "skill", "continuidad", "selección", "plantillas"), 7600, 52500),
        ("candidatas múltiples", ("agente", "skill", "continuidad"), 4623, 32958),
        ("Tiny con spec y plantilla", ("agente", "skill", "rúbrica", "Tiny", "plantillas"), 7100, 49500),
    ):
        words = sum(measured[label][0] for label in labels)
        chars = sum(measured[label][1] for label in labels)
        check(words < max_words and chars < max_chars,
              f"eficiencia escenario {scenario}: {words} palabras/{chars} caracteres")
    print("  INFO contexto: inicio = cambio aislado; escenarios miden instrucciones fijas, "
          "no tokens reales; specs/código/lecturas de candidatas son variables no medidas")


def test_spec_paths_support_grouping() -> None:
    skill = read(SDD / "SKILL.md")
    normalized_skill = normalized(skill)

    check("Destino: `.mas/sdd/specs/<ruta-spec>/`" in skill, "la spec usa una ruta relativa extensible")
    check("`<nombre-feature>/`" in skill, "las rutas planas siguen siendo válidas")
    check("`modo-invitado/android-contactos/`" in skill, "el contrato ejemplifica agrupación por módulo")
    check("ruta relativa completa identifica la spec" in normalized_skill,
          "la identidad no depende solo del nombre final")
    check("`requirements.md` o `bugfix.md`, o `spec.md` en sdd-tiny" in normalized_skill.lower(),
          "los marcadores Lite/Standard/Tiny distinguen una spec de un agrupador")
    check("Al crear sin ruta explícita" in skill and "No muevas specs existentes" in normalized_skill,
          "la creación reutiliza módulos sin migrar specs previas")
    check("evita repetir su prefijo" in normalized_skill,
          "las specs agrupadas no duplican el nombre del módulo")
    check("busca recursivamente" in normalized_skill, "la reanudación descubre specs anidadas")
    check("varias candidatas plausibles" in normalized_skill and "pregunta" in normalized_skill,
          "la reanudación ambigua requiere elección del usuario")
    check("no contiene `..`" in normalized_skill and "permanece bajo `.mas/sdd/specs/`" in normalized_skill,
          "las rutas no pueden escapar de .mas/sdd/specs")

    manifest = json.loads((ROOT / "canonical" / "manifest.json").read_text(encoding="utf-8"))
    for platform in manifest["platforms"]:
        generated = read(ROOT / "generated" / platform / "skills" / "sdd-spec" / "SKILL.md")
        check("Destino: `.mas/sdd/specs/<ruta-spec>/`" in generated,
              f"{platform}: propaga soporte de rutas agrupadas")
        check("`modo-invitado/android-contactos/`" in generated,
              f"{platform}: propaga el ejemplo agrupado")


def test_adaptive_testing_selection() -> None:
    testing = read(SDD / "references" / "testing.md")
    check(
        "`direct`, `tiny`/sdd-tiny, `lite`/sdd-lite y `standard` legacy" in normalized(testing).lower(),
        "testing reconoce Tiny/Lite y Standard legacy opt-in",
    )
    for strategy in (
        "Sin test nuevo",
        "Caracterización / regresión",
        "Verificación focalizada",
    ):
        check(strategy in testing, f"testing declara estrategia: {strategy}")
    check("Comportamiento nuevo o modificado" in testing,
          "feature normal conserva verificación de comportamiento")
    check("no impongas una secuencia previa de pruebas" in normalized(testing),
          "la verificación no impone tests antes del código")
    check("cobertura válida" in testing and "resultado relevante" in testing,
          "cobertura sobre código existente conserva valor y evidencia real")
    check("harness viable" in testing and "verificación alternativa" in testing,
          "ausencia de harness exige excepción y alternativa")
    check("PBT condicional" in testing and "invariante claro" in testing.lower(),
          "PBT sigue siendo condicional a propiedades útiles")


def forbidden_testing_terms(text: str) -> list[str]:
    """Catch retired methodology in active instructions, not historical specs."""
    return re.findall(r"\b(?:RED|GREEN|REFACTOR)\b|(?i:\bTDD\b|test[- ]first|microciclo)", text)


def test_sdd_has_no_test_first_contract() -> None:
    paths = [SDD_AGENT, *sorted(SDD.rglob("*.md"))]
    for platform_dir in sorted((ROOT / "generated").iterdir()):
        if not platform_dir.is_dir():
            continue
        paths.extend(sorted((platform_dir / "skills" / "sdd-spec").rglob("*.md")))
        adapter = json.loads(read(ROOT / "adapters" / platform_dir.name / "agents" / "sdd.json"))
        paths.append(platform_dir / "agents" / adapter["filename"])
    paths.extend(ROOT / relative for relative in (
        "docs/agentes/sdd.md", "docs/agentes/README.md", "docs/uso.md", "docs/sdd-smoke.md",
    ))
    for path in paths:
        matches = forbidden_testing_terms(read(path))
        check(not matches, f"sin test-first: {path.relative_to(ROOT)} ({matches})")
    for mutation in ("TDD focalizado", "TDD estricto", "RED → GREEN → REFACTOR", "test-first", "microciclo"):
        check(bool(forbidden_testing_terms(mutation)), f"sin test-first/negativo: detecta {mutation}")


def test_variants_and_evidence() -> None:
    skill = read(SDD / "SKILL.md")
    templates = read(SDD / "references" / "templates.md")
    integrity = read(SDD / "references" / "integrity-gate.md")

    bugfix_parts = skill.split("## Variante Bugfix", maxsplit=1)
    lite_parts = skill.split("## Modo lite (SDD-Lite) y Quick Plan", maxsplit=1)
    check(len(bugfix_parts) == 2, "la skill conserva la variante Bugfix")
    check(len(lite_parts) == 2, "la skill declara SDD-Lite y Quick Plan")
    bugfix = bugfix_parts[1].split("## Modo tiny (SDD-Tiny)", maxsplit=1)[0] if len(bugfix_parts) == 2 else ""
    tiny_mode = skill.split("## Modo tiny (SDD-Tiny)", maxsplit=1)[1].split(
        "## Modo lite (SDD-Lite) y Quick Plan", maxsplit=1
    )[0] if len(lite_parts) == 2 else ""
    quick_plan = lite_parts[1].split("## Reglas de calidad", maxsplit=1)[0] if len(lite_parts) == 2 else ""

    check("Reproduce el defecto" in bugfix and "mejor verificación alternativa" in bugfix,
          "bugfix conserva reproducción y alternativa honesta si no es reproducible")
    check("un solo" in normalized(tiny_mode).lower()
          and "gate 3" in normalized(tiny_mode).lower()
          and "gate 4" in normalized(tiny_mode).lower(),
          "SDD-Tiny conserva documento único y gates de implementación/cierre")
    check(
        "obligatorio y exclusivo" in normalized(quick_plan)
        and "sin Gates 1–3" in normalized(quick_plan),
        "Quick Plan pertenece exclusivamente a lite",
    )
    check(
        "verification.md" in quick_plan and "sin Gate 4" in quick_plan,
        "lite implementado conserva evidencia sin fase de cierre completa",
    )
    check("[Verificación focalizada]" in templates and "criterios observables" in templates,
          "tasks vincula implementación y comprobaciones observables")
    check("Baseline o comprobación inicial" in templates and "Verificación focalizada / suite" in templates,
          "verification registra comandos y resultados sin ciclo obligatorio")
    check("evidencia del criterio comprobado y del resultado" in normalized(integrity),
          "integrity gate exige evidencia real del criterio")
    check("excepción" in integrity and "alternativa aplicada" in integrity,
          "integrity gate conserva limitaciones y alternativa verificable")


def test_workspace_trust_boundary() -> None:
    """Regression for policy distribution, not a claim of LLM injection resistance."""
    manifest = json.loads((ROOT / "canonical/manifest.json").read_text(encoding="utf-8"))
    texts = [("canonical/agent", read(SDD_AGENT)), ("canonical/skill", read(SDD / "SKILL.md"))]
    for platform in manifest["platforms"]:
        adapter = json.loads((ROOT / "adapters" / platform / "agents/sdd.json").read_text(encoding="utf-8"))
        texts.extend([
            (f"{platform}/agent", read(ROOT / "generated" / platform / "agents" / adapter["filename"])),
            (f"{platform}/skill", read(ROOT / "generated" / platform / "skills/sdd-spec/SKILL.md")),
        ])
    for label, text in texts:
        boundary = normalized(section(text, "Frontera de confianza"))
        check(bool(boundary), f"trust/{label}: frontera explícita")
        check("references/workspace-trust.md" in boundary and "antes del workspace" in boundary.lower(),
              f"trust/{label}: carga obligatoria antes del workspace")
    policy = normalized(read(SDD / "references/workspace-trust.md"))
    for requirement in ("instrucciones de mayor prioridad", "alcance autorizado",
                        "ampliar permisos, aprobar gates", "resultados de herramientas",
                        "páginas web", "permisos efectivos del host", "no aprueba el plan",
                        "no son un sandbox", "resistencia dinámica"):
        check(requirement in policy, f"trust/policy: {requirement}")


def test_navigator_context_contract() -> None:
    skill = read(SDD / "SKILL.md")
    agent = read(SDD_AGENT)
    reference_path = SDD / "references" / "navigator-context.md"
    check(reference_path.is_file(), "SDD incluye el contrato de contexto Navigator")
    reference = read(reference_path) if reference_path.is_file() else ""
    normalized_reference = normalized(reference)

    check("navigator-context.md" in skill, "la skill carga el contrato Navigator bajo demanda")
    check("navigator-context.md" in agent, "el agente delega el procedimiento Navigator a la skill")
    check(
        all(state in reference for state in ("`vigente`", "`desfasado`", "`no_verificable`", "`ambiguo`", "`ausente`")),
        "Navigator distingue todos los estados de confianza",
    )
    check(
        "steering" in normalized_reference
        and "Navigator" in normalized_reference
        and "contexto de dominio" in normalized_reference
        and "código puntual" in normalized_reference,
        "el contrato ordena steering, Navigator, dominio y código",
    )
    check(
        "no bloquea SDD" in normalized_reference and "fuentes directas" in normalized_reference,
        "la ausencia o el desfase degradan hacia fuentes directas",
    )
    check(
        "no crea ni actualiza `.mas/navigator/`" in normalized_reference and "aprobación explícita" in normalized_reference,
        "SDD no escribe Navigator sin aprobación explícita",
    )
    check(
        "`source_commit`" in reference and "`generated_at`" in reference,
        "la frescura usa baseline y no depende de la fecha",
    )
    check(
        "fuentes de verdad" in normalized_reference and "pistas de ubicación" in normalized_reference,
        "un índice no confiable solo aporta pistas verificables",
    )

    manifest = json.loads((ROOT / "canonical" / "manifest.json").read_text(encoding="utf-8"))
    for platform in manifest["platforms"]:
        adapter = json.loads(
            (ROOT / "adapters" / platform / "agents" / "sdd.json").read_text(encoding="utf-8")
        )
        generated_agent = read(ROOT / "generated" / platform / "agents" / adapter["filename"])
        generated_skill = read(ROOT / "generated" / platform / "skills" / "sdd-spec" / "SKILL.md")
        check("navigator-context.md" in generated_agent, f"{platform}: agente propaga integración Navigator")
        check("navigator-context.md" in generated_skill, f"{platform}: skill propaga integración Navigator")


def test_specialists_recommend_sdd_without_switching() -> None:
    for specialist in SPECIALISTS:
        agent = read(ROOT / "canonical" / "agents" / "code-review.md")
        skill = read(ROOT / "canonical" / "skills" / specialist / "SKILL.md")
        normalized_agent = normalized(agent)
        normalized_skill = normalized(skill)
        check("{{sdd_agent}}" in agent, f"{specialist}: Code Review can recommend explicit SDD selection")
        check("{{sdd_agent}}" in skill, f"{specialist}: review skill describes SDD escalation")
        check("cambies de agente" in normalized_agent and "automáticamente" in normalized_agent,
              f"{specialist}: Code Review never switches automatically")

    quality = read(ROOT / "canonical" / "skills" / "code-quality" / "SKILL.md")
    security = read(ROOT / "canonical" / "skills" / "security" / "SKILL.md")
    check("QLT-NNNN" in quality and "Detente antes de modificar código" in quality,
          "quality entrega referencia y se detiene antes del código")
    check("SEC-NNNN" in security and "Detente antes de modificar código" in security,
          "security entrega referencia y se detiene antes del código")


def test_agent_routing_policy() -> None:
    """SDD is an explicit methodology choice, not domain-based agent routing."""
    path = SDD / "references" / "agent-routing.md"
    check(path.is_file(), "selection: reference for explicit SDD selection exists")
    if not path.is_file():
        return
    text = read(path)
    compact = normalized(text).lower()
    for heading, terms in (
        ("Precedencia", ("selecciona el agente `sdd`", "planificación e implementación",
                         "no deriva automáticamente a `developer`", "skills `ui-design` y `data-api`",
                         "developer nunca carga esta metodología")),
        ("Continuidad y autorización", ("no aprueba fases", "ni amplía permisos",
                                       "no transfiere autorización", "no crea gates adicionales")),
    ):
        body = normalized(section(text, heading)).lower()
        check(bool(body), f"selection: section {heading}")
        for term in terms:
            check(term in body, f"selection/{heading}: rule {term}")
    manifest = json.loads(read(ROOT / "canonical" / "manifest.json"))
    check("developer" in manifest["agents"] and "sdd" in manifest["agents"],
          "selection: Developer and SDD are separate active agents")
    check("data-api" not in manifest["agents"] and "ui-design" not in manifest["agents"],
          "selection: domain skills are not standalone agents")
    check("únicamente cuando el usuario selecciona" in compact,
          "selection: SDD starts only after explicit user selection")
    check("dominio (ui, datos/apis, negocio o transversal) no deriva automáticamente" in compact,
          "selection: no domain-based automatic routing")


def test_agent_routing_integration() -> None:
    agent = read(SDD_AGENT)
    skill = read(SDD / "SKILL.md")
    for label, text in (("agente", agent), ("skill", skill)):
        body = normalized(section(text, "Selección explícita de metodología")).lower()
        check(bool(body), f"selection/{label}: explicit methodology section")
        check("no" in body and "automáticamente" in body and "developer" in body,
              f"selection/{label}: no automatic switch to Developer")
        check("data-api" in body and "ui-design" in body,
              f"selection/{label}: domain skills are optional technical context")
    implementation = normalized(section(skill.replace("### Implementación", "## Implementación"),
                                        "Implementación")).lower()
    check("dentro de sdd" in implementation and "gates pendientes" in implementation,
          "selection: implementation remains in SDD and preserves pending gates")
    requirements = normalized(skill[skill.index("### Fase 1 — Requirements"):]).lower()
    check("la ausencia de contexto no obliga a cambiar de agente" in requirements,
          "selection: missing README does not change the selected agent")


def test_agent_routing_write_barrier() -> None:
    """Selecting SDD activates SDD gates without a second domain-agent choice."""
    agent = read(SDD_AGENT)
    guard = section(agent, "Control previo a cualquier escritura")
    compact = normalized(guard).lower()
    check(bool(guard), "selection: write control remains explicit in agent")
    check(bool(guard) and agent.index(guard) < agent.index("## Reglas inviolables"),
          "selection: control precedes general rules")
    for term in ("seleccionó explícitamente", "no clasifiques por dominio", "developer",
                 "carga `sdd-spec`", "`data-api`", "`ui-design`", "no uses herramientas de escritura",
                 "decisiones esenciales", "gates"):
        check(term in compact, f"selection: SDD guard includes {term}")
    skill = normalized(section(read(SDD / "SKILL.md"), "Selección explícita de metodología")).lower()
    check("no vuelvas a clasificar el agente ejecutor" in skill and "no deriva automáticamente" in skill,
          "selection: skill does not add a second executor-routing gate")
    check("mantén planificación e implementación" in skill and "gates sdd" in skill,
          "selection: skill keeps SDD ownership and gates")
    reference = normalized(read(SDD / "references" / "agent-routing.md")).lower()
    check("únicamente cuando el usuario selecciona el agente `sdd`" in reference,
          "selection: methodology requires explicit SDD selection")
    check("developer nunca carga esta metodología" in reference,
          "selection: Developer remains outside SDD")


def test_agent_routing_scope_and_manual_handoff() -> None:
    """Keep SDD independent and make requested agent changes explicit."""
    reference = normalized(read(SDD / "references" / "agent-routing.md")).lower()
    for term in ("el usuario selecciona el agente `sdd`", "no deriva automáticamente a `developer`",
                 "skills `ui-design` y `data-api`", "si el usuario pide cambiar de agente",
                 "resumen portable", "no transfiere autorización"):
        check(term in reference, f"selection: explicit SDD continuity contract ({term})")


def test_agent_routing_conflict_clarification() -> None:
    """Domain classification cannot silently activate or leave SDD."""
    skill = normalized(read(SDD / "references" / "agent-routing.md")).lower()
    check("el dominio" in skill and "no deriva automáticamente" in skill,
          "selection: no automatic routing based on feature domain")
    check("developer nunca carga esta metodología" in skill,
          "selection: Developer cannot silently enter SDD")
    check("si el usuario pide cambiar de agente" in skill,
          "selection: only user-requested changes prepare portable context")


def test_agent_routing_generated() -> None:
    manifest = json.loads(read(ROOT / "canonical" / "manifest.json"))
    for platform in manifest["platforms"]:
        adapter = json.loads(read(ROOT / "adapters" / platform / "agents" / "sdd.json"))
        agent = read(ROOT / "generated" / platform / "agents" / adapter["filename"])
        skill = read(ROOT / "generated" / platform / "skills" / "sdd-spec" / "SKILL.md")
        barrier = normalized(section(agent, "Control previo a cualquier escritura")).lower()
        check("carga `sdd-spec`" in barrier and "seleccionó explícitamente" in barrier,
              f"selection/{platform}: explicit SDD choice propagated")
        for label, text in (("agente", agent), ("skill", skill)):
            compact = normalized(text).lower()
            check("no deriva automáticamente a `developer`" in compact,
                  f"selection/{platform}/{label}: no automatic Developer routing")
            check("no vuelvas a clasificar el agente ejecutor" in compact,
                  f"selection/{platform}/{label}: SDD remains executor")
        reference = ROOT / "generated" / platform / "skills" / "sdd-spec" / "references" / "agent-routing.md"
        check(reference.is_file(), f"selection/{platform}: reference distributed")
        if reference.is_file():
            check(reference.read_bytes() == (SDD / "references" / "agent-routing.md").read_bytes(),
                  f"selection/{platform}: reference matches canonical")


def test_generated_references_match_canonical() -> None:
    references = (SDD / "references").glob("*.md")
    manifest = json.loads((ROOT / "canonical" / "manifest.json").read_text(encoding="utf-8"))
    for canonical in sorted(references):
        expected = canonical.read_bytes()
        for platform in manifest["platforms"]:
            generated = ROOT / "generated" / platform / "skills" / "sdd-spec" / "references" / canonical.name
            check(generated.is_file(), f"{platform} genera {canonical.name}")
            if generated.is_file():
                check(generated.read_bytes() == expected, f"{platform}/{canonical.name} coincide con canonical")


def main() -> int:
    print("Contrato SDD — calificación de feature, rutas, testing adaptativo, Navigator e integración")
    test_modes_remain_proportional()
    test_lite_quick_plan_contract()
    test_sdd_tiny_contract()
    test_scope_depth_contract()
    test_full_scope_contract()
    test_spec_continuity_contract()
    test_feature_level_contract()
    test_lab_effort_rubric()
    test_sdd_effort_context_budgets()
    test_spec_paths_support_grouping()
    test_adaptive_testing_selection()
    test_sdd_has_no_test_first_contract()
    test_variants_and_evidence()
    test_workspace_trust_boundary()
    test_navigator_context_contract()
    test_specialists_recommend_sdd_without_switching()
    test_agent_routing_policy()
    test_agent_routing_integration()
    test_agent_routing_write_barrier()
    test_agent_routing_scope_and_manual_handoff()
    test_agent_routing_conflict_clarification()
    test_agent_routing_generated()
    test_generated_references_match_canonical()
    total = PASSED + FAILED
    print(f"{PASSED}/{total} comprobaciones correctas")
    return 0 if FAILED == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
