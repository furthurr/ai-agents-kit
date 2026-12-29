# Migración voluntaria de documentación MAS 4.x a 5.x

Usa este procedimiento si tu proyecto conserva documentación MAS en las rutas de
4.x. Si el proyecto es nuevo o ya usa solo `.mas/`, no necesitas migrar. La utilidad
es independiente de agentes, instaladores y hosts LLM.

MAS 5 agrupa los ocho dominios de documentación bajo `.mas/`. El README y
`AGENTS.md` de la raíz conservan su ubicación. Para otras guías Markdown, indica
su ruta al orquestador y revisa los [permisos del host](../../permisos-hosts.md).

## Obtener y verificar el script

Runtime mínimo: **Python 3.10**, sin paquetes adicionales. Usa `python` o el nombre
que tenga ese intérprete en tu equipo. El script trabaja en la raíz del proyecto
actual y no necesita red ni privilegios elevados.

1. Abre la [release v5.0.1](https://github.com/furthurr/ai-agents-kit/releases/tag/v5.0.1)
   e identifica el commit al que apunta su tag. Descarga el
   [script fijado a v5.0.1](https://raw.githubusercontent.com/furthurr/ai-agents-kit/v5.0.1/docs/extra-tools/migracion-mas/migrar.py)
   y revisa su contenido. El tag fija la guía y el script de este procedimiento.
2. Calcula el SHA-256 sin ejecutar el script y compáralo con el publicado en la release:

   ```text
   python -c "import hashlib, pathlib; print(hashlib.sha256(pathlib.Path('migrar.py').read_bytes()).hexdigest())"
   ```

   Si falta el tag, el commit, el hash publicado o la coincidencia exacta, no
   ejecutes la descarga. Tampoco uses copias descargadas desde ramas mutables.

## Inspeccionar y aplicar

Cierra editores, sincronizadores y otros procesos que puedan escribir en el
proyecto mientras lo migras. Desde su raíz, ejecuta:

```text
python "<RUTA_AL_SCRIPT>/migrar.py" inspect
```

La inspección lista las raíces antiguas, destinos, enlaces afectados y bloqueos
sin escribir. El script exige señales de pertenencia a MAS: por ejemplo, los
índices de Navigator, un README con la estructura del especialista, el tablero
de Quality/Security, una spec SDD reconocible o las convenciones de Release.
Un nombre de carpeta o un README genérico no bastan.

Para incluir enlaces entrantes de guías ordinarias, añade `--include RUTA.md`
por cada archivo Markdown que hayas revisado y autorizado expresamente. El
README y `AGENTS.md` raíz también requieren esa opción si hay que ajustar sus
enlaces. Por ejemplo, si el diagnóstico señala `README.md` y `docs/guia.md`:

```text
python "<RUTA_AL_SCRIPT>/migrar.py" inspect --include README.md --include docs/guia.md
```

Copia las raíces indicadas **completas** y los Markdown que cambiarían fuera de
ellas a una carpeta separada del proyecto, conservando las rutas relativas.
Incluye archivos ocultos del dominio, cambios locales y archivos no versionados.
Un commit o un diff por sí solos no son un respaldo. Vuelve a inspeccionar con
los mismos `--include` y el respaldo ya creado:

```text
python "<RUTA_AL_SCRIPT>/migrar.py" inspect --backup "<RUTA_AL_RESPALDO>" --include README.md --include docs/guia.md
```

El script compara inventarios y SHA-256 de los archivos afectados. Si el resultado
es aplicable, muestra un identificador del plan. Revisa el diagnóstico; si usas
un asistente, pídele que espere tu **autorización expresa** antes de aplicar.
Si decides aplicar, usa las mismas opciones con el identificador recién revisado:

```text
python "<RUTA_AL_SCRIPT>/migrar.py" apply --backup "<RUTA_AL_RESPALDO>" --include README.md --include docs/guia.md --confirm "<ID_DEL_PLAN>"
```

`apply` revalida el plan y el respaldo antes de escribir. Mueve directorios sin
reemplazar destinos y solo cambia destinos de enlaces inequívocos en Markdown
autorizado. Verifica los destinos y los bytes esperados antes de cerrar. Consulta
`.mas/migracion-4x.jsonl` para ver los movimientos y ediciones completados; guarda
el respaldo hasta comprobar el resultado.

### Límites del diagnóstico

- Se comprueban enlaces relativos entrantes y salientes de Markdown UTF-8. Se
  ajustan enlaces, imágenes y definiciones de referencia simples, conservando
  consultas y fragmentos. Se verifican rutas locales; los identificadores de
  ancla dependen del renderizador y se conservan tal como estaban.
- No se reescriben texto plano, ejemplos de código, JSON/YAML ni archivos de
  configuración, ni se traducen URLs web. Una sintaxis ambigua relevante
  (HTML, destinos complejos, rutas absolutas al mover un documento, etc.) se
  deriva a revisión manual, con el archivo y línea. Revisa manualmente otras
  referencias a las rutas antiguas, como scripts e índices con rutas en texto.
- Las raíces ambiguas, los árboles con código o archivos no reconocidos, los
  enlaces simbólicos/junctions, alias de ruta y puntos de montaje incompatibles
  pueden bloquear la utilidad. No se ignoran destinos en conflicto ni se mezclan
  árboles. No uses `apply` mientras otro proceso pueda cambiar los archivos.

## Procedimiento manual y recuperación

Si no dispones del runtime, el sistema no admite un traslado sin reemplazo o
hay un bloqueo, usa estos pasos directamente. Si interviene un asistente, debe
mostrar diagnóstico y corrección propuesta, y esperar aprobación antes de
modificar archivos. No hace falta crear otro migrador.

1. En la raíz, identifica solo los dominios que puedas atribuir a MAS por sus
   artefactos. La correspondencia es `.navigator` → `.mas/navigator`,
   `.architecture` → `.mas/architecture`, `.data` → `.mas/data`, `.design` →
   `.mas/design`, `.quality` → `.mas/quality`, `.security` → `.mas/security`,
   `.sdd` → `.mas/sdd` y `.release` → `.mas/release`.
2. Comprueba cada origen y destino: sin alias de mayúsculas, enlaces/junctions,
   otros volúmenes ni colisiones. Prepara una copia recuperable con rutas
   relativas y verifica archivos, incluidos los no versionados y cambios locales.
   Localiza los Markdown que enlazan a las raíces y revisa las rutas relativas
   salientes de cada documento que se movería. Anota los ajustes exactos y su alcance.
3. Si coexisten `.mas/` y raíces antiguas, o el registro no termina con estado
   `completa`, para. Contrasta el registro, el árbol real y el respaldo: un
   movimiento puede haber ocurrido justo antes de que se registrara. Distingue
   qué se movió o editó, qué falta y qué cambió después. Propón restaurar solo lo
   aprobado desde el respaldo, o completar manualmente los movimientos que no
   tengan conflicto. No sobrescribas ni fusiones árboles de forma automática.
4. Tras aprobar el plan, mueve exclusivamente los dominios reconocidos que no
   tengan destino y ajusta solo los enlaces Markdown revisados. Anota cada
   movimiento. Comprueba al final que los destinos existen, su contenido coincide
   con el respaldo salvo los ajustes aprobados y los enlaces siguen apuntando al
   mismo contenido. Conserva el respaldo hasta completar esa comprobación.
