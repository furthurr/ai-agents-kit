"""Tests for the installers, run against a throwaway HOME.

Every test copies the kit into a temporary directory, points ``HOME`` at another
temporary directory and runs the real installer. Nothing touches the developer's
actual installation.

Covered contracts (docs/mejoras.md P0.4):

* A complete install leaves every skill and agent of the manifest in place.
* Missing or partial ``generated/`` content aborts with a non-zero exit code and
  never prints a success line, including missing or altered nested references.
* The shared preflight verifies every expected installed file and SHA-256 before
  an installer reports success.
* ``--dry-run`` creates and modifies nothing.
* Re-running the installer is idempotent.
* The backup taken before overwriting can restore the previous state.

PowerShell installers are not exercised here: ``pwsh`` is not available on every
development machine. Static parity is checked here; Antigravity's real Windows
execution is covered separately by test_antigravity_install.py and its CI job.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Windows can default stdout to cp1252; the progress markers use UTF-8.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# Per platform: installer name, skills destination, agents destination, backup root.
PLATFORMS = {
    "copilot": (".copilot/skills", ".copilot/agents", ".copilot-backup"),
    "opencode": (".config/opencode/skills", ".config/opencode/agent", ".opencode-kit-backup"),
    "kiro": (".kiro/skills", ".kiro/agents", ".kiro-kit-backup"),
    "claude": (".claude/skills", ".claude/agents", ".claude-kit-backup"),
    "pi": (".pi/agent/skills", ".pi/agent/prompts", ".pi-kit-backup"),
    "antigravity": (".gemini/config/skills", ".gemini/config/agents", ".antigravity-kit-backup"),
    "codex": (".agents/skills", ".codex/agents", ".codex-kit-backup"),
}

# Directories the kit needs in order to render, validate and install.
COPIED = ("canonical", "adapters", "tools", "scripts", "generated")

SUCCESS_MARKERS = ("Instalación completada", "Restauración completada")

PASSED = 0
FAILED = 0


def ok(msg: str) -> None:
    global PASSED
    PASSED += 1
    print(f"  \033[32m\u2713\033[0m {msg}")


def fail(msg: str, detail: str = "") -> None:
    global FAILED
    FAILED += 1
    print(f"  \033[31m\u2717\033[0m {msg}")
    if detail:
        for line in detail.strip().splitlines():
            print(f"      {line}")


def check(condition: bool, msg: str, detail: str = "") -> None:
    ok(msg) if condition else fail(msg, detail)


def manifest() -> dict:
    return json.loads((ROOT / "canonical" / "manifest.json").read_text(encoding="utf-8"))


def agent_filenames(platform: str, agents: list[str]) -> list[str]:
    names = []
    if platform == "codex":
        return names
    for agent_id in agents:
        adapter = ROOT / "adapters" / platform / "agents" / f"{agent_id}.json"
        names.append(json.loads(adapter.read_text(encoding="utf-8"))["filename"])
    return names


def build_repo(base: Path) -> Path:
    """Copy the parts of the kit an installer needs into an isolated repo."""
    repo = base / "kit"
    repo.mkdir()
    for name in COPIED:
        source = ROOT / name
        if source.is_dir():
            shutil.copytree(source, repo / name, ignore=shutil.ignore_patterns("__pycache__"))
    return repo


def run_installer(
    repo: Path,
    home: Path,
    platform: str,
    *args: str,
    config_dir: Path | None = None,
    extra_path: Path | None = None,
):
    """Run an installer with an isolated HOME and a deterministic XDG path."""
    env = dict(os.environ)
    env["HOME"] = str(home)
    env["USERPROFILE"] = str(home)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    # opencode falls back to $HOME/.config only when XDG_CONFIG_HOME is unset.
    env.pop("XDG_CONFIG_HOME", None)
    env.pop("CLAUDE_CONFIG_DIR", None)
    env.pop("PI_CODING_AGENT_DIR", None)
    env.pop("CODEX_HOME", None)
    if config_dir is not None:
        env["CLAUDE_CONFIG_DIR"] = str(config_dir)
    if extra_path is not None:
        env["PATH"] = str(extra_path) + os.pathsep + env.get("PATH", "")
    return subprocess.run(
        ["bash", str(repo / "scripts" / "install" / f"{platform}.sh"), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
    )


def run_check_installed(repo: Path, platform: str, skills_dest: Path, agents_dest: Path):
    return subprocess.run(
        [
            sys.executable,
            str(repo / "tools" / "install_preflight.py"),
            "--platform",
            platform,
            "--check-installed",
            "--skills-dest",
            str(skills_dest),
            "--agents-dest",
            str(agents_dest),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
    )


def installed_paths(home: Path, platform: str) -> tuple[Path, Path]:
    skills_rel, agents_rel, _ = PLATFORMS[platform]
    return home / skills_rel, home / agents_rel


def missing_artifacts(home: Path, platform: str) -> list[str]:
    data = manifest()
    skills_dest, agents_dest = installed_paths(home, platform)
    expected_skills = data["skills"] + ([f"mas-{agent}" for agent in data["agents"]] if platform == "codex" else [])
    missing = [
        skill for skill in expected_skills if not (skills_dest / skill / "SKILL.md").is_file()
    ]
    missing += [
        name
        for name in agent_filenames(platform, data["agents"])
        if not (agents_dest / name).is_file()
    ]
    return missing


def claims_success(result) -> bool:
    return any(marker in result.stdout for marker in SUCCESS_MARKERS)


def entries_under(path: Path) -> list[Path]:
    return [child for child in path.rglob("*")] if path.is_dir() else []


# ---------------------------------------------------------------------------
# 1. A complete installation installs everything the manifest declares
# ---------------------------------------------------------------------------
def test_install_completo() -> None:
    print("\n\033[1m[1] Instalación completa\033[0m")
    data = manifest()
    for platform in PLATFORMS:
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            repo = build_repo(base)
            home = base / "home"
            home.mkdir()
            result = run_installer(repo, home, platform)
            check(result.returncode == 0, f"{platform}: exit 0", result.stderr)
            missing = missing_artifacts(home, platform)
            check(
                not missing,
                f"{platform}: instala {len(data['skills'])} skills y "
                f"{len(data['agents'])} agentes",
                "faltan: " + ", ".join(missing) if missing else "",
            )


# ---------------------------------------------------------------------------
# 2. Missing generated/ must abort, not report success
# ---------------------------------------------------------------------------
def test_falla_si_falta_generated() -> None:
    print("\n\033[1m[2] Falla temprano si falta generated/\033[0m")
    for platform in PLATFORMS:
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            repo = build_repo(base)
            shutil.rmtree(repo / "generated" / platform)
            home = base / "home"
            home.mkdir()
            result = run_installer(repo, home, platform)
            check(result.returncode != 0, f"{platform}: exit distinto de cero", result.stdout)
            check(
                not claims_success(result),
                f"{platform}: no declara la instalación completada",
                result.stdout,
            )


# ---------------------------------------------------------------------------
# 3. Partial content must abort too
# ---------------------------------------------------------------------------
def test_falla_si_falta_una_skill() -> None:
    print("\n\033[1m[3] Falla si el contenido está incompleto\033[0m")
    victim = manifest()["skills"][0]
    for platform in PLATFORMS:
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            repo = build_repo(base)
            shutil.rmtree(repo / "generated" / platform / "skills" / victim)
            home = base / "home"
            home.mkdir()
            result = run_installer(repo, home, platform)
            check(
                result.returncode != 0,
                f"{platform}: rechaza una instalación sin '{victim}'",
                result.stdout,
            )
            check(
                not claims_success(result),
                f"{platform}: no declara éxito con contenido incompleto",
                result.stdout,
            )


def test_origen_rechaza_referencia_anidada_incompleta_o_alterada() -> None:
    print("\n\033[1m[3b] Preflight rechaza recursos anidados ausentes o alterados\033[0m")
    relative = Path("skills/documentation-orchestrator/references/handoff.md")
    for platform in PLATFORMS:
        for mutation in ("missing", "modified"):
            with tempfile.TemporaryDirectory() as temporary:
                base = Path(temporary)
                repo = build_repo(base)
                reference = repo / "generated" / platform / relative
                if mutation == "missing":
                    reference.unlink()
                else:
                    reference.write_text("contenido alterado\n", encoding="utf-8")
                home = (base / "home").resolve()
                home.mkdir()
                result = run_installer(repo, home, platform)
                check(result.returncode != 0,
                      f"{platform}/{mutation}: falla antes de instalar la referencia")
                check(not claims_success(result),
                      f"{platform}/{mutation}: no declara la instalación completa")
                check(not entries_under(home),
                      f"{platform}/{mutation}: no escribe contenido parcial")


def test_destino_rechaza_referencia_anidada_ausente_o_alterada() -> None:
    print("\n\033[1m[3c] Postflight verifica bytes de recursos anidados\033[0m")
    relative = Path("documentation-orchestrator/references/handoff.md")
    for platform in PLATFORMS:
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            repo = build_repo(base)
            home = (base / "home").resolve()
            home.mkdir()
            result = run_installer(repo, home, platform)
            check(result.returncode == 0, f"{platform}: instala antes de probar el postflight", result.stderr)
            skills_dest, agents_dest = installed_paths(home, platform)
            target = skills_dest / relative
            original = target.read_bytes()

            target.unlink()
            missing_result = run_check_installed(repo, platform, skills_dest, agents_dest)
            check(missing_result.returncode != 0,
                  f"{platform}: postflight rechaza referencia ausente", missing_result.stderr)

            target.write_bytes(original + b"\nmodified\n")
            modified_result = run_check_installed(repo, platform, skills_dest, agents_dest)
            check(modified_result.returncode != 0,
                  f"{platform}: postflight rechaza referencia alterada", modified_result.stderr)


# ---------------------------------------------------------------------------
# 4. --dry-run must not create or modify anything
# ---------------------------------------------------------------------------
def test_dry_run_sin_efectos() -> None:
    print("\n\033[1m[4] --dry-run no escribe nada\033[0m")
    for platform in PLATFORMS:
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            repo = build_repo(base)
            home = base / "home"
            home.mkdir()
            result = run_installer(repo, home, platform, "--dry-run")
            check(result.returncode == 0, f"{platform}: exit 0 en dry-run", result.stderr)
            created = entries_under(home)
            check(
                not created,
                f"{platform}: no crea rutas bajo HOME",
                "creado: " + ", ".join(str(p.relative_to(home)) for p in created),
            )


# ---------------------------------------------------------------------------
# 5. Installing twice is idempotent
# ---------------------------------------------------------------------------
def test_actualizacion_idempotente() -> None:
    print("\n\033[1m[5] Actualización idempotente\033[0m")
    for platform in PLATFORMS:
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            repo = build_repo(base)
            home = base / "home"
            home.mkdir()
            run_installer(repo, home, platform)
            result = run_installer(repo, home, platform)
            check(result.returncode == 0, f"{platform}: segunda ejecución exit 0", result.stderr)
            missing = missing_artifacts(home, platform)
            check(
                not missing,
                f"{platform}: el destino sigue completo",
                "faltan: " + ", ".join(missing) if missing else "",
            )


def test_actualiza_orquestador_y_referencias_anteriores() -> None:
    """Update stale installed profiles without touching the real user's HOME."""
    print("\n[5b] Actualiza agente documental, skill y referencias con backup")
    for platform in PLATFORMS:
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            repo = build_repo(base)
            home = base / "home"
            home.mkdir()
            skills_dest, agents_dest = installed_paths(home, platform)
            agent_name = "documentation-orchestrator.toml" if platform == "codex" else agent_filenames(platform, ["documentation-orchestrator"])[0]
            artifacts = [] if platform == "codex" else [(agents_dest / agent_name,
                          repo / "generated" / platform / "agents" / agent_name)]
            source_skill = repo / "generated" / platform / "skills/documentation-orchestrator"
            artifacts.extend((skills_dest / "documentation-orchestrator" / path.relative_to(source_skill), path)
                             for path in source_skill.rglob("*") if path.is_file())
            previous = b"PERFIL ANTERIOR: AGENTS.md bloqueado\n"
            for target, _ in artifacts:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(previous)
            # A consumer project may have its own profile. Global install must not overwrite it.
            local_profile = home / "consumer-project" / f".{platform}" / "agents" / agent_name
            local_profile.parent.mkdir(parents=True)
            local_profile.write_bytes(b"PERFIL LOCAL PERSONALIZADO\n")
            result = run_installer(repo, home, platform)
            check(result.returncode == 0 and claims_success(result),
                  f"{platform}: actualiza instalación anterior", result.stdout + result.stderr)
            for target, source in artifacts:
                check(target.read_bytes() == source.read_bytes(),
                      f"{platform}: actualiza bytes de {target.name}")
            postflight = run_check_installed(repo, platform, skills_dest, agents_dest)
            check(postflight.returncode == 0,
                  f"{platform}: postflight verifica hashes del destino", postflight.stderr)
            backup_root = home / PLATFORMS[platform][2]
            for target, _ in artifacts:
                check(any(path.read_bytes() == previous for path in backup_root.rglob(target.name) if path.is_file()),
                      f"{platform}: backup conserva {target.name}")
            result = run_installer(repo, home, platform)
            check(result.returncode == 0 and all(target.read_bytes() == source.read_bytes()
                                               for target, source in artifacts),
                  f"{platform}: actualización idempotente", result.stderr)
            check(local_profile.read_bytes() == b"PERFIL LOCAL PERSONALIZADO\n",
                  f"{platform}: no sobrescribe perfil de proyecto ajeno al destino")


# ---------------------------------------------------------------------------
# 6. The backup restores the previous state
# ---------------------------------------------------------------------------
def test_reemplaza_artefactos_gestionados() -> None:
    """Update a previously installed MAS profile; preserve unrelated files."""
    print("\n[5c] Actualización de artefactos MAS, con personalizados y extras")
    for platform in PLATFORMS:
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            repo = build_repo(base)
            home = base / "home"
            home.mkdir()
            first = run_installer(repo, home, platform)
            if first.returncode:
                fail(f"{platform}: preparación de perfil MAS", first.stderr)
                continue
            skills_dest, agents_dest = installed_paths(home, platform)
            objects = []
            for section, dest in (("agents", agents_dest), ("skills", skills_dest)):
                if platform == "codex" and section == "agents":
                    continue
                source = repo / "generated" / platform / section
                for item in sorted(source.rglob("*")):
                    if item.is_file():
                        rel = item.relative_to(source)
                        target = dest / rel
                        current = target.read_bytes()
                        same_metadata = section == "skills" and rel == Path("developer/SKILL.md")
                        previous = (bytes([current[0] ^ 1]) + current[1:]) if same_metadata \
                            else current + b"\nLOCAL MAS PERSONALIZADO\n"
                        target.write_bytes(previous)
                        if same_metadata:
                            source_stat = item.stat()
                            os.utime(target, ns=(source_stat.st_atime_ns, source_stat.st_mtime_ns))
                            assert target.stat().st_size == source_stat.st_size
                            assert target.stat().st_mtime_ns == source_stat.st_mtime_ns
                        objects.append(("prompts" if platform == "pi" and section == "agents" else section, rel, target, item, previous))
            extra = agents_dest / "usuario-propio.md"
            if platform == "codex":
                extra.parent.mkdir(parents=True, exist_ok=True)
            extra.write_text("AGENTE AJENO A MAS\n", encoding="utf-8")
            nested = skills_dest / "developer" / "notas-locales.txt"
            nested.write_text("RECURSO AJENO\n", encoding="utf-8")
            metadata = skills_dest / "developer" / ".DS_Store"
            metadata.write_bytes(b"METADATA AJENA\n")
            state = {target: previous for _, _, target, _, previous in objects}
            dry = run_installer(repo, home, platform, "--dry-run")
            check(dry.returncode == 0 and all(p.read_bytes() == data for p, data in state.items()),
                  f"{platform}: dry-run no toca personalizaciones", dry.stderr)
            result = run_installer(repo, home, platform)
            check(result.returncode == 0 and claims_success(result),
                  f"{platform}: actualización MAS sin forzar", result.stdout + result.stderr)
            check(all(target.is_file() and target.read_bytes() == source.read_bytes()
                      for _, _, target, source, _ in objects),
                  f"{platform}: {len(objects)} artefactos gestionados oficiales sustituidos")
            check(extra.is_file() and extra.read_text(encoding="utf-8") == "AGENTE AJENO A MAS\n"
                  and nested.is_file() and nested.read_text(encoding="utf-8") == "RECURSO AJENO\n"
                  and metadata.is_file() and metadata.read_bytes() == b"METADATA AJENA\n",
                  f"{platform}: agente y recurso ajenos intactos")
            backup_root = home / PLATFORMS[platform][2]
            backups = [path for path in backup_root.iterdir() if path.is_dir()] if backup_root.is_dir() else []
            check(any(all((backup / section / rel).is_file()
                          and (backup / section / rel).read_bytes() == previous
                          for section, rel, _, _, previous in objects)
                      for backup in backups),
                  f"{platform}: respaldo íntegro de personalizaciones")
            verified = run_check_installed(repo, platform, skills_dest, agents_dest)
            check(verified.returncode == 0,
                  f"{platform}: validador confirma hashes oficiales", verified.stderr)


def test_rollback_desde_backup() -> None:
    print("\n\033[1m[6] Rollback desde el backup\033[0m")
    for platform in PLATFORMS:
        skills_rel, _, backup_rel = PLATFORMS[platform]
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            repo = build_repo(base)
            home = base / "home"
            home.mkdir()

            # Seed a previous installation with a recognisable marker.
            victim = manifest()["skills"][0]
            previous = home / skills_rel / victim
            previous.mkdir(parents=True)
            (previous / "SKILL.md").write_text("VERSION ANTERIOR\n", encoding="utf-8")

            result = run_installer(repo, home, platform)
            check(result.returncode == 0, f"{platform}: instala sobre lo previo", result.stderr)

            overwritten = (previous / "SKILL.md").read_text(encoding="utf-8")
            check(
                "VERSION ANTERIOR" not in overwritten,
                f"{platform}: sobrescribe la versión anterior",
            )

            backup_root = home / backup_rel
            copies = list(backup_root.rglob(f"{victim}/SKILL.md")) if backup_root.is_dir() else []
            preserved = [
                path for path in copies if "VERSION ANTERIOR" in path.read_text(encoding="utf-8")
            ]
            check(
                bool(preserved),
                f"{platform}: el backup conserva la versión anterior",
                f"buscado en {backup_root}",
            )

            if preserved:
                shutil.copy(preserved[0], previous / "SKILL.md")
                restored = (previous / "SKILL.md").read_text(encoding="utf-8")
                check(
                    "VERSION ANTERIOR" in restored,
                    f"{platform}: la restauración recupera el estado previo",
                )


# ---------------------------------------------------------------------------
# 7. Claude Code respects CLAUDE_CONFIG_DIR
# ---------------------------------------------------------------------------
def test_claude_config_dir() -> None:
    print("\n\033[1m[7] Claude Code respeta CLAUDE_CONFIG_DIR\033[0m")
    data = manifest()
    with tempfile.TemporaryDirectory() as temporary:
        base = Path(temporary)
        repo = build_repo(base)
        home = base / "home"
        home.mkdir()
        config_dir = base / "custom-claude"
        result = run_installer(repo, home, "claude", config_dir=config_dir)
        check(result.returncode == 0, "claude: exit 0 con CLAUDE_CONFIG_DIR", result.stderr)
        check(
            all((config_dir / "skills" / skill / "SKILL.md").is_file() for skill in data["skills"]),
            "claude: instala skills en CLAUDE_CONFIG_DIR",
        )
        check(
            all((config_dir / "agents" / name).is_file() for name in agent_filenames("claude", data["agents"])),
            "claude: instala agentes en CLAUDE_CONFIG_DIR",
        )
        check(not (home / ".claude").exists(), "claude: no crea ~/.claude cuando se define CLAUDE_CONFIG_DIR")


# ---------------------------------------------------------------------------
# 7b. Host compatibility warnings do not break old installations
# ---------------------------------------------------------------------------
def write_fake_host(directory: Path, name: str, body: str) -> None:
    path = directory / name
    path.write_text("#!/bin/sh\n" + body, encoding="utf-8")
    path.chmod(0o755)


def test_avisos_compatibilidad_host() -> None:
    print("\n\033[1m[7b] Avisos de compatibilidad sin romper hosts antiguos\033[0m")
    if sys.platform == "win32":
        print("  (omitido: ejecutables POSIX falsos)")
        return

    with tempfile.TemporaryDirectory() as temporary:
        base = Path(temporary)
        repo = build_repo(base)
        bin_dir = base / "fake-bin"
        bin_dir.mkdir()
        write_fake_host(
            bin_dir,
            "kiro-cli",
            'if [ "$1" = "--version" ]; then echo "kiro-cli 2.37.1"; exit 0; fi\n'
            'if [ "$1" = "settings" ]; then echo "No value associated with chat.agentEngine" >&2; exit 1; fi\n'
            'exit 0\n',
        )
        home = base / "home"
        home.mkdir()
        result = run_installer(repo, home, "kiro", extra_path=bin_dir)
        check(result.returncode == 0 and claims_success(result),
              "kiro: la CLI 2.37 con V2 no bloquea la instalación", result.stderr)
        check("chat.agentEngine v3" in result.stdout + result.stderr,
              "kiro: indica cómo activar el motor V3")
        check("no se cargarán" in result.stdout + result.stderr,
              "kiro: advierte de que los .md no se cargan en V2")

        strict_home = base / "strict-home"
        strict_home.mkdir()
        strict = run_installer(repo, strict_home, "kiro", "--strict-host", extra_path=bin_dir)
        check(strict.returncode != 0,
              "kiro: --strict-host aborta con motor V2", strict.stdout)
        check(not claims_success(strict),
              "kiro: --strict-host no declara instalación completa")
        check(not entries_under(strict_home),
              "kiro: --strict-host no escribe nada antes de abortar")

    with tempfile.TemporaryDirectory() as temporary:
        base = Path(temporary)
        repo = build_repo(base)
        bin_dir = base / "fake-bin"
        bin_dir.mkdir()
        write_fake_host(
            bin_dir,
            "opencode",
            'if [ "$1" = "--version" ]; then echo "opencode 2.2.7"; exit 0; fi\nexit 0\n',
        )
        home = base / "home"
        home.mkdir()
        result = run_installer(repo, home, "opencode", extra_path=bin_dir)
        check(result.returncode == 0 and claims_success(result),
              "opencode: OpenCode 2.x sigue instalando el formato V1", result.stderr)
        check("V2 lo traduce" in result.stdout + result.stderr,
              "opencode: explica la compatibilidad V1 en V2")
        check("temperature" in result.stdout + result.stderr,
              "opencode: advierte de que temperature no se aplica en V2")


# ---------------------------------------------------------------------------
# 8. bash and PowerShell installers stay in parity (static check)
# ---------------------------------------------------------------------------
def test_paridad_bash_powershell() -> None:
    """The PowerShell installers cannot be executed on every machine.

    Their contract is therefore enforced statically, so a fix applied to the bash
    side cannot silently skip its PowerShell counterpart.
    """
    print("\n\033[1m[8] Paridad bash / PowerShell (estático)\033[0m")
    for platform in PLATFORMS:
        for ext in ("sh", "ps1"):
            path = ROOT / "scripts" / "install" / f"{platform}.{ext}"
            rel = path.relative_to(ROOT)
            if not path.is_file():
                fail(f"{rel}: no existe")
                continue
            content = path.read_text(encoding="utf-8")
            check("install_preflight" in content, f"{rel}: delega en install_preflight.py")
            check(
                f"--platform {platform}" in content,
                f"{rel}: pasa --platform {platform}",
            )
            check("--check-source" in content, f"{rel}: valida el origen antes de escribir")
            check(
                "--check-installed" in content,
                f"{rel}: verifica el destino antes de declarar éxito",
            )
            # -printf is a GNU extension missing from the find shipped with macOS.
            check("-printf" not in content, f"{rel}: sin extensiones GNU de find")
            for flag in ("--migrate-retired-agents", "--approve-retired-file", "--approve-retired-sha256", "--validate-migration"):
                check(flag in content, f"{rel}: delega {flag} en Python")
            if platform in {"kiro", "opencode"}:
                check("host_compat.py" in content, f"{rel}: comprueba la versión del host")
            if platform == "kiro":
                strict_flag = "--strict-host" if ext == "sh" else "StrictHost"
                check(strict_flag in content, f"{rel}: permite abortar con host incompatible")


def main() -> int:
    print("\033[1mTests de instalación (HOME temporal)\033[0m")
    if sys.platform == "win32":
        print("\nLos instaladores bash no se ejecutan en Windows; se omiten [1]-[7].")
    else:
        test_install_completo()
        test_falla_si_falta_generated()
        test_falla_si_falta_una_skill()
        test_origen_rechaza_referencia_anidada_incompleta_o_alterada()
        test_destino_rechaza_referencia_anidada_ausente_o_alterada()
        test_dry_run_sin_efectos()
        test_actualizacion_idempotente()
        test_actualiza_orquestador_y_referencias_anteriores()
        test_reemplaza_artefactos_gestionados()
        test_rollback_desde_backup()
        test_claude_config_dir()
        test_avisos_compatibilidad_host()
    test_paridad_bash_powershell()
    total = PASSED + FAILED
    print(f"\n{PASSED}/{total} pruebas correctas")
    return 0 if FAILED == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
