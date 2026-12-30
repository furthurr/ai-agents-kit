<#
.SYNOPSIS
    Importa los artefactos declarados de Codex para revisión.
.DESCRIPTION
    No modifica canonical/, adapters/ ni generated/. Guarda una instantánea scoped
    en imports\codex\ para que sus cambios se revisen y promocionen explícitamente.
#>
[CmdletBinding()]
param([switch]$DryRun)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot  = Split-Path -Parent (Split-Path -Parent $ScriptDir)
$CodexProfile = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $env:USERPROFILE ".codex" }
$args = @("$RepoRoot\tools\import_installed.py", "codex", "--skills-dir", "$env:USERPROFILE\.agents\skills", "--agents-dir", (Join-Path $CodexProfile "agents"))
if ($DryRun) { $args += "--dry-run" }
& python @args
exit $LASTEXITCODE
