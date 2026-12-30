# Refactorización posterior al traslado MAS 4.x

Carga esta guía únicamente después de verificar el traslado: usa el registro
`.mas/migracion-4x.jsonl` con estado `traslado_completo` o, si no hay registro,
un mapa manual verificado junto con el respaldo. Si el registro ya indica
`traslado_completo_con_pendientes` o `completa`, contrasta el cierre con el
reporte y retoma solo pendientes o discrepancias. No vuelvas a mover carpetas.

**Alcance documental:** el código existente es la fuente de verdad. Léelo en
solo lectura para contrastar documentación y actualizarla cuando corresponda
con evidencia verificable. No modifiques código de producto (ni comentarios en
él), tests, scripts, CI, configuración funcional ni lógica de negocio para
hacerlos coincidir con documentos antiguos. Conserva especificaciones SDD,
decisiones históricas y límites de cada rol; distingue planes de hechos
implementados. Reporta las referencias que requieran modificar archivos no
documentales, sin ejecutarlas. No inventes información ni regeneres todo.

1. Lee el mapa origen/destino (entradas `movido` del registro o mapa manual)
   y las exclusiones. Verifica los destinos y el respaldo completo. Para el
   mapa manual, confirma que los orígenes trasladados ya no existen y que el
   inventario y los bytes de cada traslado se verificaron contra el respaldo.
   Si la copia no corresponde al proyecto migrado, conserva todo y resuelve
   la discrepancia.
2. Busca referencias reales a las rutas anteriores en los documentos trasladados
   y en archivos externos pertinentes: README, AGENTS, índices, configuración,
   scripts, comentarios y código. Resuelve las rutas relativas desde su
   ubicación anterior y actual. No confundas nombres similares, URLs, ejemplos
   históricos ni carpetas de otros workflows. No recorras secretos, caches,
   enlaces fuera del proyecto ni repositorios ajenos.
3. Antes de editar cada archivo documental, comprueba su versión original en el
   respaldo. Actualiza las referencias inequívocas con el mapa y corrige la
   documentación desactualizada que puedas acreditar con el código actual.
   No modifiques archivos no documentales; registra sus referencias pendientes.
   Mantén el contenido ajeno a MAS y no amplíes permisos del host.
   En el `README.md` y `AGENTS.md` raíz, corrige las frases de las raíces
   trasladadas que las llamen «workflow externo» o den a entender que son
   ajenas. Para `.mas/sdd/`, indica: «SDD pertenece a MAS, es responsabilidad
   del agente `sdd` y el orquestador documental no lo sincroniza ni modifica».
   Para `.mas/release/`, indica: «Release pertenece a MAS, es responsabilidad
   del agente `git-release-manager` y el orquestador documental no lo sincroniza
   ni modifica». Conserva el resto del contenido y los límites de esos roles.
   Si un enlace, configuración o dependencia no puede corregirse con seguridad,
   consérvalo y anota la ubicación y el motivo; no deshagas el traslado.
4. Revisa el diff y comprueba que las referencias corregidas apuntan al mismo
   contenido ahora bajo .mas. Comprueba rutas antiguas restantes y distingue
   exclusiones intencionales de pendientes reales. Ejecuta solo verificaciones
   pertinentes; no inventes scripts complejos ni ejecutes cambios peligrosos.
5. Guarda el reporte de cierre en `.mas/informe-migracion-4x.md`, con estos
   encabezados: `## Traslado` (mapa y exclusiones), `## Respaldo`,
   `## Refactorización` (archivos y referencias corregidos),
   `## Verificaciones`, `## Pendientes` e `## Interacciones`.
   Mientras verificas el cierre, escribe `Estado: traslado_completo` (cierre pendiente).
   Al cerrar, coloca inmediatamente después del título, entre las primeras
   cinco líneas, la línea exacta ``Estado: `completa`.`` o
   ``Estado: `traslado_completo_con_pendientes`.`` (con las comillas
   invertidas del formato Markdown).
   Escribe «Ninguno» donde corresponda.
   Si queda un pendiente real, incluye un
   prompt copiable para resolverlo con el mapa y el respaldo, sin repetir la
   migración. Incluye explícitamente: «Actualiza únicamente la documentación
   pertinente con evidencia del código actual; el código es la fuente de
   verdad. No modifiques código de producto, comentarios en código, tests,
   scripts, CI, lógica de negocio ni configuración funcional. Reporta las
   referencias que requieran cambios fuera de documentación». Si no quedan
   pendientes, no generes otro prompt.
   Cuando haya pendientes, bajo `## Pendientes` escribe «Ejecuta el prompt de
   reparación con el agente de ejecución predeterminado del host, no con los
   agentes MAS ni las skills de rol de Codex». Identifica el host actual y
   nombra su agente nativo si lo conoces con certeza (Build solo en OpenCode).
   Si no tiene un selector o no conoces su nombre, indica usar una sesión
   normal de ejecución del host; no inventes nombres.
   Presenta inmediatamente después el prompt completo en un bloque Markdown
   copiable de texto (```text). En la respuesta final visible del host, muestra
   la misma indicación y el mismo bloque completo de texto, sin obligar al
   usuario a abrir el informe. Si no hay pendientes, omite ambos bloques.
   Si existe un reporte previo, actualízalo solo si corresponde al mismo
   traslado; no sobrescribas contenido ajeno.
6. Tras guardar y verificar el reporte, si existe el registro de traslado válido
   `.mas/migracion-4x.jsonl`, añade una línea JSON al final, sin alterar su historia:
   `{"estado":"completa"}` si no quedan pendientes o
   `{"estado":"traslado_completo_con_pendientes"}` si los hay.
   Comprueba la última línea, actualiza el estado del reporte al mismo valor
   y verifica que ambos coinciden. No dupliques un cierre idéntico.
   Si el traslado fue manual y no hay registro, identifícalo y conserva su mapa
   verificado en el reporte; marca allí el estado final, sin inventar un registro
   del script. Si falla una escritura o verificación, conserva el estado
   `traslado_completo` (cierre pendiente) en el reporte si es posible, informa
   del fallo y reconcilia el cierre sin volver a mover raíces.

La solicitud expresa de migración autoriza correcciones de rutas seguras.
Pide intervención solo ante una pérdida, colisión o decisión ajena al alcance.
