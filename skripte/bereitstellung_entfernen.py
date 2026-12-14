"""Entfernt das abgeschaffte Metadatenfeld aus aktiven Regeln (Standard: Prüflauf)."""
import argparse
from pathlib import Path

from neue_regeln import KATEGORIEN, entferne_altfeld_bereitstellung, lesen
from schema_v2 import SCHEMA_V2, schema_laden


def plane(root):
    schema = schema_laden((root / SCHEMA_V2).read_text())
    if "bereitgestellt_von" in schema["regel"]["felder"]:
        raise ValueError("Zuerst das Prüfschema aktualisieren.")
    plan = {}
    for kategorie in KATEGORIEN:
        for path in sorted((root / kategorie).glob("r*/dokument.md")):
            rel = path.relative_to(root)
            vorher = lesen(root, rel)
            nachher = entferne_altfeld_bereitstellung(vorher)
            if vorher != nachher:
                plan[rel] = nachher
    return plan


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--schreiben", action="store_true", help="Nur dokument.md schreiben; CI erzeugt JSON.")
    args = parser.parse_args()
    plan = plane(args.repo)
    if args.schreiben:
        for path, data in plan.items():
            (args.repo / path).write_bytes(data.encode("utf-8"))
    print(f"{len(plan)} aktive Regeldateien {'bereinigt' if args.schreiben else 'zur Bereinigung vorgesehen'}.")


if __name__ == "__main__":
    main()
