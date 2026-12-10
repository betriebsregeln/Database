"""Verlustfreie Umstellung von Quellen-IDs auf interne Stellen-IDs in gilt_fuer."""
import argparse
import json
from pathlib import Path
import yaml
from neue_regeln import FRONTMATTER, KATEGORIEN, alte_stellen_ids, git_paths, lesen, lesen_md, scope_migrieren


def umstellen(raw, aliases):
    if not FRONTMATTER.fullmatch(raw) or "gilt_fuer" not in raw.split("---", 2)[1]:
        return raw, 0
    meta, mark = lesen_md(raw)
    old = meta.get("gilt_fuer")
    if not isinstance(old, list) or not any(isinstance(r, dict) and "fragdenstaat_id" in r for r in old):
        return raw, 0
    new = scope_migrieren(old, aliases)
    if new is None:
        raise ValueError("Keine eindeutige Stellen-ID für mindestens einen Eintrag, oder doppelte Zuordnung.")
    node = yaml.compose(mark[1], Loader=yaml.SafeLoader)
    areas = next(v for k, v in node.value if k.value == "gilt_fuer")
    edits = []
    for i, entry in enumerate(areas.value):
        pairs = [(k, v) for k, v in entry.value if k.value == "fragdenstaat_id"]
        if not pairs:
            continue
        if "stellen_id" in old[i]:
            raise ValueError("Beide IDs bereits vorhanden; Eintrag bitte einzeln prüfen.")
        k, v = pairs[0]
        if "\n" in mark[1][k.start_mark.index:v.end_mark.index]:
            raise ValueError("Mehrzeilige Quellen-ID; bitte einzeln prüfen.")
        start = mark.start(1)
        edits.append((start + k.start_mark.index, start + v.end_mark.index, "stellen_id: " + new[i]["stellen_id"]))
    for left, right, value in reversed(edits):
        raw = raw[:left] + value + raw[right:]
    if lesen_md(raw)[0] != {**meta, "gilt_fuer": new}:
        raise ValueError("Beim Umbau wurden weitere Daten verändert.")
    return raw, len(edits)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--schreiben", action="store_true", help="Nur Markdown ändern, JSON erzeugt der PR-Check.")
    args = parser.parse_args()
    aliases = alte_stellen_ids(args.root)
    changed, blocked = {}, {}
    for path in git_paths(args.root, "ls-files", "-z", "--", *KATEGORIEN):
        if len(path.parts) != 3 or path.name != "dokument.md":
            continue
        old = lesen(args.root, path)
        try:
            new, count = umstellen(old, aliases)
        except (ValueError, yaml.YAMLError) as exc:
            blocked[str(path)] = str(exc)
            continue
        if count:
            changed[str(path)] = count
            if args.schreiben:
                (args.root / path).write_bytes(new.encode("utf-8"))
    print(json.dumps({"zuordnungen": sum(changed.values()), "regeln": len(changed), "dateien": changed, "offen": blocked}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
