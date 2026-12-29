# Recuperación: actualización y conflictos

Lee esta guía antes de escribir cuando el destino ya contiene archivos de MAS.
Si el perfil es nuevo y el preflight aprueba, vuelve al flujo normal.

## Identifica la versión base

1. Clasifica **por archivo**, solo dentro de las rutas efectivas que el
   instalador sobrescribiría: los bytes idénticos al nuevo release no requieren
   buscar una base histórica.
2. Para los archivos distintos identifica una base MAS fiable mediante
   registros, manifiestos, respaldos o hashes oficiales. La versión del host
   y la de MAS son distintas; una instalación mixta no se clasifica en bloque.
   Si hace falta, descarga el tag base exacto en un directorio independiente.
3. Compara por ruta y hash contra esa base. Diferir del nuevo release no
   demuestra personalización. Si no puedes determinar el origen de un archivo
   distinto que realmente se sobrescribiría, consérvalo y solicita criterio.
   No investigues tags anteriores para justificar extras que se conservarán.

## Clasifica antes de instalar

| Estado | Acción |
|---|---|
| Archivo idéntico a su versión base o al destino nuevo | Actualización normal: respalda y permite que el instalador lo actualice. |
| Archivo modificado respecto de la base confirmada | Personalización: conserva una copia y solicita aprobación específica antes de sobrescribirlo. |
| Base desconocida, mixta o archivo sin origen comprobable | No adivines: conserva, presenta las diferencias y solicita un criterio. |
| Archivo ajeno al inventario del kit | Conserva; no borres ni sustituyas por coincidencia de nombre. |

Respalda los archivos que serán sustituidos fuera del árbol activo y comprueba
sus hashes. Revisa los destinos efectivos, incluyendo `agent/` y `agents/`
en OpenCode si existen. No modifiques configuración, permisos del host, credenciales
ni el contexto del proyecto. Si no hay una forma soportada de continuar sin
sobrescribir archivos personalizados o inciertos, detente antes de escribir.
No edites manualmente los artefactos generados para simular una instalación
selectiva; si una personalización debe conservarse, acuerda cómo integrarla
y verifica separadamente el resultado, sin afirmar igualdad al release.

## Reglas oficiales y permisos del host

La actualización solicitada autoriza copiar los artefactos oficiales, incluidas
sus reglas de agente, según el manifiesto del release validado. Una diferencia
entre las reglas oficiales de dos versiones no es por sí sola una
personalización ni motivo para bloquear la copia. Informa el cambio esperado;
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
y sus límites. Si el usuario tiene políticas propias más restrictivas,
consérvalas y solicita aprobación para resolver conflictos materiales.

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
