# Instalación

Los instaladores copian los artefactos de `generated/<plataforma>/` a las rutas
globales de cada herramienta. **No edites `generated/` a mano**: se regenera por
completo en cada render.

Si aparece un bloqueo, consulta el índice
[docs/instalacion-recuperacion/README.md](instalacion-recuperacion/README.md)
de esta misma versión; lee únicamente la guía correspondiente al fallo antes
de continuar. La recuperación no cambia el alcance de la instalación ni los
permisos del host. Instalar el release solicitado incluye sus artefactos y
reglas oficiales: reemplaza los artefactos gestionados por MAS incluso si fueron
personalizados localmente. La actualización no autoriza sustituir archivos
ajenos o de origen incierto, retirar agentes ni activar permisos adicionales,
modo autónomo o modificar la configuración de seguridad del host. Consulta la
guía de actualización para distinguir propiedad del artefacto de sus diferencias.
Antes de copiar, inspecciona las rutas efectivas que el script va a escribir:
el dry-run lista destinos previstos, pero no garantiza detectar colisiones,
symlinks o personalizaciones. Si existen archivos con bytes distintos del release,
sigue la guía de actualización del índice. Verifica y conserva aparte el respaldo
del estado anterior de los elementos existentes que se sobrescribirán; un destino
nuevo sin elementos previos no necesita respaldo de contenido.

## Requisitos

- **Python 3** — render, validación, métricas e importación
- **Bash** (macOS/Linux) o **PowerShell** (Windows) — scripts de install/backup
- **Git** — versionar cambios del kit (recomendado)
- La herramienta destino instalada (Copilot, OpenCode, Kiro, Claude Code, Pi o
  Antigravity 2.x, o Codex CLI con skills, según cada distribución)

Versiones mínimas, formatos y comportamiento con hosts antiguos:
[compatibilidad-hosts.md](compatibilidad-hosts.md).

## Obtener la versión publicada

Para instalar o actualizar, elige un tag estable en
[Releases](https://github.com/furthurr/ai-agents-kit/releases) y extrae su
**Source code (zip)** en un directorio nuevo. También puedes clonar solo ese tag:

```bash
git clone --depth 1 --branch TAG https://github.com/furthurr/ai-agents-kit.git
```

Sustituye `TAG` por el tag publicado que elegiste. Un clon completo conserva el
historial; retirar archivos del árbol de una versión no reduce ese historial.
El ZIP es suficiente para instalar. Algunas pruebas de mantenimiento necesitan
el historial Git indicado en la [guía de desarrollo](desarrollo.md).

## Flujo recomendado

Siempre en este orden:

1. Renderizar artefactos  
2. Validar paridad y reproducibilidad  
3. (Opcional) Medir coste de contexto  
4. Instalar la plataforma deseada  
5. Reiniciar la herramienta destino

### macOS / Linux

```bash
python3 tools/render.py
python3 tools/validate.py
python3 tools/measure_context.py   # opcional

./scripts/install/copilot.sh       # GitHub Copilot
./scripts/install/opencode.sh      # OpenCode
./scripts/install/kiro.sh          # Kiro
./scripts/install/claude.sh        # Claude Code
./scripts/install/pi.sh            # Pi
./scripts/install/antigravity.sh   # Antigravity 2.x
./scripts/install/codex.sh         # Codex CLI
```

### Windows (PowerShell)

```powershell
python tools/render.py
python tools/validate.py
python tools/measure_context.py    # opcional

.\scripts\install\copilot.ps1
.\scripts\install\opencode.ps1
.\scripts\install\kiro.ps1
.\scripts\install\claude.ps1
.\scripts\install\pi.ps1
.\scripts\install\antigravity.ps1
.\scripts\install\codex.ps1
```

Puedes instalar **varias plataformas** en la misma máquina; cada script es
independiente.

## Opciones de los instaladores

| Opción | Bash | PowerShell | Efecto |
|--------|------|------------|--------|
| Dry-run | `--dry-run` | `-DryRun` | Muestra qué haría sin copiar |
| Force | `--force` | `-Force` | Omite el backup previo de sobrescrituras vigentes; nunca el respaldo de retirada |
| Migrar retirados | `--migrate-retired-agents` | `-MigrateRetiredAgents` | Retirada opt-in con respaldo obligatorio |
| Aprobar archivo | `--approve-retired-file PATH` repetible | `-ApproveRetiredFile` lista | Ruta absoluta exacta revisada; requiere SHA paralelo |
| Aprobar bytes | `--approve-retired-sha256 SHA` repetible | `-ApproveRetiredSha256` lista | SHA-256 real del plan, emparejado por posición con cada ruta |
| Destinos adicionales | `--additional-agents-dest RUTA` repetible | `-AdditionalAgentsDest` lista | Directorios locales explícitos, solo para migración opt-in |
| Host estricto (solo Kiro) | `--strict-host` | `-StrictHost` | Aborta si Kiro CLI no tiene el motor V3 activo; por defecto solo avisa. Se omite en dry-run para no crear estado del host |
| Ayuda | `-h` / `--help` | (según script) | Uso del script |

Ejemplos:

```bash
./scripts/install/opencode.sh --dry-run
./scripts/install/opencode.sh --force
```

## Destinos de instalación

| Plataforma | Skills | Agentes |
|------------|--------|---------|
| Copilot | `~/.copilot/skills/` | `~/.copilot/agents/` |
| OpenCode | `~/.config/opencode/skills/` (o `$XDG_CONFIG_HOME/opencode/skills/`) | `~/.config/opencode/agent/` (V2 también descubre `agents/`) |
| Kiro | `~/.kiro/skills/` | `~/.kiro/agents/` (Markdown V3; CLI 2.x en motor V2 lo ignora) |
| Claude Code | `~/.claude/skills/` (o `$CLAUDE_CONFIG_DIR/skills/`) | `~/.claude/agents/` (o `$CLAUDE_CONFIG_DIR/agents/`) |
| Pi | `<agent-dir>/skills/` | `<agent-dir>/prompts/` |
| Antigravity 2.x | `~/.gemini/config/skills/` | `~/.gemini/config/agents/` |
| Codex CLI | `~/.agents/skills/` (16 skills) | No se instalan agentes TOML |

### Codex CLI

El adaptador instala las once skills de dominio y cinco skills de rol `mas-*`
generadas desde los agentes canónicos. Selecciona una explícitamente en una
sesión nueva. Los cinco TOML se conservan como artefactos experimentales;
su invocación nativa no está certificada y no se instalan por defecto.
No escribe `config.toml`, credenciales, reglas ni `AGENTS.md`. La ruta personal
`~/.agents/skills` es compartida: identifica colisiones antes de sobrescribir.
El entorno de ejecución y las aprobaciones son exclusivamente del host.
Para instalar, usa el dry-run y respaldo habituales. Los elementos anteriores
se guardan en un directorio exclusivo `~/.codex-kit-backup/<timestamp>-<id>/skills`.
Para recuperar, aplica [la guía de restauración](instalacion-recuperacion/restauracion.md):
verifica el respaldo, el estado actual y la ruta efectiva (`~/.agents/skills` o
`%USERPROFILE%\.agents\skills`), conserva las ediciones posteriores y trata por
separado las skills nuevas que no existían antes. No se modifica `CODEX_HOME/agents`.
El backup/import es `scripts/backup/codex.sh` o `scripts/backup/codex.ps1`.
Codex no tiene agentes MAS históricos que retirar. Recarga iniciando una sesión nueva.
La compatibilidad conversacional se verifica mediante las skills de rol, no el selector de subagentes.

### Kiro: motor V2, V3 y CLI

El kit distribuye agentes Markdown V3, el formato de Kiro IDE 1.x y del motor
V3. Kiro CLI 2.37+ incluye el motor V3, pero el valor predeterminado puede seguir
siendo V2. En V2 los `.md` no se cargan y se conservan los agentes JSON previos.
El instalador detecta la versión y avisa; no borra esos JSON.

```bash
kiro-cli settings chat.agentEngine v3   # opt-in global al motor V3
kiro-cli --v3                           # alternativa por sesión
./scripts/install/kiro.sh --strict-host # aborta si V3 no está activo
```

Kiro CLI anterior a 2.37 no tiene motor V3 estable: actualiza o usa el IDE. La
CLI 3.x usa V3 por defecto. Detalle: [compatibilidad-hosts.md](compatibilidad-hosts.md#kiro-v2-v3-y-compatibilidad).

### Antigravity 2.x

El alcance inicial es global: once directorios de skills con sus recursos y cinco
agentes `<id>.md`. Bash resuelve `~` desde HOME; PowerShell usa USERPROFILE, no
un carácter `~` literal. La instalación no modifica credenciales, settings,
`GEMINI.md`, `AGENTS.md` ni `.agents/rules/*.md`.
El bridge `GEMINI.md` → `AGENTS.md` **no está implementado**; declarar fuentes
de steering no equivale a crear ese puente.

```bash
./scripts/install/antigravity.sh --dry-run
./scripts/install/antigravity.sh
# Solo si decides omitir el respaldo de sobrescrituras vigentes (no de retirada):
./scripts/install/antigravity.sh --force
```

```powershell
.\scripts\install\antigravity.ps1 -DryRun
.\scripts\install\antigravity.ps1
# Solo si decides omitir el respaldo de sobrescrituras vigentes (no de retirada):
.\scripts\install\antigravity.ps1 -Force
```

En ambos shells, las skills se copian por **fusión**: se conservan elementos
ajenos al inventario y recursos propios dentro de skills existentes; también
pueden quedar recursos antiguos. Los agentes del inventario se sustituyen por
archivo. No hay borrado espejo ni rollback transaccional automático: un fallo de
copia puede dejar cambios parciales, devuelve error y requiere revisión manual.
El respaldo previo, si lo hubo, permite recuperar elementos sobrescritos.

La copia de archivos y el preflight no prueban descubrimiento ni funcionamiento
del host. Los scripts de instalación/exportación tienen evidencia de ejecución
con fixtures en Linux, macOS y Windows: **22/22 pruebas nativas por OS**, Python
3.10, [run 37510771502](https://github.com/furthurr/ai-agents-kit/actions/runs/37510771502).
**Runtime Antigravity: PENDIENTE** para descubrimiento 5/11, selección UI, carga
de referencias e `invoke_subagent`. La versión de referencia de la aplicación
será la registrada en un smoke completo exitoso, no el build de CI del kit.
La App y el CLI leen `~/.gemini/config/`; este instalador cubre esa ruta
compartida. El CLI añade dos rutas de mayor prioridad
(`~/.gemini/antigravity-cli/skills/` y `~/.gemini/skills/`), que no se modifican:
si una skill tiene el mismo nombre allí, prevalece la del CLI. Tampoco se
certifican agentes personalizados del IDE standalone. Recarga y selección real:
[antigravity-smoke.md](antigravity-smoke.md). Detalle:
[compatibilidad-hosts.md](compatibilidad-hosts.md#antigravity).

### Pi

Pi descubre las skills como Agent Skills nativos y los agentes como prompt
templates invocables. Tras instalar y reiniciar Pi:

- **Skills:** `/skill:<nombre>` — por ejemplo, `/skill:sdd-spec`.
- **Agentes:** `/<nombre> <tarea>` — por ejemplo, `/sdd implementar login`.

El directorio de Pi se toma de `$PI_CODING_AGENT_DIR` o `~/.pi/agent` por
defecto. Los agentes son plantillas de prompt dentro de la sesión activa: no
crean subagentes aislados ni aplican permisos distintos por agente.

### Copilot y Claude Code en VS Code

VS Code descubre tanto los agentes Copilot de `~/.copilot/agents/` como los
agentes con formato Claude de `~/.claude/agents/`. Si instalas ambas plataformas,
el kit conserva los agentes en las dos rutas para que cada herramienta funcione,
pero marca la copia Claude con `user-invocable: false`: Claude Code la sigue
cargando y VS Code muestra solo la copia `*.agent.md` de Copilot. Después de
actualizar una instalación, reinicia VS Code para refrescar el selector.

Antes de sobrescribir, los instaladores (salvo `--force`) crean un backup local
timestamped. Rutas por plataforma:

| Plataforma | Raíz de backup |
|------------|----------------|
| Copilot | `~/.copilot-backup/<AAAAMMDD-HHMMSS>/` |
| OpenCode | `~/.opencode-kit-backup/<AAAAMMDD-HHMMSS>/` |
| Kiro | `~/.kiro-kit-backup/<AAAAMMDD-HHMMSS>/` |
| Claude Code | `~/.claude-kit-backup/<AAAAMMDD-HHMMSS>/` |
| Pi | `~/.pi-kit-backup/<AAAAMMDD-HHMMSS>/` |
| Antigravity | `~/.antigravity-kit-backup/<timestamp>/` |

Dentro de cada backup, el contenido previo queda en `skills/` y `agents/`.
En Antigravity solo se respaldan elementos existentes que se van a sobrescribir;
no es una instantánea completa del perfil. Una colisión de timestamp se resuelve
sin reutilizar ni borrar un respaldo anterior.

## Garantías del instalador

Los instaladores delegan en `tools/install_preflight.py`, que toma
`canonical/manifest.json` como fuente de verdad. De ahí se derivan tres
garantías verificadas por `tools/test_install.py`:

El contrato de Antigravity se comprueba además con
`tools/test_antigravity_install.py`; sus ejecuciones por OS deben acreditarse por
separado y no equivalen a una prueba runtime del host. El run citado acredita
22/22 en cada uno de los tres OS; el SHA y los resultados por job se detallan en
[evidencia automatizada de CI](antigravity-smoke.md#evidencia-automatizada-de-ci).

1. **No instalan de menos en silencio.** Antes de tocar el destino, el preflight
   compara el árbol completo de `generated/<plataforma>/` con un render temporal
   de las fuentes canónicas, incluidos recursos anidados y hashes. Si falta o
   cambia cualquier archivo esperado, aborta antes de copiar.
   Una instalación parcial es peor que ninguna: se manifiesta como un agente que
   parece ignorar su alcance cuando en realidad falta un archivo.
2. **`--dry-run` no escribe nada.** No crea ni modifica directorios, ni siquiera
   los de destino.
3. **Verifican antes de declarar éxito.** Al terminar, comprueban la presencia y
   el hash de cada archivo esperado, incluidos todos los recursos de referencia.
   Los elementos adicionales del perfil se informan, pero no se borran.

Si el preflight aborta, casi siempre falta regenerar:

```bash
python3 tools/render.py
python3 tools/validate.py
```

Los instaladores también **informan** de skills o agentes presentes en el destino
que el manifest no declara (propios tuyos, o restos de una versión anterior del
kit). Una instalación normal y `--check-installed` solo informan y no los retiran.
La excepción es la [migración explícita de agentes retirados](migracion-agentes.md):
`--migrate-retired-agents`, respaldo obligatorio fuera de árboles escaneados y
aprobación exacta por archivo personalizado/incierto mediante
los pares repetibles `--approve-retired-file PATH --approve-retired-sha256 SHA`
tras revisión. `--force` no concede retirada ni aprobación de bytes nuevos.

## Actualizar el core documental

`documentation-orchestrator` sustituye las entradas de agente `architecture` y
`project-navigator`; **ambas skills siguen separadas y disponibles**, igual que
`.mas/architecture/` y `.mas/navigator/`. Developer reúne las entradas `data-api` y
`ui-design`, cuyas skills y carpetas documentales permanecen disponibles. El catálogo
tiene cinco agentes y once skills.
Usa `inspect` para consultas sin escritura, `bootstrap-core` para proponer la
inicialización y sync para mantenimiento autorizado. No hay aliases ejecutables.

La copia por fusión no elimina recursos obsoletos que ya no están en `generated/`.
Para los dos ficheros conocidos de la implementación anterior de Developer en
OpenCode, revisa la [limpieza opt-in y su recuperación](migracion-agentes.md#recursos-obsoletos-de-developer-en-opencode).
Esa limpieza no retira el ID `developer` ni sustituye la revisión de overrides,
aliases y otros destinos.

Antes de migrar una instalación anterior, revisa el
[plan, clasificación y recuperación segura](migracion-agentes.md). Un hash
histórico conocido permite reconocer una copia; nombres o versiones sin registro
de propiedad no bastan. Los desconocidos se conservan y dejan la migración
incompleta sin aprobación específica. Simula primero con `--dry-run` y registra
respaldo/hash antes de retirar; reinicia el host tras actualizar si corresponde.

OpenCode revisa por defecto `agent/` y su hermano `agents/` en el perfil global
efectivo; instala contenido vigente en `agent/`. El frontmatter V1 es intencional:
OpenCode 1.x lo usa de forma nativa y 2.x lo traduce; en V2, `temperature` no se
aplica. No migres el adaptador a `permissions` nativo sin ofrecer antes una
variante por versión, porque rompería OpenCode 1.x. Directorios locales requieren
`--additional-agents-dest RUTA` explícito (PowerShell: `-AdditionalAgentsDest` lista),
sin descubrimiento recursivo. En PowerShell las aprobaciones usan listas paralelas
`-ApproveRetiredFile` y `-ApproveRetiredSha256`, con igual longitud y orden.
Los [ejemplos con pares revisados](migracion-agentes.md#clasificación-y-aprobación-específica)
incluyen placeholders que deben sustituirse con SHA reales del plan.
La migración y recuperación **nativas en Windows siguen PENDIENTES**; la evidencia
CI histórica de instalación/exportación no valida este flujo nuevo.

## Actualizar a Code Review

El kit sustituye los agentes `code-quality` y `security` por `code-review` en las
distribuciones del catálogo de seis plataformas. **Las skills `code-quality` y `security` siguen existiendo**,
igual que `.mas/quality/`, `.mas/security/` y sus IDs `QLT`/`SEC`. Esta
consolidación de agentes no migra ni borra datos del proyecto por sí sola.
Si el proyecto conserva la documentación de MAS 4.x en los dominios antiguos,
la migración documental a `.mas/` es un paso independiente y voluntario. Consulta
[la guía de migración](extra-tools/migracion-mas/README.md) y revisa el plan y el
respaldo antes de aplicarlo; no confundas este flujo con la retirada de agentes.

1. Regenera y valida el kit e instala tu plataforma con su script habitual.
2. Revisa el backup de la instalación anterior. Los instaladores informan de
   agentes extra pero no los borran automáticamente.
3. Si confirmas que son las copias anteriores del kit, retira manualmente solo
   `code-quality.md` y `security.md` del directorio **de agentes** de esa plataforma
   (Copilot: `code-quality.agent.md` y `security.agent.md`; Pi: directorio `prompts/`).
   Conserva archivos personalizados y las carpetas homónimas **de skills**.
4. Cierra y reinicia la herramienta (OpenCode incluido) para cargar `code-review`
   y refrescar el selector. En Pi la invocación es `/code-review <tarea>`.

Los nombres retirados no tienen aliases en el catálogo nuevo. Las peticiones de
solo calidad, solo seguridad o revisión completa se hacen al mismo agente.
No necesitas borrar documentación ni hallazgos existentes de tus proyectos.

## Tras instalar

1. **Reinicia** la herramienta para que cargue skills y agentes nuevos.
2. Comprueba que aparecen los agentes del [catálogo](catalogo.md).
3. Abre un proyecto de prueba y prueba una petición simple (p. ej. documentar
   arquitectura o preparar un commit en dry-run conversacional).

Detalle de uso diario: [uso.md](uso.md).

## Importar cambios hechos en la instalación local

Si editaste skills/agentes **ya instalados** en tu máquina y quieres revisarlos
sin pisar la fuente del repo:

```bash
./scripts/backup/copilot.sh --dry-run
./scripts/backup/opencode.sh --dry-run
./scripts/backup/kiro.sh --dry-run
./scripts/backup/claude.sh --dry-run
./scripts/backup/pi.sh --dry-run
./scripts/backup/antigravity.sh --dry-run
```

En Windows: `scripts\backup\*.ps1`.

Antigravity, simulación y exportación efectiva:

```bash
./scripts/backup/antigravity.sh --dry-run
./scripts/backup/antigravity.sh
```

```powershell
.\scripts\backup\antigravity.ps1 -DryRun
.\scripts\backup\antigravity.ps1
```

Estos scripts exportan lo instalado **ahora** a
`imports/antigravity/<timestamp>/{skills,agents}/`; no recuperan el contenido
anterior de `~/.antigravity-kit-backup/<timestamp>/`. La exportación tolera
elementos no instalados con avisos: un import parcial no demuestra instalación
completa. Los errores de copia se propagan como salida distinta de cero.
El importador compartido usa timestamps con precisión de segundos: evita dos
exportaciones en el mismo segundo. Si ya existe una carpeta de skill, la colisión
produce error; en una instalación parcial con solo agentes puede sobrescribir
archivos de la exportación anterior. No reutilices deliberadamente ese destino.
Este límite del importador no afecta al respaldo previo del instalador Antigravity,
que reserva una carpeta nueva con sufijo ante colisiones.

Comportamiento:

- **No sobrescriben** `canonical/` ni `adapters/`.
- Copian solo elementos declarados en el manifest a `imports/<plataforma>/<fecha>/`.
- Skills o agentes ajenos al kit se listan como aviso y **no se copian**.
- Tú decides qué promover manualmente a `canonical/` o `adapters/`.

## Restaurar un backup

Una instalación sin `--force` respalda los elementos previamente existentes
que va a sobrescribir; no es una instantánea transaccional ni garantiza hashes
del respaldo. Antes de recuperar, identifica el respaldo real e inventario previo,
verifica sus hashes y confirma los destinos efectivos del intento, incluidos
`XDG_CONFIG_HOME` u otros directorios configurados. Los ejemplos siguientes
son orientativos y no deben ejecutarse sobre rutas que no correspondan al
respaldo. En Pi, los agentes se respaldan bajo `prompts/`, no `agents/`.
Restaura solo las rutas afectadas, sin sobrescribir cambios posteriores sin aprobación.
Ejemplo con Kiro:

Los ejemplos de fusión siguientes son recuperación general de una instalación,
no restauración segura de agentes retirados. Para esos agentes usa la
[restauración por archivo sin overwrite](migracion-agentes.md#restauración-segura-por-archivo):
verifica el hash y restaura solo a destino ausente, conservando cualquier archivo nuevo.

```bash
ls ~/.kiro-kit-backup/                       # elige la marca de tiempo
BK=~/.kiro-kit-backup/20260831-120000        # ajusta a la tuya

cp -R "$BK"/skills/. ~/.kiro/skills/
cp -R "$BK"/agents/. ~/.kiro/agents/
```

Para las otras plataformas cambia la raíz de backup y el destino:

| Plataforma | Origen | Destino skills | Destino agentes |
|------------|--------|----------------|-----------------|
| Copilot | `~/.copilot-backup/<fecha>/` | `~/.copilot/skills/` | `~/.copilot/agents/` |
| OpenCode | `~/.opencode-kit-backup/<fecha>/` | `~/.config/opencode/skills/` | `~/.config/opencode/agent/` |
| Kiro | `~/.kiro-kit-backup/<fecha>/` | `~/.kiro/skills/` | `~/.kiro/agents/` |
| Claude Code | `~/.claude-kit-backup/<fecha>/` | `~/.claude/skills/` | `~/.claude/agents/` |
| Pi | `~/.pi-kit-backup/<fecha>/` | `~/.pi/agent/skills/` | `~/.pi/agent/prompts/` |
| Antigravity | `~/.antigravity-kit-backup/<timestamp>/` | `~/.gemini/config/skills/` | `~/.gemini/config/agents/` |

En Windows (PowerShell):

```powershell
$BK = "$env:USERPROFILE\.kiro-kit-backup\20260831-120000"
Copy-Item -Path "$BK\skills\*" -Destination "$env:USERPROFILE\.kiro\skills" -Recurse -Force
Copy-Item -Path "$BK\agents\*" -Destination "$env:USERPROFILE\.kiro\agents" -Recurse -Force
```

Restaurar **fusiona**: recupera lo anterior, pero no elimina lo que el kit añadió
después. Si quieres partir de cero, desinstala primero y restaura luego.

Ejemplo Antigravity, ajustando el timestamp tras revisar el respaldo. Las carpetas
`skills` o `agents` pueden faltar si no había elementos previos de ese tipo:

```bash
BK="$HOME/.antigravity-kit-backup/20261006-120000"
mkdir -p "$HOME/.gemini/config/skills" "$HOME/.gemini/config/agents"
if [ -d "$BK/skills" ]; then cp -R "$BK/skills/." "$HOME/.gemini/config/skills/"; fi
if [ -d "$BK/agents" ]; then cp -R "$BK/agents/." "$HOME/.gemini/config/agents/"; fi
```

```powershell
$BK = "$env:USERPROFILE\.antigravity-kit-backup\20261006-120000"
$Skills = "$env:USERPROFILE\.gemini\config\skills"
$Agents = "$env:USERPROFILE\.gemini\config\agents"
New-Item -ItemType Directory -Path $Skills, $Agents -Force | Out-Null
if (Test-Path -LiteralPath "$BK\skills") {
    Get-ChildItem -LiteralPath "$BK\skills" -Force | Copy-Item -Destination $Skills -Recurse -Force
}
if (Test-Path -LiteralPath "$BK\agents") {
    Get-ChildItem -LiteralPath "$BK\agents" -Force | Copy-Item -Destination $Agents -Recurse -Force
}
```

Revisa los archivos recuperados y recarga el host siguiendo el smoke. Esta
restauración manual de skills **y** agentes no retira archivos añadidos después
ni recupera elementos sin respaldo (por ejemplo, tras `--force`/`-Force`).

## Desinstalar

Los instaladores no traen un modo de desinstalación automática: borrar en el
`HOME` del usuario es irreversible y el destino puede contener skills propias
junto a las del kit. El procedimiento es manual y explícito.

Primero revisa qué hay instalado y qué declara el manifest:

```bash
python3 tools/install_preflight.py --platform kiro --check-installed \
  --skills-dest ~/.kiro/skills --agents-dest ~/.kiro/agents
```

Lo que aparezca como *no declarado en el manifest* **no** pertenece al kit
(o es de una versión anterior): decide caso por caso.

Para retirar solo lo que el kit instaló, lista los nombres y bórralos tras
revisarlos. Con Kiro:

```bash
# 1. Ver qué se borraría (no borra nada)
python3 -c "import json;print('\n'.join(json.load(open('canonical/manifest.json'))['skills']))"

# 2. Borrar las skills del kit, una vez revisada la lista
for s in $(python3 -c "import json;print(' '.join(json.load(open('canonical/manifest.json'))['skills']))"); do
  rm -rf ~/.kiro/skills/"$s"
done

# 3. Borrar los agentes del kit
for a in ~/.kiro/agents/*.md; do echo "$a"; done   # revisa antes de borrar
```

Revisa siempre la lista del paso 1 antes de ejecutar el paso 2. Si tienes skills
propias con el mismo nombre que una del kit, respáldalas primero.

Alternativa sin borrar nada: restaura el backup previo a la primera instalación.

La carpeta `imports/` está en `.gitignore` (puede contener configuración local).

Herramienta relacionada: `tools/import_installed.py` (usada por el flujo de
importación).

El importador acepta únicamente archivos y directorios regulares del inventario.
Rechaza symlinks (internos o externos), junctions/puntos de reanálisis y archivos especiales
en los artefactos y sus rutas de origen; usa una ruta real sin enlaces ni `..`.
Valida y lee todos los artefactos antes de crear la instantánea, también en
`--dry-run`. Requiere un origen estable durante la lectura; no es un sandbox frente
a otro proceso que sustituya concurrentemente directorios. Los elementos ajenos al
inventario se ignoran sin seguirlos. No modifica la instalación ni promociona archivos.

## Actualizar el kit

Desde el directorio del nuevo release, repite el flujo de instalación:

```bash
python3 tools/render.py
python3 tools/validate.py
./scripts/install/<plataforma>.sh --dry-run
```

Antes de copiar, aplica [la guía de actualización](instalacion-recuperacion/actualizacion.md):
clasifica por archivo, resuelve colisiones y verifica el respaldo separado contra
los bytes previos. Solo después de aprobar ese preflight, ejecuta:

```bash
./scripts/install/<plataforma>.sh
# reiniciar la herramienta
```

## Seguridad

- No incluyas secretos, tokens ni credenciales en fuentes, adapters, generated o
  imports.
- Revisa siempre el dry-run si no estás seguro del destino.
- Los agentes de Git/release **exigen confirmación** antes de commit, push o tag;
  eso no sustituye tu criterio al instalar en una máquina compartida.
