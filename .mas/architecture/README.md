# Arquitectura — AI Agents Kit

Documentación canónica de la arquitectura del repositorio. Léela antes de
cambiar sus fuentes, adaptadores, renderer o distribución.

## Estado de sincronización

- Tecnología detectada: Markdown, JSON, Python 3, Bash y PowerShell.
- Modo: `full`.
- Último commit documentado: `10373b3e9510cc71049eb37c5393b4e18415e40d` (fuentes verificadas; los cambios locales de esta sesión son documentales).
- Última actualización de la sincronización histórica: 2026-10-13.
- Marca histórica: revisión focalizada de inventario y modos operativos; no representa una sincronización completa de diagramas.
- Referencia estable verificada: MAS 5.0.2 (`3a862c6e960980bd3dbb094ff313d7f92f38b367`).
- Contraste focalizado: 2026-12-29, cambios documentales del candidato 5.0.3; no se declara un commit del candidato ni una sincronización completa.

## Contexto para IA

- **Qué es el sistema:** repositorio fuente y pipeline para producir e instalar
  skills y agentes del MAS en GitHub Copilot, OpenCode, Kiro, Claude Code, Pi y
  Antigravity 2.x (instalación nativa comprobada; smoke de conducta pendiente) y Codex CLI (skills de rol; TOML experimental).
  No es una aplicación de usuario ni un servicio runtime propio.
- **Estilo arquitectónico:** contenido canónico compartido + adaptadores
  declarativos por plataforma + render determinista a artefactos consumibles.
- **Módulos y límites:** `canonical/` conserva inventario y contenido común;
  `adapters/` expresa diferencias de host; `tools/` renderiza, valida y apoya
  mantenimiento/importación; `generated/` es salida regenerable; `scripts/`
  instala o importa artefactos; `docs/` describe el uso y el pipeline. `.mas/navigator/`
  y `.mas/architecture/` aportan contexto documental para IA/equipo, no artefactos
  del runtime del kit.
- **Regla de dependencia:** `canonical/manifest.json` gobierna el catálogo.
  Renderer/validador consumen `canonical/` y `adapters/`; los instaladores
  consumen `generated/` y verifican el inventario con las herramientas Python.
  No editar `generated/` manualmente ni invertir dependencias hacia el contenido
  canónico desde un host.
- **Decisión clave:** separación de fuentes comunes y adaptación de plataforma;
  registrada en [ADR 0001](decisions/0001-fuente-canonica-y-adaptadores.md).
- **Fuentes de contexto:** `../../README.md:5-15`,
  `../../docs/arquitectura-del-kit.md:7-43` y
  `../../canonical/manifest.json:1-31`.

Las carpetas raíz `copilot/` y `opencode/` son snapshots legados cuando están
presentes; no forman parte del pipeline canónico (`../../docs/desarrollo.md:15-17`).

## Índice

1. [Objetivos, alcance y restricciones](01-overview.md)
2. [Contexto del sistema — C4 nivel 1](02-context.md)
3. [Contenedores — C4 nivel 2](03-containers.md)
4. [Componentes clave — C4 nivel 3](04-components.md)
5. [Flujos y secuencias](05-runtime.md)
6. [Distribución e instalación](06-deployment.md)
7. [Conceptos transversales](07-crosscutting.md)
8. [Atributos de calidad y riesgos](08-quality-risks.md)
9. [Glosario](glossary.md)
10. [Decisiones](decisions/0001-fuente-canonica-y-adaptadores.md)
11. [Deuda técnica de arquitectura](arch-tech-debt.md)

## Alcance de la revisión histórica de octubre

La revisión del 2026-10-12 confirma once skills, cinco agentes y seis distribuciones;
SDD ofrece `direct`, SDD-Tiny y SDD-Lite, mientras `standard` queda como legacy
opt-in. El contexto del orquestador asigna documentación UI/Data a sus skills y la
implementación de producto a Developer.
Fuentes: `../../canonical/manifest.json:1-31`, `../../docs/catalogo.md:6, 22-39`,
`../../docs/uso.md:22-35`,
`../../canonical/skills/sdd-spec/references/scope-depth.md:16-59`,
`../../canonical/skills/sdd-spec/references/spec-continuity.md:22-77` y
`../../.github/workflows/ci.yml:10-73`.
El working tree contiene cambios locales sin integrar; el baseline documentado es
`10373b3`. Los cambios fuera de los apartados citados no se presumen reflejados en
esta revisión. No se sincronizaron diagramas en esa revisión. La documentación no certifica una
auditoría de seguridad, la compatibilidad efectiva de cada host ni la ejecución
conversacional de los agentes.

## Contraste vigente

El manifiesto confirma cinco agentes, once skills y siete plataformas. La entrada
recomendada usa el ZIP publicado o clone superficial del tag; los prompts de
instalación y migración documental 4.x son separados. 5.0.2 retiró
`docs/experimentos/` del paquete y preservó fixtures activos en `tools/fixtures/`.
La CI general corre en Ubuntu y hay jobs nativos Antigravity en macOS/Windows.
El candidato conserva el pipeline y los artefactos de agentes intactos; revisar
[distribución](06-deployment.md) y [calidad](../quality/README.md) para límites.
