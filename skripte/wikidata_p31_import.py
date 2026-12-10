"""Erzeugt prüfbare Stellen-Änderungen aus dem Wikidata-P31-Abgleich; kein Push."""
import argparse
from collections import Counter
import json
from pathlib import Path, PurePosixPath

from datenfelder import feldbelege_pruefen, feldschema
from gruppengeltung import bemerkung_aktiv
from neue_regeln import ist_beleg_url, ist_stellendatei, lesen, lesen_md, yaml_abschnitte_setzen
from wikidata_ist_eine import qid


def importieren(root, snapshot, auswahl=(), limit=100):
    day, entities = snapshot["abgerufen_am"], snapshot["stellen"]
    schema = root / "DATENFELDER.md"
    bemerkungspflicht = schema.is_file() and bemerkung_aktiv(feldschema(schema.read_text(encoding="utf-8")))
    entries, counts = [], Counter()
    for path in sorted((root / "Stellen").rglob("bs*.md")):
        relative = PurePosixPath(path.relative_to(root).as_posix())
        if not ist_stellendatei(relative):
            continue
        raw = lesen(root, relative)
        meta, marker = lesen_md(raw)
        id_ = meta.get("wikidata_id")
        if qid(id_):
            counts[id_] += 1
            if (not auswahl or path.stem in auswahl) and meta.get("stellen_id") == path.stem:
                entries.append((relative, raw, meta, marker))
    changes, skipped = {}, Counter()
    for relative, raw, meta, marker in entries:
        id_ = meta["wikidata_id"]
        classes = entities.get(id_)
        if counts[id_] != 1:
            skipped["mehrdeutige_wikidata_id"] += 1
            continue
        if not isinstance(classes, list) or not classes or not all(qid(value) for value in classes):
            skipped["keine_p31_werte"] += 1
            continue
        classes = sorted(set(classes))
        if meta.get("ist_eine"):
            skipped["bereits_erfasst" if sorted(meta["ist_eine"]) == classes else "bestehende_klassifikation"] += 1
            continue
        if len(changes) >= limit:
            skipped["ausserhalb_des_limits"] += 1
            continue
        url = f"https://www.wikidata.org/wiki/{id_}#P31"
        version = snapshot.get("revisionen", {}).get(id_)
        if type(version) is int and version > 0:
            url = f"https://www.wikidata.org/w/index.php?title={id_}&oldid={version}#P31"
        updates = {
            "ist_eine": classes,
            "feldbelege": list(meta.get("feldbelege", [])) + [{
                "felder": [f"ist_eine[{i}]" for i in range(1, len(classes) + 1)],
                "fundstelle": url, "abrufdatum": day,
                **({"bemerkung": "Die verlinkte Wikidata-Fassung nennt diese direkten Klassen unter P31."}
                   if bemerkungspflicht else {}),
            }],
        }
        feldbelege_pruefen({**meta, **updates}, meta, "Stelle", ist_beleg_url,
                           bemerkungspflicht=bemerkungspflicht)
        changes[relative] = yaml_abschnitte_setzen(raw, meta, marker, updates)
    return changes, dict(skipped)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--snapshot", type=Path, required=True)
    parser.add_argument("--stellen", nargs="*", default=[])
    parser.add_argument("--limit", type=int, default=100)
    parser.add_argument("--schreiben", action="store_true", help="Nur die lokalen Stellendateien ändern")
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("--limit muss positiv sein")
    snapshot = json.loads(args.snapshot.read_text(encoding="utf-8"))
    changes, skipped = importieren(args.root, snapshot, args.stellen, args.limit)
    for path, source in changes.items():
        print(path)
        if args.schreiben:
            (args.root / path).write_bytes(source.encode("utf-8"))
    print(json.dumps({"vorschlaege": len(changes), "geschrieben": args.schreiben,
                      "uebersprungen": skipped}, ensure_ascii=False))


if __name__ == "__main__":
    main()
