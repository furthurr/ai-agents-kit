# MAS (Multi-Agent System)

![MAS: más control, más enfoque, más alcance y menos ruido](assets/branding/mas-banner.avif)

Cinco **agentes especializados** y once **skills** con contexto de proyecto
compartido para [GitHub Copilot](https://github.com/features/copilot),
[OpenCode](https://opencode.ai), [Kiro](https://kiro.dev),
[Claude Code](https://code.claude.com/), [Pi](https://pi.dev),
[Google Antigravity](https://antigravity.google/) y [Codex](https://developers.openai.com/codex/skills/) (roles como skills; no subagentes independientes).

## Instalación y actualización con tu IA

Selecciona el agente de ejecución predeterminado del host (por ejemplo,
Build en OpenCode), no un agente MAS ni una skill de rol `$mas-*` en Codex.

Copia este prompt en el chat de la herramienta donde quieras instalar o actualizar MAS:

```text
Instala o actualiza MAS solo en el host actual.
Descarga el ZIP del último release estable de
https://github.com/furthurr/ai-agents-kit/releases; si falla, clona superficialmente
su tag; si ambos fallan, detente.
Sigue docs/instalacion.md: identifica host, versiones, destino; renderiza, valida,
revisa dry-run y colisiones antes de copiar.
Ante bloqueos o diferencias locales, consulta docs/instalacion-recuperacion/README.md;
aplica solo el caso pertinente. Reintenta ese paso una vez; si persiste, detente e informa.
Reemplaza artefactos gestionados por MAS por los oficiales, incluso personalizados;
conserva ajenos, verifica respaldo y no fuerces. Pide aprobación ante origen incierto,
retirada de agentes o acciones riesgosas. No amplíes permisos del host ni migres documentación.
Verifica artefactos, informa versión, destino, respaldo, pendientes; reinicia el host
o indica cómo recargarlo.
```

## Migración opcional de documentación MAS 4.x

Si el proyecto es nuevo o ya usa solo `.mas/`, omite este paso.

Selecciona el agente de ejecución predeterminado del host (por ejemplo,
Build en OpenCode), no el modo de consulta o planeación. No selecciones
ningún agente MAS: `developer`, `documentation-orchestrator`, `code-review`,
`sdd` ni `git-release-manager`. En Codex, tampoco invoques las skills de rol
`$mas-*` para este procedimiento.

Si quedan rutas de 4.x, usa la [guía de migración](docs/extra-tools/migracion-mas/README.md)
o copia este prompt:

```text
Migra la documentación MAS 4.x de la raíz a .mas/.
Usa la guía y el script fijados a v5.1.0:
https://github.com/furthurr/ai-agents-kit/blob/v5.1.0/docs/extra-tools/migracion-mas/README.md
https://raw.githubusercontent.com/furthurr/ai-agents-kit/v5.1.0/docs/extra-tools/migracion-mas/migrar.py
Verifica el commit y SHA-256 publicado en
https://github.com/furthurr/ai-agents-kit/releases/tag/v5.1.0 antes de ejecutar.
Confirma ausencia de escritores concurrentes y verifica un respaldo completo
externo, incluidos cambios locales y no versionados.
Verifica la pertenencia de cada raíz con sus artefactos y el contexto del
proyecto. «Externo a la orquestación documental» no significa ajeno a MAS.
Las raíces MAS .sdd y .release se trasladan a .mas/sdd y .mas/release.
Conserva graphify-out y preserva cualquier raíz realmente ajena pasando
--exclude-domain NOMBRE a inspect y apply para continuar con las demás.
Ejecuta inspect con respaldo y apply con el ID del plan sin pedir otra
confirmación para un traslado seguro.
No fuerces colisiones ni riesgos reales. Tras verificar el traslado, carga
docs/extra-tools/migracion-mas/refactorizacion.md del mismo tag y aplica sus
instrucciones con el mapa del registro o, si no hay registro, con un mapa
manual verificado. Conserva el respaldo y guarda el cierre estándar según la
guía; si quedan pendientes, incluye el mismo prompt de reparación en el
informe y en la respuesta final del host, en un bloque de texto copiable,
precedido de la indicación de usar el agente de ejecución nativo, no un agente MAS.
Actualiza la documentación pertinente según el código actual, fuente de verdad.
No modifiques código, comentarios en código, tests, scripts, CI ni configuración
funcional; informa las referencias que exijan cambios fuera de documentación.
```

## Qué agente elegir

| Necesidad | Agente |
|-----------|--------|
| Entender arquitectura, localizar módulos o actualizar contexto documental | `documentation-orchestrator` |
| Revisar calidad de código o seguridad | `code-review` |
| Implementar una feature, bugfix o cambio de producto en UI, datos/APIs y negocio | `developer` |
| Usar metodología Spec-Driven Development con requisitos, diseño y gates | `sdd` (solo si se selecciona explícitamente) |
| Preparar commits, push o una release | `git-release-manager` |

## Guías

- [Instalación manual](docs/instalacion.md) · [Compatibilidad](docs/compatibilidad-hosts.md)
  · [Permisos por host](docs/permisos-hosts.md). En Antigravity se validaron los
  scripts; el [runtime 2.x](docs/antigravity-smoke.md) sigue pendiente.
- [Uso diario](docs/uso.md) · [Catálogo](docs/catalogo.md) · [SDD](docs/agentes/sdd.md).
- [Desarrollo](docs/desarrollo.md) · [Índice de documentación](docs/README.md)
  · [Historial de cambios](CHANGELOG.md).

**Autor:** [Pedro G. V.](https://furthurr.github.io/) · [@furthurr](https://github.com/furthurr)
· [pedrogvas@gmail.com](mailto:pedrogvas@gmail.com) · **Licencia:** [MIT](LICENSE).
