# Visión del kit

## Qué es

**AI Agents Kit** es una fuente versionada de **skills** y **agentes** para
asistentes de código con IA:

- [GitHub Copilot](https://github.com/features/copilot)
- [OpenCode](https://opencode.ai)
- [Kiro](https://kiro.dev)
- [Claude Code](https://code.claude.com/)
- [Pi](https://pi.dev)
- [Antigravity](https://antigravity.google/)

El sistema multiagente se denomina **MAS** (*Multi-Agent System*). En este
documento, `MAS` se refiere al conjunto coordinado de agentes, skills,
orquestación y handoffs del kit. La convención completa está en [mas.md](mas.md).

La lógica común se escribe **una sola vez** en `canonical/` y se renderiza para
cada herramienta mediante adaptadores declarativos. Así se evita mantener seis
copias del mismo prompt.

## Problema que resuelve

Sin especialización ni contexto persistente, un agente genérico suele:

- Reexplorar el repositorio en cada sesión.
- Mezclar dominios (UI + seguridad + datos en el mismo cambio).
- Dar respuestas inconsistentes porque no hay una fuente única de verdad.
- Gastar tokens leyendo código que ya podría estar documentado de forma estable.

## Solución

El kit combina tres ideas:

### 1. Especialistas con alcance fijo

Cada agente tiene un **dominio inviolable**. Documentation Orchestrator no refactoriza
negocio; Code Review no implementa pantallas; el de Git no toca la UI.
Cuando la petición sale de su alcance, se detiene y redirige al especialista
adecuado.

### 2. Skills como procedimiento canónico

La **skill** define el cómo (pasos, plantillas, estándares, gates). El **agente**
define el rol, el tono y los límites. Si agente y skill divergen, **manda la
skill**.

### 3. Carpetas canónicas en el proyecto del usuario

Varios especialistas dejan documentación estructurada en el repo donde trabajan:

| Carpeta | Dominio |
|---------|---------|
| `.mas/navigator/` | Contexto, módulos e índices de navegación |
| `.mas/architecture/` | Arquitectura (arc42, C4, ADRs) |
| `.mas/design/` | Sistema visual y tokens |
| `.mas/data/` | APIs, DTOs, contratos, ER |
| `.mas/security/` | Hallazgos y estándares de seguridad |
| `.mas/quality/` | Deuda de calidad y reglas |
| `.mas/sdd/` | Specs (requirements, design, tasks, verification) |
| `.mas/release/` | Perfil de versionado del proyecto |

Eso da contexto reutilizable entre sesiones y entre agentes (por ejemplo, SDD
lee el README de contexto del dominio cuando existe).

## Principios

1. **Una fuente de verdad** — editar `canonical/` + `adapters/`; nunca `generated/` a mano.
2. **Alcance inviolable** — cada especialista se queda en su dominio.
3. **Confirmación explícita** — commit, push, tag, release y acciones destructivas piden OK del usuario.
4. **Sin secretos** — no incluir tokens ni credenciales en prompts, adapters ni artefactos.
5. **Contexto selectivo** — cargar solo lo necesario; las referencias pesadas van bajo demanda (`references/`).
6. **Español por defecto** — prompts y comunicación en español; se adaptan si el usuario escribe en otro idioma.

## Skill vs agente

```text
Usuario pide algo
       │
       ▼
   Agente (rol + límites + permisos de la plataforma)
       │
       ▼
   Skill (procedimiento, estándares, plantillas)
       │
       ▼
   Artefactos en el repo del usuario (si aplica)
   p. ej. .mas/architecture/, .mas/sdd/specs/...
```

El catálogo conserva cinco agentes y once skills.
Developer carga su skill de flujo y usa `data-api`/`ui-design` bajo demanda;
`Git & Release Manager` orquesta `git-commit` y `release-management`.
`Documentation Orchestrator` ejecuta localmente las skills core separadas
`architecture` y `project-navigator`, además de `data-api`/`ui-design` para
documentación. Solo quality/security pueden continuar con un handoff a `code-review`;
no sustituye la autoridad de las skills ni crea una carpeta propia.

## Multiplataforma

```text
canonical/     lógica y contenido común
    +
adapters/      frontmatter, nombres, permisos y sustituciones por herramienta
    │
    ▼  tools/render.py
generated/     artefactos listos para instalar (no editar)
    │
    ▼  scripts/install/*
~/.copilot/  ·  ~/.config/opencode/  ·  ~/.kiro/  ·  ~/.claude/
```

Detalle técnico: [arquitectura-del-kit.md](arquitectura-del-kit.md).

## Project Navigator

Project Navigator forma parte del kit como **skill instalable**, atendida por
`documentation-orchestrator`; no tiene agente independiente. Materializa
contexto selectivo en `.mas/navigator/` mediante capas: contexto raíz y mapa de
módulos obligatorios; símbolos y grafo opt-in; código puntual como último nivel.

La fuente operativa es
[`canonical/skills/project-navigator/SKILL.md`](../canonical/skills/project-navigator/SKILL.md)
y sus referencias. El uso diario se documenta en [uso.md](uso.md), la validación
manual en [navigator-smoke.md](navigator-smoke.md) y la evolución pendiente en
[mejoras.md](mejoras.md).

## Documentation Orchestrator

El orquestador ofrece `inspect` para consultas core sin persistencia y una entrada
única para comprobar, inicializar y sincronizar
las carpetas documentales. Su core de bootstrap es `.mas/navigator/` más
`.mas/architecture/`; Data y Design son condicionales, mientras Quality y Security
son assurance recomendado y se sincronizan cuando existen o se solicitan.

Antes de operar ejecuta un preflight barato sin recomendar niveles ni modelos LLM.
`status` y `release-check` inspeccionan e informan; las escrituras conservan la
aprobación del plan global y los gates de especialistas. El alcance de cada modo
determina el trabajo y sus gates, no una selección de modelo.
El detalle operativo vive en
[`canonical/skills/documentation-orchestrator/SKILL.md`](../canonical/skills/documentation-orchestrator/SKILL.md).
