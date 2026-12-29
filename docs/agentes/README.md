# Guía interna de agentes y skills

Esta guía explica, en lenguaje de usuario, qué hace cada agente del kit, qué skill
utiliza y cómo pedirle trabajo. La fuente normativa sigue siendo el agente y la
skill canónicos en `canonical/`; estas páginas sirven como orientación rápida.

## Cómo elegir un agente

| Necesitas… | Agente | Skill principal | Escribe principalmente en… |
|---|---|---|---|
| Entender el repositorio, módulos o símbolos | [Documentation Orchestrator](documentation-orchestrator.md) | `project-navigator` | Consulta sin escritura; índices autorizados en `.mas/navigator/` |
| Documentar decisiones y estructura técnica | [Documentation Orchestrator](documentation-orchestrator.md) | `architecture` | `.mas/architecture/` con autorización |
| Implementar una feature en UI, datos/APIs y negocio | [Developer](developer.md) | `developer` + `data-api`/`ui-design` bajo demanda | Código y pruebas; si la documentación canónica queda desfasada, prepara continuidad para `documentation-orchestrator` |
| Documentar colores, componentes, APIs o persistencia | [Documentation Orchestrator](documentation-orchestrator.md) | `documentation-orchestrator` + skills de dominio | `.mas/design/`, `.mas/data/` con aprobación |
| Revisar calidad, seguridad o ambas | [Code Review](code-review.md) | `code-quality` y/o `security` | `.mas/quality/` y/o `.mas/security/`; correcciones autorizadas |
| Comprobar o sincronizar documentación | [Documentation Orchestrator](documentation-orchestrator.md) | `documentation-orchestrator` + skills locales; `code-review` si hay handoff | Carpetas documentales aplicables |
| Trabajar con metodología SDD | [SDD](sdd.md) | `sdd-spec` | `.mas/sdd/` y código aprobado por las tareas; solo al seleccionar SDD explícitamente |
| Crear commits, push o preparar releases | [Git & Release Manager](git-release-manager.md) | `git-commit` + `release-management` | Git, versión, tag y CHANGELOG |

## Agente frente a skill

- El **agente** define el rol, el alcance, los límites y la forma de interactuar
  con la plataforma.
- La **skill** define el procedimiento, los artefactos, los estándares y los
  gates de aprobación.
- Si ambos textos difieren, manda la skill.
- Los agentes de dominio no reciben otras responsabilidades solo porque puedan
  leer documentación. `developer` es la excepción deliberada: implementa features
  completas y coordina todas sus capas.

## Uso por plataforma

Los cinco agentes vigentes se distribuyen en las seis plataformas; se mantienen once skills:

| Plataforma | Forma habitual de invocación |
|---|---|
| OpenCode | Selecciona el agente o menciónalo, por ejemplo `@developer`, `@documentation-orchestrator`, `@sdd` o `@code-review`. |
| GitHub Copilot | Selecciona el agente personalizado instalado; los nombres salen del catálogo. |
| Kiro | Selecciona el agente de `~/.kiro/agents/`; para una skill también puede usarse su comando, según la UI. |
| Claude Code | Delega al subagente o menciónalo, por ejemplo `@developer`, `@documentation-orchestrator` o `@sdd`; las skills se invocan con `/nombre`. |
| Pi | Usa `/code-review <tarea>` como plantilla de prompt; no crea un subagente aislado. |
| Antigravity 2.x | Usa la selección comprobada en el smoke del host; `@<agente>` es notación semántica, no sintaxis nativa verificada. |

No hace falta conocer los modos internos ni elegir skills: describe en lenguaje
natural qué quieres conseguir. Por ejemplo:

```text
@documentation-orchestrator Explícame cómo está organizado el módulo de autenticación.
@documentation-orchestrator Revisa y actualiza la documentación existente de autenticación.
@documentation-orchestrator Comprueba si la documentación está lista para publicar.
```

## Gates que debes esperar

Ningún agente recomienda ni selecciona modelos LLM. SDD emite una sola vez el bloque
de esfuerzo previsto tras definir una feature. La
[rúbrica ReserveLab](../../canonical/skills/sdd-spec/references/feature-level.md)
define su formato y comparación; la nota no habilita lite ni representa el resultado
funcional. Solo decisiones y gates reales requieren intervención.

- **Documentación:** el Orchestrator no recomienda modelos; `status`/`release-check`
  inspeccionan e informan. Presenta un plan y espera su aprobación antes de escribir.
- **Skill Navigator (core local):** bootstrap y updates son explícitos; conserva el
  gate técnico de disponibilidad. Las escrituras, exportaciones y sobrescrituras
  conservan su autorización efectiva.
- **Skill Architecture (core local), Data & API y UI Design:** no recomiendan modelos;
  la primera documentación masiva conserva sus gates de estudio, propuesta y escritura.
- **Code Review:** no recomienda modelo. Consultas y barridos autorizados conservan
  su alcance; las auditorías documentales autorizadas
  registran todas las severidades verificadas sin pedir otro filtro; consultas sin
  escrituras y remediación con aprobación antes del primer y cada siguiente paso.
- **Developer:** una petición clara de implementación avanza sin aprobación rutinaria
  de un plan; `PLAN`/consulta son solo lectura y no implementan. Verifica con checks
  proporcionales, protege el baseline en código compartido y crea continuidad solo si
  petición y diff no bastan. No usa ni activa SDD.
- **SDD:** recomienda por score de feature `direct` (1–3), SDD-Tiny (4–8) o SDD-Lite
  (9–10/10+), sin puntuar bugs, consultas o exploraciones. `standard` queda
  deprecado/legacy y solo se activa ante solicitud explícita; una elección compatible
  previa se conserva. Presenta y valida el alcance completo antes de generar artefactos.
  Tiny mantiene un `spec.md` único, pruebas proporcionales y Gates 3/4; Lite conserva
  Quick Plan sin Gates 1–4. Direct mantiene todas sus guardas. Si no hay una ruta
  segura con los modos proporcionales, se detiene y pide reducir/dividir o solicitar
  `standard`; el flujo legacy conserva los Gates 1–4. Tras definir
  alcance, SDD emite una sola vez la nota de esfuerzo conforme a
  la rúbrica ReserveLab; no recomienda ni
  selecciona modelos, no repite el nivel por fase ni pausa el flujo por modelo. Las
  solicitudes de `deep` informan que fue retirado y esperan elección de Direct,
  SDD-Tiny o SDD-Lite
  o solicitud explícita de `standard`. Las pruebas son proporcionales a criterios y
  riesgos, sin imponer un orden de escritura de tests y código.
- **Git y releases:** commit, push, cambios de versión, tags y CHANGELOG requieren
  confirmación explícita; las acciones destructivas requieren doble confirmación.

## Fichas detalladas

| Agente | Ficha | Skill(s) |
|---|---|---|
| Code Review Agent | [code-review.md](code-review.md) | `code-quality` y/o `security` |
| Developer | [developer.md](developer.md) | `developer`, `data-api` y `ui-design` bajo demanda |
| Documentation Orchestrator | [documentation-orchestrator.md](documentation-orchestrator.md) | `documentation-orchestrator`, skills locales y handoff opcional a `code-review` |
| Git & Release Manager | [git-release-manager.md](git-release-manager.md) | `git-commit` + `release-management` |
| Agente SDD | [sdd.md](sdd.md) | `sdd-spec` |

## Fuentes canónicas

Guías de skills core: [architecture.md](architecture.md) y
[project-navigator.md](project-navigator.md). Ambas se ejecutan localmente desde
`documentation-orchestrator`; no son receptores de handoff. `inspect` investiga sin
escribir; bootstrap/sync conservan sus gates. Los demás agentes pueden consumir
contexto core directamente, con lectura selectiva y verificación de frescura.

- Inventario: [`canonical/manifest.json`](../../canonical/manifest.json).
- Agentes: [`canonical/agents/`](../../canonical/agents/).
- Skills: [`canonical/skills/`](../../canonical/skills/).
- Uso general del kit: [Cómo usarlo](../uso.md).
- Catálogo resumido: [Catálogo](../catalogo.md).
