"""Benenne bei Stellen nur den YAML-Schlüssel regeltypen in hat_regeltypen um."""
import argparse
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile

import yaml
from yaml.nodes import MappingNode, ScalarNode

from neue_regeln import FRONTMATTER, Formatfehler, git_paths, ist_stellendatei, lesen_md

ALT, NEU = "regeltypen", "hat_regeltypen"


def umbenennen(raw, stellen_id):
    """Prüfe die Struktur und erhalte alle Bytes außerhalb des Schlüssels."""
    text = raw.decode("utf-8")
    match = FRONTMATTER.fullmatch(text)
    if not match:
        raise ValueError("Kein gültiger YAML-Kopf.")
    yaml_text = match[1]
    # Kein Kandidat: weder YAML-Parser noch Umschreiben nötig.
    if ALT not in yaml_text and r"\u" not in yaml_text and r"\x" not in yaml_text and r"\U" not in yaml_text:
        return raw
    node = yaml.compose(yaml_text, Loader=yaml.SafeLoader)
    if not isinstance(node, MappingNode):
        raise ValueError("YAML-Kopf muss ein Objekt sein.")
    keys = [key for key, _ in node.value if isinstance(key, ScalarNode)]
    old = [key for key in keys if key.value == ALT]
    new = [key for key in keys if key.value == NEU]
    if len(old) > 1 or len(new) > 1 or (old and new):
        raise ValueError("Altes und neues Feld stehen zugleich oder doppelt im YAML-Kopf.")
    data, _ = lesen_md(text)
    if ALT in data and NEU in data:
        raise ValueError("Altes und neues Feld stehen zugleich im YAML-Kopf.")
    if ALT not in data:
        if old:
            raise ValueError("Der alte Schlüssel konnte nicht eindeutig gelesen werden.")
        return raw
    if len(old) != 1 or type(data[ALT]) is not list:
        raise ValueError("Das alte Feld muss eine ausdrücklich gesetzte Liste sein.")
    if data.get("stellen_id") != stellen_id:
        raise ValueError("Stellen-ID stimmt nicht mit dem Dateinamen überein.")
    offset = match.start(1)
    start, end = offset + old[0].start_mark.index, offset + old[0].end_mark.index
    key_text = text[start:end]
    if key_text not in (ALT, f"'{ALT}'", f'"{ALT}"'):
        raise ValueError("Ungewöhnliche Schreibweise des Schlüssels; bitte manuell prüfen.")
    changed = text[:start] + key_text.replace(ALT, NEU) + text[end:]
    expected = dict(data)
    expected[NEU] = expected.pop(ALT)
    if lesen_md(changed)[0] != expected:
        raise ValueError("Die Umbenennung würde weitere Werte verändern.")
    return changed.encode("utf-8")


def vorbereiten(root):
    changes, errors = {}, []
    for path in git_paths(root, "ls-files", "-z", "--", "Stellen"):
        if not ist_stellendatei(path):
            continue
        file = root / path
        try:
            if file.is_symlink() or not file.is_file():
                raise ValueError("Keine reguläre Datei.")
            raw = file.read_bytes()
            new = umbenennen(raw, path.stem)
            if new != raw:
                changes[path] = (raw, new)
        except (OSError, ValueError, Formatfehler, yaml.YAMLError) as exc:
            errors.append(f"{path}: {exc}")
    if errors:
        raise ValueError("\n".join(errors))
    return changes


def speichern(file, original, new):
    if file.is_symlink() or file.read_bytes() != original:
        raise ValueError(f"{file}: Datei wurde seit der Prüfung verändert.")
    with tempfile.NamedTemporaryFile(dir=file.parent, delete=False) as handle:
        temp = Path(handle.name)
        try:
            handle.write(new)
            handle.close()
            temp.chmod(stat.S_IMODE(file.stat().st_mode))
            os.replace(temp, file)
        finally:
            temp.unlink(missing_ok=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1],
                        help="Pfad zum Git-Checkout (Standard: dieses Repository)")
    parser.add_argument("--schreiben", action="store_true", help="Dateien tatsächlich umstellen")
    args = parser.parse_args(argv)
    try:
        if args.schreiben and git_paths(args.repo, "status", "--porcelain", "-z", "--", "Stellen"):
            raise ValueError("Stellen/ enthält lokale Änderungen. Bitte zuerst sichern oder committen.")
        changes = vorbereiten(args.repo)
        for path, (raw, new) in changes.items():
            if args.schreiben:
                speichern(args.repo / path, raw, new)
            print(path)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(exc, file=sys.stderr)
        return 2
    print(f"{len(changes)} Stellendateien "
          f"{'umgestellt' if args.schreiben else 'würden umgestellt (nur Vorschau)'}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
