# Refactorización posterior al traslado MAS 4.x

Carga esta guía únicamente después de verificar el traslado: usa el registro
`.mas/migracion-4x.jsonl` con estado `traslado_completo` o, si no hay registro,
un mapa manual verificado junto con el respaldo. No vuelvas a mover carpetas.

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
3. Antes de editar cada archivo, comprueba su versión original en el respaldo.
   Actualiza las referencias inequívocas con el mapa, mantén el contenido y
   comportamiento que no corresponde a MAS y no amplíes permisos del host.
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
5. Entrega un reporte Markdown separado con dominios trasladados, excluidos,
   archivos y referencias corregidos, respaldo, verificaciones e interacciones.
   Si queda un pendiente real, incluye un prompt copiable para resolverlo
   usando exclusivamente esos archivos, el mapa y el respaldo, sin repetir
   la migración. Si no quedan pendientes, no generes otro prompt.

La solicitud expresa de migración autoriza correcciones de rutas seguras.
Pide intervención solo ante una pérdida, colisión o decisión ajena al alcance.
