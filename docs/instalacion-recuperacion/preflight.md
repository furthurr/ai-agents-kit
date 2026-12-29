# Recuperación: preflight

Lee este documento solo si falla una comprobación previa a escribir en el
perfil. Usa los scripts y las instrucciones del mismo tag estable.

## Descarga y requisitos

- Confirma el tag del último release estable en
  [Releases de MAS](https://github.com/furthurr/ai-agents-kit/releases).
  Si falla la descarga del ZIP, usa un clon superficial del **mismo** tag.
  No sustituyas el release por main, un fork o un archivo de origen incierto.
  Si no puedes obtenerlo, informa el bloqueo sin tocar el perfil.
- Comprueba Python 3 y Bash o PowerShell según el sistema, acceso al destino,
  espacio para el paquete y el respaldo. Usa herramientas ya disponibles.
  Si falta un requisito, explica cuál y pide autorización para cualquier
  instalación externa o cambio de permisos necesario; no los modifiques
  silenciosamente.
- Identifica host, versión y destino efectivos según
  [docs/instalacion.md](../instalacion.md) y
  [docs/compatibilidad-hosts.md](../compatibilidad-hosts.md).
  No supongas rutas por defecto si el host usa una configuración distinta.

## Render, validación y dry-run

- Si el paquete contiene artefactos incompletos o desfasados, regenera con
  `python3 tools/render.py` (o `python tools/render.py` en Windows), ejecuta
  `tools/validate.py` siguiendo la guía y repite el preflight oficial una vez.
  No edites `generated/` a mano ni omitas el preflight.
- Ejecuta el dry-run del instalador correspondiente. Además, inspecciona antes
  de copiar cada ruta efectiva que el script escribiría, incluidos recursos
  anidados: el dry-run normal puede listar destinos sin comparar bytes ni
  detectar enlaces o personalizaciones. Si hay colisiones con bytes distintos,
  consulta la guía de actualización aunque el dry-run apruebe. Comprueba espacio
  y el respaldo de los archivos existentes; un perfil nuevo no necesita
  respaldo de contenido. Si aparece una ruta inesperada, symlink inseguro o
  conflicto de escritura, detente hasta aclararlo.
- Distingue los errores obligatorios del instalador (código de salida no
  exitoso o contrato incumplido) de diagnósticos opcionales. Los avisos no
  bloqueantes se registran según la guía de compatibilidad; no conviertas
  una prueba de mantenimiento o de migración no aplicable en requisito.
  Un host incompatible o un resultado funcional no verificado no se
  presenta como compatible. Para Kiro V2, informa la limitación descrita
  en la guía; no actives V3 globalmente sin autorización.

Si la inspección previa a copiar encuentra **archivos existentes con diferencias**, consulta
[docs/instalacion-recuperacion/actualizacion.md](actualizacion.md) antes de
copiar. Si no se resuelve la causa tras el reintento, detente e informa sin
escribir en el perfil.

Volver a [docs/instalacion-recuperacion/README.md](README.md).
