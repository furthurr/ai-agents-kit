# Configuración de releases

## Fuente y formato

- La versión canónica vive en `VERSION` como SemVer puro: `MAJOR.MINOR.PATCH`.
- No se usa build number porque MAS no es una aplicación móvil ni un paquete
  publicado por un gestor de dependencias.
- El CHANGELOG canónico vive en `CHANGELOG.md` y antepone cada nueva versión.

## Flujo

1. Revisar los cambios desde el último tag y ejecutar `python3 tools/render.py`.
2. Ejecutar `python3 tools/validate.py` y la suite completa del repositorio.
3. Actualizar `VERSION` y añadir la entrada correspondiente en `CHANGELOG.md`.
4. Tras aprobación explícita, crear el commit Conventional Commit y publicar
   la rama candidata. Esperar la CI de la rama.
5. Integrar a `main` solo si la CI de la rama está verde y el alcance autorizado
   incluye la integración; esperar la CI de `main` en el commit exacto.
6. Crear el tag anotado `vX.Y.Z` sobre ese commit y publicar el release estable
   con Git/GitHub CLI solo tras confirmación explícita y CI aprobada.
7. Verificar tag, commit, versión y disponibilidad del paquete; no marcar como
   publicada una versión candidata ni saltar pruebas por cancelaciones de runners.

## Bump SemVer

- `MAJOR`: breaking change o incompatibilidad de contrato.
- `MINOR`: nueva capacidad compatible (`feat`).
- `PATCH`: corrección, documentación, refactor o mantenimiento compatible.

La observación de la primera release `0.1.0` se conserva como antecedente
histórico. La base estable verificada actual es 5.0.2 (`3a862c6`); un candidato
posterior no sustituye esa base hasta publicarse y verificarse.
