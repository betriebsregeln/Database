"""One-time lossless pairing of legacy rule types and name-list records."""
import argparse
from collections import Counter
from pathlib import Path
import re

from neue_regeln import (
    Formatfehler, NAMENSLISTEN_TYPEN, ist_stellendatei, lesen_md, listen_index,
    schluessel, stelle_synchronisieren, typen_index, yaml_abschnitte_setzen,
    zugehoerige_liste,
)


def reconcile(meta):
    types = typen_index(meta)
    lists, idx = listen_index(meta)
    linked = {zugehoerige_liste(t, idx) for t in types}
    extra = {key for key in lists if key not in linked}
    missing_lists = sum(zugehoerige_liste(t, idx) is None for t in types)
    if not extra and not missing_lists:
        return None, (0, 0)
    added = []
    for key in lists:
        if key not in extra:
            continue
        name = schluessel(key)
        typ = NAMENSLISTEN_TYPEN.get(name, name)
        row = lists[key]
        if not isinstance(row, dict):
            raise Formatfehler(f"Namensliste {key} ist kein Objekt; Einzelprüfung nötig.")
        source = row.get("quelle")
        sourced = bool(isinstance(source, str) and re.fullmatch(r"https?://[^\s]+", source))
        # Die drei betroffenen DV-Listen wurden anhand ihrer vorhandenen Quellen
        # und Bemerkungen geprüft; auch BS158 belegt DVs trotz unvollständiger Liste.
        confirmed = sourced and typ == "dienstvereinbarung" and meta.get("stellen_id") in {"bs158", "bs62", "bs6042"}
        added.append({
            "regeltyp": typ,
            "regeltyp_sicherheit": "sicher" if confirmed else "unsicher",
            "quelle": source if sourced else None,
            "bemerkung": ("Durch die vorhandene Namensliste belegt." if confirmed else
                          "Vorläufig aus dem vorhandenen Namenslistenfeld übernommen. Das Feld allein belegt nicht, dass die Stelle diesen Regeltyp hat."),
        })
    candidate = {**meta, "hat_regeltypen": [*meta.get("hat_regeltypen", []), *added]}
    fixed = stelle_synchronisieren(meta, candidate)
    new_types = typen_index(fixed)
    new_lists, new_idx = listen_index(fixed)
    if {zugehoerige_liste(t, new_idx) for t in new_types} != new_lists.keys():
        raise Formatfehler("Unvollständige Paarung.")
    if not all(new_lists[key] == value for key, value in lists.items()):
        raise Formatfehler("Bestehende Namenslisten dürfen sich nicht ändern.")
    if not all(new_types[key] == value for key, value in types.items()):
        raise Formatfehler("Bestehende Regeltypen dürfen sich nicht ändern.")
    return fixed, (len(added), missing_lists)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    totals = Counter()
    changes = {}
    for path in sorted((args.root / "Stellen").rglob("bs*.md")):
        if not ist_stellendatei(path.relative_to(args.root)):
            continue
        raw = path.read_bytes().decode("utf-8")
        meta, marker = lesen_md(raw)
        if meta["stellen_id"] != path.stem:
            raise Formatfehler(f"{path}: Stellen-ID stimmt nicht überein.")
        totals["dateien"] += 1
        fixed, (types, lists) = reconcile(meta)
        if fixed is not None:
            result = yaml_abschnitte_setzen(raw, meta, marker, fixed)
            final, _ = lesen_md(result)
            if reconcile(final)[0] is not None:
                raise Formatfehler(f"{path}: Zweiter Lauf wäre nicht leer.")
            changes[path] = result
            totals.update({ "typen_neu": types, "namenslisten_neu": lists, "geandert": 1})
    if totals["dateien"] < 42000:
        raise Formatfehler("Stellenbestand unvollständig, keine Änderung.")
    print(dict(totals))
    if args.apply:
        for path, result in changes.items():
            path.write_bytes(result.encode("utf-8"))


if __name__ == "__main__":
    main()
