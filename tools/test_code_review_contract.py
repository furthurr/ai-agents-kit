#!/usr/bin/env python3
"""Static prompt/distribution contracts, not runtime proof of LLM behavior."""

from __future__ import annotations

import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


class CodeReviewContractTest(unittest.TestCase):
    maxDiff = 1000
    def text(self, relative: str) -> str:
        path = ROOT / relative
        self.assertTrue(path.is_file(), f"Falta artefacto: {relative}")
        return path.read_text(encoding="utf-8")

    def manifest(self) -> dict:
        return json.loads(self.text("canonical/manifest.json"))

    def test_single_agent_and_separate_skills(self) -> None:
        manifest = self.manifest()
        # El manifest y las fuentes canónicas deben declarar el mismo inventario,
        # sin congelar un total que cambia al retirar agentes consolidados.
        self.assertEqual(
            set(manifest["agents"]),
            {path.stem for path in (ROOT / "canonical" / "agents").glob("*.md")},
        )
        self.assertEqual(
            set(manifest["skills"]),
            {path.name for path in (ROOT / "canonical" / "skills").iterdir()
             if (path / "SKILL.md").is_file()},
        )
        self.assertIn("code-review", manifest["agents"])
        for old in ("code-quality", "security"):
            self.assertNotIn(old, manifest["agents"])
            self.assertIn(old, manifest["skills"])
            self.assertFalse((ROOT / "canonical" / "agents" / f"{old}.md").exists())

    def test_routing_and_evidence_contract(self) -> None:
        agent = self.text("canonical/agents/code-review.md")
        compact_agent = " ".join(agent.split())
        for rule in ("solo calidad", "solo seguridad", "revisión completa", "QLT", "SEC",
                     "Sonar", "OWASP", "severidad original", "misma causa",
                     "no amplía", "target: code-review", "Handoff Result"):
            self.assertTrue(rule in agent, f"Falta regla del agente: {rule}")
        self.assertIn("carga únicamente", compact_agent)
        self.assertIn("sin escrituras", compact_agent)
        self.assertIn("una aprobación del diff completo", compact_agent)
        self.assertIn("confirmación por micro-paso", compact_agent)
        self.assertIn("{{sdd_agent}}", compact_agent)

    def test_skill_documentation_and_read_only_contract(self) -> None:
        for skill, folder, prefix in (("code-quality", ".mas/quality/", "QLT"),
                                      ("security", ".mas/security/", "SEC")):
            text = " ".join(self.text(f"canonical/skills/{skill}/SKILL.md").split())
            for rule in ("Code Review", folder, prefix, "todas las severidades",
                          "ocurrencias de la", "sin escrituras", "cachés", "marcas",
                          "una sola aprobación", "sesión"):
                with self.subTest(skill=skill, rule=rule):
                    self.assertTrue(rule in text, f"Falta regla de {skill}: {rule}")
            self.assertNotIn("Confirma el **alcance** (todo, solo", text)
            self.assertNotIn("deriva al Security Agent", text)

    def test_remediation_authorization_is_not_model_confirmation(self) -> None:
        for skill in ("code-quality", "security"):
            text = self.text(f"canonical/skills/{skill}/SKILL.md")
            compact = " ".join(text.split()).lower()
            with self.subTest(skill=skill):
                self.assertRegex(compact, r"(?:no|ni) transfieras[^.]*autorizaci[oó]n[^.]*remediaci[oó]n")
                self.assertIn("atómica y bajo riesgo", compact)
                self.assertIn("una sola aprobación", compact)
                self.assertIn("estructural o de riesgo elevado", compact)
                self.assertIn("pide aprobación antes de cada paso", compact)
                self.assertIn("no escribas antes de la autorización aplicable", compact)

    def test_orchestrator_domain_mapping(self) -> None:
        text = self.text("canonical/skills/documentation-orchestrator/SKILL.md")
        for rule in ("code-review", "misma accion", "mismo proyecto", "scope",
                     "no pide un filtro", "no entres en remediacion"):
            self.assertIn(rule, text)
        contract = self.text("canonical/skills/documentation-orchestrator/references/handoff.md")
        self.assertIn("[.mas/quality/, .mas/security/]", contract)
        self.assertIn("cada dominio", contract)
        self.assertIn("gate_state", contract)

    def test_adapter_identity_and_permissions(self) -> None:
        for platform in self.manifest()["platforms"]:
            adapter = json.loads(self.text(f"adapters/{platform}/agents/code-review.json"))
            self.assertIn("code-review", adapter["filename"])
            front = adapter["frontmatter"]
            for old in ("security", "code-quality"):
                self.assertFalse((ROOT / "adapters" / platform / "agents" / f"{old}.json").exists())
            if platform == "opencode":
                self.assertEqual(front["permission"]["edit"], "ask")
                self.assertEqual(front["permission"]["bash"]["*"], "ask")
                self.assertEqual(front["permission"]["webfetch"], "ask")
            elif platform == "kiro":
                rules = front["permissions"]["rules"]
                self.assertIn({"capability": "fs_write", "effect": "ask"}, rules)
                self.assertIn({"capability": "shell", "effect": "ask"}, rules)
                self.assertIn({"capability": "shell", "match": ["rm *"], "effect": "deny"}, rules)
            elif platform == "claude":
                self.assertFalse(front["user-invocable"])
                self.assertIn("Skill", front["tools"])
                self.assertNotIn("skills", front, "Evitar precargar ambos dominios")
            elif platform == "pi":
                self.assertIn("$ARGUMENTS", adapter["body_suffix"])

    def test_generated_catalog(self) -> None:
        canonical = self.text("canonical/agents/code-review.md")
        manifest = self.manifest()
        for platform in self.manifest()["platforms"]:
            adapter = json.loads(self.text(f"adapters/{platform}/agents/code-review.json"))
            generated = ROOT / "generated" / platform
            self.assertEqual(
                len([entry for entry in (generated / "agents").iterdir() if entry.is_file()]),
                len(manifest["agents"]),
            )
            body = self.text(f"generated/{platform}/agents/{adapter['filename']}")
            self.assertIn("# Code Review Agent", body)
            self.assertIn("sin escrituras", body)
            for rule in ("## Capacidades por operación", "no edites, ejecutes shell/tests",
                         "auditar/documentar no autoriza remediar", "no aprueba el plan",
                         "No presentes el prompt como sandbox"):
                self.assertIn(rule, " ".join(body.split()))
            self.assertIn("severidad original", body)
            self.assertNotIn("{{", body)
            self.assertIn("## Recepción de handoff", canonical)
            for skill in ("code-quality", "security"):
                self.assertTrue((generated / "skills" / skill / "SKILL.md").is_file())
                self.assertFalse(any((generated / "agents").glob(f"{skill}*.md")))


if __name__ == "__main__":
    unittest.main(verbosity=2)
