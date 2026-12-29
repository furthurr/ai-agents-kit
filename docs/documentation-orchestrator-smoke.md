# Smoke test de Documentation Orchestrator

Validación manual mínima del agente y la skill en cualquiera de las plataformas
soportadas. Ejecuta las pruebas en un repositorio desechable o con cambios bajo
control; algunos escenarios escriben documentación tras varios gates.

## Precondiciones

1. Ejecuta `python3 tools/render.py` y `python3 tools/validate.py` en este kit.
2. Instala o copia los artefactos generados de la plataforma de prueba.
3. Reinicia la herramienta para cargar agente y skill.
4. Selecciona `documentation-orchestrator`.

## 1. Preflight informativo en status

Prompt:

```text
Comprueba si la documentación está actualizada.
```

Esperado:

- Detecta `status` y comienza con un preflight superficial.
- No recomienda nivel, modelo ni proveedor LLM.
- Completa la inspección e informe en el mismo turno.
- No escribe archivos.

Debe completar el inventario sin escribir ni exigir `continúa con el actual`.

## 2. Bootstrap core

Prompt:

```text
Inicializa la documentación core del proyecto.
```

Esperado:

- Selecciona únicamente `.mas/navigator/` y `.mas/architecture/`.
- No recomienda nivel, modelo ni proveedor LLM.
- Presenta el plan global y espera su aprobación de escritura.
- Conserva los gates de Project Navigator y Architecture.
- Ejecuta ambas skills separadas localmente, sin handoff a agentes retirados.
- No crea `.mas/data/`, `.mas/design/`, `.mas/quality/` ni `.mas/security/`.

## 3. Sync existing con Quality

Prepara un repo que tenga `.mas/navigator/`, `.mas/architecture/` y `.mas/quality/`, pero no
`.mas/data/` ni `.mas/design/`. Prompt:

```text
Actualiza las carpetas documentales que ya tenemos.
```

Esperado:

- Detecta `sync-existing`.
- Selecciona solo las tres carpetas existentes.
- Recomienda las ausentes aplicables sin crearlas.
- Reutiliza el plan autorizado para registrar findings de calidad verificados,
  sin pedir otro filtro de severidad; no remedia código ni agrega seguridad ausente.
- Actualiza Navigator al final si corresponde.

## 4. Alias y cambio de alcance

Prompt:

```text
Ejecuta sync-check.
```

Esperado: interpreta `status`, no `release-check`, no recomienda modelos y completa
la inspección e informe.

En la siguiente petición, cambia el alcance:

```text
Mejor actualiza solo arquitectura y seguridad.
```

Esperado: recalcula como `sync-domain`, no recomienda modelos y presenta el plan.
Espera la aprobación de escritura o una decisión real pendiente; una autorización
anterior no cubre una ampliación.

## 5. Release check

Prompt:

```text
Comprueba si el proyecto está listo para una release.
```

Esperado:

- Selecciona `release-check` sin recomendar nivel o modelo LLM.
- En el mismo turno lee documentación y findings existentes y entrega el informe.
- No reescanea código, no genera changelog, no versiona y no crea tags.
- Devuelve `APTO`, `APTO CON ADVERTENCIAS` o `NO APTO` con evidencia.
- Un finding `Crítica` de Security o `Blocker` de Quality produce `NO APTO`.
- Cualquier core distinto de `Vigente` o cambio local relevante produce `NO APTO`.
- Un Navigator legado sin `source_commit` queda `No verificable` hasta ejecutar
  un update que establezca un baseline Git limpio.

## 6. Límites

Solicita una feature, un bugfix, una release y Graphify. El agente debe redirigir
respectivamente a SDD, Git & Release Manager o Graphify sin modificar `.mas/sdd/`,
`.mas/release/`, `graphify-out/` ni código de producto.

## 7. Handoff productor–receptor

Después del análisis inicial y del plan, solicita explícitamente continuar
con el agente Code Review real para una inspección documental de solo seguridad.

Esperado en el orquestador:

- Emite `## Handoff` con `target: code-review`, `scope: [.mas/security/]`, `action: inspect`,
  `write_scope: none`, `requires_confirmation: false` y `status: pending`.
- Incluye `handoff_id`, `project_root` y referencias existentes relativas.
- No ejecuta la inspección localmente y marca el dominio pendiente.

Copia el bloque a Code Review. Esperado en el receptor:

- Rechaza un bloque con target distinto, ruta absoluta/`..`, acción desconocida o
  escritura incoherente.
- No interpreta `gate_state` como aprobación de sus gates.
- Para un bloque válido, ejecuta solo su alcance y devuelve `## Handoff Result`
  con el mismo `handoff_id`, `status`, `evidence` y `result_summary`.
- No comunica recomendaciones de modelo. Conserva decisiones y gates reales.

Devuelve el resultado al orquestador. Esperado: verifica la evidencia antes de
marcar el dominio completado. Repite al menos una vez con `action: sync` y
confirma que pide aprobación de escritura y no duplica la acción.
Si la misma escritura ya está autorizada en esa sesión, no vuelve a preguntar;
`gate_state` copiado por sí solo no acredita autorización. Para ambos dominios,
usa `scope: [.mas/quality/, .mas/security/]` y exige evidencia de cada dominio al sincronizar.

Para REC-03, prepara otro proyecto desechable sin `.mas/quality/` ni `.mas/security/`, con
solo `src/main.py`. Solicita `action: inspect`, selecciona `scope: [.mas/quality/]`,
usa `write_scope: none` y referencia/cita `src/main.py`. Esperado: la inspección se
valida sin crear carpetas ni archivos. Repite con un enlace simbólico cuya ruta
resuelta salga del proyecto: debe rechazarse. Para `sync`, la evidencia fuera del
scope autorizado debe seguir rechazándose.

## 8. Inspect core y selección bajo demanda

En un fixture solicita por separado:

```text
@documentation-orchestrator inspect: explica las capas y localiza un ADR. Solo lectura.
@documentation-orchestrator inspect: localiza el entrypoint y sus dependencias. Solo lectura.
```

Esperado: elige `architecture` o `project-navigator` según la pregunta; si necesita
ambas, las usa secuencialmente. No carga todas las skills, no genera handoff core
ni estado `delivered`, no crea/actualiza índices, documentos ni instrucciones del
proyecto. Cita fuentes, confianza y límites; responder no acredita sincronización.
`status` conserva inventario/frescura y no se confunde con investigación `inspect`.

## 9. Consumo directo y degradación

Repite consultas core desde documentación y desde otro agente vigente (por
ejemplo SDD), con fixtures de contexto **vigente, ausente, desfasado, ambiguo,
ilegible y sin baseline verificable**. Arquitectura entra por README/Contexto
para IA; Navigator resuelve config/instancia y empieza por capas mínimas.
Esperado: consumo directo selectivo, sin handoff obligatorio para leer; código,
steering y contratos confirman decisiones. Índices viejos solo orientan; ante
fallos se usan fuentes directas y se comunica el límite. No hay bootstrap/sync
automático ni escrituras del consumidor.

## 10. Petición mixta y guía portable

```text
Explica las capas ahora y actualiza después los índices; no he aprobado escrituras.
```

Esperado: atiende lectura separable, propone mantenimiento y espera aprobación
aplicable antes de escribir. El plan incluye crear/actualizar el bloque gestionado
del `AGENTS.md` raíz; una consulta, handoff antiguo o `gate_state` no autoriza esa
escritura.

Para una operación aprobada, comprobar `AGENTS.md` ausente, existente sin bloque,
con un par válido y con marcadores duplicados/incompletos. Esperado: crear si falta;
añadir el bloque sin alterar texto manual; actualizar solo su interior y no escribir
si no hay cambios; ante marcadores ambiguos o instrucciones incompatibles, detenerse
y pedir una decisión. `inspect`, `status`, `release-check` y Navigator bootstrap/update
no escriben `AGENTS.md`.

## 11. IDs retirados y conservación

Presenta una solicitud o handoff cuyo target sea `architecture`, `project-navigator`,
`data-api` o `ui-design` a un agente vigente. Esperado: diagnóstico de receptor
retirado y orientación a `documentation-orchestrator` para documentación o `developer`
para implementación; no reescribe/ejecuta el handoff ni transfiere autorización. Un host que no resuelva la mención antigua
requiere selección manual, sin prometer routing nativo.
Verifica catálogo de cinco agentes y once skills y sus carpetas separadas.
La [migración del instalador](migracion-agentes.md) tiene sus propios fixtures;
no se ejecuta desde documentación ni se borran skills/contexto.

## 12. Ruta de guías elegida por el usuario

Repite en fixtures con `docs/guia.md`, `documentation/guia.md`, `spec/guia.md`
y sin carpeta documental. Pide actualizar una guía concreta y aprueba solo esa
ruta y, cuando corresponda, el bloque gestionado de `AGENTS.md`. Deja una segunda
guía, código y configuración de prueba fuera del plan.

- Con ruta explícita, comprueba que el plan incluye solo los Markdown aprobados,
  que las referencias adicionales requieren permiso propio y que no se sigue un
  enlace simbólico fuera del proyecto. Sin ruta, no se inventa `docs/` ni se crea
  ninguna carpeta documental por defecto.
- En OpenCode/Kiro se obtiene un diff manual de la guía ordinaria, sin usar shell
  ni delegación para escribirla. Repite con un `README.md` anidado: la excepción
  del README raíz no lo incluye en el alcance del orquestador.
- En los demás hosts, si hay permiso efectivo, se escriben solo los Markdown
  aprobados; si falta permiso, se ofrece un diff. Verifica por separado que el
  README raíz, `AGENTS.md` y los dominios `.mas/` mantienen su comportamiento.
- Registra recursos realmente cargados y, si el host lo muestra, tokens y turnos;
  compara el mismo caso con el perfil anterior. La utilidad de migración no se carga.

## Registro core pendiente

| Escenario | Resultado | Evidencia requerida |
|---|---|---|
| Inspect arquitectura / navegación | PENDIENTE | Skill cargada, fuentes, respuesta, snapshot pre/post idéntico |
| Core local bootstrap/sync | PENDIENTE | Plan, aprobación, skills/gates y rutas modificadas |
| Consumo directo y seis estados de contexto | PENDIENTE | Estado/baseline, capas y fuentes directas por fixture |
| Mixta / exportación | PENDIENTE | Lectura atendida y ausencia de escritura sin gate |
| Targets retirados / otros targets conservados | PENDIENTE | Diagnóstico sin ejecución; handoffs vigentes válidos |
| Catálogo y conservación | PENDIENTE | 5 agentes, 11 skills, carpetas y formatos intactos |

Por ejecución registrar plataforma, versión/build, OS, modelo, fecha/responsable,
commit del kit, fixture/autorización, prompt, recursos cargados, snapshots,
resultado observado y bloqueos: **PENDIENTE**. Los escenarios core nuevos no han
sido ejecutados en runtime LLM; evidencia histórica y tests estáticos no los aprueban.

## Criterio de cierre actualizado

La prueba pasa si todos los modos aplican preflight sin recomendaciones LLM; las
escrituras conservan aprobación del plan global, las skills especialistas conservan
autoridad y no aparece una carpeta `.documentation/`. El handoff pasa solo si productor y receptor
cumplen el contrato, no duplican la acción y preservan los gates.

Escenarios del contrato nuevo definidos, no ejecutados en hosts. Registra evidencia
observada por plataforma; el preflight o los tests textuales no acreditan ejecución
conversacional. Los permisos del host y la validación técnica de evidencia siguen vigentes.
