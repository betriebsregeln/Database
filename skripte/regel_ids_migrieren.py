"""Nummerngleiche Umstellung br -> r in einer lokalen Kopie, standardmäßig lesend."""
import argparse
import json
from pathlib import Path
import re

import yaml

from regel_ids_migrationsplan import HEADER, plan


def umstellungsdaten(root, rows):
    """Prüft alle Änderungen vor dem ersten Schreibzugriff."""
    prepared = []
    for row in rows:
        old, new = row["alt"], row["neu"]
        src, dst = root / row["pfad_alt"], root / row["pfad_neu"]
        if dst.exists() or dst.is_symlink():
            raise ValueError(f"Ziel existiert: {dst.relative_to(root)}")
        md, js = (src / n for n in ("dokument.md", "dokument.json"))
        md_text, js_text = (f.read_bytes().decode("utf-8") for f in (md, js))
        head = HEADER.match(md_text)
        before = yaml.safe_load(head[1])
        idline = re.compile(r'(?m)^([ \t]*dokument_id[ \t]*:[ \t]*)(["\']?)' + re.escape(old) + r'\2(?=[ \t]*(?:#|\r?$))')
        yaml_text, md_count = idline.subn(lambda m: m[1]+m[2]+new+m[2], head[1])
        old_json = json.loads(js_text)
        jsonid = re.compile(r'("dokument_id"\s*:\s*")' + re.escape(old) + r'(")')
        new_json, json_count = jsonid.subn(lambda m: m[1]+new+m[2], js_text)
        expected = dict(old_json)
        expected["metadaten"] = dict(expected["metadaten"], dokument_id=new)
        if md_count != 1 or yaml.safe_load(yaml_text) != dict(before, dokument_id=new):
            raise ValueError(f"Nicht verlustfrei änderbare Markdown-ID: {row['pfad_alt']}")
        if json_count != 1 or json.loads(new_json) != expected:
            raise ValueError(f"Nicht verlustfrei änderbare JSON-ID: {row['pfad_alt']}")
        new_md = md_text[:head.start(1)] + yaml_text + md_text[head.end(1):]
        assert new_md[HEADER.match(new_md).end():] == md_text[head.end():]
        prepared.append((src, dst, new_md.encode(), new_json.encode()))
    return prepared


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--schreiben", action="store_true", help="Nur in einer lokalen isolierten Kopie anwenden.")
    modes.add_argument("--nur-r", action="store_true", help="Fehlschlag, solange br-Ordner übrig sind.")
    args = parser.parse_args()
    result = plan(args.root)
    if result["blocker"]:
        raise SystemExit(json.dumps(result["blocker"], ensure_ascii=False))
    rows = result["verschiebungen"]
    if args.nur_r and rows:
        raise SystemExit(f"{len(rows)} Altordner mit br-ID vorhanden.")
    prepared = umstellungsdaten(args.root, rows)
    if args.schreiben:
        for src, dst, md, js in prepared:
            src.rename(dst)
            (dst / "dokument.md").write_bytes(md)
            (dst / "dokument.json").write_bytes(js)
        final = plan(args.root)
        if final["blocker"] or final["verschiebungen"] or final["regelordner"] != result["regelordner"]:
            raise SystemExit("Nachprüfung fehlgeschlagen.")
    print(json.dumps({"regeln": result["regelordner"], "umstellungen": len(rows),
                      "geschrieben": args.schreiben}, ensure_ascii=False))


if __name__ == "__main__":
    main()
