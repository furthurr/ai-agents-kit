#!/usr/bin/env bash
#
# install-codex.sh — Instala las skills de este repo en Codex.
#
# A diferencia de install.sh (que apunta a GitHub Copilot en ~/.copilot/), este
# script instala en las rutas globales de codex:
#   generated/codex/skills/  ->  ~/.agents/skills/
#   generated/codex/agents/  ->  solo referencia experimental; no se copia
#
# Los artefactos se generan desde canonical/ y adapters/codex/ mediante
# tools/render.py. No se instalan fuentes editables ni overlays.
#
# Antes de sobrescribir, respalda lo existente (salvo --force).
#
# Uso:
#   --migrate-retired-agents: retirada opt-in con backup obligatorio.
#   --approve-retired-file RUTA --approve-retired-sha256 SHA: repetibles, ruta exacta.
#   --additional-agents-dest RUTA: destino local adicional para migración explícita.
#   ./scripts/install/codex.sh              # instala con backup de lo previo
#   ./scripts/install/codex.sh --force      # instala sin crear backup
#   ./scripts/install/codex.sh --dry-run    # muestra lo que haría, sin copiar nada
#
set -euo pipefail

# --- Configuración ---
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
TIMESTAMP="$(date +%Y%m%d-%H%M%S)"
FORCE=0
DRY_RUN=0
MIGRATE=0
MIGRATION_ARGS=(--backup-root "$HOME/.codex-kit-backup")

while [ "$#" -gt 0 ]; do
  arg="$1"; shift
  case "$arg" in
    --force)   FORCE=1 ;;
    --dry-run) DRY_RUN=1 ;;
    --migrate-retired-agents) MIGRATE=1 ;;
    --approve-retired-file|--approve-retired-sha256|--additional-agents-dest)
      [ "$#" -gt 0 ] || { echo "Falta valor para $arg" >&2; exit 2; }
      MIGRATION_ARGS+=("$arg" "$1"); shift ;;
    -h|--help)
      grep '^#' "$0" | sed 's/^# \{0,1\}//' | sed '/^!/d'
      exit 0
      ;;
    *) echo "Argumento desconocido: $arg" >&2; exit 2 ;;
  esac
done

# --- Colores ---
if [ -t 1 ]; then
  BOLD="\033[1m"; GREEN="\033[32m"; YELLOW="\033[33m"; BLUE="\033[34m"; RED="\033[31m"; RESET="\033[0m"
else
  BOLD=""; GREEN=""; YELLOW=""; BLUE=""; RED=""; RESET=""
fi
info()  { printf "${BLUE}➜${RESET} %b\n" "$1"; }
ok()    { printf "${GREEN}✓${RESET} %b\n" "$1"; }
warn()  { printf "${YELLOW}⚠${RESET} %b\n" "$1"; }
err()   { printf "${RED}✗${RESET} %b\n" "$1" >&2; }

# --- Rutas ---
CODEX_PROFILE="${CODEX_HOME:-$HOME/.codex}"
SKILLS_DEST="$HOME/.agents/skills"
AGENTS_DEST="$CODEX_PROFILE/agents"
BACKUP_ROOT=""

SKILLS_SRC="$REPO_ROOT/generated/codex/skills"

# --- Preflight compartido ---
# tools/install_preflight.py define qué significa "instalación completa" para
# todos los instaladores, tomando canonical/manifest.json como fuente de verdad.
PYTHON=""
for candidate in python3 python; do
  if command -v "$candidate" >/dev/null 2>&1; then PYTHON="$candidate"; break; fi
done

preflight() {
  if [ -z "$PYTHON" ]; then
    err "Se requiere Python 3 para verificar la instalación."
    return 1
  fi
  "$PYTHON" "$REPO_ROOT/tools/install_preflight.py" --platform codex "$@"
}

# --- Copia con exclusión de basura ---
copy_tree() {  # $1=origen $2=destino
  if command -v rsync >/dev/null 2>&1; then
    rsync -ac --exclude='.DS_Store' "$1/" "$2/"
  else
    mkdir -p "$2"
    cp -R "$1/." "$2/"
  fi
}

backup_item() {  # $1=ruta existente $2=subcarpeta-etiqueta
  [ "$FORCE" -eq 1 ] && return 0
  local path="$1" label="$2"
  [ -e "$path" ] || return 0
  if [ -z "$BACKUP_ROOT" ]; then
    mkdir -p "$HOME/.codex-kit-backup"
    BACKUP_ROOT=$(mktemp -d "$HOME/.codex-kit-backup/$TIMESTAMP-XXXXXXXX")
  fi
  mkdir -p "$BACKUP_ROOT/$label"
  cp -R "$path" "$BACKUP_ROOT/$label/"
  warn "backup: $(basename "$path") -> $BACKUP_ROOT/$label/"
}

# --- Instalar skills de un directorio origen ---
install_skills_from() {  # $1=dir origen
  local base="$1" src name dest
  [ -d "$base" ] || return 0
  for src in "$base"/*/; do
    [ -d "$src" ] || continue
    name="$(basename "$src")"
    dest="$SKILLS_DEST/$name"
    if [ "$DRY_RUN" -eq 1 ]; then
      printf "    (dry-run) skill %s -> %s\n" "$name" "$dest"
      continue
    fi
    backup_item "$dest" "skills"
    copy_tree "$src" "$dest"
    ok "skill: $name"
  done
}

# --- Instalar skills generadas ---
install_skills() {
  if [ ! -d "$SKILLS_SRC" ]; then
    err "No existe $SKILLS_SRC"; exit 1
  fi
  info "Instalando ${BOLD}skills${RESET} -> $SKILLS_DEST"
  if [ "$DRY_RUN" -eq 0 ]; then mkdir -p "$SKILLS_DEST"; fi
  install_skills_from "$SKILLS_SRC"
}


echo
printf "${BOLD}== Instalación de skills en Codex ==${RESET}\n"
echo
[ "$DRY_RUN" -eq 1 ] && warn "Modo --dry-run: no se copiará nada."
[ "$FORCE" -eq 1 ]   && warn "Modo --force: omite backup de sobrescritura vigente; retirada siempre con backup."

# Verificar el origen antes de tocar el destino: una instalación incompleta es
# peor que ninguna, porque se manifiesta como un agente que ignora su alcance.
VALIDATION_ARGS=(--agents-dest "$AGENTS_DEST" --skills-dest "$SKILLS_DEST")
VALIDATION_ARGS+=(--migration-requested)
preflight --validate-migration "${VALIDATION_ARGS[@]}" "${MIGRATION_ARGS[@]}"
if ! preflight --check-source; then
  err "Instalación abortada. Regenera los artefactos: python3 tools/render.py"
  exit 1
fi

# El host puede escribir estado al consultar su versión; no hacerlo en dry-run.
if [ "$DRY_RUN" -eq 0 ]; then
  "$PYTHON" "$REPO_ROOT/tools/host_compat.py" --check codex || \
    warn "No se pudo comprobar la versión de Codex."
fi

install_skills
echo

if [ "$DRY_RUN" -eq 1 ]; then
  [ "$MIGRATE" -eq 0 ] || preflight --migrate-retired-agents --dry-run --agents-dest "$AGENTS_DEST" "${MIGRATION_ARGS[@]}"
  ok "Dry-run finalizado: no se escribió nada."
  exit 0
fi

if ! preflight --check-installed --skills-dest "$SKILLS_DEST" --agents-dest "$AGENTS_DEST"; then
  err "La instalación quedó incompleta; no se declara completada."
  exit 1
fi

[ "$MIGRATE" -eq 0 ] || preflight --migrate-retired-agents --skills-dest "$SKILLS_DEST" --agents-dest "$AGENTS_DEST" "${MIGRATION_ARGS[@]}"
ok "Instalación completada."
if [ "$FORCE" -eq 0 ] && [ -d "$BACKUP_ROOT" ]; then
  info "Backups del contenido previo en: $BACKUP_ROOT"
  info "Recuperación: docs/instalacion-recuperacion/restauracion.md; verifica el respaldo y $SKILLS_DEST. Trata las skills añadidas por separado."
fi
echo
info "Reinicia codex para que detecte las nuevas skills."
