# Recuperación: copia incompleta y verificación

Lee esta guía si la instalación ya empezó a escribir, si la verificación
final falla o si el host no reconoce los artefactos. No declares éxito
solo porque el proceso terminó.

## Comprueba el estado antes de reintentar

1. Conserva el log y el código de salida; registra rutas de destino,
   respaldo e inventario esperado del tag. No copies ni elimines más
   archivos mientras desconozcas el estado.
2. Comprueba presencia y hashes esperados con `--check-installed` del host
   según [docs/instalacion.md](../instalacion.md); ese chequeo no reconstruye
   el estado previo ni verifica respaldos. Contrasta el inventario previo
   aparte para distinguir ausentes, modificados, añadidos, extras y symlinks.
   Verifica que ningún otro proceso escribe en el destino.
3. Si la causa es reversible y está resuelta, conserva **aparte e íntegro**
   el respaldo original verificado antes de cualquier reintento. No reutilices
   su ruta ni un nombre por timestamp que pueda colisionar. En un perfil nuevo,
   el inventario previo debe demostrar que no había archivos que sustituir.
   Si no hay conflictos y el estado permite reintentar mediante el instalador
   oficial, sigue la única regla de reintento del índice. Si no hay evidencia
   del estado previo, detente e informa.

## Restauración

Los instaladores no proporcionan rollback transaccional automático.
Para recuperar el estado previo, usa el respaldo verificado y el procedimiento
de restauración de [docs/instalacion.md](../instalacion.md), ajustado a las
rutas afectadas, al origen real del respaldo y al destino efectivo registrado.
Por ejemplo, Pi usa `prompts/` y OpenCode puede usar `XDG_CONFIG_HOME`.
La copia de restauración fusiona; por sí sola no elimina archivos añadidos
ni demuestra igualdad con el perfil de origen. Identifica añadidos con el
inventario previo y trata su retirada como una decisión independiente.

Antes de restaurar, identifica qué rutas se van a sobrescribir y comprueba
si hay ediciones posteriores. Pide aprobación específica si la recuperación
implica sobrescribirlas, retirar archivos o realizar otra acción riesgosa.
No ejecutes un borrado general, no retires extras ni inventes una
desinstalación automática. Si no puedes garantizar la recuperación, conserva
respaldos y explica con precisión el estado parcial y el siguiente paso.

## Recarga y resultado

- Si los hashes coinciden, recarga el host cuando sea seguro y comprueba
  el descubrimiento de agentes/skills según la
  [compatibilidad del host](../compatibilidad-hosts.md).
- Si la recarga no es posible o hay una limitación conocida del runtime,
  informa que la instalación de archivos pasó pero el descubrimiento quedó
  pendiente; explica cómo recargar. No reinicies servicios ajenos al alcance.
- Entrega un resumen: release exacto, host y versión, destinos, respaldo,
  artefactos verificados, acciones recuperadas y pendientes.
  Si hubo restauración, indica específicamente qué estado recuperaste y
  qué no pudiste verificar. No declares la instalación completa si algún
  artefacto esperado falla su comprobación.

Volver a [docs/instalacion-recuperacion/README.md](README.md).
