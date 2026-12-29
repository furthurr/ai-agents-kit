# MAS (Multi-Agent System)

![MAS: más control, más enfoque, más alcance y menos ruido](assets/branding/mas-banner.avif)

Cinco **agentes especializados** y once **skills** con contexto de proyecto
compartido para [GitHub Copilot](https://github.com/features/copilot),
[OpenCode](https://opencode.ai), [Kiro](https://kiro.dev),
[Claude Code](https://code.claude.com/), [Pi](https://pi.dev) y
[Google Antigravity](https://antigravity.google/).

## Instalación con tu IA

Copia este prompt en el chat de la herramienta donde quieras instalar MAS:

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

Si el proyecto es nuevo o ya usa solo `.mas/`, omite este paso. Si quedan
rutas de 4.x, usa la [guía de migración](docs/extra-tools/migracion-mas/README.md)
o copia este prompt:

```text
Ayúdame a migrar la documentación MAS 4.x en la raíz de mi proyecto.
Lee la guía y revisa el script fijados a v5.0.1:
https://github.com/furthurr/ai-agents-kit/blob/v5.0.1/docs/extra-tools/migracion-mas/README.md
https://raw.githubusercontent.com/furthurr/ai-agents-kit/v5.0.1/docs/extra-tools/migracion-mas/migrar.py
Identifica el commit del tag y comprueba el SHA-256 del script contra el publicado en:
https://github.com/furthurr/ai-agents-kit/releases/tag/v5.0.1
Si falta el commit, el hash publicado o la coincidencia exacta, no ejecutes la descarga.
Confirma que ningún otro proceso esté escribiendo en el proyecto. Ejecuta inspect,
identifica bloqueos y revisa las rutas Markdown que requieren --include. Prepara
un respaldo externo completo, incluidas las ediciones locales y los archivos no
versionados. Repite inspect con el respaldo y los mismos --include.
Muéstrame el diagnóstico, el respaldo verificado y el ID del plan. Espera mi
autorización expresa antes de apply con ese ID y esas mismas opciones. Verifica
los destinos, enlaces y el registro final; conserva el respaldo. Si el script no
se puede ejecutar o falla, usa el procedimiento manual de la guía y pide
aprobación antes de tocar archivos. No improvises otro migrador ni fusiones árboles.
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
