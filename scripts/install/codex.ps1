<#
.SYNOPSIS
    Instala las skills de este repo en Codex (Windows).

.DESCRIPTION
    Equivalente en PowerShell de install-codex.sh. A diferencia de install.ps1
    (que apunta a GitHub Copilot en %USERPROFILE%\.copilot\), este script instala
    en las rutas globales de codex:
        generated\codex\skills\  ->  %USERPROFILE%\.agents\skills\
        generated\codex\agents\  ->  solo referencia experimental; no se copia

    CODEX_HOME es el directorio de configuración de Codex (por defecto, %USERPROFILE%\.codex).

    Los artefactos se generan desde canonical\ y adapters\codex\ mediante
    tools\render.py. No se instalan fuentes editables ni overlays.

    Antes de sobrescribir, respalda lo existente (salvo -Force).

    Nota: si usas codex dentro de WSL, la configuracion vive en el sistema de
    archivos de Linux; en ese caso ejecuta install-codex.sh dentro de WSL, no
    este script.

.PARAMETER Force
    Sobrescribe sin crear backup previo.

.PARAMETER DryRun
    Muestra lo que haria, sin copiar nada.

.EXAMPLE
    .\install-codex.ps1
    .\install-codex.ps1 -Force
    .\install-codex.ps1 -DryRun
#>
[CmdletBinding()]
param(
    [switch]$Force,
    [switch]$DryRun,
    [Alias("migrate-retired-agents")][switch]$MigrateRetiredAgents,
    [Alias("approve-retired-file")][string[]]$ApproveRetiredFile = @(),
    [Alias("approve-retired-sha256")][string[]]$ApproveRetiredSha256 = @(),
    [Alias("additional-agents-dest")][string[]]$AdditionalAgentsDest = @()
)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot  = Split-Path -Parent (Split-Path -Parent $ScriptDir)
$Timestamp = Get-Date -Format "yyyyMMdd-HHmmss"

# --- Rutas destino (skills personales compartidas; agentes respetan CODEX_HOME) ---
$CodexProfile = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $env:USERPROFILE ".codex" }
$SkillsDest = Join-Path $env:USERPROFILE ".agents\skills"
$AgentsDest = Join-Path $CodexProfile "agents"
$script:BackupRoot = $null

# --- Rutas origen ---
$SkillsSrc = Join-Path $RepoRoot "generated\codex\skills"

function Write-Info { param($m) Write-Host "-> $m" -ForegroundColor Blue }
function Write-Ok   { param($m) Write-Host "OK $m" -ForegroundColor Green }
function Write-Warn { param($m) Write-Host "!  $m" -ForegroundColor Yellow }
function Write-Err  { param($m) Write-Host "X  $m" -ForegroundColor Red }

# --- Preflight compartido ---
# tools\install_preflight.py define que significa "instalacion completa" para los
# todos los instaladores, tomando canonical\manifest.json como fuente de verdad.
$Python = $null
foreach ($candidate in @("python", "python3")) {
    if (Get-Command $candidate -ErrorAction SilentlyContinue) { $Python = $candidate; break }
}

function Invoke-Preflight {
    param([string[]]$Arguments)
    if (-not $Python) {
        Write-Err "Se requiere Python 3 para verificar la instalacion."
        return $false
    }
    $preflight = Join-Path $RepoRoot "tools\install_preflight.py"
    & $Python $preflight --platform codex @Arguments | Out-Host
    return ($LASTEXITCODE -eq 0)
}

# --- Copia el contenido de un arbol excluyendo basura de macOS (.DS_Store) ---
# Fusiona sin borrar lo previo (equivalente a rsync sin --delete / cp -R).
function Invoke-RetiredMigration {
    param([switch]$ValidateOnly)
    if (-not $Python) { exit 1 }
    $options = @("--agents-dest", $AgentsDest, "--skills-dest", $SkillsDest, "--backup-root", (Join-Path $env:USERPROFILE ".codex-kit-backup"))
    if ($ValidateOnly) {
        $options += "--validate-migration"
        $options += "--migration-requested"
    } else {
        $options += "--migrate-retired-agents"
        if ($DryRun) { $options += "--dry-run" }
    }
    foreach ($path in $ApproveRetiredFile) { $options += @("--approve-retired-file", $path) }
    foreach ($sha in $ApproveRetiredSha256) { $options += @("--approve-retired-sha256", $sha) }
    foreach ($dest in $AdditionalAgentsDest) { $options += @("--additional-agents-dest", $dest) }
    & $Python (Join-Path $RepoRoot "tools/install_preflight.py") --platform codex @options | Out-Host
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}
Invoke-RetiredMigration -ValidateOnly

function Copy-Tree {
    param([string]$Src, [string]$Dest)
    $srcFull = (Resolve-Path -LiteralPath $Src).Path
    Get-ChildItem -LiteralPath $srcFull -Recurse -Force -File |
        Where-Object { $_.Name -ne ".DS_Store" } |
        ForEach-Object {
            $rel = $_.FullName.Substring($srcFull.Length).TrimStart('\', '/')
            $target = Join-Path $Dest $rel
            $targetDir = Split-Path -Parent $target
            if (-not (Test-Path -LiteralPath $targetDir)) {
                New-Item -ItemType Directory -Force -Path $targetDir | Out-Null
            }
            Copy-Item -LiteralPath $_.FullName -Destination $target -Force
        }
}

# --- Respalda una ruta existente antes de sobrescribir ---
function Backup-Item {
    param([string]$Path, [string]$Label)
    if ($Force) { return }
    if (-not (Test-Path -LiteralPath $Path)) { return }
    if (-not $script:BackupRoot) {
        $backupParent = Join-Path $env:USERPROFILE ".codex-kit-backup"
        New-Item -ItemType Directory -Force -Path $backupParent | Out-Null
        $candidate = Join-Path $backupParent "$Timestamp-$([Guid]::NewGuid().ToString('N'))"
        New-Item -ItemType Directory -Path $candidate | Out-Null
        $script:BackupRoot = $candidate
    }
    $backupPath = Join-Path $script:BackupRoot $Label
    New-Item -ItemType Directory -Force -Path $backupPath | Out-Null
    Copy-Item -LiteralPath $Path -Destination $backupPath -Recurse -Force
    Write-Warn "backup: $(Split-Path $Path -Leaf) -> $backupPath"
}

# --- Instala las skills (una subcarpeta por skill) de un directorio origen ---
function Install-SkillsFrom {
    param([string]$Base)
    if (-not (Test-Path -LiteralPath $Base)) { return }
    Get-ChildItem -LiteralPath $Base -Directory | ForEach-Object {
        $name = $_.Name
        $dest = Join-Path $SkillsDest $name
        if ($DryRun) {
            Write-Host "    (dry-run) skill $name -> $dest"
            return
        }
        Backup-Item -Path $dest -Label "skills"
        Copy-Tree -Src $_.FullName -Dest $dest
        Write-Ok "skill: $name"
    }
}

# --- Instala skills generadas ---
function Install-Skills {
    if (-not (Test-Path -LiteralPath $SkillsSrc)) {
        Write-Err "No existe $SkillsSrc"
        exit 1
    }
    Write-Info "Instalando skills -> $SkillsDest"
    if (-not $DryRun) { New-Item -ItemType Directory -Force -Path $SkillsDest | Out-Null }
    Install-SkillsFrom -Base $SkillsSrc
}


Write-Host ""
Write-Host "== Instalacion de skills en Codex ==" -ForegroundColor White
Write-Host ""

if ($DryRun) { Write-Warn "Modo -DryRun: no se copiara nada." }
if ($Force)  { Write-Warn "Modo -Force: omite backup de sobrescritura vigente; retirada siempre con backup." }

# Verificar el origen antes de tocar el destino: una instalacion incompleta es
# peor que ninguna, porque se manifiesta como un agente que ignora su alcance.
if (-not (Invoke-Preflight @("--check-source"))) {
    Write-Err "Instalacion abortada. Regenera los artefactos: python tools\render.py"
    exit 1
}

if (-not $DryRun) {
    & $Python (Join-Path $RepoRoot "tools/host_compat.py") --check codex | Out-Host
}

Install-Skills
Write-Host ""

if ($DryRun) {
    if ($MigrateRetiredAgents) { Invoke-RetiredMigration }
    Write-Ok "Dry-run finalizado: no se escribio nada."
    exit 0
}

if (-not (Invoke-Preflight @("--check-installed", "--skills-dest", $SkillsDest, "--agents-dest", $AgentsDest))) {
    Write-Err "La instalacion quedo incompleta; no se declara completada."
    exit 1
}

if ($MigrateRetiredAgents) { Invoke-RetiredMigration }
Write-Ok "Instalacion completada."
if (-not $Force -and $BackupRoot -and (Test-Path -LiteralPath $BackupRoot)) {
    Write-Info "Backups del contenido previo en: $BackupRoot"
    Write-Info "Recuperacion: docs/instalacion-recuperacion/restauracion.md; verifica el respaldo y $SkillsDest. Trata las skills anadidas por separado."
}
Write-Host ""
Write-Info "Reinicia codex para que detecte las nuevas skills."
