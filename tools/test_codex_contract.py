#!/usr/bin/env python3
"""Codex distribution and isolated native-shell install contract; no LLM calls."""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
import render
from test_antigravity_install import prepare_shell_profile, snapshot, WINDOWS, SHELL

try:
    import tomllib
except ImportError:  # Python 3.10 distribution CI uses deterministic render checks.
    tomllib = None

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = json.loads((ROOT / "canonical/manifest.json").read_text(encoding="utf-8"))


class CodexContract(unittest.TestCase):
    def test_native_toml_agents_and_skills(self):
        generated = ROOT / "generated/codex"
        self.assertIn("codex", MANIFEST["platforms"])
        self.assertEqual({p.stem for p in (generated / "agents").glob("*.toml")}, set(MANIFEST["agents"]))
        self.assertEqual({p.parent.name for p in (generated / "skills").glob("*/SKILL.md")}, set(render.platform_skills(MANIFEST, "codex")))
        config = json.loads((ROOT / "adapters/codex/platform.json").read_text(encoding="utf-8"))
        substitutions = {**render.shared_substitutions(), **config["substitutions"]}
        for agent in MANIFEST["agents"]:
            with self.subTest(agent=agent):
                adapter = json.loads((ROOT / "adapters/codex/agents" / f"{agent}.json").read_text(encoding="utf-8"))
                metadata = adapter["frontmatter"]
                self.assertEqual(set(metadata), {"name", "description"})
                self.assertEqual(metadata["name"], agent)
                body = render.substitute((ROOT / "canonical/agents" / f"{agent}.md").read_text(encoding="utf-8"), substitutions, agent) + adapter["body_suffix"]
                actual = (generated / "agents" / adapter["filename"]).read_text(encoding="utf-8")
                self.assertEqual(actual, render.agent_document("codex", metadata, body))
                if tomllib:
                    parsed = tomllib.loads(actual)
                    self.assertEqual(parsed, {**metadata, "developer_instructions": body})
                self.assertIn("heredas sandbox y aprobaciones del padre", body)
                role = generated / "skills" / f"mas-{agent}" / "SKILL.md"
                canonical_body = render.substitute((ROOT / "canonical/agents" / f"{agent}.md").read_text(encoding="utf-8"), {**substitutions, "{{sdd_agent}}": "$mas-sdd"}, agent)
                self.assertEqual(role.read_text(encoding="utf-8"), render.codex_role_skill(agent, metadata["description"], canonical_body))
                self.assertEqual((role.parent / "agents/openai.yaml").read_text(encoding="utf-8"),
                                 f'interface:\n  display_name: "MAS {agent}"\n'
                                 '  short_description: "Selecciona el rol MAS"\n'
                                 'policy:\n  allow_implicit_invocation: false\n')
        for skill in MANIFEST["skills"]:
            source = ROOT / "canonical/skills" / skill
            target = generated / "skills" / skill
            for resource in source.rglob("*"):
                if resource.is_file() and resource.name != "SKILL.md":
                    self.assertEqual(resource.read_bytes(), (target / resource.relative_to(source)).read_bytes())

    def test_install_backup_import_and_profile_isolation(self):
        self.assertTrue(SHELL, "Native shell required")
        with tempfile.TemporaryDirectory(prefix="mas codex ") as tmp:
            home = Path(tmp).resolve() / "home"
            home.mkdir()
            profile = Path(tmp).resolve() / "custom codex profile"
            profile.mkdir()
            skills = home / ".agents/skills"
            agents = profile / "agents"
            agents.mkdir()
            (agents / "unrelated.toml").write_text("unrelated", encoding="utf-8")
            (agents / "architecture.toml").write_text("personal subagent, not a retired MAS agent", encoding="utf-8")
            (profile / "config.toml").write_text("# do not modify", encoding="utf-8")
            (agents / "developer.toml").write_text("old managed agent", encoding="utf-8")
            (skills / "developer").mkdir(parents=True)
            (skills / "developer/SKILL.md").write_text("old managed skill", encoding="utf-8")
            (skills / "developer/custom.txt").write_text("unrelated resource", encoding="utf-8")
            env = {**os.environ, "HOME": str(home), "USERPROFILE": str(home),
                   "CODEX_HOME": str(profile), "PYTHONDONTWRITEBYTECODE": "1",
                   "PYTHONIOENCODING": "utf-8"}
            prepare_shell_profile(home, env, WINDOWS)
            script = ROOT / "scripts/install" / ("codex.ps1" if WINDOWS else "codex.sh")
            cmd = [SHELL, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File", str(script)] if WINDOWS else [SHELL, str(script)]
            before = snapshot(Path(tmp))
            result = subprocess.run(cmd + (["-DryRun"] if WINDOWS else ["--dry-run"]), env=env, capture_output=True, text=True, timeout=120)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(snapshot(Path(tmp)), before)
            result = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=120)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            for section, dest in (("skills", skills),):
                source = ROOT / "generated/codex" / section
                for path in source.rglob("*"):
                    if path.is_file():
                        self.assertEqual(path.read_bytes(), (dest / path.relative_to(source)).read_bytes())
            self.assertEqual((profile / "config.toml").read_text(), "# do not modify")
            self.assertEqual((agents / "unrelated.toml").read_text(), "unrelated")
            self.assertEqual((agents / "architecture.toml").read_text(), "personal subagent, not a retired MAS agent")
            self.assertEqual((skills / "developer/custom.txt").read_text(), "unrelated resource")
            backups = list((home / ".codex-kit-backup").iterdir())
            self.assertEqual(len(backups), 1)
            self.assertEqual((agents / "developer.toml").read_text(), "old managed agent")
            self.assertFalse((backups[0] / "agents").exists())
            self.assertEqual({p.name for p in agents.iterdir()}, {"developer.toml", "architecture.toml", "unrelated.toml"})
            self.assertEqual((backups[0] / "skills/developer/SKILL.md").read_text(), "old managed skill")
            (skills / "developer/SKILL.md").write_text("second unique state", encoding="utf-8")
            result = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=120)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            all_backups = list((home / ".codex-kit-backup").iterdir())
            self.assertEqual(len(all_backups), 2)
            self.assertEqual({(p / "skills/developer/SKILL.md").read_text() for p in all_backups}, {"old managed skill", "second unique state"})
            self.assertEqual((agents / "developer.toml").read_text(), "old managed agent")
            # Codex never had a legacy distribution: explicit retirement is a no-op.
            flags = ["-MigrateRetiredAgents", "-Force"] if WINDOWS else ["--migrate-retired-agents", "--force"]
            result = subprocess.run(cmd + flags, env=env, capture_output=True, text=True, timeout=120)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual((agents / "architecture.toml").read_text(), "personal subagent, not a retired MAS agent")
            # A linked (or non-directory) CODEX_HOME is not an installation destination.
            unused_profile = Path(tmp).resolve() / "unused-profile"
            if WINDOWS:
                unused_profile.write_text("not a directory", encoding="utf-8")
            else:
                unused_profile.symlink_to(profile, target_is_directory=True)
            unused_env = {**env, "CODEX_HOME": str(unused_profile)}
            old_profile = snapshot(profile)
            for flags in (["-DryRun"] if WINDOWS else ["--dry-run"], []):
                result = subprocess.run(cmd + flags, env=unused_env, capture_output=True, text=True, timeout=120)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertEqual(snapshot(profile), old_profile)
            # Unlike CODEX_HOME, the real backup destination must be checked before writes.
            blocked_home = Path(tmp).resolve() / "blocked_home"
            blocked_home.mkdir()
            (blocked_home / ".codex-kit-backup").write_text("not a directory", encoding="utf-8")
            blocked_env = {**env, "HOME": str(blocked_home), "USERPROFILE": str(blocked_home)}
            prepare_shell_profile(blocked_home, blocked_env, WINDOWS)
            before = snapshot(blocked_home)
            for flags in (["-DryRun"] if WINDOWS else ["--dry-run"], []):
                rejected = subprocess.run(cmd + flags, env=blocked_env, capture_output=True, text=True, timeout=120)
                self.assertNotEqual(rejected.returncode, 0, rejected.stdout + rejected.stderr)
                self.assertEqual(snapshot(blocked_home), before)
            # Import dry-run must not write artifacts or access unrelated config.
            backup = ROOT / "scripts/backup" / ("codex.ps1" if WINDOWS else "codex.sh")
            cmd = [SHELL, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File", str(backup), "-DryRun"] if WINDOWS else [SHELL, str(backup), "--dry-run"]
            before = snapshot(Path(tmp))
            result = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=120)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(snapshot(Path(tmp)), before)
            bad_home = Path(tmp).resolve() / "bad_home"
            (bad_home / ".agents").mkdir(parents=True)
            (bad_home / ".agents/skills").write_text("not a directory", encoding="utf-8")
            bad_env = {**env, "HOME": str(bad_home), "USERPROFILE": str(bad_home)}
            rejected = subprocess.run(cmd + (["-DryRun"] if WINDOWS else ["--dry-run"]), env=bad_env, capture_output=True, text=True, timeout=120)
            self.assertNotEqual(rejected.returncode, 0, rejected.stdout + rejected.stderr)

    def test_rejects_unmanifested_source(self):
        with tempfile.TemporaryDirectory(prefix="mas-codex-source-") as tmp:
            import install_preflight as p
            source = Path(tmp).resolve() / "generated"
            shutil.copytree(ROOT / "generated/codex", source / "codex")
            old = p.GENERATED
            try:
                p.GENERATED = source
                self.assertFalse(p.check_source("codex", MANIFEST))
                rogue = source / "codex/skills/rogue/SKILL.md"
                rogue.parent.mkdir()
                rogue.write_text("unmanifested", encoding="utf-8")
                self.assertTrue(any("recurso no declarado" in x for x in p.check_source("codex", MANIFEST)))
                rogue.unlink()
                self.assertTrue(any("directorio no declarado" in x for x in p.check_source("codex", MANIFEST)))
            finally:
                p.GENERATED = old

if __name__ == "__main__":
    unittest.main(verbosity=2)
