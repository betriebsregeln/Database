"""Prüft den gesamten Bestand auf dokumentierte Feldnamen, ohne Daten zu ändern."""
import argparse
import csv
import subprocess
from collections import Counter
from pathlib import Path

import yaml

from datenfelder import altformat_aus_checkout, feldschema, pruefschema_datei, unbekannte_felder
from neue_regeln import (KATEGORIEN, Formatfehler, git_paths, ist_stellendatei,
                         json_lesen, lesen, lesen_md, regel_ordner)


def pruefe_bestand(root):
    alt = altformat_aus_checkout(root)
    schema = alt[0] if alt else feldschema(pruefschema_datei(root).read_text(encoding="utf-8"))
    folders = regel_ordner(git_paths(root, "ls-files", "-z", "--", *KATEGORIEN))
    counts, results = Counter(), []
    for path in git_paths(root, "ls-files", "-z", "--", "Stellen"):
        if not ist_stellendatei(path):
            continue
        counts["Stellen"] += 1
        try:
            meta, _ = lesen_md(lesen(root, path))
            results.extend((path, shown, "Feld nicht dokumentiert")
                           for _, shown, _ in unbekannte_felder(meta, schema["Stelle"]))
        except (ValueError, OSError, yaml.YAMLError) as ex:
            results.append((path, "", f"Nicht prüfbar: {ex}"))
    for folder, members in sorted(folders.items()):
        counts["Regeln"] += 1
        for ext in ("md", "json"):
            path = folder / f"dokument.{ext}"
            if path not in members:
                results.append((path, "", "Erwartete Datei fehlt"))
                continue
            counts[f"Regel-{ext}"] += 1
            try:
                raw = lesen(root, path)
                if ext == "json":
                    data = json_lesen(raw)
                    results.extend((path, shown, "Feld nicht dokumentiert")
                                   for _, shown, _ in unbekannte_felder(
                                       data, schema["JSON-Hülle"], json_huelle=True))
                    meta = data["metadaten"]
                    prefix = "metadaten."
                else:
                    meta, _ = lesen_md(raw)
                    prefix = ""
                results.extend((path, prefix + shown, "Feld nicht dokumentiert")
                               for _, shown, _ in unbekannte_felder(meta, schema["Betriebsregel"]))
            except (ValueError, OSError, yaml.YAMLError) as ex:
                results.append((path, "", f"Nicht prüfbar: {ex}"))
    return counts, sorted(results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, help="Bericht mit Datei und genauem Feldpfad")
    args = parser.parse_args()
    root = Path.cwd()
    try:
        counts, results = pruefe_bestand(root)
        if args.csv:
            with args.csv.open("x", encoding="utf-8-sig", newline="") as file:
                writer = csv.writer(file, delimiter=";")
                writer.writerow(("Datei", "Feld", "Befund"))
                writer.writerows(results)
        else:
            for path, field, reason in results:
                print(f"{path}: {field}: {reason}")
    except (Formatfehler, ValueError, OSError, subprocess.CalledProcessError) as ex:
        parser.exit(2, f"Bestandsprüfung fehlgeschlagen: {ex}\n")
    print(", ".join(f"{n} {name}" for name, n in counts.items()))
    print(f"{len(results)} Befunde in {len({x[0] for x in results})} Dateien.")
    return int(bool(results))


if __name__ == "__main__":
    raise SystemExit(main())
