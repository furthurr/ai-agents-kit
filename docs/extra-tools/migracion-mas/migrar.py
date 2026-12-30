#!/usr/bin/env python3
"""Migración voluntaria de documentación MAS 4.x, con Python 3.10+."""

import argparse
import ctypes
from functools import lru_cache
import hashlib
import json
import os
import re
import stat
import sys
import unicodedata
from pathlib import Path


DOMAINS = (".navigator", ".architecture", ".data", ".design", ".quality", ".security", ".sdd", ".release")
JOURNAL = ".mas/migracion-4x.jsonl"
HOST_PATHS = {".git", ".github", ".opencode", ".kiro", ".claude", ".gemini", ".pi", ".vscode",
              ".cursor", ".codex", ".agents", ".agent", ".antigravity", "claude.md", "gemini.md", "kiro.md", "copilot-instructions.md"}
SENSITIVE_EXTENSIONS = {".key", ".pem", ".p12", ".pfx", ".jks", ".keystore",
                        ".kdbx", ".ppk"}
SENSITIVE_NAMES = {".secrets", ".ssh", ".aws", ".gnupg", "credentials.json",
                   "secrets.json", "local.properties", ".npmrc", ".netrc", ".pypirc"}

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


@lru_cache(maxsize=1)
def linux_mounts() -> set[Path]:
    if sys.platform != "linux":
        return set()
    try:
        lines = Path("/proc/self/mountinfo").read_text(encoding="utf-8").splitlines()
    except OSError:
        return set()
    return {Path(re.sub(r"\\([0-7]{3})", lambda m: chr(int(m[1], 8)), line.split()[4]))
            for line in lines if len(line.split()) > 4}


def mount_boundary(path: Path, device: int) -> bool:
    return ordinary(path).st_dev != device or os.path.ismount(path) or path in linux_mounts()


def inventory(base, relative):
    """Registra directorios (incluso vacíos) y bytes de los archivos de un dominio."""
    source = checked(base, relative)
    device = base.stat().st_dev
    if not source.is_dir():
        raise Blocked(f"No es un dominio documental: {relative}")
    if any(mount_boundary(path, device) for path in (source, *source.parents)
           if path != base and path.is_relative_to(base)):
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
            if (key(name) in HOST_PATHS | SENSITIVE_NAMES or key(name).startswith(".env")
                    or path.suffix.lower() in SENSITIVE_EXTENSIONS):
                raise Blocked(f"Configuración de host o material sensible dentro del dominio: {path}")
            info = ordinary(path)
            if mount_boundary(path, device):
                raise Blocked(f"Otro volumen o punto de montaje: {path}")
            entry = path.relative_to(source).as_posix()
            if stat.S_ISDIR(info.st_mode):
                entries[entry] = None
                continue
            if info.st_nlink != 1:
                raise Blocked(f"Archivo con enlaces duros: {path}")
            # Preserve regular files byte-for-byte regardless of their name or extension.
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
        specs = {Path(name) for name in files if name.startswith("specs/") and name.count("/") >= 2}
        for path in specs:
            if (path.name in ("requirements.md", "bugfix.md")
                    and {path.with_name("design.md"), path.with_name("tasks.md")} <= specs):
                return True
        # A generic spec.md is ambiguous; Tiny declares its mode explicitly.
        return any(
            re.search(r"^[ \t]*(?:- +)?(?:\*\*)?Modo SDD:(?:\*\*)?[ \t]*tiny(?:\*\*)?[ \t]*$",
                      (root / domain / path).read_text(encoding="utf-8", errors="replace"), re.M | re.I)
            for path in sorted(specs) if path.name == "spec.md"
        )
    if "README.md" not in files:
        return False
    text = (root / domain / "README.md").read_text(encoding="utf-8").casefold()
    if domain == ".release":
        return (("esquema de versión" in text and "convención de tag" in text)
                or bool(re.search(r"^# +releases?\b", text, re.M)
                        and re.search(r"^[ \t]*(?:[-*]|\d+\.) +(?:versión: +semver(?: +en +[^\n]+)?[ \t]*$|bump de versión\b[^\n]*\(semver(?: +\+ +buildnumber)?\)\.?[ \t]*$)", text, re.M)
                        and re.search(r"^[ \t]*(?:[-*]|\d+\.) +tag anotado: +`?vx\.y\.z`?\.?[ \t]*$", text, re.M)))
    titles = {
        ".architecture": "arquitectura", ".data": "datos", ".design": "sistema de diseño",
        ".quality": "calidad", ".security": "seguridad",
    }
    title = titles.get(domain)
    if title and re.search(rf"^# +{title}\b", text, re.M):
        if "estado de sincronización" in text and "contexto para ia" in text:
            return True  # Keep the 5.0.6 signatures.
    def section(name):
        return re.search(rf"^#{{2,6}} +{name}[ \t]*$", text, re.M)
    # Legacy compact architecture indexes and short design titles.
    if domain == ".architecture":
        return bool(re.search(r"^# +arquitectura\b", text, re.M)
                    and section("estado de sincronización")
                    and re.search(r"^- +modo: +lite[ \t]*$", text, re.M)
                    and re.search(r"^- +último commit documentado: +(?:pendiente\b|`?[0-9a-f]{7,40}\b)", text, re.M))
    if domain == ".design":
        return bool(re.search(r"^# +diseño\b", text, re.M)
                    and section("estado de sincronización") and section("contexto para ia"))
    return False


def relocate(path: str, domains: list[str]) -> str:
    head, _, tail = path.partition("/")
    if head in domains:
        return ".mas/" + head[1:] + ("/" + tail if tail else "")
    return path


def inspect(root, domains):
    snapshots = {domain: inventory(root, domain) for domain in domains}
    for domain, entries in snapshots.items():
        if not recognized(root, domain, entries):
            raise Blocked(f"Raíz ambigua: {domain}. Verifica sus artefactos y procedencia. "
                          "Si es ajena, preserva la raíz con --exclude-domain y vuelve a inspeccionar.")
    if not os.access(root, os.W_OK | os.X_OK):
        raise Blocked(f"Sin permiso para crear .mas o mover raíces en {root}")
    return snapshots


def verify_backup(root, backup, snapshots):
    if backup == root or backup.is_relative_to(root) or root.is_relative_to(backup):
        raise Blocked("El respaldo debe estar en un árbol separado del proyecto.")
    for domain, entries in snapshots.items():
        if inventory(backup, domain) != entries:
            raise Blocked(f"Respaldo incompleto o desactualizado: {domain}")
    print(f"Respaldo de los dominios verificado por inventario y SHA-256: {backup}")
    print("La copia completa del proyecto debe verificarse antes de refactorizar otros archivos.")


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


def apply(root, domains, snapshots, backup, token, excluded=()):
    """Move documentary trees only. Never interpret or rewrite project contents."""
    move = no_replace_rename()
    if exact_child(root, ".mas"):
        raise Blocked("Apareció .mas después de inspeccionar. No se combinarán directorios.")
    destination = root / ".mas"
    completed = []
    try:
        destination.mkdir()
        with (root / JOURNAL).open("x", encoding="utf-8") as journal:
            def record(event, value):
                journal.write(json.dumps({event: value}, ensure_ascii=True) + "\n")
                journal.flush()
                os.fsync(journal.fileno())

            record("plan", {"respaldo": str(backup), "id": token, "origenes": domains,
                            "excluidos": sorted(excluded)})
            for domain in domains:
                target = relocate(domain, domains)
                if exact_child(destination, Path(target).name) or inventory(root, domain) != snapshots[domain]:
                    raise Blocked(f"Cambió el origen o apareció un destino: {domain} → {target}")
                move(root / domain, root / target)
                completed.append(domain)
                record("movido", [domain, target])
                print(f"Movido: {domain} → {target}")
            for domain, expected in snapshots.items():
                target = relocate(domain, domains)
                if exact_child(root, domain) or inventory(root, target) != expected:
                    raise Blocked(f"Falló la verificación de {domain} → {target}")
            record("refactorizacion", "pendiente")
            record("estado", "traslado_completo")
    except (Blocked, OSError, KeyboardInterrupt):
        print(f"Movimientos completados: {completed}; pendientes: {sorted(set(domains) - set(completed))}.\n"
              f"Contrasta el árbol con {JOURNAL}; respaldo: {backup}. No reanudes automáticamente.",
              file=sys.stderr)
        raise
    print(f"Traslado verificado. Mapa de rutas y respaldo en {JOURNAL}")
    print("Carga ahora la guía refactorizacion.md de la misma versión; no repitas el traslado.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("inspect", "apply"))
    parser.add_argument("--backup", type=Path, help="copia independiente con las mismas rutas relativas")
    parser.add_argument("--include", action="append", default=[], metavar="ARCHIVO.md",
                        help="Compatibilidad con versiones anteriores; no cambia el traslado")
    parser.add_argument("--exclude-domain", action="append", choices=DOMAINS, default=[],
                        help="Preservar una raíz ajena o con dependencia externa no corregible (repetible)")
    parser.add_argument("--include-sdd", action="store_true",
                        help="Compatibilidad con versiones anteriores; no cambia el traslado de .sdd")
    parser.add_argument("--confirm", help="identificador del plan verificado que se autoriza aplicar")
    args = parser.parse_args()
    try:
        root = directory(Path.cwd())
        detected = [domain for domain in DOMAINS if exact_child(root, domain)]
        excluded = set(args.exclude_domain)
        if not excluded <= set(detected):
            raise Blocked("El dominio excluido debe existir en el proyecto.")
        domains = [domain for domain in detected if domain not in excluded]
        if exact_child(root, ".mas"):
            checked(root, ".mas")
            if not (root / ".mas").is_dir():
                raise Blocked(".mas existe y no es un directorio.")
            if exact_child(root / ".mas", Path(JOURNAL).name):
                records = [json.loads(line) for line in checked(root, JOURNAL).read_text(encoding="utf-8").splitlines()]
                if not records or records[-1].get("estado") not in ("completa", "traslado_completo_con_pendientes", "traslado_completo"):
                    raise Blocked(f"Migración interrumpida: revisa {JOURNAL} y el respaldo.")
                plan_record = records[0].get("plan", {})
                origins = plan_record.get("origenes", [])
                moved = [record["movido"] for record in records if "movido" in record]
                if (not isinstance(origins, list) or not origins
                        or any(domain not in DOMAINS for domain in origins)
                        or len(set(origins)) != len(origins)
                        or moved != [[domain, relocate(domain, origins)] for domain in origins]):
                    raise Blocked(f"Registro de traslados inválido: {JOURNAL}")
                for _, target in moved:
                    if not checked(root, target).is_dir():
                        raise Blocked(f"Falta destino de traslado: {target}")
                recorded_excluded = set(plan_record.get("excluidos", []))
                if set(detected).intersection(origins) or set(detected) - recorded_excluded:
                    raise Blocked(f".mas y raíces antiguas no excluidas coexisten. Revisa {JOURNAL}.")
                state = records[-1]["estado"]
                if state in ("completa", "traslado_completo_con_pendientes"):
                    report = root / ".mas/informe-migracion-4x.md"
                    # Structural success is independent of the optional agent closeout.
                    try:
                        valid_report = ordinary(report).st_nlink == 1 and report.is_file()
                        matching = valid_report and f"Estado: `{state}`." in report.read_text(encoding="utf-8", errors="replace").splitlines()[:5]
                    except (Blocked, OSError):
                        matching = False
                    if not matching:
                        print("Traslado ya completo; cierre no verificado. Reconcilia el informe y el registro sin repetir el traslado.")
                        return 0
                if state in ("traslado_completo_con_pendientes", "traslado_completo"):
                    print(f"Traslado ya completo; carga la guía de refactorización con el mapa de {JOURNAL}.")
                    return 0
            elif detected:
                raise Blocked(f".mas y raíces antiguas coexisten. Revisa {JOURNAL} si existe.")
            print("Ya existe .mas; no hace falta migrar.")
            return 0
        for domain in domains:
            print(f"Origen detectado: {domain} → {relocate(domain, domains)}")
        if not domains:
            print("No hay dominios MAS que trasladar; se conservaron las raíces excluidas."
                  if excluded else "No se detectaron raíces antiguas; no hay cambios que hacer.")
            return 0
        no_replace_rename()
        snapshots = inspect(root, domains)
        print("Dominios para el respaldo: " + ", ".join(domains))
        if args.backup is None:
            if args.action == "apply":
                raise Blocked("Falta --backup. Inspecciona de nuevo con el respaldo antes de aplicar.")
            print("Diagnóstico sin escritura. Falta verificar el respaldo para obtener el plan aplicable.")
            return 0
        backup = directory(args.backup)
        verify_backup(root, backup, snapshots)
        plan = [str(root), str(backup), snapshots, sorted(excluded)]
        token = hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest()
        print(f"Plan verificado: {token}")
        if args.action == "apply":
            if args.confirm != token:
                raise Blocked("Falta confirmar este plan o el plan cambió. Revisa con inspect.")
            apply(root, domains, snapshots, backup, token, excluded)
        else:
            print("Inspección completada sin escritura.")
        return 0
    except (Blocked, OSError, UnicodeError, json.JSONDecodeError, KeyboardInterrupt) as error:
        print(f"Bloqueado: {error or 'operación interrumpida'}. Consulta la guía para resolverlo.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="backslashreplace")
    sys.stderr.reconfigure(errors="backslashreplace")
    sys.exit(main())
