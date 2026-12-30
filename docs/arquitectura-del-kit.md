# Arquitectura del kit

Cómo se construyen los artefactos instalables. No describe la arquitectura de
*tus* proyectos (eso lo hace la skill `architecture`); describe **este
repositorio**.

## Vista general

```text
┌─────────────────────────────────────────────────────────────┐
│  canonical/                                                 │
│    manifest.json      inventario skills / agents / platforms│
│    skills/<id>/       SKILL.md + references/ (+ extras)     │
│    agents/<id>.md     prompt común sin frontmatter de tool  │
└────────────────────────────┬────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────┐
│  adapters/<platform>/                                       │
│    platform.json      sustituciones globales {{tokens}}     │
│    agents/<id>.json   filename + frontmatter + overrides    │
│    skills/<id>.json   opcional                              │
└────────────────────────────┬────────────────────────────────┘
                             │  tools/render.py
┌────────────────────────────▼────────────────────────────────┐
│  generated/<platform>/                                      │
│    skills/<id>/       listo para copiar                     │
│    agents/<file>      con frontmatter de la herramienta     │
└────────────────────────────┬────────────────────────────────┘
                             │  scripts/install/*
                             ▼
      ~/.copilot  ·  ~/.config/opencode  ·  ~/.kiro  ·  ~/.claude  ·  ~/.pi/agent
      ~/.gemini/config/{skills,agents} (Antigravity 2.x)
      ~/.agents/skills (Codex CLI; roles como skills)
```

## Capas y responsabilidades

| Capa | Responsabilidad | ¿Se edita a mano? |
|------|-----------------|-------------------|
| `canonical/` | Comportamiento y texto compartido | Sí |
| `adapters/` | Diferencias por herramienta | Sí |
| `generated/` | Salida determinista del render | **No** |
| `tools/` | Render, validación, métricas, import, tests | Sí (con cuidado) |
| `scripts/` | Install y backup multi-OS | Sí |
| `imports/` | Instantáneas locales para revisión | Generado; gitignored |

## `manifest.json`

Fuente de verdad del inventario:

```json
{
  "skills": [ "architecture", "code-quality", "..." ],
  "agents": [ "documentation-orchestrator", "code-review", "..." ],
  "platforms": [ "copilot", "opencode", "kiro", "claude", "pi", "antigravity", "codex" ]
}
```

El render itera estas listas. Si falta un agent adapter en una plataforma
declarada, la validación o el render fallarán según el caso.
El inventario compartido es de cinco agentes y once skills en siete distribuciones;
la existencia de artefactos no certifica el comportamiento de los siete hosts.

## Adaptadores

### `platform.json`

Define sustituciones de texto aplicadas a skills (y al combinar con el adapter
del agente). Tokens declarados hoy:

| Token | Uso típico |
|-------|------------|
| `{{sdd_agent}}` | Cómo referenciar al agente SDD (`@sdd`, `sdd`, …) |
| `{{gate_instruction}}` | Matiz de plataforma sobre el gate; vacío si no hace falta |
| `{{steering_paths}}` | Rutas de steering (`AGENTS.md`, `CLAUDE.md`, `.claude/rules/`, …) |

Reglas:

- Cualquier `{{token}}` sin resolver aborta el render.
- Un token usado en canonical debe estar declarado en **todas** las plataformas
  del manifest, aunque el valor sea la cadena vacía.
- Una sustitución declarada y **no** usada en canonical también falla la
  validación: la config muerta se desincroniza de los prompts que dice adaptar.
- Para las skills, `render.py` sustituye tokens en `SKILL.md`, pero no dentro de
  `references/`; allí llegarían literales al modelo y la validación los rechaza.
  En los cuerpos de los agentes canónicos sí aplica sustituciones antes de
  anteponer el frontmatter de cada plataforma.

### Adapter de agente (`agents/<id>.json`)

Campos habituales:

- `filename` — nombre del archivo en `generated/<platform>/agents/`
- `frontmatter` — YAML que entiende la herramienta (name, description, tools,
  permissions, mode, temperature, argument-hint, …)
- `substitutions` — opcionales, se fusionan sobre las globales

Diferencias notables entre plataformas:

| Aspecto | Copilot | OpenCode | Kiro | Claude Code | Pi | Antigravity 2.x |
|---------|---------|----------|------|-------------|-----|-----------------|
| Extensión agente | `.agent.md` | `.md` | `.md` | `.md` | `.md` (prompt template) | `<id>.md` |
| Nombre del agente | campo `name` en frontmatter | vía archivo / config | nombre de archivo (sin `name`) | `name` en minúsculas y con guiones | nombre de archivo → comando `/<id>` | `name` igual al ID |
| Permisos | lista `tools` | `permission` (edit, bash, …) | `tools` + `permissions.rules` | `tools`, `disallowedTools` y settings | herramientas de la sesión Pi | `tools` por rol + permisos heredados del host |
| Default shell sensible | según tool | confirmación (`ask`) | `ask` por defecto; `deny` en destructivos | flujo de permisos de Claude Code | permisos del proceso Pi | política del usuario; sin override del kit |
| Argumentos | — | — | — | — | `$ARGUMENTS` en `body_suffix` | contexto explícito del padre si se invoca como hijo |

### Contrato Antigravity

La fuente común permanece en `canonical/`; `adapters/antigravity/` aporta
frontmatter y notas del host, y el renderer existente produce
`generated/antigravity/{skills,agents}/`. No se duplican agentes como skills.

- Cinco agentes con `model: inherit`, `mainAgent: true`, `subagent: true` y listas
  literales de tools por rol. Ningún agente recomienda ni selecciona modelos LLM.
- `{{sdd_agent}}` → `sdd` (identificador nominal), `{{gate_instruction}}` → vacío,
  `{{steering_paths}}` → `GEMINI.md`, `AGENTS.md`, `.agents/rules/*.md`.
  El bridge `GEMINI.md` → `AGENTS.md` no está implementado; el token declara
  fuentes de steering, no un mecanismo automático de enlace.
- El `body_suffix` distingue routing semántico `@<agente>` de selección nativa;
  la UI efectiva requiere smoke. `/agents` solo está documentado para CLI.
- Descubrimiento global de skills y lectura de `SKILL.md`/referencias; no se añade
  el campo `skills` porque su resolución de paths no está suficientemente descrita.
- No se declaran políticas de ejecución, plugins, MCP ni hooks nuevos. Los nombres
  de tools se respaldan en la referencia de Hooks, no en un hook instalado por el kit.

Las listas L/D/G/W/Q y su distribución por rol se detallan en el
[smoke](antigravity-smoke.md). Son un contrato del adapter, no el catálogo
exhaustivo del host ni un sandbox: shell puede eludir límites de archivos. Los
roles no reciben `invoke_subagent`; la prueba usa un padre habilitado del host,
solo por petición explícita y sin alterar el protocolo de handoff.

El alcance inicial es 2.0. CLI usa skills globales en
`~/.gemini/antigravity-cli/skills/`; agentes personalizados del IDE standalone no
están verificados. La ejecución de scripts con fixtures está acreditada en Linux,
macOS y Windows: **22/22 pruebas nativas por OS**, Python 3.10, en el
[run 37510771502](https://github.com/furthurr/ai-agents-kit/actions/runs/37510771502).
**Runtime Antigravity: PENDIENTE** (descubrimiento 5/11, UI, referencias e
`invoke_subagent`); la validación y las pruebas de scripts no certifican el host.

VS Code también descubre los archivos de `~/.claude/agents/` cuando usa el
formato Claude. Por eso los adapters de Claude emiten `user-invocable: false`:
la copia sigue disponible para Claude Code, pero no duplica en el selector la
entrada equivalente de `~/.copilot/agents/`.

### Adapter de skill

Opcional. Si no existe `adapters/<platform>/skills/<id>.json`, la skill se copia
desde canonical aplicando solo las sustituciones de `platform.json`.

## Pipeline de render (`tools/render.py`)

Para cada plataforma del manifest:

1. Borra `generated/<platform>/` si existe.
2. Por cada skill: copia el árbol de la skill y reescribe `SKILL.md` con
   sustituciones.
3. Por cada agente: lee el markdown canónico, aplica sustituciones, antepone el
   frontmatter del adapter y escribe `filename`.

Salida **determinista**: mismo canonical + adapters ⇒ mismo generated.

## Validación (`tools/validate.py`)

Comprueba, entre otras cosas:

- Coherencia del manifest con archivos presentes (tipos, campos, IDs únicos).
- Adapters requeridos, `filename` seguro y `frontmatter` válido.
- Que un re-render en un directorio temporal reproduce `generated/` sin
  modificarlo (validación **no destructiva**): una interrupción no altera
  `generated/`.
- Ausencia de duplicados, colisiones de salida y artefactos huérfanos.

`tools/render.py` acepta `--output <dir>` para renderizar fuera de `generated/`.

Ejecutar siempre antes de instalar o de commitear cambios de prompts.

## Otras herramientas

| Script | Función |
|--------|---------|
| `tools/measure_context.py` | Inventario de texto y volumen por conjunto observado de archivos; no estima tokens del host |
| `tools/host_compat.py` | Matriz de versiones y aviso de compatibilidad; no modifica configuración del host |
| `tools/import_installed.py` | Apoyo a importar lo instalado hacia `imports/` |
| `tools/check_links.py` | Enlaces Markdown internos de docs y fuentes canónicas |
| `tools/test_integrity.py` | Tests de integridad del repo/pipeline |
| `tools/test_validate.py` | Pruebas negativas de `validate.py` y `render.py` |

## Scripts de instalación y backup

```text
scripts/
  install/   copilot|opencode|kiro|claude|pi|antigravity|codex  .sh / .ps1
  backup/    copilot|opencode|kiro|claude|pi|antigravity|codex  .sh / .ps1
```

- **install:** `generated/<p>/` → rutas globales de la tool; backup timestamped
  salvo `--force`.
- **backup:** instalación local → `imports/<p>/<fecha>/` solo ids del manifest;
  no escribe en canonical.

Antigravity instala en `~/.gemini/config/{skills,agents}` y respalda elementos
sobrescritos en `~/.antigravity-kit-backup/<timestamp>/{skills,agents}` salvo
`--force`/`-Force`. Bash y PowerShell fusionan skills, preservan extras y pueden
conservar recursos antiguos; no hay rollback transaccional. El exportador lleva
el estado instalado a `imports/antigravity/<timestamp>/`, distinto del respaldo
previo; sus avisos de import parcial no acreditan una instalación completa.

Detalle de uso: [instalacion.md](instalacion.md).

## Permisos y seguridad en runtime

El kit declara límites en dos niveles:

1. **Prompt** — alcance inviolable, confirmaciones, no exponer secretos.
2. **Frontmatter de plataforma** — tools permitidos y reglas shell
   (deny/ask en comandos irreversibles de git y `rm`).

OpenCode tiende a pedir confirmación en shell por defecto. Kiro usa `ask` como
efecto por defecto y niega patrones destructivos explícitos. Copilot expone el
conjunto de tools declarado en el adapter. Claude Code combina las tools del
subagente con sus permisos de sesión, settings y hooks; el kit no modifica esos
settings.

Ninguna de estas capas sustituye el criterio humano en máquinas compartidas o
CI.

## Extensibilidad

Añadir skill, agente o plataforma: pasos en [desarrollo.md](desarrollo.md).

Principio de diseño: **ampliar adapters y, solo si hace falta, el renderer**;
no ramificar copias del texto canónico por herramienta.

## Project Navigator en el kit

Project Navigator está implementado como skill del manifest, ejecutada localmente
por `documentation-orchestrator`. Usa capas
de contexto en `.mas/navigator/` para responder con la fuente más barata suficiente:
contexto raíz, mapa de módulos, símbolos opt-in, grafo opt-in y código puntual.

### Autoridad documental

La única autoridad de comportamiento runtime es
[`canonical/skills/project-navigator/SKILL.md`](../canonical/skills/project-navigator/SKILL.md).
Sus contratos y procedimientos bajo `references/` se copian a todas las
plataformas mediante el pipeline normal. Las plantillas son ejemplos; los
contratos normativos de índices viven en `references/schemas.md`.

### Decisiones de diseño

- Las skills Navigator y Architecture permanecen separadas: Navigator localiza y resume; Architecture
  documenta decisiones, límites y deuda estructural.
- El comportamiento es agnóstico al proveedor y al modelo. Ningún agente recomienda
  niveles o cambios de modelo, ni puede seleccionar el modelo del host.
- Capas 0–1 forman el MVP; símbolos y grafo son opt-in y no bloquean bootstrap.
- Los límites declarados por prompts no equivalen a un sandbox. Los adapters
  reducen o solicitan permisos según las capacidades reales de cada host.
- Métricas de ahorro son hipótesis hasta disponer de la evidencia definida en
  [mejoras.md](mejoras.md) y [navigator-smoke.md](navigator-smoke.md).

## Documentation Orchestrator en el kit

Documentation Orchestrator sigue el mismo patrón canónico de skill + agente, pero
coordina procedimientos de varios dominios. No depende de APIs de subagentes de
una plataforma: el core se ejecuta localmente con skills bajo demanda; para otros
dominios carga la skill aplicable o emite un handoff
Markdown para continuar con el agente especialista real, nunca ambas. El handoff
conserva la misma semántica en las siete distribuciones, sin implicar que la
delegación nativa esté comprobada en todos los hosts.

### Límites y autoridad

- `documentation-orchestrator` gobierna clasificación, orden, preflight de solo lectura y
  cierre global.
- Cada skill especialista sigue siendo autoridad dentro de su propia carpeta y
  conserva sus gates.
- Un handoff documental se usa solo para continuar con el agente real `code-review`;
  datos y UI se documentan localmente con sus skills. El orquestador espera resultado
  o evidencia y no emite handoffs a agentes retirados.
- El agente no crea `.documentation/`; el estado permanece en los READMEs y
  artefactos ya definidos por cada especialista.
- `.mas/sdd/` y `.mas/release/` pertenecen a MAS y son responsabilidad de `sdd`
  y `git-release-manager`, respectivamente. Esas carpetas y `graphify-out/`
  (ajeno a MAS) son solo contexto de lectura para el orquestador.
- Ningún agente recomienda niveles o cambios de modelo y ningún adapter permite
  seleccionar el modelo del host. SDD emite una sola clasificación de nivel de
  feature después de analizar el alcance definido; no es una recomendación LLM.
- Las decisiones de alcance, gates y permisos sí pueden requerir intervención y
  conservan sus autorizaciones efectivas.

Smoke test: [documentation-orchestrator-smoke.md](documentation-orchestrator-smoke.md).

## Contrato SDD y continuidad

El agente `sdd` ejecuta `sdd-spec`; sus referencias separan alcance/profundidad,
calificación de esfuerzo, continuidad de specs, routing y estrategia de pruebas.
El flujo común presenta alcance completo y resuelve su validación explícita y
la elección pendiente antes de artefactos o código. Validación, modo, ejecutor,
autorización de implementación y gates de fase son decisiones distintas.

`direct` no crea spec formal; SDD-Tiny usa un `spec.md` único con Gate 3 antes de
implementar y Gate 4 al cerrar; SDD-Lite genera Quick Plan sin Gates 1–4. `standard`
queda legacy/opt-in explícito y conserva los cuatro gates. Las enmiendas preservan acuerdos e historia
y revalidan solo tareas/evidencias afectadas, tras aceptar el alcance completo
actualizado. Una consulta informativa no activa esas aprobaciones.

Fuentes: `canonical/skills/sdd-spec/references/scope-depth.md`,
`spec-continuity.md` e `integrity-gate.md` en ese mismo directorio.
`tools/test_sdd_contract.py` verifica el contrato escrito, casos negativos y
paridad de las siete distribuciones; [sdd-smoke.md](sdd-smoke.md) registra por
separado los escenarios runtime pendientes.

`inspect` investiga core sin escribir ni declarar sincronización. Los demás agentes
consumen contexto relevante directamente y verifican frescura; ante ausencia,
ambigüedad o desfase usan fuentes directas. La [migración de agentes](migracion-agentes.md)
es opt-in del instalador, respaldada y distinta del mantenimiento documental.
