# Uso diario

Tras [instalar](instalacion.md), eliges el **agente** (o dejas que la herramienta
active la **skill** por relevancia) y describes la tarea en lenguaje natural.

Consulta la [guía interna de agentes y skills](agentes/README.md) para conocer el
alcance, el flujo, los artefactos y ejemplos de cada agente.

El sistema se denomina **MAS** (*Multi-Agent System*). Usa `MAS:` para una
instrucción dirigida al sistema completo y `@<agente>` como notación semántica
del kit para un especialista; no garantiza una invocación nativa del host.
Consulta la [guía de MAS](mas.md) para la terminología completa.

## Skill vs agente (en la práctica)

| | Skill | Agente |
|---|--------|--------|
| Qué es | Procedimiento y estándares | Rol + límites + permisos de la plataforma |
| Cuándo se nota | Pasos, plantillas, gates | Selector de agente / mención `@…` |
| Precedencia | Si hay conflicto, manda la skill | Debe cargar y seguir su skill |

Para implementar producto, empieza con **Developer**: carga `data-api` y `ui-design`
bajo demanda y puede coordinar la característica completa. Para trabajar con
metodología SDD, selecciona explícitamente **SDD**; no se activa como derivación
automática desde Developer. Una petición clara de implementación permite avanzar
sin aprobación rutinaria de un plan; `PLAN` es una consulta de solo lectura.

## Elegir el agente según la tarea

| Quieres… | Empieza con… | Flujo |
|----------|---------------|-------|
| Entender capas o localizar código | `documentation-orchestrator` | `inspect`, consulta de solo lectura |
| Actualizar el contexto ya existente | `documentation-orchestrator` | `sync-existing`, plan documental aprobado |
| Revisar calidad o seguridad | `code-review` | Auditoría del dominio; remediación con aprobación por micro-paso |
| Implementar una feature, API, UI, negocio o bugfix | `developer` | Ejecución proporcional; PLAN explícito es solo lectura y no implementa |
| Planificar/implementar con metodología Spec-Driven Development | `sdd` | Solo se activa al seleccionar explícitamente el agente SDD |
| Publicar cambios o versionar | `git-release-manager` | Commit/push o release con autorización explícita |

Mantener contexto también tiene un coste: las carpetas canónicas deben reflejar
las fuentes actuales. Las consultas verifican frescura y recurren al código si
el contexto está desfasado; actualizar índices o documentación es una operación
solicitada y aprobada, no un efecto automático de consultar.

## Cómo invocar por plataforma

### Codex CLI

En una sesión nueva, selecciona explícitamente la skill del rol:
`$mas-developer`, `$mas-documentation-orchestrator`, `$mas-code-review`,
`$mas-sdd` o `$mas-git-release-manager`. El rol ejecuta las instrucciones
canónicas en la misma sesión; carga solo las skills de dominio necesarias.
La política de Codex desactiva la selección implícita de estas cinco skills.
No son subagentes independientes ni aplican permisos diferentes. Los TOML
se conservan como artefactos experimentales; no se garantiza su invocación.
Para consultas estrictas utiliza el modo de solo lectura del host y conserva
las aprobaciones. La instalación no cambia `AGENTS.md` ni la documentación
`.mas/` del proyecto; los cambios posteriores siguen el alcance autorizado.
Referencia: [skills Codex](https://developers.openai.com/codex/skills/).


Los nombres exactos del selector pueden variar según versión de la herramienta.
IDs estables del kit:

| ID | Nombre visible típico |
|----|------------------------|
| `code-review` | Code Review Agent |
| `developer` | Developer |
| `documentation-orchestrator` | Documentation Orchestrator |
| `sdd` | Agente SDD / SDD |
| `git-release-manager` | Git & Release Manager |

### OpenCode

- Selecciona el agente (p. ej. `@developer`, `@documentation-orchestrator`, `@sdd`, `@code-review`).
- Las skills viven en `~/.config/opencode/skills/` y pueden cargarse por
  relevancia del prompt.
- Ejemplo: con `@sdd` — *“Planifica el login biométrico en modo standard”*.

### GitHub Copilot

- Agentes instalados como `*.agent.md` en `~/.copilot/agents/`.
- Usa el selector de agentes personalizados del IDE/CLI y elige el del kit.
- Las skills van a `~/.copilot/skills/`.

### Kiro

- Agentes en `~/.kiro/agents/` (el nombre sale del archivo, p. ej. `sdd.md`).
- Skills en `~/.kiro/skills/`; también puedes invocar por comando de skill
  (p. ej. `/sdd-spec` según la UI de Kiro).
- Steering del proyecto: `.kiro/steering/*.md` y/o `AGENTS.md` si existen.

### Claude Code

- Agentes en `~/.claude/agents/` o `$CLAUDE_CONFIG_DIR/agents/`; se invocan con
  una petición de delegación o mención `@documentation-orchestrator`, `@sdd`, etc.
- Skills en `~/.claude/skills/` o `$CLAUDE_CONFIG_DIR/skills/`; también puedes
  invocarlas con `/sdd-spec`, `/security`, etc.
- Steering del proyecto: `CLAUDE.md`, `.claude/CLAUDE.md` y `.claude/rules/*.md`.
- El instalador no crea ni modifica `CLAUDE.md` ni `.claude/settings.json`.

### Pi

- Agentes como plantillas de prompt en `~/.pi/agent/prompts/` (o
  `$PI_CODING_AGENT_DIR/prompts/`): `/<id> <tarea>`, por ejemplo `/sdd planifica login`.
- Skills en el directorio `skills/` del mismo perfil: `/skill:<nombre>`.
- Las plantillas usan la sesión activa; no crean subagentes aislados.

### Antigravity 2.x

- Agentes globales en `~/.gemini/config/agents/<id>.md`; selecciona el principal
  mediante el mecanismo de la UI que se observe en tu versión. **La selección
  real está pendiente de smoke**: no se prescribe un nombre de menú no comprobado.
- Skills globales en `~/.gemini/config/skills/<skill-name>/`; el mecanismo
  documentado es `/<skill-name>`, por ejemplo `/sdd-spec`. Comprueba además que el
  agente carga `SKILL.md` y sus referencias, tanto principal como subagente.
- Tras instalar o actualizar, reinicia la superficie objetivo y comprueba otra
  vez el descubrimiento 5/11; registra el mecanismo de recarga realmente observado
  en [antigravity-smoke.md](antigravity-smoke.md).
- `@sdd` y `@<agente>` expresan routing del kit, **no sintaxis nativa confirmada**.
  La sustitución `{{sdd_agent}}` produce el identificador nominal `sdd`, no un
  comando. `/agents` pertenece a la documentación del **CLI**; no se atribuye a
  Antigravity 2.x sin prueba.
- El CLI documenta otra ruta de skills, `~/.gemini/antigravity-cli/skills/`; el
  instalador 2.0 no la cubre. Agentes personalizados del IDE standalone: no
  verificados. Scripts con fixtures: **22/22 pruebas nativas por OS** en Linux,
  macOS y Windows, Python 3.10, en el
  [run 37510771502](https://github.com/furthurr/ai-agents-kit/actions/runs/37510771502).
  Runtime (descubrimiento 5/11, UI, referencias e `invoke_subagent`): **PENDIENTE**.
- Steering admitido: `GEMINI.md`, `AGENTS.md`, `.agents/rules/*.md`; el instalador
  no crea ni sobrescribe estas reglas ni settings del usuario.
  El bridge `GEMINI.md` → `AGENTS.md` no está implementado.
- Los cinco agentes declaran `model: inherit`, `mainAgent: true`, `subagent: true`
  y herramientas por rol. Esto no cambia automáticamente el modelo ni constituye
  un sandbox por carpeta/comando. Las skills se descubren globalmente: no se
  declara un campo `skills` explícito cuya resolución de rutas es ambigua.

No hay delegación automática. El handoff sigue siendo explícito y portable; una
invocación nativa de prueba requiere un padre del host con `invoke_subagent`, una
petición explícita del usuario y contexto autorizado completo. Los cinco roles
del kit no reciben esa herramienta para encadenar delegaciones.

Si no ves un agente tras instalar, **reinicia** la herramienta y verifica la
ruta de destino en [instalacion.md](instalacion.md).

## Guía rápida por intención

| Dices algo como… | Agente |
|------------------|--------|
| “¿Cómo está organizado este proyecto?”, “¿dónde se gestiona autenticación?” | Documentation Orchestrator |
| “¿Está actualizada la documentación?”, “actualiza la documentación existente” | Documentation Orchestrator |
| “Prepara la documentación base”, “documenta la arquitectura” | Documentation Orchestrator |
| “Solo calidad: revisa code smells”, “baja complejidad” | Code Review — `code-quality` |
| “Implementa un endpoint”, “actualiza DTO de login”, “cambia un formulario” | Developer |
| “Solo seguridad”, “¿hay secretos en claro?”, “hardening TLS” | Code Review — `security` |
| “Revisión completa de calidad y seguridad del módulo” | Code Review — ambas skills |
| “Actualiza catálogo de APIs”, “extrae el design system”, “deuda visual” | Documentation Orchestrator con skills `data-api`/`ui-design` |
| “Especifica esta feature”, “bugfix estructurado”, “tasks de la spec” | SDD |
| “Haz commit”, “pushea”, “prepara la release 1.4.0” | Git & Release Manager |

Catálogo completo: [catalogo.md](catalogo.md).

## Buenas prácticas

1. **Elige según la operación** — Developer implementa características completas con
   ejecución proporcional y verificación;
   Documentation Orchestrator mantiene contexto documental; Code Review audita
   calidad/seguridad. Las skills `data-api` y `ui-design` se conservan bajo demanda.
2. **Primera vez en un repo** — usa Documentation Orchestrator con `inspect` para
   investigar sin persistencia, o solicita `bootstrap-core` para proponer
   `.mas/navigator/` y `.mas/architecture/`; cada skill conserva sus gates y su carpeta.
   Ningún agente recomienda niveles o selección de modelos LLM. Las escrituras
   conservan los gates efectivos de estudio, propuesta y autorización; el Orchestrator
   no añade una pausa por modelo.
3. **SDD solo cuando se selecciona** — para features definidas, recomienda `direct`
    en notas 1–3, SDD-Tiny (`tiny`) en 4–8 y SDD-Lite (`lite`) en 9–10/10+. La
    recomendación no selecciona modo contra una elección explícita ni aprueba alcance
    o gates. Bugs, consultas y exploraciones no reciben nota de feature. Para 10+,
    el valor es nota 10 más `exceeds_x13=true` y se ofrecen entregas seguras.
    `standard` queda deprecado/legacy y solo se activa por solicitud explícita; una
    elección previa compatible se conserva. No es fallback automático.
    Presenta el alcance funcional completo y espera validación explícita y selección
    antes de artefactos/código; elegir modo no valida alcance ni autoriza implementar.
    Ajustes requieren presentar el conjunto actualizado. Tiny crea un único
    `.mas/sdd/specs/<ruta>/spec.md`, con estado inicial anterior a cambios de producto;
    aprueba Gate 3 antes de implementar y actualiza el mismo documento con pruebas,
    resultados reales y cierre en Gate 4. Tiny requiere pruebas proporcionales, pero
    no Quick Plan, cuatro documentos, EARS completa ni matriz completa.
    SDD-Lite (`lite`) conserva Quick Plan obligatorio y exclusivo, sin Gates 1–3 ni
    Gate 4; Standard conserva sus cuatro gates. Combinar Quick Plan con Direct, Tiny
    o Standard es inválido. Los bugfixes no triviales conservan el flujo `lite` y no
    se califican como features; un bug trivial puede ser `direct` si es elegible.
    `direct` mantiene sus guardas de cambio pequeño, claro, localizado, reversible y
    sin exclusiones de riesgo: una nota 1–3 no las elimina. Si falla elegibilidad,
    explica el conflicto y aplica la ruta segura vigente sin cambiar la nota.
    Tras definir el alcance, solo SDD emite una vez la nota, registrando referente,
    justificación y supuestos en la spec según la
    [rúbrica ReserveLab](../canonical/skills/sdd-spec/references/feature-level.md).
    La nota orienta recomendación, no predice recursos ni demuestra elegibilidad.
    La atención puede ser naranja bajo 8 con complicaciones controlables; las
    entregas se evalúan individualmente, aunque sigan 10/10+. No se repite por fase,
    no recomienda ni selecciona LLM y no pausa el flujo por modelo. Se espera solo
    por decisiones pendientes o gates reales; planificación no autoriza implementar.
    Una modificación comprueba specs relacionadas localmente. Si cambia un requisito,
    conserva modo/gates y revalida evidencia afectada; una nota baja no evade acuerdos.
    La política de continuidad se carga bajo demanda, sin auditoría global rutinaria.
    Si hay `.mas/navigator/`, SDD comprueba su disponibilidad y frescura. Un índice
    desfasado solo aporta rutas candidatas; documentación y código reales confirman
    decisiones. Su ausencia no bloquea ni inicia bootstrap/update automático.
4. **Cambio de agente manual** — Developer no deriva a SDD ni convierte una consulta
   o `PLAN` en implementación. Si quieres la metodología, selecciona SDD; si una
   auditoría detecta una necesidad de especificación, revisa su recomendación y elige
   explícitamente cómo continuar.
5. **Git y releases** — el agente propondrá el plan; **tú confirmas** commit, push,
   tag o changelog aplicado.
6. **Seguridad y calidad** — la remediación va en micro-pasos con confirmación;
   no esperes un “arregla todo el repo” de un golpe.
   Una auditoría documental autorizada registra todos los hallazgos verificados
   sin volver a elegir severidades. Las consultas son sin escrituras y no autorizan
   remediación. `.mas/quality/` y `.mas/security/` conservan sus IDs y estándares.
7. **Contexto del proyecto** — si existe `CLAUDE.md`, `AGENTS.md` o steering de
   Kiro, los agentes de SDD lo leen de forma selectiva según la plataforma.
8. **Verificación adaptativa en SDD** — una feature normal usa pruebas o checks
   focalizados en sus criterios y riesgos, sin imponer que los tests precedan al
   código. Los bugs usan regresión y el legado usa caracterización. Es independiente
   de la profundidad: `direct` conserva pruebas/checks y `standard` no exige una
   estrategia más fuerte. Los resultados y limitaciones deben ser reales.

## Orquestación documental

No necesitas aprender comandos ni nombres de modos: selecciona el agente y pídele el
resultado con tus propias palabras. Por ejemplo:

- “Explícame cómo está organizado este proyecto y dónde se gestiona autenticación”.
- “Revisa si la documentación está al día y actualiza lo que esté desactualizado”.
- “Prepara la documentación base de este proyecto”.
- “Comprueba si la documentación está lista para publicar”.

Las consultas informativas no modifican archivos. Si una petición requiere cambios,
el agente te resumirá qué documentación tocará y pedirá la aprobación necesaria antes
de escribir. Solo te preguntará cuando una decisión o una ambigüedad cambie el alcance.

## Qué deja cada especialista en tu repo

| Agente | Artefactos típicos |
|--------|-------------------|
| Code Review | `.mas/quality/` y/o `.mas/security/` (hallazgos, estándares, evidencia por dominio) |
| Documentation Orchestrator / Developer | `.mas/data/` se mantiene mediante `data-api`; Developer implementa contratos de producto y, si la documentación queda desfasada, prepara continuidad para `documentation-orchestrator` |
| Documentation Orchestrator | `.mas/navigator/` mediante `project-navigator`; `.mas/architecture/` mediante `architecture`; coordina otros dominios, sin carpeta propia |
| Documentation Orchestrator / Developer | `.mas/design/` se mantiene mediante `ui-design`; Developer implementa UI y prepara continuidad para `documentation-orchestrator` si queda desactualizada; no edita la carpeta directamente |
| SDD | `.mas/sdd/specs/<ruta-spec>/` plana o agrupada: `spec.md` único para Tiny; requirements/design/tasks/verification para SDD-Lite o Standard |
| Git & Release | Commits/tags/CHANGELOG; perfil en `.mas/release/` si aplica |

Estas carpetas son **del proyecto en el que trabajas**, no del repo del kit.
Conviene versionarlas con el código para que el equipo y la IA compartan el
mismo contexto.

En SDD, SDD-Tiny solo de planificación deja `spec.md` en estado Planificado; al
implementar, actualiza el mismo archivo con evidencia real. SDD-Lite solo de
planificación crea `requirements.md`, `design.md` y `tasks.md`; si también implementa,
añade un `verification.md` compacto. `direct` no crea spec.

Project Navigator no versiona su caché local. Añade este bloque al `.gitignore`
del proyecto que indexas:

```gitignore
# project-navigator
.mas/navigator/cache/
```

Si el grafo es grande o solo local, también puedes ignorar `.mas/navigator/graph/`.

## Límites que debes esperar

- La skill Project Navigator **no** implementa features ni escribe fuera de `.mas/navigator/`;
  no crea ni exporta `AGENTS.md`. La guía portable la mantiene el Documentation
  Orchestrator dentro de un plan de escritura documental aprobado. No recomienda ni selecciona modelos.
- Documentation Orchestrator no modifica producto, no recomienda ni selecciona
  modelos y no administra `.mas/sdd/`, `.mas/release/` ni `graphify-out/`.
- La skill Architecture **no** refactoriza código de negocio.
- Code Review usa `security` para riesgos, no los corrige con criterios de calidad;
  una revisión de solo calidad no autoriza ampliar a seguridad.
- Data & API **no** implementa pantallas.
- Code Review **no** expone secretos reales en la documentación.
- Git & Release **no** hace commit/push/tag sin confirmación explícita;
  acciones destructivas piden doble confirmación.
- SDD **no** recomienda ni selecciona modelos, ni marca tareas hechas sin evidencia
  (integrity gate). Su nivel de feature es una clasificación del alcance, no del LLM.

## Ejemplo de flujo completo

Los agentes pueden consumir contexto core directamente sin handoff: entrar por
`.mas/architecture/README.md` y resolver config/instancia de `.mas/navigator/` para leer
`ai-context.md` o `module-map.json`. Verificar baseline y cambios relevantes;
escalar a símbolos/grafo solo si hace falta. Si falta contexto, es ambiguo,
ilegible o desfasado, continuar con fuentes directas y declarar límites.
Código, steering y contratos son autoridad; un índice viejo solo orienta.
Consultar no autoriza crear, sincronizar ni exportar contexto.

Las menciones `@architecture`, `@project-navigator`, `@data-api` y `@ui-design` ya
no son receptores vigentes. Para consultas/actualizaciones de documentación usa
`@documentation-orchestrator`; para implementación de producto usa `@developer`.
No se transfiere ninguna autorización antigua. Si el host no resuelve una mención
retirada, selecciona el agente vigente manualmente. Consulta
[migración segura](migracion-agentes.md).

Los `@<agente>` siguientes identifican roles del kit; en Antigravity usa la
selección comprobada en el smoke, sin interpretar estas líneas como comandos.

```text
1. @documentation-orchestrator → “Inicializa la documentación core”
2. @developer → “Implementa refresh token offline; analiza API, persistencia, UI y pruebas”
3. Usuario resuelve solo decisiones funcionales; Developer implementa y verifica
4. Si `.mas/data/` o `.mas/design/` quedó desactualizada, Developer consulta si se desea actualizar
5. @documentation-orchestrator → “Actualiza la documentación afectada” (si se aprueba)
6. @git-release-manager → “Prepara el commit autorizado”
7. @documentation-orchestrator → “Ejecuta release-check”
8. @git-release-manager → “Prepara la release patch”
```

No es obligatorio seguir este orden en cada cambio; sirve como mapa cuando el
trabajo cruza varios dominios.
