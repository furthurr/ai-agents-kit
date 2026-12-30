# AI Agents Kit

## Propósito
- Qué es: kit con 11 skills, 5 agentes y 7 plataformas MAS para Copilot, OpenCode, Kiro, Claude Code, Pi y Antigravity 2.x (instalación nativa comprobada; smoke de conducta pendiente) y Codex CLI (skills de rol; TOML experimental).
- Alcance: define contenido compartido en `canonical/`, diferencias en `adapters/`, artefactos en `generated/` y herramientas/scripts de render e instalación.
- Fuera de alcance: no es una aplicación runtime; `generated/` es salida del pipeline, no se edita a mano.

## Stack
- Lenguajes y formatos: Python 3, Bash, PowerShell, Markdown y JSON.
- Build: no se detectó manifiesto de build/gestor de paquetes; el flujo documentado usa `python3 tools/render.py` y `python3 tools/validate.py`.
- Entrypoints: `tools/render.py`, `tools/validate.py`, `scripts/install/`.

## Mapa rápido
- `canonical/` → fuente de verdad de skills, agentes y manifiesto.
- `adapters/` → configuración por plataforma; inventario en `canonical/manifest.json`.
- `tools/` → render, validación, métricas, comprobaciones de permisos/enlaces, fixtures activos e importación; ver `module-map.json`.
- `generated/` → salidas renderizadas por plataforma.
- `scripts/` → instalación y backup/importación.
- `docs/` → guías de uso, desarrollo y arquitectura del pipeline; experimentos históricos retirados desde 5.0.2. `assets/branding/` es material de consulta, no entrada del render.

## Convenciones
- Flujo principal: `canonical/` + `adapters/` → `tools/render.py` → `generated/` → `scripts/install/`.
- Consultar `docs/arquitectura-del-kit.md` antes de navegar el pipeline; detalle y dependencias en `module-map.json`.
- SDD: alcance completo validado antes de artefactos/código; `direct` sin spec, `tiny` con `spec.md` único y Gates 3/4, `lite` con Quick Plan sin Gates 1–4 y `standard` legacy solo por solicitud explícita con Gates 1–4. Continuidad en `canonical/skills/sdd-spec/references/spec-continuity.md`.

## Docs y contexto externo
- `README.md`, `docs/README.md` y `docs/arquitectura-del-kit.md` — presentes.
- `.mas/architecture/` — presente; índice en `README.md` (C4, flujos, despliegue,
  ADRs y deuda); overview en `01-overview.md`.
- `.mas/quality/` — [índice de calidad](../quality/README.md), con auditoría
  histórica y contraste de 5.0.2.
- `.mas/security/` — [índice de seguridad](../security/README.md), con evidencia
  histórica F07 y contraste 5.0.2; no certifica el kit completo.
- `.mas/data/` y `.mas/design/` — no presentes; `.mas/sdd/steering/` no presente (`.mas/sdd/`
  contiene `specs/`).
- `AGENTS.md` — presente; `CLAUDE.md`, `.cursorrules`, `.cursor/rules/` — no detectados.

## Riesgos y restricciones
- No indexar secretos ni archivos de credenciales; patrones excluidos en `config.yaml`.
- Esta actualización focalizada contrasta Capa 0 con fuentes directas del
  worktree; se omite `source_commit` hasta que los cambios documentales estén
  incluidos en un commit verificable.
- `.agent-lab/` es experimental y local; no pertenece al render ni a la distribución.

## Meta
- Actualizado: 2026-12-29 (contraste contra base estable 5.0.2 `3a862c6` y cambios documentales locales 5.0.3).
- Navigator root: `.`
- Generado por: inspección Documentation Orchestrator 5.0.2 y sincronización focalizada supervisada de capas 0–1; no se atribuyen cambios locales al commit base.
