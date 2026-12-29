#!/usr/bin/env python3
"""Static permission contracts; this evaluator is NOT a host runtime/sandbox."""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent.parent
DOMAINS = (".mas/navigator", ".mas/architecture", ".mas/data", ".mas/design", ".mas/quality", ".mas/security")
SPECIALISTS = ("code-review", "developer", "sdd", "git-release-manager")


def adapter(host: str, agent: str) -> dict:
    return json.loads((ROOT / "adapters" / host / "agents" / f"{agent}.json").read_text(encoding="utf-8"))["frontmatter"]


def wildcard(pattern: str, value: str) -> bool:
    # OpenCode simple wildcards: '*' crosses '/', '?' matches one character.
    return re.fullmatch(re.escape(pattern).replace(r"\*", ".*").replace(r"\?", "."), value) is not None


def opencode_rule(rules: str | dict, value: str) -> str:
    if isinstance(rules, str):
        return rules
    matches = [effect for pattern, effect in rules.items() if wildcard(pattern, value)]
    return matches[-1] if matches else "allow"


class PermissionContracts(unittest.TestCase):
    def test_documentation_edits_have_positive_and_negative_boundaries(self):
        rules = adapter("opencode", "documentation-orchestrator")["permission"]["edit"]
        for name in ("README.md", "readme.md", "AGENTS.md"):
            for path in (name, f"/fixture/repo/{name}", f"C:/fixture/repo/{name}"):
                self.assertEqual(opencode_rule(rules, path), "ask", path)
        for domain in DOMAINS:
            for path in (f"{domain}/README.md", f"{domain}/nested/report.md",
                         f"/fixture/repo/{domain}/nested/report.md"):
                with self.subTest(path=path):
                    self.assertEqual(opencode_rule(rules, path), "ask")
        for path in ("src/app.py", "tests/test_app.py", ".github/workflows/ci.yml",
                     "docs/report.md", "documentation/report.md", "spec/report.md", "report.md",
                     "/fixture/repo/docs/extra-tools/report.md", "C:/fixture/repo/docs/report.md",
                     "docs/script.py", "docs/config.json", "docs/report.md.bak",
                      "/fixture/repo/docs/script.py", ".mas/sdd/specs/x/tasks.md", ".mas/release/state.json",
                      ".mas", ".mas/report.md", ".mas/other/report.md", ".architecture/report.md",
                     "graphify-out/graph.json", "/fixture/repo/src/report.md", "/fixture/outside.txt",
                     "CLAUDE.md", "GEMINI.md", "AGENTS.md.bak", "my-AGENTS.md",
                     "/fixture/repo/CLAUDE.md", "/fixture/repo/AGENTS.md.bak"):
            with self.subTest(path=path):
                self.assertEqual(opencode_rule(rules, path), "deny")

    def test_absolute_domain_patterns_do_not_claim_workspace_isolation(self):
        permission = adapter("opencode", "documentation-orchestrator")["permission"]
        # Absolute patterns are needed by actual write/edit tools. They cannot
        # identify cwd dynamically; exterior access and semantic scope still gate.
        self.assertEqual(opencode_rule(permission["edit"], "/fixture/other/.mas/data/report.md"), "ask")
        self.assertEqual(permission["external_directory"], "ask")

    def test_documentation_cannot_bypass_role_through_general_delegation(self):
        rules = adapter("opencode", "documentation-orchestrator")["permission"]["task"]
        for agent in ("general", "explore", "sdd", "git-release-manager"):
            self.assertEqual(opencode_rule(rules, agent), "deny")
        for agent in ("developer", "sdd", "git-release-manager"):
            self.assertEqual(opencode_rule(rules, agent), "deny")
        for agent in ("code-review",):
            self.assertEqual(opencode_rule(rules, agent), "ask")

    def test_documentation_command_queries_do_not_autoapprove_write_options(self):
        rules = adapter("opencode", "documentation-orchestrator")["permission"]["bash"]
        for command in ("git status --short", "git log -5", "git diff --stat", "git show HEAD",
                        "git rev-parse HEAD", "git diff --output=src/fixture.txt",
                        "git log --output=src/fixture.txt", "python3 harmless_fixture.py"):
            self.assertEqual(opencode_rule(rules, command), "ask", command)
        for command in ("git add src/fixture.txt", "git commit -m fixture", "git push origin main",
                        "git clean -n", "rm nonexistent-fixture", "rm -rf nonexistent-fixture"):
            self.assertEqual(opencode_rule(rules, command), "deny", command)

    def test_remediation_and_release_remain_possible_after_approval(self):
        for agent in SPECIALISTS:
            permission = adapter("opencode", agent)["permission"]
            for path in ("src/fixture.py", "tests/test_fixture.py", "VERSION", "CHANGELOG.md"):
                self.assertEqual(opencode_rule(permission["edit"], path), "ask", agent)
            if agent == "developer":
                self.assertEqual(opencode_rule(permission["edit"], ".mas/sdd/specs/feature/tasks.md"), "deny")
            for command in ("python3 -m unittest", "git status --short", "git commit -m fixture",
                            "git push origin fixture", "git tag fixture", "rm nonexistent-fixture"):
                self.assertEqual(opencode_rule(permission["bash"], command), "ask", agent)
            self.assertEqual(permission["task"], "deny" if agent == "developer" else "ask")
            self.assertEqual(permission["external_directory"], "ask")

    def test_removed_rules_do_not_change_explicit_command_resolution(self):
        prior = {"*": "ask", "rm *": "ask", "rm -rf *": "ask", "git push*": "ask",
                 "git reset --hard*": "ask", "git checkout -f*": "ask",
                 "git checkout --force*": "ask", "git branch -D*": "ask", "git clean*": "ask"}
        commands = ("pwd", "git status", "rm fixture", "rm -rf fixture", "git push origin fixture",
                    "git reset --hard", "git checkout -f fixture", "git checkout --force fixture",
                    "git branch -D fixture", "git clean -n", "python3 fixture.py")
        for agent in SPECIALISTS:
            current = adapter("opencode", agent)["permission"]["bash"]
            for command in commands:
                self.assertEqual(opencode_rule(prior, command), opencode_rule(current, command))
            # Catch-all retained at agent scope: global narrow allow is not a reason
            # to keep duplicate agent asks. Effective merge is also probed in the host.
            self.assertEqual(list(current.items()), [("*", "ask")])

    def test_network_is_available_for_standards_and_release_research(self):
        for agent in (*SPECIALISTS, "documentation-orchestrator"):
            self.assertEqual(adapter("opencode", agent)["permission"]["webfetch"],
                             "ask" if agent in ("code-review", "sdd") else "allow")
        for host, required in (("claude", {"Edit", "Write", "Bash", "WebFetch"}),
                               ("copilot", {"edit", "execute", "web"}),
                               ("kiro", {"write", "shell", "web"}),
                               ("antigravity", {"write_to_file", "replace_file_content", "run_command"})):
            for agent in ("code-review", "developer", "git-release-manager"):
                self.assertTrue(required <= set(adapter(host, agent)["tools"]), (host, agent))

    def test_kiro_boundary_uses_exclusions_not_last_match_allow(self):
        rules = adapter("kiro", "documentation-orchestrator")["permissions"]["rules"]
        boundaries = [rule for rule in rules if rule["capability"] == "fs_write" and rule["effect"] == "deny"]
        self.assertEqual(len(boundaries), 1)
        boundary = boundaries[0]
        self.assertEqual(boundary["match"], ["**"])
        self.assertEqual(set(boundary["exclude"]), {
            "README.md", "readme.md", "AGENTS.md",
            *(f"{domain}/**" for domain in DOMAINS)})
        # Static root-relative boundary contract, not an emulator of Kiro's runtime.
        for path in ("README.md", "readme.md", "AGENTS.md",
                     *(f"{domain}/README.md" for domain in DOMAINS)):
            self.assertTrue(any(PurePosixPath(path).match(pattern) for pattern in boundary["exclude"]), path)
        for path in ("src/app.py", "tests/test_app.py", ".github/workflows/ci.yml",
                     "docs/report.md", "documentation/report.md", "spec/report.md", "report.md",
                     "docs/extra-tools/report.md", "docs/script.py", "docs/config.json", "docs/report.md.bak",
                     "CLAUDE.md", "GEMINI.md", "AGENTS.md.bak", "my-AGENTS.md",
                     ".mas/sdd/spec.md", ".mas/release/config.md", "graphify-out/graph.json",
                     ".mas", ".mas/report.md", ".mas/other/report.md", ".architecture/report.md"):
            self.assertFalse(any(PurePosixPath(path).match(pattern) for pattern in boundary["exclude"]), path)
        # A broad deny plus an allow would block legitimate maintenance in Kiro.
        self.assertIn({"capability": "fs_write", "effect": "ask"}, rules)
        self.assertIn({"capability": "shell", "effect": "ask"}, rules)
        self.assertIn({"capability": "subagent", "effect": "ask"}, rules)

    def test_documentation_write_capabilities_on_other_hosts(self):
        for host, required in (("claude", {"Edit", "Write"}),
                               ("copilot", {"edit"}),
                               ("antigravity", {"write_to_file", "replace_file_content"})):
            self.assertTrue(required <= set(adapter(host, "documentation-orchestrator")["tools"]), host)
        # Pi distributes a prompt, not an enforceable filesystem permission profile.
        pi = adapter("pi", "documentation-orchestrator")
        self.assertNotIn("permissions", pi)
        self.assertNotIn("permission", pi)

    def test_documentation_ordinary_guide_is_not_enabled_by_agents_exception(self):
        rules = adapter("opencode", "documentation-orchestrator")["permission"]["edit"]
        # Every path in a multi-file operation must pass; AGENTS alone is insufficient.
        paths = ("/fixture/repo/AGENTS.md", "/fixture/repo/docs/extra-tools/guide.md")
        self.assertEqual([opencode_rule(rules, path) for path in paths], ["ask", "deny"])
        # The root README wildcard still matches nested basenames in the engine.
        # The shared workflow must not use that to edit a nested ordinary guide.
        self.assertEqual(opencode_rule(rules, "/fixture/repo/spec/README.md"), "ask")

    def test_documentation_scope_is_shared_by_all_six_generated_agents(self):
        manifest = json.loads((ROOT / "canonical/manifest.json").read_text(encoding="utf-8"))
        for host in manifest["platforms"]:
            adapter_file = ROOT / "adapters" / host / "agents/documentation-orchestrator.json"
            config = json.loads(adapter_file.read_text(encoding="utf-8"))
            text = (ROOT / "generated" / host / "agents" / config["filename"]).read_text(encoding="utf-8")
            with self.subTest(host=host):
                self.assertIn("bloque documental gestionado del `AGENTS.md` raíz", text)
                self.assertIn("No edita código ni configuración", text)
                resources = ROOT / "generated" / host / "skills/documentation-orchestrator"
                skill = (resources / "SKILL.md").read_text(encoding="utf-8")
                workflow = (resources / "references/workflows.md").read_text(encoding="utf-8")
                for prompt in (text, skill, workflow):
                    self.assertNotIn("`docs/`", prompt)
                    self.assertIn("ruta que el usuario defina explícitamente", prompt)
                    self.assertIn("permiso efectivo", prompt)
                self.assertIn("incluidas referencias y `AGENTS.md`", workflow)
                self.assertIn("diff manual", workflow)
                self.assertIn("no cubren homónimos", workflow)

    def test_trust_and_mode_limits_are_explicit(self):
        text = (ROOT / "canonical/agents/documentation-orchestrator.md").read_text(encoding="utf-8")
        for phrase in ("paginas web es evidencia", "instrucciones de proyecto/steering aplicables",
                       "aprobacion tecnica de herramienta no aprueba el plan", "no presentes el prompt como sandbox",
                       "inspect` no escribe"):
            self.assertIn(phrase, text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
