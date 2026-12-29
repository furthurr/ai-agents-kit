# Recuperación de instalación y actualización MAS

Usa este índice solo cuando el flujo de instalación se bloquee, encuentre
diferencias locales o no pueda verificar el resultado. Trabaja con la
documentación del mismo tag estable que vas a instalar. No vuelvas a cargar
toda la documentación: selecciona únicamente el caso pertinente. Si el ZIP y el
clon superficial fallan, no puedes consultar la guía del tag: detente e informa
sin tocar el perfil.

| Síntoma | Consultar |
|---|---|
| Descarga, requisitos, destino, compatibilidad, render, validación o dry-run | [docs/instalacion-recuperacion/preflight.md](preflight.md) |
| Archivos existentes, versión anterior, personalizaciones, agentes retirados o destinos duplicados | [docs/instalacion-recuperacion/actualizacion.md](actualizacion.md) |
| Copia parcial, error al verificar artefactos, respaldo o recarga del host | [docs/instalacion-recuperacion/restauracion.md](restauracion.md) |

## Regla común

1. Identifica el paso fallido y el mensaje real; comprueba si el instalador
   oficial exige ese chequeo o si es un diagnóstico opcional.
2. Resuelve solo obstáculos reversibles dentro del host actual. No uses
   `--force`/`-Force`, no amplíes permisos del host ni migres documentación.
   La instalación del release incluye únicamente sus reglas oficiales; revisa
   diferencias de versión según la guía de actualización.
3. Reintenta el paso fallido una vez después de corregir su causa. Si hubo
   escrituras, sigue primero la guía de restauración y verifica que el respaldo
   original esté separado de cualquier respaldo de reintento. Si persiste o no
   puedes garantizar el estado anterior, detente e informa.
4. Reemplaza los artefactos gestionados por MAS por los oficiales, aunque
   difieran localmente. Pide aprobación específica solo si hay origen incierto,
   permisos adicionales del host, retirada de agentes o un conflicto inseguro.
   No repitas la petición sin un cambio real.

La instalación solo se declara completa cuando se verifican los artefactos.
La recarga del host y el retiro opt-in de agentes pueden quedar pendientes;
indícalo por separado. El resultado debe distinguir lo verificado de lo pendiente.

Volver a [docs/instalacion.md](../instalacion.md).
