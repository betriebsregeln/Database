"""Erfasst r-ID-Ziele und strukturelle Hindernisse; schreibt keine Datensätze."""
import argparse
import json
from pathlib import Path
import re

import yaml


DIRS = ("Vereinbarungen", "Weisungen")
ID = re.compile(r"(?:br|r)[1-9]\d*\Z")
HEADER = re.compile(r"\A---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|\Z)", re.S)


def canonical(rule_id):
    return rule_id[1:] if rule_id.startswith("br") else rule_id


def plan(root):
    root = Path(root)
    folders = [folder for category in DIRS for folder in sorted((root / category).iterdir())
               if folder.is_dir() and ID.fullmatch(folder.name)]
    targets = {}
    moves, blocked = [], []
    for folder in folders:
        target_id = canonical(folder.name)
        rel = folder.relative_to(root).as_posix()
        other = targets.get(target_id)
        if other is not None:
            blocked.append({"pfad": rel, "grund": "Nummer doppelt", "anderer_ordner": other})
        else:
            targets[target_id] = rel
        if folder.is_symlink() or any(p.is_symlink() for p in folder.rglob("*")):
            blocked.append({"pfad": rel, "grund": "Symbolischer Link"})
            continue
        try:
            md = HEADER.match((folder / "dokument.md").read_text(encoding="utf-8"))
            meta = yaml.safe_load(md[1]) if md else None
            if not isinstance(meta, dict) or meta.get("dokument_id") != folder.name:
                raise ValueError("Markdown-ID stimmt nicht mit Ordner überein")
            body = json.loads((folder / "dokument.json").read_text(encoding="utf-8"))
            if not isinstance(body, dict) or not isinstance(body.get("metadaten"), dict) or body["metadaten"].get("dokument_id") != folder.name:
                raise ValueError("JSON-ID stimmt nicht mit Ordner überein")
        except (OSError, UnicodeError, yaml.YAMLError, ValueError, TypeError) as err:
            blocked.append({"pfad": rel, "grund": str(err)})
            continue
        if folder.name != target_id:
            moves.append({"alt": folder.name, "neu": target_id, "pfad_alt": rel,
                          "pfad_neu": folder.with_name(target_id).relative_to(root).as_posix()})
    return {"regelordner": len(folders), "verschiebungen": moves, "blocker": blocked}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    result = plan(args.root)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result["blocker"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
