#!/usr/bin/env python3
"""Migración voluntaria de documentación MAS 4.x, con Python 3.10+."""

import argparse
import ctypes
import hashlib
import html
import json
import os
import posixpath
import re
import stat
import sys
import tempfile
import unicodedata
from pathlib import Path
from urllib.parse import quote, unquote


DOMAINS = (".navigator", ".architecture", ".data", ".design", ".quality", ".security", ".sdd", ".release")
JOURNAL = ".mas/migracion-4x.jsonl"
MARKDOWN = {".md", ".markdown"}
DOCUMENTS = MARKDOWN | {
    ".txt", ".json", ".yaml", ".yml", ".csv", ".svg", ".png", ".jpg", ".jpeg",
    ".gif", ".webp", ".pdf", ".mmd", ".puml", ".drawio", ".dot",
}
HOST_PATHS = {".git", ".github", ".opencode", ".kiro", ".claude", ".gemini", ".pi", ".vscode",
              ".cursor", ".codex", "claude.md", "gemini.md", "kiro.md", "copilot-instructions.md"}
LEGACY = re.compile(r"(?<![\w.-])(?:" + "|".join(re.escape(name) for name in DOMAINS)
                    + r")(?![\w.-])", re.I)
LINK = re.compile(
    r"""(?:(?P<inline>(?<!\\)!?\[(?:[^\[\]\r\n]|\[[^\[\]\r\n]*\])*\]\([ \t]*)"""
    r"""|^ {0,3}\[[^\[\]\r\n]+\]:[ \t]*)"""
    r"""(?P<target><[^<>\r\n]+>|[^\s<>()\\]+)"""
    r"""(?:[ \t]+(?:"[^"\r\n]*"|'[^'\r\n]*'|\([^()\r\n]*\)))?"""
    r"""(?(inline)[ \t]*\)|[ \t]*\r?$)""",
    re.M,
)
OTHER_LINK = re.compile(
    r"""\]\(\s*[^\r\n]*|^[ \t]*\[[^\]\r\n]+\]:[ \t]*(?:\r?\n[ \t]*)?[^\r\n]*"""
    r"""|\[\[[^\]\r\n]+\]\]|\b(?:href|src|srcset|poster)\s*=\s*(?:"[^"]*"|'[^']*'|[^\s>]+)""",
    re.I | re.M,
)


class Blocked(Exception):
    pass


def key(name):
    return unicodedata.normalize("NFC", name).casefold()


def ordinary(path):
    info = path.lstat()
    if (getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
            or not (stat.S_ISDIR(info.st_mode) or stat.S_ISREG(info.st_mode))):
        raise Blocked(f"Enlace, junction o archivo especial: {path}")
    return info


def exact_child(parent, name):
    matches = sorted(child.name for child in parent.iterdir() if key(child.name) == key(name))
    if matches and matches != [name]:
        raise Blocked(f"Alias de ruta en {parent}: se esperaba {name}; existe {', '.join(matches)}")
    return bool(matches)


def checked(base, relative):
    path = base
    for name in Path(relative).parts:
        if not exact_child(path, name):
            raise Blocked(f"No existe {relative} en {base}")
        path /= name
        ordinary(path)
    return path


def directory(path):
    path = Path(os.path.abspath(path))
    checked(Path(path.anchor), path.relative_to(path.anchor))
    if not path.is_dir():
        raise Blocked(f"No es un directorio: {path}")
    return path


def digest(path):
    result = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            result.update(chunk)
    return result.hexdigest()


def walk_error(error):
    raise error


def inventory(base, relative):
    """Registra directorios (incluso vacíos) y bytes de los archivos de un dominio."""
    source = checked(base, relative)
    device = base.stat().st_dev
    if not source.is_dir():
        raise Blocked(f"No es un dominio documental: {relative}")
    if source.stat().st_dev != device or os.path.ismount(source):
        raise Blocked(f"Otro volumen o punto de montaje: {source}")
    entries = {".": None}
    for parent, dirs, files in os.walk(source, onerror=walk_error):
        parent = Path(parent)
        dirs.sort()
        names = sorted(dirs + files)
        if len(set(map(key, names))) != len(names):
            raise Blocked(f"Nombres que solo difieren por mayúsculas o normalización: {parent}")
        for name in names:
            path = parent / name
            info = ordinary(path)
            if key(name) in HOST_PATHS or (name.startswith(".") and name != ".gitignore"):
                raise Blocked(f"Archivo o directorio oculto ajeno al dominio: {path}")
            if info.st_dev != device or os.path.ismount(path):
                raise Blocked(f"Otro volumen o punto de montaje: {path}")
            entry = path.relative_to(source).as_posix()
            if stat.S_ISDIR(info.st_mode):
                entries[entry] = None
                continue
            if info.st_nlink != 1 or (path.suffix.lower() not in DOCUMENTS
                                     and not (relative in (".navigator", ".mas/navigator")
                                              and entry == ".gitignore")):
                raise Blocked(f"Archivo no documental o con enlaces duros: {path}")
            entries[entry] = digest(path)
    return entries


def recognized(root, domain, entries):
    files = {name for name, checksum in entries.items() if checksum is not None}
    markers = {
        ".navigator": ({"ai-context.md", "module-map.json"}, {"ai-context.md", "config.yaml"}),
        ".architecture": ({"01-overview.md", "02-context.md"}, {"arch-tech-debt.md"}),
        ".data": ({"01-endpoints.md", "02-models.md"}, {"data-tech-debt.md"}),
        ".design": ({"ui-tech-debt.md"},),
        ".quality": ({"quality-tech-debt.md"},),
        ".security": ({"security-tech-debt.md"},),
        ".release": (),
        ".sdd": (),
    }
    if any(signature <= files for signature in markers[domain]):
        return True
    if domain == ".sdd":
        for name in sorted(files):
            if not name.startswith("specs/") or name.count("/") < 2:
                continue
            parent, _, filename = name.rpartition("/")
            if filename == "requirements.md" and f"{parent}/tasks.md" in files:
                return True
            if filename == "spec.md":
                text = (root / domain / name).read_text(encoding="utf-8").casefold()
                if "alcance y aceptación" in text and "verificación y cierre" in text and "checklist" in text:
                    return True
        return False
    if "README.md" not in files:
        return False
    text = (root / domain / "README.md").read_text(encoding="utf-8").casefold()
    if domain == ".release":
        return "esquema de versión" in text and "convención de tag" in text
    titles = {
        ".architecture": "arquitectura", ".data": "datos", ".design": "sistema de diseño",
        ".quality": "calidad", ".security": "seguridad",
    }
    title = titles.get(domain)
    return bool(title and re.search(rf"^# +{title}\b", text, re.M)
                and "estado de sincronización" in text and "contexto para ia" in text)


def markdown_files(root):
    for parent, dirs, files in os.walk(root, onerror=walk_error):
        parent = Path(parent)
        dirs[:] = sorted(name for name in dirs if key(name) != ".git")
        for name in dirs:
            ordinary(parent / name)
        for name in sorted(files):
            path = parent / name
            if path.suffix.lower() in MARKDOWN and not key(name).startswith(".env"):
                ordinary(path)
                yield path.relative_to(root).as_posix()


def blank(text):
    return re.sub(r"[^\r\n]", " ", text)


def mask_code(text):
    if text.startswith("\ufeff"):
        text = " " + text[1:]
    lines = []
    fence = ""
    for line in text.splitlines(keepends=True):
        marker = re.match(r"^ {0,3}(?:> ?)*(?P<run>`{3,}|~{3,})(?P<tail>.*)", line)
        if fence:
            lines.append(blank(line))
            if (marker and marker["run"][0] == fence[0] and len(marker["run"]) >= len(fence)
                    and not marker["tail"].strip()):
                fence = ""
        elif marker:
            fence = marker["run"]
            lines.append(blank(line))
        else:
            lines.append(line)
    return re.sub(r"(?<!`)(`+)(?!`)[\s\S]*?(?<!`)\1(?!`)|<!--[\s\S]*?(?:-->|\Z)",
                  lambda match: blank(match[0]), "".join(lines))


def relocate(path, domains):
    head, _, tail = path.partition("/")
    if head in domains:
        return ".mas/" + head[1:] + ("/" + tail if tail else "")
    return path


def link_edits(root, source, text, domains, targets):
    masked = mask_code(text)
    new_source = relocate(source, domains)
    moved = new_source != source
    remainder = []
    previous = 0
    edits = []
    for match in LINK.finditer(masked):
        start, end = match.span("target")
        raw = text[start:end]
        enclosed = raw.startswith("<") and raw.endswith(">")
        url = raw[1:-1] if enclosed else raw
        line_start = text.rfind("\n", 0, match.start()) + 1
        if (raw != match["target"] or "\\" in url
                or text.startswith(("    ", "\t"), line_start)):
            continue  # Se comprueba como sintaxis ambigua más abajo.
        remainder.extend((masked[previous:match.start()], blank(match[0])))
        previous = match.end()
        scheme = re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", url)
        if url.startswith("//") or (scheme and scheme[0].lower() != "file:" and len(scheme[0]) > 2):
            continue
        raw_path = re.split(r"[?#]", url, maxsplit=1)[0]
        if not raw_path:
            continue
        path = unquote(html.unescape(raw_path))
        suspicious = moved or LEGACY.search(path)
        line = text.count("\n", 0, start) + 1
        location = f"{source}:{line}"
        if (path.startswith("/") or scheme or "\\" in path or re.search(r"%2f", raw_path, re.I)
                or any(ord(char) < 32 for char in path)):
            if suspicious:
                raise Blocked(f"{location}: revisa manualmente el destino no relativo o ambiguo {raw_path!r}")
            continue
        before = posixpath.normpath(posixpath.join(posixpath.dirname(source), path))
        after = relocate(before, domains)
        if before.split("/")[0] not in domains and key(before.split("/")[0]) in domains:
            raise Blocked(f"{location}: corrige las mayúsculas en el destino {raw!r}")
        if not moved and before == after:
            continue
        if before == ".." or before.startswith("../"):
            raise Blocked(f"{location}: el enlace saldría del proyecto: {raw_path!r}")
        try:
            checked(root, before)
        except (Blocked, OSError) as error:
            raise Blocked(f"{location}: verifica el destino de {raw_path!r}: {error}") from error
        targets.add(after)
        unchanged = posixpath.normpath(posixpath.join(posixpath.dirname(new_source), path))
        if unchanged != after:
            replacement = quote(posixpath.relpath(after, posixpath.dirname(new_source) or "."))
            if path.endswith("/"):
                replacement += "/"
            replacement += url[len(raw_path):]
            edits.append((start, end, f"<{replacement}>" if enclosed else replacement, location))
    remainder.append(masked[previous:])
    for match in OTHER_LINK.finditer("".join(remainder)):
        if moved or LEGACY.search(unquote(html.unescape(match[0])).replace("\\", "")):
            line = text.count("\n", 0, match.start()) + 1
            raise Blocked(f"{source}:{line}: enlace ambiguo; revisa el destino y ajústalo manualmente")
    return edits


def editable(path):
    if (ordinary(path).st_nlink != 1 or not os.access(path, os.W_OK)
            or not os.access(path.parent, os.W_OK | os.X_OK)):
        raise Blocked(f"Sin permiso de escritura o con enlaces duros: {path}")


def inspect(root, domains, included):
    snapshots = {domain: inventory(root, domain) for domain in domains}
    for domain, entries in snapshots.items():
        if not recognized(root, domain, entries):
            raise Blocked(f"Raíz ambigua: {domain}. No se reconocen artefactos de MAS.")
    if not os.access(root, os.W_OK | os.X_OK):
        raise Blocked(f"Sin permiso para crear .mas o mover raíces en {root}")
    for source in included:
        path = checked(root, source)
        if (not path.is_file() or path.suffix.lower() not in MARKDOWN
                or any(key(name) in HOST_PATHS or key(name).startswith(".env") for name in Path(source).parts)):
            raise Blocked(f"--include exige Markdown documental que no sea configuración del host: {source}")
    changes = {}
    targets = set()
    missing = []
    for source in markdown_files(root):
        path = root / source
        content = path.read_bytes()
        try:
            text = content.decode("utf-8")
        except UnicodeError as error:
            raise Blocked(f"{source}: Markdown no legible como UTF-8") from error
        edits = link_edits(root, source, text, domains, targets)
        if not edits:
            continue
        if source.split("/")[0] not in domains and source not in included:
            missing.extend(f"{location} → {re.split(r'[?#]', replacement, maxsplit=1)[0]}"
                           for _, _, replacement, location in edits)
            continue
        editable(path)
        if path.stat().st_dev != root.stat().st_dev or os.path.ismount(path):
            raise Blocked(f"Otro volumen o punto de montaje: {source}")
        for start, end, replacement, location in reversed(edits):
            displayed = re.split(r"[?#]", replacement, maxsplit=1)[0]
            print(f"  Enlace {location} → {displayed}")
            text = text[:start] + replacement + text[end:]
        changes[source] = (hashlib.sha256(content).hexdigest(), text.encode("utf-8"))
    if missing:
        raise Blocked("Enlaces fuera del alcance. Incluye explícitamente su Markdown o corrige manualmente:\n  "
                      + "\n  ".join(missing))
    return snapshots, changes, sorted(targets)


def verify_backup(root, backup, snapshots, changes, domains):
    if backup == root or backup.is_relative_to(root) or root.is_relative_to(backup):
        raise Blocked("El respaldo debe estar en un árbol separado del proyecto.")
    for domain, entries in snapshots.items():
        if inventory(backup, domain) != entries:
            raise Blocked(f"Respaldo incompleto o desactualizado: {domain}")
    for source, (checksum, _) in changes.items():
        if source.split("/")[0] not in domains and digest(checked(backup, source)) != checksum:
            raise Blocked(f"Respaldo incompleto o desactualizado: {source}")
    print(f"Respaldo verificado por inventario y SHA-256: {backup}")


def no_replace_rename():
    # POSIX rename puede sustituir un directorio vacío; no se usa como fallback.
    if os.name == "nt":
        return os.rename
    libc = ctypes.CDLL(None, use_errno=True)
    if sys.platform == "darwin":
        native = libc.renamex_np
        native.argtypes = (ctypes.c_char_p, ctypes.c_char_p, ctypes.c_uint)

        def rename(source, destination):
            return native(source, destination, 4)  # RENAME_EXCL
    elif sys.platform == "linux":
        native = getattr(libc, "renameat2", None)
        if native is None:
            raise Blocked("El sistema no ofrece renameat2 sin reemplazo; usa el procedimiento manual.")
        native.argtypes = (ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint)

        def rename(source, destination):
            return native(-100, source, -100, destination, 1)  # AT_FDCWD, RENAME_NOREPLACE
    else:
        raise Blocked("Sistema sin traslado seguro soportado; usa el procedimiento manual.")

    def move(source, destination):
        if rename(os.fsencode(source), os.fsencode(destination)) != 0:
            error = ctypes.get_errno()
            raise OSError(error, os.strerror(error), str(source), None, str(destination))

    return move


def rewrite(path, checksum, content):
    editable(path)
    stream = tempfile.NamedTemporaryFile(dir=path.parent, prefix=".migracion-mas-", delete=False)
    temporary = Path(stream.name)
    try:
        with stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        temporary.chmod(stat.S_IMODE(ordinary(path).st_mode))
        if digest(path) != checksum:
            raise Blocked(f"Cambió antes de editar: {path}")
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def apply(root, domains, snapshots, changes, targets, backup, token):
    move = no_replace_rename()
    if exact_child(root, ".mas"):
        raise Blocked("Apareció .mas después de inspeccionar. No se combinarán directorios.")
    destination = root / ".mas"
    completed = []
    edited = []
    try:
        destination.mkdir()
        with (root / JOURNAL).open("x", encoding="utf-8") as journal:
            def record(event, value):
                journal.write(json.dumps({event: value}, ensure_ascii=True) + "\n")
                journal.flush()
                os.fsync(journal.fileno())

            record("plan", {"respaldo": str(backup), "id": token, "origenes": domains,
                            "enlaces": sorted(changes)})
            for domain in domains:
                target = relocate(domain, domains)
                if exact_child(destination, Path(target).name) or inventory(root, domain) != snapshots[domain]:
                    raise Blocked(f"Cambió el origen o apareció un destino: {domain} → {target}")
                move(root / domain, root / target)
                completed.append(domain)
                record("movido", [domain, target])
                print(f"Movido: {domain} → {target}")
            for source, (checksum, content) in changes.items():
                target = relocate(source, domains)
                rewrite(checked(root, target), checksum, content)
                edited.append(source)
                record("editado", target)
            for domain, expected in snapshots.items():
                target = relocate(domain, domains)
                updated = {source[len(domain) + 1:]: hashlib.sha256(content).hexdigest()
                           for source, (_, content) in changes.items() if source.startswith(domain + "/")}
                if exact_child(root, domain) or inventory(root, target) != {**expected, **updated}:
                    raise Blocked(f"Falló la verificación de {domain} → {target}")
            for source, (_, content) in changes.items():
                if checked(root, relocate(source, domains)).read_bytes() != content:
                    raise Blocked(f"Falló la verificación del Markdown: {source}")
            for target in targets:
                checked(root, target)
            record("estado", "completa")
    except (Blocked, OSError, KeyboardInterrupt):
        print(f"Movimientos completados: {completed}; pendientes: {sorted(set(domains) - set(completed))}.\n"
              f"Enlaces editados: {edited}; pendientes: {sorted(set(changes) - set(edited))}.\n"
              f"Contrasta el árbol con {JOURNAL}; respaldo: {backup}. No reanudes automáticamente.",
              file=sys.stderr)
        raise
    print(f"Migración verificada. Registro: {JOURNAL}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("inspect", "apply"))
    parser.add_argument("--backup", type=Path, help="copia independiente con las mismas rutas relativas")
    parser.add_argument("--include", action="append", default=[], metavar="ARCHIVO.md",
                        help="Markdown del proyecto autorizado para ajustar enlaces (repetible)")
    parser.add_argument("--confirm", help="identificador del plan verificado que se autoriza aplicar")
    args = parser.parse_args()
    try:
        root = directory(Path.cwd())
        domains = [domain for domain in DOMAINS if exact_child(root, domain)]
        for domain in domains:
            print(f"Origen detectado: {domain} → {relocate(domain, domains)}")
        if exact_child(root, ".mas"):
            checked(root, ".mas")
            if not (root / ".mas").is_dir():
                raise Blocked(".mas existe y no es un directorio.")
            if domains:
                raise Blocked(f".mas y raíces antiguas coexisten. Revisa {JOURNAL} si existe.")
            if exact_child(root / ".mas", Path(JOURNAL).name):
                last = checked(root, JOURNAL).read_text(encoding="utf-8").splitlines()
                if not last or last[-1] != '{"estado": "completa"}':
                    raise Blocked(f"Migración interrumpida: revisa {JOURNAL} y el respaldo.")
            print("Ya existe .mas y no hay raíces antiguas; no hace falta migrar.")
            return 0
        if not domains:
            print("No se detectaron raíces antiguas; no hay cambios que hacer.")
            return 0
        no_replace_rename()
        included = set()
        for name in args.include:
            path = Path(name)
            if path.anchor or ".." in path.parts or "\\" in path.as_posix():
                raise Blocked(f"--include exige una ruta relativa dentro del proyecto: {name}")
            included.add(path.as_posix())
        snapshots, changes, targets = inspect(root, domains, included)
        print("Copia para el respaldo: " + ", ".join([*domains, *(source for source in changes
                                                                if source.split("/")[0] not in domains)]))
        if args.backup is None:
            if args.action == "apply":
                raise Blocked("Falta --backup. Inspecciona de nuevo con el respaldo antes de aplicar.")
            print("Diagnóstico sin escritura. Falta verificar el respaldo para obtener el plan aplicable.")
            return 0
        backup = directory(args.backup)
        verify_backup(root, backup, snapshots, changes, domains)
        fingerprints = {source: [checksum, hashlib.sha256(content).hexdigest()]
                        for source, (checksum, content) in changes.items()}
        plan = [str(root), str(backup), snapshots, sorted(included), fingerprints, targets]
        token = hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest()
        print(f"Plan verificado: {token}")
        if args.action == "apply":
            if args.confirm != token:
                raise Blocked("Falta confirmar este plan o el plan cambió. Revisa con inspect.")
            apply(root, domains, snapshots, changes, targets, backup, token)
        else:
            print("Inspección completada sin escritura.")
        return 0
    except (Blocked, OSError, UnicodeError, KeyboardInterrupt) as error:
        print(f"Bloqueado: {error or 'operación interrumpida'}. Consulta la guía para resolverlo.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="backslashreplace")
    sys.stderr.reconfigure(errors="backslashreplace")
    sys.exit(main())
