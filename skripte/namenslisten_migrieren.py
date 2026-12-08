"""Migriere vorhandene Namenslisten in einem sauberen Git-Arbeitsbaum, ohne andere YAML-Felder anzufassen."""
import argparse
from pathlib import Path

from neue_regeln import (git_paths, ist_stellendatei, lesen, lesen_md,
                         namenslisten_normalisieren, yaml_abschnitte_setzen)


def vorbereiten(root):
    changes = {}
    for path in git_paths(root, "ls-files", "-z", "--", "Stellen"):
        if not ist_stellendatei(path):
            continue
        raw = lesen(root, path)
        if "\nnamenslisten:" not in raw:
            continue
        meta, marker = lesen_md(raw)
        if meta.get("stellen_id") != path.stem:
            raise ValueError(f"{path}: Stellen-ID stimmt nicht überein.")
        lists = namenslisten_normalisieren(meta)
        if namenslisten_normalisieren({"namenslisten": lists}) != lists:
            raise ValueError(f"{path}: Migration ist nicht idempotent.")
        new = yaml_abschnitte_setzen(raw, meta, marker, {"namenslisten": lists})
        if new != raw:
            changes[path] = new
    return changes


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--schreiben", action="store_true", help="Dateien tatsächlich schreiben")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    result = vorbereiten(root)
    if args.schreiben:
        for path, content in result.items():
            (root / path).write_bytes(content.encode("utf-8"))
    print(f"{len(result)} Stellendateien {'umgestellt' if args.schreiben else 'zur Umstellung vorgesehen'}.")
