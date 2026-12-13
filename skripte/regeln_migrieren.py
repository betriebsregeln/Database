"""Regel-Metadaten verlustfrei auf Beleglisten umstellen. Standard ist ein Prüflauf."""
import argparse
from collections import Counter
from copy import deepcopy
from functools import lru_cache
import os
from pathlib import Path
import re
import stat
import subprocess
import tempfile
from urllib.parse import urlsplit

import yaml

from neue_regeln import (KATEGORIEN, git_paths, ist_beleg_url, lesen, lesen_md,
                         quellen_erweitern, regel_ordner, stellen_index)
from schema_v2 import SCHEMA_V2, domain_erlaubt, pruefen_v2, schema_laden

BELEG = ("fundstelle", "abrufdatum", "bemerkung")


def belege(row, prefix=""):
    key = prefix + "belege"
    alt = {k: row[prefix+k] for k in BELEG if prefix+k in row}
    if not alt:
        return
    if key in row or not alt.get("fundstelle") or not alt.get("bemerkung"):
        raise ValueError(f"{prefix}belege: gemischter oder unvollständiger Einzelbeleg")
    for k in alt:
        del row[prefix+k]
    row[key] = [alt]


def dokumente(meta):
    volltext = {k.removeprefix("volltext."): v for k, v in meta.items() if k.startswith("volltext.")}
    teile = []
    if "belege" in volltext and "link_zum_dokument_im_repo" not in volltext:
        teile.append({"dokumentenart": "Volltext", "bezeichnung": meta["titel"], **volltext})
        for k in volltext:
            del meta["volltext." + k]
    anlagen = meta.get("anlagen", [])
    if anlagen and all("belege" in a and "link_zum_dokument_im_repo" not in a for a in anlagen):
        teile.extend({"dokumentenart": "Anlage", **a} for a in anlagen)
        del meta["anlagen"]
    if not teile:
        return
    if meta.get("dokumente"):
        raise ValueError("Dokumente und alte Dokumentangaben gemeinsam vorhanden")
    meta["dokumente"] = [{"dokument_id": f"{meta['dokument_id']}-d{i:03d}", **teil}
                         for i, teil in enumerate(teile, 1)]


def migrieren(alt, schema):
    neu = deepcopy(alt)
    for feld in [*schema["regel"]["skalare_mit_beleg"], "volltext"]:
        belege(neu, feld + ".")
    if isinstance(neu.get("bereitgestellt_von"), str):
        if not neu.get("bereitgestellt_von.belege"):
            raise ValueError("Bereitstellung ohne Beleg")
        neu["bereitgestellt_von"] = [{"stellen_id": neu["bereitgestellt_von"],
                                      "belege": neu.pop("bereitgestellt_von.belege")}]
    for feld in ("gilt_fuer", "gilt_nicht_fuer", "tarifgebiet", "ersetzt", "ersetzt_durch", "ergaenzt", "anlagen"):
        for row in neu.get(feld, []):
            if feld == "anlagen" and not ("fundstelle" in row or "abrufdatum" in row):
                continue
            belege(row)
    dokumente(neu)
    if neu == alt:
        return neu
    if neu.get("heutige_geltung") not in (None, "gilt noch", "gilt nicht mehr"):
        raise ValueError("Altstatus der heutigen Geltung und Bestätigungsdatum redaktionell prüfen")
    domains = set()
    for key, value in neu.items():
        if key.endswith(".belege"):
            domains.update(urlsplit(b["fundstelle"]).hostname for b in value)
        elif isinstance(value, list):
            for row in value:
                if isinstance(row, dict):
                    domains.update(urlsplit(b["fundstelle"]).hostname for b in row.get("belege", []))
    fremd = {host for host in domains if not domain_erlaubt(host, schema["quellendomains"])}
    if fremd:
        raise ValueError("Quelle außerhalb der Liste: " + ", ".join(sorted(map(str, fremd))))
    sortiert = {}
    for key in neu:
        sortiert[key] = neu[key]
        if key + ".belege" in neu:
            sortiert[key + ".belege"] = neu[key + ".belege"]
    return sortiert


def rendern(text, marker, neu):
    kopf = marker[1]
    if re.search(r"(^|\s)#", kopf) or any(isinstance(t, (yaml.tokens.AnchorToken, yaml.tokens.AliasToken))
                                         for t in yaml.scan(kopf)):
        raise ValueError("YAML-Kommentare oder Anker manuell prüfen")
    eol = "\r\n" if "\r\n" in text[:marker.start(1)] else "\n"
    yaml_text = yaml.safe_dump(neu, allow_unicode=True, sort_keys=False, width=120, line_break=eol)
    result = text[:marker.start(1)] + yaml_text.removesuffix(eol) + text[marker.end(1):]
    if lesen_md(result)[0] != neu:
        raise ValueError("YAML-Rückprüfung fehlgeschlagen")
    return result


def ersetzen(path, vorher, nachher):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        name = Path(tmp.name)
        try:
            tmp.write(nachher.encode("utf-8"))
            tmp.flush()
            os.fchmod(tmp.fileno(), stat.S_IMODE(path.stat().st_mode))
            if path.is_symlink() or path.read_bytes() != vorher.encode("utf-8"):
                raise ValueError("Datei wurde zwischenzeitlich geändert")
            os.replace(name, path)
        finally:
            name.unlink(missing_ok=True)


def lauf(root, ids, schreiben):
    schema = schema_laden((root / SCHEMA_V2).read_text(encoding="utf-8"))
    quellen_erweitern(schema, root, "HEAD")
    ordner = regel_ordner(git_paths(root, "ls-files", "-z", "--", *KATEGORIEN))
    dateien = [f / "dokument.md" for f, files in ordner.items() if f / "dokument.md" in files]
    regeln = Counter(p.parent.name for p in dateien)
    if ids - regeln.keys():
        raise ValueError("Unbekannte IDs: " + ", ".join(sorted(ids - regeln.keys())))
    geaendert = set(git_paths(root, "diff", "--name-only", "-z", "HEAD", "--", *KATEGORIEN))
    stellen = stellen_index(root)

    @lru_cache(maxsize=2048)
    def stelle(sid):
        paths = stellen.get(sid, [])
        if len(paths) != 1:
            return {}
        data = lesen_md(lesen(root, paths[0]))[0]
        return data if data.get("stellen_id") == sid else {}

    statistik = Counter()
    for path in sorted(dateien):
        rid = path.parent.name
        if ids and rid not in ids:
            continue
        try:
            text = lesen(root, path)
            alt, marker = lesen_md(text)
            if alt.get("dokument_id") != rid or regeln[rid] != 1:
                raise ValueError("ID nicht eindeutig oder falscher Ordner")
            neu = migrieren(alt, schema)
            if neu == alt:
                statistik["unverändert"] += 1
                continue
            if path in geaendert:
                raise ValueError("Lokale Änderungen vorhanden")
            pruefen_v2(neu, alt, "regel", schema, schema["regeltypen"], url_ok=ist_beleg_url,
                       stelle_ok=lambda sid: bool(stelle(sid)), regel_ok=lambda r: regeln[r] == 1,
                       read_stelle=stelle)
            if schema["regeltypen"][neu["regeltyp"]] != KATEGORIEN[path.parts[0]]:
                raise ValueError("Regeltyp passt nicht zur Ablage")
            result = rendern(text, marker, neu)
            if schreiben:
                ersetzen(root / path, text, result)
            statistik["migrierbar"] += 1
        except (ValueError, KeyError, TypeError, AttributeError, OSError, yaml.YAMLError) as exc:
            print(f"{path}: {exc}")
            statistik["offen"] += 1
    return statistik


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ids", nargs="*", help="Nur diese Regel-IDs bearbeiten, sonst alle")
    parser.add_argument("--schreiben", action="store_true", help="Geprüfte Markdown-Dateien ändern")
    args = parser.parse_args()
    try:
        ergebnis = lauf(Path(__file__).resolve().parents[1], set(args.ids), args.schreiben)
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
    modus = "geschrieben" if args.schreiben else "migrierbar"
    print(f"{ergebnis['migrierbar']} {modus}, {ergebnis['unverändert']} unverändert, {ergebnis['offen']} offen.")
    return int(bool(ergebnis["offen"]))


if __name__ == "__main__":
    raise SystemExit(main())
