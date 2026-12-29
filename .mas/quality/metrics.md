# Métricas de calidad

- Snapshot evaluado: working tree local, 2026-10-05. No se usa `HEAD` como
  baseline.
- Archivos incluidos: 16 archivos Python bajo `tools/`; 20 scripts bajo
  `scripts/` (10 Bash y 10 PowerShell).
- Cobertura de pruebas: N/D; no hay reporte de cobertura y no se ejecutó una
  herramienta de cobertura.
- Duplicación: N/D; no se ejecutó SonarQube ni otra medición de duplicación.
- Complejidad: N/D; no se ejecutó un analizador que mida complejidad.
- Deuda técnica estimada: aproximadamente 10 minutos para QLT-0001; estimación
  manual, no derivada de Sonar.
- Quality gate: no configurado/no medido; no se declara `passed` ni `failed`.

## Verificaciones ejecutadas

- Pasaron con código de salida 0: `test_code_review_contract.py`,
  `test_handoff_contract.py`, `test_install.py`, `test_sdd_contract.py` y
  `test_integrity.py`. Esta última suite también ejecutó las pruebas de
  validación, enlaces, recomendaciones de modelo e identidad MAS.
- Parseo AST correcto en los 16 archivos Python de `tools/`.
- `bash -n` correcto en los 10 scripts Bash.
- `pwsh` y `shellcheck` no estaban disponibles: no se pudo ejecutar la suite
  PowerShell ni ShellCheck. `test_install.py` comprueba estáticamente parte de
  la paridad de los instaladores.

## Evidencia de mantenimiento de MAS 5.0.2

- Base publicada `3a862c6`, CI de main [52456924786](https://github.com/furthurr/ai-agents-kit/actions/runs/52456924786): Linux, macOS y Windows aprobados; macOS tras reintento de infraestructura.
- ZIP fuente distribuido: 4.788.415 bytes; se conservaron 14 fixtures activos de los experimentos.
- Dogfood local aislado 4.1.0 → 5.0.2: instalación y migración secuenciales; 5 agentes y 43 archivos de 11 skills comprobados, seis dominios y cuatro Markdown externos revisados, 166 hashes, inspección posterior idempotente. Dos enlaces multilínea requirieron normalización sin cambiar texto ni URL, solo en la copia desechable. No se escribió en el perfil real.
- El análisis sintáctico PowerShell de CI y las pruebas Antigravity no equivalen a ejecutar todos los instaladores y retiradas de agentes en cada host.
- El quality gate Sonar, métricas de cobertura y conducta LLM general siguen sin acreditarse.

## Validación local del candidato 5.0.3 — 2026-12-29

- 34 comprobaciones locales terminaron con código 0: validación/render, suite de contratos y regresiones, sintaxis Bash, permisos, paridad y escaneos acotados.
- Integridad 423/423, instaladores 349/349, Antigravity 22/22, migración documental 7/7 y verificador de enlaces 7/7; 251 Markdown revisados sin enlaces rotos. Los recuentos son de suites, no se suman como casos independientes.
- OpenCode 2.5.1: 27 decisiones del motor V2 correctas; no ejecuta tools ni acredita consentimiento humano.
- Escaneo de firmas soportadas de secretos: 754 archivos candidatos, sin coincidencias; privacidad móvil: 12 fixtures, cero hallazgos dentro del alcance.
- Artefactos canónicos, agentes, skills, adaptadores, instaladores, migrador y permisos permanecen iguales al baseline. Sin staging, commit, push, tag ni release. **La CI remota de 5.0.3 sigue pendiente**.
