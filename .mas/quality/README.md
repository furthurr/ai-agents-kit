# Calidad de código — AI Agents Kit

Estado canónico de calidad del repositorio. Léelo antes de continuar auditorías
o iniciar una remediación.

## Estado de sincronización

- Lenguajes auditados: Python 3, Bash y PowerShell.
- Alcance auditado: `tools/*.py` y `scripts/install/`, `scripts/backup/`.
- Snapshot: working tree local observado el 2026-10-05, incluidos sus cambios
  locales; no se declara `HEAD` como baseline ni como fuente de esos cambios.
- Última actualización: 2026-10-05.
- Revalidación puntual QLT-0001: 2026-10-14 sobre MAS 3.2.0 y cambios locales;
  remediado y verificado. No equivale a una nueva auditoría completa.
- Estado: auditoría inicial; no hay marca basada en commit.

## Contexto para IA

- **Stack y pruebas:** utilidades Python basadas en la biblioteca estándar,
  pruebas de contrato/integridad e instaladores Bash y PowerShell.
- **Quality gate:** no configurado ni medido; no se encontró configuración o
  reporte de SonarQube.
- **Métricas:** sin reporte de cobertura, duplicación o complejidad; ver
  [`metrics.md`](metrics.md).
- **Hallazgos abiertos registrados:** 0; [`QLT-0001`](findings/QLT-0001-expresiones-duplicadas-en-integridad.md)
  resuelto; su revalidación de octubre documenta 416/416. El fallo de enlace
  local se conserva como evidencia histórica, no como un fallo vigente.
- **Reglas Sonar de referencia:** Python, regla `python:S1764`, cacheada en
  [`standards/python.md`](standards/python.md).
- **Límite de evidencia:** las pruebas y comprobaciones describen el snapshot
  local de esta auditoría. No validan ejecución de PowerShell en Windows ni
  equivalen a un análisis Sonar.

## Contraste MAS 5.0.2 y candidato 5.0.3

- Base publicada: `3a862c6e960980bd3dbb094ff313d7f92f38b367`; CI general Linux
  y jobs macOS/Windows aprobados ([run de main](https://github.com/furthurr/ai-agents-kit/actions/runs/52456924786), reintento macOS).
- Instalación de 5.0.2 mediante prompts publicados en perfil aislado: cinco
  agentes y 43 archivos de skills verificados; migración documental 4.x
  preservó los seis dominios del fixture y 166 hashes tras revisar dos enlaces
  multilínea y cuatro documentos externos. La repetición no hizo cambios.
  No se actualizó el entorno real.
- Las regresiones de enlaces cubren `.MD` y `.mas/` en el candidato; los
  resultados finales del candidato se registran en [métricas](metrics.md).
  No hay SonarQube, cobertura medida ni garantía de conducta LLM por host.

## Índice

- Tablero de hallazgos: [`quality-tech-debt.md`](quality-tech-debt.md)
- Detalle por hallazgo: [`findings/`](findings/)
- Métricas: [`metrics.md`](metrics.md)
- Reglas cacheadas: [`standards/`](standards/)
