# Recuperación: actualización y conflictos

Lee esta guía antes de escribir cuando el destino ya contiene archivos de MAS.
Si el perfil es nuevo y el preflight aprueba, vuelve al flujo normal.

## Identifica los artefactos gestionados

La actualización de MAS reemplaza los componentes gestionados por la distribución
con los oficiales del nuevo release, incluso cuando fueron modificados localmente.
No es necesario autorizar de nuevo cada diferencia de contenido. La decisión
corresponde a la actualización de OpenCode de 5.0.4: cinco agentes personalizados
bloquearon un reemplazo que era precisamente el objetivo de la actualización.

1. Identifica los destinos efectivos del instalador y el inventario del release.
2. Exige evidencia positiva de que **el archivo concreto** que se sustituirá
   es gestionado por MAS: identidad y contenido de MAS, registro o manifiesto
   de instalación vinculado a esa ruta y su contenido, o respaldo/hash oficial.
   Inventario, nombre coincidente o versión instalada por sí solos no prueban
   propiedad. Los hashes históricos ayudan si hay dudas; no son requisito
   cuando la pertenencia del archivo concreto está confirmada.
3. Una instalación mixta se clasifica por archivo. No investigues tags anteriores
   para justificar extras que permanecerán intactos.

## Clasifica antes de instalar

| Estado | Acción |
|---|---|
| Artefacto MAS confirmado, idéntico o diferente, incluidas personalizaciones locales | Respalda y sustituye por los bytes oficiales del nuevo release. No bloquees por diferencias de contenido. |
| Archivo de origen incierto en un destino que se sobrescribiría | Conserva; solicita criterio explícito para resolver la colisión. |
| Archivo confirmado ajeno a MAS, incluso en ruta inventariada | Conserva; no borres ni sustituyas por coincidencia de nombre. |

Respalda los archivos que serán sustituidos fuera del árbol activo y comprueba
sus hashes. Revisa los destinos efectivos, incluyendo `agent/` y `agents/`
en OpenCode si existen; identifica IDs vigentes duplicados en ambos directorios.
No declares descubrimiento efectivo del agente hasta comprobar cuál carga el host;
conserva duplicados y trata cualquier retirada como opt-in separado.
No modifiques configuración, permisos globales del host,
credenciales ni contexto del proyecto. Si no hay una forma soportada de continuar
sin sobrescribir archivos ajenos o de origen incierto, detente antes de escribir.
No edites manualmente artefactos generados para simular instalación selectiva.
Si el usuario pide conservar una personalización, acuerda la integración por
separado y verifica su resultado sin afirmar igualdad al release.

## Reglas oficiales y permisos del host

La actualización solicitada autoriza reemplazar artefactos MAS confirmados,
incluidas sus reglas de agente oficiales, según el manifiesto del release
validado. Una regla local distinta en un artefacto MAS confirmado no bloquea
el reemplazo oficial; informa el cambio esperado;
no agregues permisos fuera de esos artefactos, no cambies reglas globales,
no elimines aprobaciones ni actives modo autónomo. Si una diferencia no
pertenece a los artefactos oficiales verificados o exige permisos adicionales
del host, conserva el estado y solicita autorización antes de modificarlo.

Ejemplo 4.1.0 → 5.x en OpenCode: la protección específica de Developer cambia
de `.sdd/**` a `.mas/sdd/**`; la ruta antigua queda sujeta a la regla
general de aprobación, no a permiso automático. El orquestador documental
traslada sus seis raíces autorizadas a `.mas/`; la edición general sigue
denegada. No alteres esos artefactos para retener rutas de una versión anterior
ni interpretes la nueva regla como permiso para editar documentación heredada.
Si queda documentación 4.x, informa que la protección específica de rutas
antiguas cambió y recomienda la migración documental opcional por separado
antes de usar los agentes sobre ese proyecto; no la ejecutes aquí.

Consulta [docs/permisos-hosts.md](../permisos-hosts.md) y
[docs/compatibilidad-hosts.md](../compatibilidad-hosts.md) para el contrato oficial
y sus límites. Las políticas globales del usuario o del host, ajenas a los artefactos MAS,
se conservan. Solicita aprobación para resolver conflictos materiales en ellas.

## Agentes retirados

- Usa el inventario del nuevo release y
  [docs/migracion-agentes.md](../migracion-agentes.md). Solo si hay candidatos
  retirados, revisa la retirada opt-in y su dry-run. No ejecutes pruebas
  adicionales de retirada si no hay candidatos.
- Si el instalador oficial permite actualizar los artefactos vigentes sin
  retirar candidatos, completa esa parte con respaldo y deja la retirada
  pendiente. No declares que retiraste agentes que permanecen activos.
- OpenCode: la versión anterior o un aviso de extras no activa la limpieza
  de Developer. Solo cuando existan `agents/developer.md` o
  `skills/developer/references/plan.md` en el perfil efectivo, informa del
  posible conflicto y deja esa limpieza específica opt-in pendiente de revisión
  y aprobación posterior a la instalación. No ejecutes su diagnóstico como
  preflight obligatorio ni retires el ID `developer` vigente.
- Pide aprobación por las rutas y hashes que exige la guía antes de retirar
  archivos; los extras no declarados no deben borrarse. No confundas retirada
  de agentes con migración opcional de documentación `.mas/`.

Con la clasificación resuelta y el dry-run aprobado, continúa con el script
oficial sin forzar. Si el preflight obligatorio falla, aplica
[docs/instalacion-recuperacion/preflight.md](preflight.md) según el caso;
si el fallo ocurrió después de escribir, consulta
[docs/instalacion-recuperacion/restauracion.md](restauracion.md).

Volver a [docs/instalacion-recuperacion/README.md](README.md).
