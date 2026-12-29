# Seguridad — ai-agents-kit / laboratorio SDD

Registro de hallazgos del kit y revisión puntual del circuito experimental F07.
No es una certificación del repositorio completo ni del sandbox.

## Contraste MAS 5.0.2 — 2026-12-29

- Baseline `3a862c6e960980bd3dbb094ff313d7f92f38b367`: la distribución ya no
  contiene `docs/experimentos/`. Se preservaron fixtures anonimizados necesarios
  y respaldo histórico; no implica purga de objetos Git, reflogs ni copias externas.
  SEC-0006 no se declara resuelto globalmente. Los registros de noviembre
  conservan las rutas y resultados de su momento; `MAS.png` era una imagen
  examinada entonces y en el candidato 5.0.3 se conserva en AVIF (`MAS.avif`).
- OpenCode 2.5.1: 27 decisiones efectivas del motor local de permisos verificadas;
  no equivale a ejecución completa de herramientas ni resistencia LLM.
- El scanner de privacidad cubre los fixtures actuales y sus reglas acotadas;
  la búsqueda de secretos soportados no certifica ausencia universal. No se
  amplían permisos, ni se certifican otras plataformas o el sandbox completo.

## Evidencias históricas de Genera Android/iOS — 2026-11-10

- [SEC-0006](findings/SEC-0006-exposicion-evidencias-moviles.md): anonimización
  parcial del árbol actual, con métricas históricas conservadas. Persisten
  objetos/reflogs previos y copias externas; imágenes revisadas mediante OCR local
  y blobs sin ruta mantienen límites de cobertura. Se aplicó la
  [reescritura local autorizada](reviews/genera-history-plan-2026-11-10.md)
  de tres commits sin push, poda ni cambios en los archivos del usuario.
  Posteriormente se autorizó eliminar la nota local de continuidad con referencias
  privadas; su retirada del árbol de trabajo está pendiente de commit.
  Los nueve avisos iniciales de comprimidos se descartaron tras
  [reclasificarlos](reviews/genera-archive-reclassification-2026-11-10.json);
  los 27 ZIP/TAR.GZ y los perfiles se mantienen intactos.
- Alcance exclusivo de esos proyectos. Los otros laboratorios y los
  perfiles/instrucciones no forman parte de esta remediación.
- Esta actualización no revalida los findings históricos del kit ni F07.

## Revalidación del kit MAS 3.2.0 — 2026-10-14

- Alcance: los cinco findings históricos del kit, sobre `10373b3` y cambios locales.
- SEC-0005/SEC-0001: políticas y mitigaciones distribuidas; comprobación del motor
  de permisos en OpenCode 1.18.34 con proveedor local simulado. Pendiente resistencia
  dinámica de LLM y controles efectivos de los otros hosts.
- SEC-0003: importación sin enlaces en orígenes estables, 9 tests OK.
- SEC-0002: cuatro referencias de Actions fijadas a SHA oficiales y Dependabot mensual.
- SEC-0004: migración opt-in ya implementada, revalidada con 26 tests; no se han
  migrado perfiles reales ni ejecutado los instaladores nativamente en Windows.
- Los IDs SEC-0001/SEC-0002 están repetidos entre kit y F07; se conservan y
  desambiguan por archivo en el tablero. No confundir sus estados.
- Evidencia y límites: [`reviews/remediacion-mas-3.2.0.md`](reviews/remediacion-mas-3.2.0.md).

## Estado de sincronización F07

- Plataforma/tecnología: Python, pytest, SQLite, Docker y OpenCode; runner local de laboratorio.
- Estándar aplicado: OWASP ASVS 5.0.0 (controles generales de límite de confianza e integridad) + CWE.
- Alcance: ejecución/evaluación F07, supervisor/inspector y proxy observado; otros dominios por revisar.
- Última actualización: 2026-10-07.

## Contexto para IA

- Perfil de riesgo: candidato LLM no confiable modifica lógica y se ejecuta para medir reservas concurrentes e integridad del inventario.
- Superficie sensible: `sandbox_lab_run`, MCP del candidato, `storage_rpc.py`, SQLite de evaluación y worker en Docker.
- PII/secretos: no son el objeto de este piloto; inventario en `pii-secrets.md`, sin valores.
- Hallazgos SEC-0001/SEC-0002 resueltos en el alcance F07 revisado; decisión y límites en `reviews/f07-2026-10-07.md`.
- Dependencias vulnerables: SCA no ejecutado; ver `dependencies.md`.

La excepción del usuario para omitir revisión formal está limitada a F01–F04
(`.agent-lab/sdd-escalation/runtime/pilot-review-waiver.json`). No cubre F07 y no es
un certificado de seguridad. La reauditoría técnica F07 fue realizada por el asistente
IA y no encontró bloqueantes pendientes en el alcance comprobado. El registro final
debe vincular fuentes/imagen y no sustituye gates SDD ni autorización de gasto/modelos.

## Índice

- Hallazgos: `findings/`
- Tablero: `security-tech-debt.md`
- PII/secretos: `pii-secrets.md`
- Dependencias: `dependencies.md`
- Estándar utilizado: `standards/python-runner.md`
