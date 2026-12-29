#!/usr/bin/env python3
"""Fixtures desechables para el punto de entrada opt-in de MAS 5.0.1."""

import contextlib
import importlib.util
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "docs/extra-tools/migracion-mas/migrar.py"
MARKERS = {
    ".navigator/ai-context.md": "# Navigator\n",
    ".navigator/module-map.json": "{}\n",
    ".architecture/01-overview.md": "# Arquitectura\n",
    ".architecture/02-context.md": "# Contexto\n",
    ".data/data-tech-debt.md": "# Datos\n",
    ".design/ui-tech-debt.md": "# Diseño\n",
    ".quality/quality-tech-debt.md": "# Calidad\n",
    ".security/security-tech-debt.md": "# Seguridad\n",
    ".sdd/specs/feature/requirements.md": "# Requisitos\n",
    ".sdd/specs/feature/tasks.md": "# Tareas\n",
    ".release/README.md": "# Releases\n- Esquema de versión: SemVer\n- Convención de tag: vX.Y.Z\n",
}


class MigrationTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="mas-501-", dir=os.environ.get("AI_AGENTS_TEST_TMP"))
        self.addCleanup(temp.cleanup)
        base = Path(temp.name).resolve()
        self.project = base / "proyecto"
        self.project.mkdir()
        self.backup = base / "respaldo"

    def write(self, name, content):
        path = self.project / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content.encode("utf-8"))

    def fixture(self, *domains):
        for name, content in MARKERS.items():
            if not domains or name.split("/")[0] in domains:
                self.write(name, content)

    def snapshot(self):
        return {path.relative_to(self.project).as_posix(): path.read_bytes() if path.is_file() else None
                for path in self.project.rglob("*")}

    def cli(self, *args, success=True):
        result = subprocess.run([sys.executable, "-B", str(SCRIPT), *map(str, args)], cwd=self.project,
                                env={**os.environ, "PYTHONIOENCODING": "utf-8"}, encoding="utf-8",
                                capture_output=True, timeout=30)
        self.assertEqual(result.returncode, 0 if success else 1, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def plan(self, *extra):
        before = self.snapshot()
        output = self.cli("inspect", "--backup", self.backup, *extra)
        self.assertEqual(self.snapshot(), before)
        return re.search(r"Plan verificado: ([0-9a-f]{64})", output)[1]

    def test_new_and_current_projects_are_noops(self):
        self.write("README.md", "# Proyecto nuevo\n")
        for current in (False, True):
            if current:
                self.write(".mas/architecture/README.md", "# Arquitectura\n")
            with self.subTest(current=current):
                before = self.snapshot()
                self.cli("inspect")
                self.cli("apply")
                self.assertEqual(self.snapshot(), before)

    def test_complete_migration_preserves_content_and_incoming_outgoing_links(self):
        self.fixture()
        self.write("README.md", "[Arquitectura](.architecture/01-overview.md#arquitectura)\r\n")
        self.write("docs/guia.md", "[contexto]: ../.navigator/ai-context.md 'Índice'\n[Ver][contexto]\n")
        self.write("src/app.py", "print('intacto')\n")
        self.write(".architecture/nota local.md", "# Local\n")
        self.write(".architecture/enlaces.md",
                   "[Local](<nota local.md>)\n[App](../src/app.py)\n"
                   "[Datos](../.data/data-tech-debt.md?modo=1#datos)\n"
                   "```md\n[Ejemplo](../src/no-existe.py)\n```\n")
        (self.project / ".architecture/vacio").mkdir()
        shutil.copytree(self.project, self.backup)
        before = self.snapshot()
        includes = ("--include", "README.md", "--include", "docs/guia.md")
        token = self.plan(*includes)
        self.assertEqual(token, self.plan(*includes))
        self.cli("apply", "--backup", self.backup, "--confirm", token, *includes)
        after = self.snapshot()
        for name, content in before.items():
            if name.startswith("."):
                new = ".mas/" + name[1:]
                self.assertNotIn(name, after)
                if name != ".architecture/enlaces.md":
                    self.assertEqual(after[new], content, new)
        self.assertEqual(after["src/app.py"], before["src/app.py"])
        self.assertEqual(after["README.md"], before["README.md"].replace(b".architecture/", b".mas/architecture/"))
        self.assertEqual(after["docs/guia.md"], before["docs/guia.md"].replace(b".navigator/", b".mas/navigator/"))
        self.assertEqual(after[".mas/architecture/enlaces.md"],
                         before[".architecture/enlaces.md"].replace(b"(../src/app.py)", b"(../../src/app.py)")
                         .replace(b"(../.data/", b"(../data/"))
        self.assertTrue(after[".mas/migracion-4x.jsonl"].endswith(b'{"estado": "completa"}\n')
                        or after[".mas/migracion-4x.jsonl"].endswith(b'{"estado": "completa"}\r\n'))
        self.cli("apply", "--backup", self.backup, "--confirm", token, *includes)
        self.assertEqual(self.snapshot(), after)

    def test_partial_migration_requires_verified_fresh_backup_and_confirmation(self):
        self.fixture(".quality")
        self.write(".quality/nota-no-versionada.md", "# Trabajo local\n")
        before = self.snapshot()
        self.assertIn("Falta verificar", self.cli("inspect"))
        self.assertEqual(self.snapshot(), before)
        shutil.copytree(self.project, self.backup)
        token = self.plan()
        self.cli("apply", "--backup", self.backup, success=False)
        self.assertEqual(self.snapshot(), before)
        self.write(".quality/nota-no-versionada.md", "# Cambio después de inspección\n")
        changed = self.snapshot()
        self.assertIn("Respaldo incompleto", self.cli("apply", "--backup", self.backup, "--confirm", token,
                                                    success=False))
        self.assertEqual(self.snapshot(), changed)
        shutil.copyfile(self.project / ".quality/nota-no-versionada.md", self.backup / ".quality/nota-no-versionada.md")
        self.assertIn("plan cambió", self.cli("apply", "--backup", self.backup, "--confirm", token, success=False))
        self.assertEqual(self.snapshot(), changed)
        self.cli("apply", "--backup", self.backup, "--confirm", self.plan())
        self.assertEqual({path.name for path in (self.project / ".mas").iterdir()}, {"quality", "migracion-4x.jsonl"})

    def test_blocks_unapproved_incoming_link_and_ambiguous_outgoing(self):
        self.fixture(".data")
        self.write("spec/guia.md", "[Datos](../.data/data-tech-debt.md)\n")
        before = self.snapshot()
        output = self.cli("inspect", success=False)
        self.assertIn("spec/guia.md:1 → ../.mas/data/data-tech-debt.md", output)
        self.assertEqual(self.snapshot(), before)
        self.write(".data/guia.md", '<a href="../README.md">Inicio</a>\n')
        before = self.snapshot()
        self.assertIn(".data/guia.md:1", self.cli("inspect", "--include", "spec/guia.md", success=False))
        self.assertEqual(self.snapshot(), before)

    def test_conflict_coexistence_and_incomplete_record_leave_existing_files_intact(self):
        self.write(".design/README.md", "# Carpeta de otra herramienta\n")
        before = self.snapshot()
        self.assertIn("Raíz ambigua", self.cli("inspect", success=False))
        self.assertEqual(self.snapshot(), before)
        self.write(".mas/design/README.md", "# Preexistente\n")
        before = self.snapshot()
        self.assertIn("coexisten", self.cli("apply", success=False))
        self.assertEqual(self.snapshot(), before)
        shutil.rmtree(self.project / ".design")
        self.write(".mas/migracion-4x.jsonl", '{"movido": [".design", ".mas/design"]}\n')
        before = self.snapshot()
        self.assertIn("Migración interrumpida", self.cli("inspect", success=False))
        self.assertEqual(self.snapshot(), before)

    def test_alias_and_unsafe_link_are_blocked(self):
        self.write(".QUALITY/quality-tech-debt.md", "# Alias\n")
        before = self.snapshot()
        self.assertIn("Alias de ruta", self.cli("inspect", success=False))
        self.assertEqual(self.snapshot(), before)
        shutil.rmtree(self.project / ".QUALITY")
        self.fixture(".quality")
        self.write("guia.md", "# Original\n")
        link = self.project / ".quality/alias.md"
        try:
            link.symlink_to(self.project / "guia.md")
        except OSError as error:
            self.skipTest(f"El host no permite crear symlinks: {error}")
        self.assertIn("Enlace, junction", self.cli("inspect", success=False))
        self.assertTrue(link.is_symlink())
        self.assertFalse((self.project / ".mas").exists())
        self.assertEqual((self.project / "guia.md").read_bytes(), b"# Original\n")

    def test_native_move_does_not_replace_and_failed_apply_keeps_recovery_evidence(self):
        spec = importlib.util.spec_from_file_location("migrar", SCRIPT)
        migrar = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(migrar)
        source = self.project / "origen"
        dest = self.project / "destino"
        source.mkdir()
        dest.mkdir()
        (source / "nota").touch()
        move = migrar.no_replace_rename()
        with self.assertRaises(OSError):
            move(source, dest)
        self.assertTrue((source / "nota").is_file())
        self.assertEqual(list(dest.iterdir()), [])
        self.fixture(".data", ".design")
        shutil.copytree(self.project, self.backup)
        domains = [".data", ".design"]
        snapshots, changes, targets = migrar.inspect(self.project, domains, set())

        def interrupted(source, destination):
            if source.name == ".design":
                raise OSError("fallo simulado en el segundo traslado")
            move(source, destination)

        with patch.object(migrar, "no_replace_rename", return_value=interrupted):
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaisesRegex(OSError, "fallo simulado"):
                    migrar.apply(self.project, domains, snapshots, changes, targets, self.backup, self.plan())
        self.assertTrue((self.project / ".mas/data/data-tech-debt.md").is_file())
        self.assertTrue((self.project / ".design/ui-tech-debt.md").is_file())
        self.assertTrue((self.backup / ".data/data-tech-debt.md").is_file())
        self.assertIn('"movido": [".data", ".mas/data"]', (self.project / migrar.JOURNAL).read_text())
        before = self.snapshot()
        self.cli("apply", "--backup", self.backup, success=False)
        self.assertEqual(self.snapshot(), before)


if __name__ == "__main__":
    unittest.main(verbosity=2)
