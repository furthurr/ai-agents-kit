#!/usr/bin/env python3
"""Fixtures desechables para la migración opt-in de documentación MAS."""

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
SPEC = importlib.util.spec_from_file_location("migrar", SCRIPT)
migrar = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(migrar)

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
    ".sdd/specs/feature/design.md": "# Diseño\n",
    ".sdd/specs/feature/tasks.md": "# Tareas\n",
    ".sdd/specs/feature/verification.md": "# Verificación\n",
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

    def test_complete_migration_preserves_every_file_and_records_mapping(self):
        self.fixture()
        self.write("README.md", "[Arquitectura](.architecture/01-overview.md)\n")
        self.write("AGENTS.md", ".sdd y .release son workflows externos a la orquestación documental.\n")
        self.write("docs/guia.md", "[contexto](../.navigator/ai-context.md)\n")
        self.write("src/app.py", "print('intacto')\n")
        self.write("graphify-out/graph.json", "{}\n")
        self.write(".architecture/nota local.md", "# Local\n")
        self.write(".architecture/enlaces.md", "[Local](<nota local.md>)\n[App](../src/app.py)\n")
        (self.project / ".architecture/vacio").mkdir()
        shutil.copytree(self.project, self.backup)
        before = self.snapshot()
        token = self.plan()
        self.assertEqual(token, self.plan("--include-sdd", "--include", "README.md"))
        self.cli("apply", "--backup", self.backup, "--confirm", token)
        after = self.snapshot()
        for name, content in before.items():
            new = ".mas/" + name[1:] if name.startswith(".") else name
            self.assertEqual(after[new], content, new)
            if new != name:
                self.assertNotIn(name, after)
        journal = after[".mas/migracion-4x.jsonl"]
        self.assertIn(b'"movido": [".sdd", ".mas/sdd"]', journal)
        self.assertIn(b'"movido": [".release", ".mas/release"]', journal)
        self.assertIn(b'"refactorizacion": "pendiente"', journal)
        self.assertIn(b'"estado": "traslado_completo"', journal)
        self.cli("apply")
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

    def test_ambiguous_markdown_and_external_references_do_not_block_or_change(self):
        self.fixture(".data")
        self.write("spec/guia.md", "[Datos](../.data/data-tech-debt.md)\n")
        self.write(".data/guia.md", '<a href="../README.md">Inicio</a>\n')
        self.write("README.md", "# Proyecto\n")
        self.write("AGENTS.md", "Documentación en .data/data-tech-debt.md.\n")
        before = self.snapshot()
        shutil.copytree(self.project, self.backup)
        self.cli("apply", "--backup", self.backup, "--confirm", self.plan())
        self.assertFalse((self.project / ".data").exists())
        self.assertEqual((self.project / ".mas/data/guia.md").read_bytes(), before[".data/guia.md"])
        self.assertEqual((self.project / "spec/guia.md").read_bytes(), before["spec/guia.md"])
        self.assertEqual((self.project / "AGENTS.md").read_bytes(), before["AGENTS.md"])
        self.assertIn("traslado_completo", (self.project / ".mas/migracion-4x.jsonl").read_text())

    def test_regular_placeholders_and_other_assets_are_preserved(self):
        self.fixture(".data", ".design")
        self.write(".data/contracts/.gitkeep", "")
        self.write(".design/foundations/.gitkeep", "")
        self.write(".data/contracts/example.unusual", "contenido intacto")
        self.write(".data/.note", "nota local")
        (self.project / ".data/diagram.custom").write_bytes(b"\x00\xff\x01")
        shutil.copytree(self.project, self.backup)
        before = self.snapshot()
        self.cli("apply", "--backup", self.backup, "--confirm", self.plan())
        for name, value in before.items():
            self.assertEqual(self.snapshot()[".mas/" + name[1:]], value, name)
        self.assertFalse((self.project / ".data").exists())
        self.assertFalse((self.project / ".design").exists())

    def test_legacy_index_variants_migrate_without_manual_fallback(self):
        self.write(".architecture/README.md", "# Arquitectura de la app\n## Estado de sincronización\n- Modo: lite\n- Último commit documentado: pendiente\n")
        self.write(".design/README.md", "# Diseño visual\n## Contexto para IA\n## Estado de sincronización\n")
        self.write(".release/README.md", "# Releases del proyecto\n- Versión: SemVer\n- Tag anotado: vX.Y.Z\n")
        self.write(".release/history.md", "# Historial\n")
        self.write(".data/README.md", "# Datos\nEstado de sincronización; Contexto para IA.\n")
        shutil.copytree(self.project, self.backup)
        before = self.snapshot()
        self.cli("apply", "--backup", self.backup, "--confirm", self.plan())
        after = self.snapshot()
        for name, value in before.items():
            self.assertEqual(after[".mas/" + name[1:]], value, name)

    def test_legacy_release_singular_and_unrelated_indexes(self):
        self.write(".release/README.md", "# Release — Proyecto\n## Flujo de release\n1. Bump de versión en pubspec.yaml (SemVer + buildNumber).\n2. Tag anotado: vX.Y.Z.\n")
        self.write(".design/README.md", "# Diseño de otra herramienta\nSin señales de MAS.\n")
        self.write(".architecture/README.md", "# Arquitectura ajena\nContexto para IA citado en prosa.\n")
        self.assertIn("Raíz ambigua", self.cli("inspect", success=False))
        shutil.copytree(self.project, self.backup)
        options = ("--exclude-domain", ".design", "--exclude-domain", ".architecture")
        self.cli("apply", "--backup", self.backup, "--confirm", self.plan(*options), *options)
        self.assertTrue((self.project / ".mas/release/README.md").is_file())
        self.assertTrue((self.project / ".design/README.md").is_file())
        self.assertTrue((self.project / ".architecture/README.md").is_file())

    def test_generic_or_negated_legacy_signals_are_not_enough(self):
        cases = (
            (".architecture", "# Arquitectura de replicación\n## Estado de sincronización de las réplicas\n"),
            (".architecture", "# Arquitectura ajena\n## Estado de sincronización\n"),
            (".design", "# Diseño de pantallas\n## Contexto para IA\n"),
            (".release", "# Release de firmware\nEste flujo no usa SemVer ni tag anotado: se publica por fecha.\n"),
            (".architecture", "# Arquitectura ajena\n## Estado de sincronización\nNo se usa modo: lite ni último commit documentado: pendiente.\n"),
            (".design", "# Diseño ajeno\nNo se usan Estado de sincronización ni Contexto para IA.\n"),
            (".release", "# Release de firmware\n- Versión: SemVer no aplica\n- Tag anotado: ninguno\n"),
        )
        for domain, content in cases:
            with self.subTest(domain=domain, content=content):
                self.write(domain + "/README.md", content)
                before = self.snapshot()
                self.assertIn("Raíz ambigua", self.cli("inspect", success=False))
                self.assertEqual(self.snapshot(), before)
                shutil.rmtree(self.project / domain)

    def test_closeout_states_are_idempotent(self):
        self.fixture(".architecture")
        shutil.copytree(self.project, self.backup)
        self.cli("apply", "--backup", self.backup, "--confirm", self.plan())
        journal = self.project / ".mas/migracion-4x.jsonl"
        report = self.project / ".mas/informe-migracion-4x.md"
        for state in ("traslado_completo_con_pendientes", "completa"):
            report.write_text(f"# Informe\nEstado: `{state}`.\n", encoding="utf-8")
            with journal.open("a", encoding="utf-8") as stream:
                stream.write('{"estado":"' + state + '"}\n')
            before = self.snapshot()
            self.assertNotIn("cierre no verificado", self.cli("apply"))
            self.assertEqual(self.snapshot(), before)
        report.write_text("# Informe\nEstado: `traslado_completo`.\n", encoding="utf-8")
        before = self.snapshot()
        self.assertIn("cierre no verificado", self.cli("inspect"))
        self.assertEqual(self.snapshot(), before)

    def test_external_domain_explicitly_excluded_without_blocking_safe_domains(self):
        self.fixture(".data")
        self.write("README.md", "[Datos](.data/data-tech-debt.md) y [SDD](.sdd/specs/feature/spec.md)\n")
        self.write(".sdd/README.md", "Artefactos de otra herramienta; esta carpeta no pertenece a MAS.\n")
        self.write(".sdd/specs/feature/spec.md", "# Spec de otra herramienta\nNo fue generado por MAS.\n")
        before = self.snapshot()
        self.assertIn("Raíz ambigua", self.cli("inspect", success=False))
        self.assertEqual(self.snapshot(), before)
        shutil.copytree(self.project, self.backup)
        options = ("--exclude-domain", ".sdd")
        token = self.plan(*options)
        self.assertEqual(token, self.plan(*options, "--include-sdd"))
        self.cli("apply", "--backup", self.backup, "--confirm", token, *options)
        after = self.snapshot()
        self.assertEqual({path: value for path, value in after.items() if path.startswith(".sdd")},
                         {path: value for path, value in before.items() if path.startswith(".sdd")})
        self.assertFalse((self.project / ".mas/sdd").exists())
        self.assertEqual(after[".mas/data/data-tech-debt.md"], before[".data/data-tech-debt.md"])
        self.assertEqual(after["README.md"], before["README.md"])
        self.assertIn(b'"excluidos": [".sdd"]', after[".mas/migracion-4x.jsonl"])
        self.cli("apply")
        self.assertEqual(self.snapshot(), after)
        self.write(".release/README.md", "Raíz detectada después del traslado.\n")
        self.assertIn("no excluidas coexisten", self.cli("inspect", "--exclude-domain", ".release",
                                                       success=False))

    def test_local_markdown_links_code_and_external_worktrees_are_untouched(self):
        self.fixture(".data")
        self.write("docs/.data/nota.md", "# Local\n")
        self.write("docs/README.md", "[Local](.data/nota.md)\n")
        self.write("README.md", "[Datos](.data/data-tech-debt.md)\n")
        self.write("docs/example.md", chr(96)*3 + "\n.data/example.md\n" + chr(96)*3 + "\n")
        self.write(".agents/rules/test.md", "[Datos](../../.data/data-tech-debt.md)\n")
        self.write("nested/.git", "gitdir: ../elsewhere\n")
        self.write("nested/README.md", "[Datos](../.data/data-tech-debt.md)\n")
        self.write("src/App.kt", "// .data/data-tech-debt.md\n")
        self.write("docs/.gitignore", ".data/\n")
        shutil.copytree(self.project, self.backup)
        before = self.snapshot()
        self.cli("apply", "--backup", self.backup, "--confirm", self.plan())
        for path in ("docs/README.md", "docs/example.md", ".agents/rules/test.md",
                     "nested/README.md", "src/App.kt", "docs/.gitignore"):
            self.assertEqual((self.project / path).read_bytes(), before[path], path)
        self.assertIn(".data/", (self.project / "README.md").read_text())

    def test_credential_names_are_blocked_before_opening(self):
        for name in (".npmrc", ".netrc", ".pypirc", ".NPMRC", "credential.key"):
            with self.subTest(name=name):
                relative = f".data/nested/{name}"
                self.write(relative, "synthetic placeholder")
                sensitive = self.project / relative
                original_open = Path.open

                def guarded_open(path, *args, **kwargs):
                    if path == sensitive:
                        raise AssertionError("No se deben abrir credenciales")
                    return original_open(path, *args, **kwargs)

                with patch.object(Path, "open", autospec=True, side_effect=guarded_open):
                    with self.assertRaisesRegex(migrar.Blocked, "material sensible"):
                        migrar.inspect(self.project, [".data"])
                self.assertIn("material sensible", self.cli("inspect", success=False))
                (self.project / relative).unlink()
        self.assertFalse((self.project / ".mas").exists())

    def test_grouped_tiny_spec_moves_without_legacy_flag(self):
        relative = "specs/modulo/feature/spec.md"
        spec = "# Feature\nModo SDD: tiny\n## Alcance y aceptación\n"
        self.write(f".sdd/{relative}", spec)
        shutil.copytree(self.project, self.backup)
        self.cli("apply", "--backup", self.backup, "--confirm", self.plan())
        self.assertEqual((self.project / ".mas/sdd" / relative).read_bytes(), spec.encode("utf-8"))
        self.assertFalse((self.project / ".sdd").exists())

    def test_completed_journal_requires_destination(self):
        self.fixture(".data")
        shutil.copytree(self.project, self.backup)
        self.cli("apply", "--backup", self.backup, "--confirm", self.plan())
        shutil.rmtree(self.project / ".mas/data")
        self.cli("inspect", success=False)

    def test_host_config_inside_domain_still_blocks(self):
        self.fixture(".data")
        self.write(".data/.env", "secret placeholder")
        before = self.snapshot()
        self.assertIn("material sensible", self.cli("inspect", success=False))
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
        snapshots = migrar.inspect(self.project, domains)

        def interrupted(source, destination):
            if source.name == ".design":
                raise OSError("fallo simulado en el segundo traslado")
            move(source, destination)

        with patch.object(migrar, "no_replace_rename", return_value=interrupted):
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaisesRegex(OSError, "fallo simulado"):
                    migrar.apply(self.project, domains, snapshots, self.backup, self.plan())
        self.assertTrue((self.project / ".mas/data/data-tech-debt.md").is_file())
        self.assertTrue((self.project / ".design/ui-tech-debt.md").is_file())
        self.assertTrue((self.backup / ".data/data-tech-debt.md").is_file())
        self.assertIn('"movido": [".data", ".mas/data"]', (self.project / migrar.JOURNAL).read_text())
        before = self.snapshot()
        self.cli("apply", "--backup", self.backup, success=False)
        self.assertEqual(self.snapshot(), before)


if __name__ == "__main__":
    unittest.main(verbosity=2)
