# Evaluaciones del MAS

## Decisiones que siguen vigentes

- **Developer:** se conservó la consulta selectiva de `data-api` y `ui-design` y
  se reforzaron las comprobaciones observables y la continuidad bajo demanda. El
  contrato offline comprueba la composición y sus variantes negativas; la
  aceptación de conducta entre sesiones sigue pendiente (véase el
  [smoke de Developer](developer-smoke.md)).
- **Variantes descartadas:** Ponytail no mostró beneficio incremental concluyente.
  La variante Developer compacta con la misma skill consumió más tiempo y tokens
  en la cohorte comparada. ODD tuvo señales de ahorro en cohortes concretas; los
  resultados parciales, las regresiones de algunas variantes y la rectificación
  de la comparación exploratoria de Gemini no justificaron incorporarlo al kit.
- **Evaluación funcional:** preservar la suite anterior no acredita requisitos
  nuevos. Compara baseline, regresión y oráculos independientes. Los ensayos
  móviles observaron resultados distintos por tarea, runtime y cohorte; no
  constituyen un ranking general de modelos ni certificación del host.

## Privacidad móvil

`tools/fixtures/mobile/` conserva los enunciados y oráculos anonimizados que
leen los adaptadores Android e iOS. Los namespaces Kotlin y los nombres de
módulo Swift son de fixture; no se incluye código de la aplicación original.
Los ZIP de aplicaciones son externos y deben ser sintéticos y autorizados.
Los adaptadores aceptan `--base-zip` y, respectivamente,
`MOBILE_BENCHMARK_ANDROID_ARCHIVE` y `MOBILE_BENCHMARK_IOS_ARCHIVE`.

CI ejecuta `tools/check_mobile_privacy.py` y las regresiones offline. El
control detecta rutas personales, namespaces Kotlin ajenos al fixture y
ciertos detalles de ejecución en JSON, sin imprimir los valores. No inspecciona
historial Git, comprimidos ni imágenes. Reubicar fixtures o retirar materiales
del árbol no elimina copias históricas ni acredita un saneamiento del historial.
El [registro SEC-0006](../.mas/security/findings/SEC-0006-exposicion-evidencias-moviles.md)
documenta el alcance histórico.
