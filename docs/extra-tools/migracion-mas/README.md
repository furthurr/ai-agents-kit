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

1. Abre la [release v5.1.0](https://github.com/furthurr/ai-agents-kit/releases/tag/v5.1.0)
   e identifica el commit al que apunta su tag. Descarga el
   [script fijado a v5.1.0](https://raw.githubusercontent.com/furthurr/ai-agents-kit/v5.1.0/docs/extra-tools/migracion-mas/migrar.py)
   y revisa su contenido. El tag fija la guía y el script de este procedimiento.
2. Calcula el SHA-256 sin ejecutar el script y compáralo con el publicado en la release:

   ```text
   python -c "import hashlib, pathlib; print(hashlib.sha256(pathlib.Path('migrar.py').read_bytes()).hexdigest())"
   ```

   Si falta el tag, el commit, el hash publicado o la coincidencia exacta, no
   ejecutes la descarga. Tampoco uses copias descargadas desde ramas mutables.

## Fase 1: traslado verificado

Cierra otros procesos que escriban en el proyecto. Crea y verifica un respaldo
completo fuera de su raíz, conservando cambios locales y archivos no
versionados. Mantén la copia local y protegida.

Antes de ejecutar, verifica la pertenencia de cada raíz por sus artefactos
y el contexto del proyecto (por ejemplo, su historial o quién la generó).
«Externo a la orquestación documental» describe el alcance del orquestador:
`.sdd` y `.release` de MAS son responsabilidad de `sdd` y `git-release-manager`
y se trasladan a `.mas/sdd` y `.mas/release`, respectivamente. `graphify-out/`
es ajeno a MAS y se conserva en su sitio.

Desde la raíz del proyecto, ejecuta:

```text
python "<RUTA_AL_SCRIPT>/migrar.py" inspect --backup "<RUTA_AL_RESPALDO>"
python "<RUTA_AL_SCRIPT>/migrar.py" apply --backup "<RUTA_AL_RESPALDO>" --confirm "<ID_DEL_PLAN>"
```

El script reconoce las raíces MAS por sus artefactos y las variantes usuales
de índices antiguos, compara inventarios y huellas con el respaldo, emite un
ID de plan y mueve los árboles sin reemplazar destinos. La detección no
sustituye la verificación de pertenencia al proyecto.
El ID revalida el plan, no es una confirmación adicional si el usuario ya pidió
migrar. Conserva archivos regulares, marcadores .gitkeep, recursos y directorios
vacíos, sin interpretar ni reescribir su contenido.

Para `.sdd`, el script reconoce en `specs/<ruta-spec>/` requisitos
(`requirements.md` o `bugfix.md`), diseño y tareas de una misma spec
(`verification.md` puede aparecer al cierre), o un `spec.md` con la declaración
`Modo SDD: tiny`. Estas señales estructurales complementan la comprobación de
procedencia: una mención de MAS, por sí sola, no la acredita. No hace falta
activar `.sdd` con un flag. Si confirmas que una raíz es ajena, usa
`--exclude-domain NOMBRE` en ambos comandos y traslada el resto. Una referencia
antigua que el agente pueda corregir no justifica excluir la raíz.

El script se detiene ante colisiones, pérdida de integridad, enlaces
simbólicos/duros, montajes ajenos, material sensible, configuración de host
dentro de una raíz o propiedad no reconocida. Si se puede preservar la raíz
problemática sin afectar las demás, vuelve a inspeccionar excluyéndola.
No fusiones ni sobrescribas árboles.

## Fase 2: refactorización

Una vez verificado el traslado, carga la
[guía de refactorización](refactorizacion.md) de este mismo tag.
El registro `.mas/migracion-4x.jsonl` contiene el estado `traslado_completo`,
el respaldo local y el mapa origen/destino. Si no hay registro tras un traslado
manual, usa el mapa manual verificado junto con el respaldo. El asistente
analiza las referencias en contexto, corrige las documentales verificables y
actualiza solo documentación pertinente conforme al código actual, fuente de
verdad. El código, sus comentarios, tests, scripts, CI y configuración funcional
son de solo lectura; reporta las referencias que requieran cambios allí. Guarda el cierre en `.mas/informe-migracion-4x.md` y actualiza
el registro existente según la guía. No repitas el traslado porque una
referencia sea difícil de corregir.

## Recuperación

Si el traslado falla, conserva el respaldo y revisa el árbol real y el
registro. Un movimiento puede haber ocurrido justo antes de registrarse;
no reanudes ni fusiones automáticamente. Si .mas ya existe sin un registro
válido o convive con raíces antiguas no excluidas, primero resuelve la
colisión. Si no se pudo crear ningún destino, comprueba el estado
antes de retirar únicamente un directorio nuevo vacío y reintentar.

Si Python o el sistema de archivos no permiten el traslado seguro,
un procedimiento manual puede mover las mismas raíces verificadas, sin
reemplazar destinos y anotando cada operación en un mapa origen/destino con
las exclusiones. Conserva el respaldo, verifica el mapa y los bytes, y
sigue la guía de refactorización. Solicita una
decisión solo ante un riesgo material que no puedas resolver sin alterar
datos o alcance.
