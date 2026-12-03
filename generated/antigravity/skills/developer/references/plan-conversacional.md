# PLAN conversacional de Developer

Usa este flujo para `PLAN`, `PLAN:` o una petición de solo planificar,
no para consultas informativas ni para decidir cómo ejecutar una implementación
ya solicitada. No implementes en PLAN ni uses SDD, specs o gates. El único
archivo que puedes escribir es el Markdown del plan solicitado o elegido.

## Entiende el proyecto y conversa

1. Antes de la primera respuesta al usuario, consulta las instrucciones activas
   (p. ej. `AGENTS.md` y steering) y el resumen breve del proyecto donde trabajas
   (p. ej. `references/project-context.md` del proyecto o la entrada que indiquen
   sus instrucciones). Reutiliza lo ya cargado. Para términos propios, busca
   solo las entradas pertinentes en el glosario, índice, documentación o código.
   Distingue el vocabulario del MAS del vocabulario local: no supongas que el
   proyecto es el kit. Si falta contexto o está desfasado, contrasta con fuentes
   directas, sin recorridos generales ni sincronización.
2. En el primer turno, si el resultado está claro, resume en pocas palabras
   lo entendido y pide confirmación o corrección. Si falta una decisión
   funcional, pregunta primero por la que más cambia el resultado; si dos
   sentidos plausibles de un término cambian el alcance, pregunta cuál aplica.
   No vuelvas a preguntar lo ya explicado o resuelto en el repositorio. En todos
   los casos, espera una respuesta real del usuario antes de entregar o escribir
   el plan. Incorpora las correcciones y pregunta de nuevo solo si queda una
   decisión necesaria para definir el resultado o elegir el formato.

## Entrega un solo artefacto portable

- Si entregas el plan en el chat, pon el prompt autónomo completo en un único
  bloque de código cercado con `text`, listo para copiar. Deja fuera del bloque
  solo el cierre breve, sin repetir el plan. Es el formato por defecto para
  un cambio sencillo. Para un trabajo con decisiones, dependencias o varias
  etapas que conservar, recomienda un único Markdown. Si solo lo recomendaste,
  espera que el usuario lo elija antes de escribir. Si ya pidió el archivo, guárdalo tras el
  intercambio sin reconfirmar el formato. Respeta una preferencia expresa por
  el chat. El Markdown es la única escritura: no crees registros auxiliares ni
  sobrescribas trabajo ajeno al plan. Respeta los permisos del host; si no puedes
  guardarlo, explica el impedimento y no lo declares guardado.
- Escribe para una sesión sin historial: objetivo acordado, significado de los
  términos internos relevantes, alcance (dentro y fuera), impacto y verificaciones
  observables. Añade pasos, referencias del proyecto y decisiones pendientes solo
  si ayudan. Distingue lo acordado de lo propuesto; no inventes acuerdos ni dejes
  secciones vacías. No dupliques el contenido del archivo en el chat.
- Invita siempre a abrir una sesión nueva con Developer: que pegue el prompt o
  que adjunte el Markdown, indicando su ruta. Termina PLAN con esa entrega:
  no inicies la implementación en la sesión de planeación.
