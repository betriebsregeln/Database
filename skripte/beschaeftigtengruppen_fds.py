"""Erstellt Prüfvorschläge für abstrakte Beschäftigtengruppen aus FragDenStaat-IDs.

Der Lauf ist vollständig offline. Er verändert keine Daten im Repository.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import unicodedata

from beschaeftigtengruppen import BS, G, REPO, header

EMPLOYMENT = re.compile(r"^(?:beschäftigte(?:n)?|mitarbeitende(?:n)?|belegschaft)(?:$|[ :])")
ROLE_PREFIX = re.compile(r"^(?:beschäftigte|mitarbeitende|belegschaft)\s+(?:von|der|des|bei)\s+")


def fds_id(value):
    if type(value) is int and value > 0:
        return str(value)
    if isinstance(value, str) and re.fullmatch(r"[1-9][0-9]*", value):
        return value
    return None


def normalize(value):
    return " ".join(unicodedata.normalize("NFC", value).casefold().split())


def propose(entries, groups, revision):
    """Trennt sichere Deduplikation von mehrdeutigen Gruppennamen."""
    records = [(p, d) for p, d in entries if d.get("stellen_id") == Path(p).stem
               and BS.fullmatch(Path(p).stem)]
    bs_count = Counter(d["stellen_id"] for _, d in records)
    fds_count = Counter(fds_id(d.get("fragdenstaat_id")) for _, d in records)
    by_place = {}
    for g in groups:
        target = g.get("uebergeordnet_stellen_id")
        name = g.get("name")
        if (g.get("art") == "geltungsgruppe" and isinstance(target, str)
                and isinstance(name, str) and EMPLOYMENT.match(normalize(name))):
            by_place.setdefault(target, []).append(normalize(name))

    rows, skipped = [], Counter()
    ambiguous = []
    for path, meta in records:
        raw = meta.get("fragdenstaat_id")
        if raw is None or raw == "":
            continue
        pid = fds_id(raw)
        bs = meta["stellen_id"]
        name = meta.get("name")
        if pid is None or not isinstance(name, str) or not name.strip():
            skipped["ungueltige_id_oder_name"] += 1
            continue
        if bs_count[bs] > 1 or fds_count[pid] > 1:
            skipped["mehrdeutige_id"] += 1
            ambiguous.append({"stellen_id": bs, "fragdenstaat_id": pid, "grund": "Mehrdeutige Kennung"})
            continue
        name = " ".join(name.split())
        names = by_place.get(bs, [])
        if any(ROLE_PREFIX.sub("", n) == normalize(name) for n in names):
            skipped["allgemeine_gruppe_bereits_vorhanden"] += 1
            continue
        if names:
            skipped["bestehende_gruppe_pruefen"] += 1
            ambiguous.append({"stellen_id": bs, "fragdenstaat_id": pid,
                              "grund": "Bestehende Beschäftigtengruppe auf Überschneidung prüfen"})
            continue
        rows.append({
            "stellen_id": bs,
            "fragdenstaat_id": pid,
            "stelle": name,
            "gruppenname": f"Beschäftigte von {name}",
            "art": "geltungsgruppe",
            "uebergeordnet_stellen_id": bs,
            "stelle_github": REPO + revision + "/" + path,
            "status": "vorschlag_ungeprueft",
            "hinweis": "Die FragDenStaat-ID identifiziert die Stelle, belegt aber keine Beschäftigung und keinen Geltungsbereich.",
        })
    key = lambda row: int(row["stellen_id"][2:])
    return {"revision": revision, "vorschlaege": sorted(rows, key=key),
            "pruefbedarf": sorted(ambiguous, key=key), "ausgelassen": dict(skipped)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--revision", required=True, help="Git-Commit des geprüften Stands")
    parser.add_argument("--out", required=True, type=Path, help="Neue JSON-Datei außerhalb des Repos")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-f0-9]{40}", args.revision):
        parser.error("Git-Revision mit 40 kleinen Hex-Zeichen angeben.")
    root, out = args.root.resolve(), args.out.resolve()
    if out == root or root in out.parents:
        parser.error("Vorschlagsdatei außerhalb des Repository-Verzeichnisses ablegen.")
    if not (root / "Stellen").is_dir() or not (root / "Gruppen").is_dir():
        parser.error("Stellen- und Gruppenverzeichnis im gewählten Stand fehlen.")
    entries = [(p.relative_to(root).as_posix(), header(p))
               for p in sorted((root / "Stellen").rglob("bs*.md")) if BS.fullmatch(p.stem)]
    groups = []
    for p in sorted((root / "Gruppen").rglob("g*.md")):
        if G.fullmatch(p.stem):
            record = header(p)
            if record.get("gruppen_id") != p.stem:
                raise ValueError(f"Gruppen-ID stimmt nicht: {p.relative_to(root)}")
            groups.append(record)
    result = propose(entries, groups, args.revision)
    with out.open("x", encoding="utf-8") as file:
        json.dump(result, file, ensure_ascii=False, indent=2)
        file.write("\n")
    print(f"{len(result['vorschlaege'])} Vorschläge, {len(result['pruefbedarf'])} Fälle mit Prüfbedarf.")


if __name__ == "__main__":
    main()
