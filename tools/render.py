#!/usr/bin/env python3
"""Render platform artifacts from canonical prompts and declarative adapters."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
CANONICAL = ROOT / "canonical"
ADAPTERS = ROOT / "adapters"
GENERATED = ROOT / "generated"
SHARED_TOKENS = {
    "{{mas_identity}}": "mas-identity.md",
    "{{project_context}}": "project-context.md",
}


def shared_substitutions() -> dict[str, str]:
    """Load short common prompt fragments once from canonical/shared/."""
    shared_dir = CANONICAL / "shared"
    return {
        token: (shared_dir / filename).read_text(encoding="utf-8").rstrip("\n")
        for token, filename in SHARED_TOKENS.items()
        if (shared_dir / filename).is_file()
    }


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def safe_relative_name(filename: str, context: str) -> Path:
    """Ensure filename is a safe relative path that stays under its destination.

    Rejects absolute paths, parent traversal (``..``) and empty names so that a
    malicious or malformed adapter cannot write outside ``agents/``.
    """
    if not filename or not isinstance(filename, str):
        raise ValueError(f"filename vacío o no válido en {context}")
    candidate = Path(filename)
    if candidate.is_absolute() or ".." in candidate.parts or filename.startswith(("/", "\\")):
        raise ValueError(f"filename inseguro (path traversal) en {context}: {filename!r}")
    return candidate


def yaml_value(value: Any, indent: int = 0) -> list[str]:
    prefix = " " * indent
    if isinstance(value, dict):
        lines: list[str] = []
        for key, item in value.items():
            yaml_key = key if key.replace("_", "").replace("-", "").isalnum() else json.dumps(key, ensure_ascii=False)
            if isinstance(item, (dict, list)):
                lines.append(f"{prefix}{yaml_key}:")
                lines.extend(yaml_value(item, indent + 2))
            else:
                lines.append(f"{prefix}{yaml_key}: {json.dumps(item, ensure_ascii=False)}")
        return lines
    if isinstance(value, list):
        lines = []
        for item in value:
            if isinstance(item, (dict, list)):
                lines.append(f"{prefix}-")
                lines.extend(yaml_value(item, indent + 2))
            else:
                lines.append(f"{prefix}- {json.dumps(item, ensure_ascii=False)}")
        return lines
    return [f"{prefix}{json.dumps(value, ensure_ascii=False)}"]


def frontmatter(data: dict[str, Any]) -> str:
    return "---\n" + "\n".join(yaml_value(data)) + "\n---\n\n"


def agent_document(platform: str, metadata: dict[str, Any], body: str) -> str:
    if platform != "codex":
        return frontmatter(metadata) + body
    # Codex reads standalone TOML with the canonical Markdown as instructions.
    # A multiline literal preserves Markdown and keeps generated artifacts readable.
    # Fall back to a JSON-quoted TOML basic string if its delimiter is present.
    fields = "\n".join(f"{name} = {json.dumps(metadata[name], ensure_ascii=False)}"
                       for name in ("name", "description"))
    delimiter = "'" * 3
    if delimiter in body or body.startswith("\n"):
        instructions = json.dumps(body, ensure_ascii=False)
    else:
        instructions = delimiter + "\n" + body + delimiter
    return fields + "\ndeveloper_instructions = " + instructions + "\n"


def platform_skills(manifest: dict[str, Any], platform: str) -> list[str]:
    return manifest["skills"] + ([f"mas-{agent}" for agent in manifest["agents"]] if platform == "codex" else [])


def codex_role_skill(agent_id: str, description: str, body: str) -> str:
    return frontmatter({"name": f"mas-{agent_id}", "description":
        f"Rol MAS {agent_id}. Seleccionar explícitamente. {description}"}) + (
        "Ejecuta este rol en la sesión actual de Codex. No simules un subagente "
        "ni cambies automáticamente de rol. Conserva sandbox y aprobaciones del host. "
        "Para cambiar de rol, inicia otra sesión o selecciona explícitamente otra skill mas-*.\n\n"
        + body
    )


def substitute(text: str, substitutions: dict[str, str], context: str) -> str:
    for source, target in substitutions.items():
        text = text.replace(source, target)
    if "{{" in text or "}}" in text:
        raise ValueError(f"Token sin resolver en {context}")
    return text


def render_platform(manifest: dict[str, Any], platform: str, generated_root: Path) -> None:
    platform_dir = ADAPTERS / platform
    config = load_json(platform_dir / "platform.json")
    output = generated_root / platform
    if output.exists():
        shutil.rmtree(output)

    global_substitutions = {**shared_substitutions(), **config.get("substitutions", {})}
    for skill_id in manifest["skills"]:
        skill_dir = CANONICAL / "skills" / skill_id
        skill = skill_dir / "SKILL.md"
        adapter_path = platform_dir / "skills" / f"{skill_id}.json"
        adapter = load_json(adapter_path) if adapter_path.exists() else {}
        substitutions = {**global_substitutions, **adapter.get("substitutions", {})}
        if platform == "codex" and skill_id in {"security", "architecture", "code-quality"}:
            substitutions["{{sdd_agent}}"] = "$mas-sdd"
        content = substitute(skill.read_text(encoding="utf-8"), substitutions, f"{platform} skill {skill_id}")
        destination_dir = output / "skills" / skill_id
        shutil.copytree(skill_dir, destination_dir)
        (destination_dir / "SKILL.md").write_text(content, encoding="utf-8")

    for agent_id in manifest["agents"]:
        agent = CANONICAL / "agents" / f"{agent_id}.md"
        adapter_path = platform_dir / "agents" / f"{agent_id}.json"
        adapter = load_json(adapter_path)
        substitutions = {**global_substitutions, **adapter.get("substitutions", {})}
        body = substitute(agent.read_text(encoding="utf-8"), substitutions, f"{platform} agent {agent_id}")
        relative = safe_relative_name(adapter["filename"], f"{platform} agent {agent_id}")
        agents_root = (output / "agents").resolve()
        destination = (agents_root / relative).resolve()
        if agents_root not in destination.parents:
            raise ValueError(
                f"filename escapa del destino en {platform} agent {agent_id}: {adapter['filename']!r}"
            )
        destination.parent.mkdir(parents=True, exist_ok=True)
        suffix = adapter.get("body_suffix", "")
        destination.write_text(agent_document(platform, adapter["frontmatter"], body + suffix), encoding="utf-8")
        if platform == "codex":
            role = output / "skills" / f"mas-{agent_id}" / "SKILL.md"
            if role.parent.exists():
                raise ValueError(f"Colisión de skill Codex: {role.parent.name}")
            role.parent.mkdir(parents=True)
            role_body = substitute(agent.read_text(encoding="utf-8"), {**substitutions, "{{sdd_agent}}": "$mas-sdd"}, f"{platform} role {agent_id}")
            role.write_text(codex_role_skill(agent_id, adapter["frontmatter"]["description"], role_body), encoding="utf-8")
            policy = role.parent / "agents" / "openai.yaml"
            policy.parent.mkdir()
            policy.write_text(
                f'interface:\n  display_name: "MAS {agent_id}"\n'
                '  short_description: "Selecciona el rol MAS"\n'
                'policy:\n  allow_implicit_invocation: false\n', encoding="utf-8")


def render(generated_root: Path | None = None) -> int:
    manifest = load_json(CANONICAL / "manifest.json")
    target = generated_root if generated_root is not None else GENERATED
    for platform in manifest["platforms"]:
        render_platform(manifest, platform, target)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Directorio de salida (por defecto: generated/). Útil para render no destructivo.",
    )
    args = parser.parse_args(argv)
    return render(args.output)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"render error: {error}", file=sys.stderr)
        raise SystemExit(1)
