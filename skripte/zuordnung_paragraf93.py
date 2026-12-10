#!/usr/bin/env python3
"""Find §-93 matches. Never writes to the source repository."""
import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

import yaml

from datenfelder import feldschema
from gruppengeltung import gruppenmodell
from neue_regeln import kanonischer_beleg


TYP = "hamburger_regelung_paragraf_93"
WARNUNG = "Kandidaten, keine geprüften Geltungszuordnungen. Nicht veröffentlichen."


def json_text(x):
    return json.dumps(x, ensure_ascii=False, indent=2) + "\n"


def frontmatter(path, txt=None):
    if txt is None:
        txt = path.read_text(encoding="utf-8")
    match = re.fullmatch(r"---\n(.*?)\n---(?:\n(.*))?", txt, flags=re.S)
    if not match:
        raise ValueError(f"{path}: Kein YAML-Frontmatter")
    m = yaml.safe_load(match[1])
    if not isinstance(m, dict):
        raise ValueError(f"{path}: Ungültige Metadaten")
    return m, match[2] or ""


def integer(x):
    return type(x) is int and x > 0


def recorded_stelle(row, stellen):
    bs = row.get("stellen_id")
    if isinstance(bs, str) and re.fullmatch(r"bs[1-9][0-9]*", bs):
        return bs
    fds = row.get("fragdenstaat_id")
    return stellen[fds][0]["stellen_id"] if integer(fds) and fds in stellen else None


def inventory(root):
    stellen, regeln = {}, {}
    if not all((root / p).is_dir() for p in ("Stellen", "Vereinbarungen", "Weisungen")):
        raise ValueError("Kein vollständiger Database-Checkout.")
    for p in sorted((root / "Stellen").glob("[0-9]*-*/bs*.md")):
        if not re.fullmatch(r"bs[0-9]+", p.stem):
            continue
        raw = p.read_text(encoding="utf-8")
        if "hat_regeltypen" not in raw:
            continue
        m, _ = frontmatter(p, raw)
        if m.get("zustaendigkeit") != "Hamburg":
            continue
        hints = m.get("hat_regeltypen", []) or []
        tag = [h for h in hints if isinstance(h, dict) and h.get("regeltyp") == TYP]
        if not tag:
            continue
        fds = m.get("fragdenstaat_id")
        if not integer(fds) or fds in stellen or len(tag) != 1 or m.get("stellen_id") != p.stem:
            raise ValueError(f"{p}: Fehlende/doppelte ID oder mehrfacher Regeltyp")
        stellen[fds] = (m, tag[0])
    for folder in ("Vereinbarungen", "Weisungen"):
        for p in sorted((root / folder).glob("*/dokument.json")):
            d = json.loads(p.read_text(encoding="utf-8"))
            m = d.get("metadaten", {})
            if m.get("regeltyp") != TYP:
                continue
            bid = m.get("dokument_id")
            if bid != p.parent.name or not re.fullmatch(r"(?:br|r)[1-9][0-9]*", bid) or bid in regeln:
                raise ValueError(f"{p}: Ungültige oder doppelte Regel-ID")
            existing = m.get("gilt_fuer") or []
            # Dieser Entwurf arbeitet noch mit Stellenpaaren. Eine bereits
            # als Gruppen-Geltung erfasste Regel nicht zurückmigrieren.
            if isinstance(existing, list) and existing and all(isinstance(z, str) for z in existing):
                continue
            if not isinstance(existing, list) or not all(isinstance(z, dict) and (recorded_stelle(z, stellen) or integer(z.get("fragdenstaat_id"))) for z in existing):
                raise ValueError(f"{p}: Ungültiges gilt_fuer")
            existing_ids = [recorded_stelle(z, stellen) or z.get("fragdenstaat_id") for z in existing]
            if len(set(existing_ids)) != len(existing_ids):
                raise ValueError(f"{p}: Doppelte vorhandene Stellenzuordnungen")
            regeln[bid] = (p, d, existing)
    if not stellen or not regeln:
        raise ValueError("Keine passenden Hamburger Stellen oder Regeln gefunden.")
    return stellen, regeln


def tag_quelle(meta, tag):
    pos = meta["hat_regeltypen"].index(tag) + 1
    proof = kanonischer_beleg(meta, f"hat_regeltypen[{pos}].regeltyp",
                              f"hat_regeltypen[{pos}].regeltyp_sicherheit")
    return proof["fundstelle"] if proof else tag.get("quelle")


def draft(stellen, regeln):
    kandid = []
    for fds, (m, tag) in sorted(stellen.items()):
        kandid.append(dict(fragdenstaat_id=fds, stellen_id=m["stellen_id"], name=m["name"],
            profil=f"https://fragdenstaat.de/behoerde/{fds}/", status="ungepruefter_kandidat",
            tag_sicherheit=tag.get("regeltyp_sicherheit"), tag_quelle=tag_quelle(m, tag)))
    rows = []
    for bid, (_, d, existing) in sorted(regeln.items(), key=lambda k: int(k[0][2:])):
        m = d["metadaten"]
        prior = {recorded_stelle(x, stellen) for x in existing}
        rows.append(dict(dokument_id=bid, titel=m["titel"], heutige_geltung=m.get("heutige_geltung"),
            vorhandenes_gilt_fuer=existing, gilt_fuer=[x for x in kandid if x["stellen_id"] not in prior]))
    return dict(schema_version=1, modus="nur_entwurf", warnung=WARNUNG,
        stellenzahl=len(stellen), regelzahl=len(regeln), anzahl_kandidaten=sum(len(x["gilt_fuer"]) for x in rows), regeln=rows)


def local_output(root, target):
    t = target.expanduser().resolve()
    if t == root or root in t.parents:
        raise ValueError("Ausgabe muss außerhalb des Database-Checkouts liegen.")
    if t.exists() or t.is_symlink():
        raise ValueError(f"Ausgabe existiert bereits: {t}")
    return t


def export(root, target, proofs, stellen, regeln):
    """Output complete MD/JSON pairs only for manually checked rows."""
    schema = root / "DATENFELDER.md"
    if schema.is_file() and gruppenmodell(feldschema(schema.read_text(encoding="utf-8"))):
        raise ValueError("Stellenpaare sind nur Entwürfe. Nach Gruppen-Umstellung nur belegte Gruppen zuordnen.")
    rows = json.loads(proofs.read_text(encoding="utf-8"))
    if not isinstance(rows, list) or not rows:
        raise ValueError("Belegdatei muss eine nichtleere JSON-Liste sein.")
    required = {"dokument_id", "fundstelle", "begruendung", "geltung_geprueft"}
    by_bs = {m["stellen_id"]:fds for fds,(m,_) in stellen.items()}
    additions, seen = {}, set()
    for x in rows:
        if not isinstance(x, dict) or not required <= set(x) <= required | {"weitere_fundstellen", "stellen_id", "fragdenstaat_id"} or x["geltung_geprueft"] is not True:
            raise ValueError("Jede Zeile braucht eine ausdrückliche Geltungsprüfung und alle Belegfelder.")
        bid, bs = x["dokument_id"], recorded_stelle(x, stellen)
        fds = by_bs.get(bs)
        if not isinstance(bid, str) or bid not in regeln or not integer(fds) or fds not in stellen:
            raise ValueError(f"Kein gültiges Regel/Stellen-Paar: {bid}, {fds}")
        if (bid, fds) in seen:
            raise ValueError(f"Doppeltes Regel/Stellen-Paar: {bid}, {fds}")
        seen.add((bid, fds))
        for key in ("fundstelle", "begruendung"):
            if not isinstance(x[key], str) or not x[key].strip():
                raise ValueError(f"Fehlender Beleg für {bid}, {fds}")
        m = regeln[bid][1]["metadaten"]
        more = x.get("weitere_fundstellen", [])
        if not isinstance(more, list):
            raise ValueError(f"{bid}, {fds}: weitere_fundstellen muss eine Liste sein.")
        urls = [x["fundstelle"], *more]
        title = m.get("titelquelle")
        if isinstance(title, dict):
            title = title.get("url")
        source = kanonischer_beleg(m, "titel")
        stelle_meta, tag = stellen[fds]
        blocked = {tag_quelle(stelle_meta, tag), title, source["fundstelle"] if source else None}
        unique = set()
        for url in urls:
            if not isinstance(url, str) or not url or any(c.isspace() for c in url):
                raise ValueError(f"{bid}, {fds}: Ungültige Fundstelle.")
            u = urlparse(url)
            if u.scheme != "https" or not u.hostname or u.username or u.password or url in blocked:
                raise ValueError(f"{bid}, {fds}: Benötigt eine HTTPS-Fundstelle zum Geltungsbereich, nicht bloß die Titelliste.")
            if url in unique:
                raise ValueError(f"{bid}, {fds}: Doppelte Fundstelle.")
            unique.add(url)
        if re.search(r"aufgehoben|au[ßs]er.?kraft|abgelaufen|historisch|ersetzt", str(m.get("heutige_geltung", "")), re.I):
            raise ValueError(f"{bid}: Historische Regel nicht als aktuell exportieren.")
        if bs not in {recorded_stelle(e, stellen) for e in regeln[bid][2]}:
            entry = {"stellen_id": bs, **{k: x[k] for k in ("fundstelle", "begruendung")}}
            if more:
                entry["weitere_fundstellen"] = more
            additions.setdefault(bid, []).append(entry)

    outputs = {}
    for bid, add in additions.items():
        p, d, existing = regeln[bid]
        md_path = p.with_suffix(".md")
        m, body = frontmatter(md_path)
        if m != d["metadaten"] or body.lstrip("\n") != d.get("text_markdown", ""):
            raise ValueError(f"{bid}: Markdown und JSON stimmen vor dem Export nicht überein.")
        migrated = []
        for entry in existing:
            key = recorded_stelle(entry, stellen)
            if not key:
                raise ValueError(f"{bid}: Altzuordnung zuerst eindeutig auf eine Stellen-ID umstellen.")
            migrated.append({**{k:v for k,v in entry.items() if k != "fragdenstaat_id"}, "stellen_id":key})
        m["gilt_fuer"] = migrated + sorted(add, key=lambda x: x["stellen_id"])
        out_d = {**d, "metadaten": m}
        fm = yaml.safe_dump(m, allow_unicode=True, sort_keys=False)
        if yaml.safe_load(fm) != json.loads(json_text(out_d))["metadaten"]:
            raise ValueError(f"{bid}: Fehler beim Erzeugen der Exportdateien.")
        outputs[p.relative_to(root)] = json_text(out_d)
        outputs[md_path.relative_to(root)] = "---\n" + fm + "---\n" + body
    if not outputs:
        return 0
    target.mkdir()
    for path, content in outputs.items():
        f = target / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(content, encoding="utf-8")
    return len(outputs) // 2


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("repo", type=Path, help="Pfad zum Database-Checkout")
    ap.add_argument("--entwurf", type=Path, help="Kandidaten-JSON außerhalb des Repos, noch nicht vorhanden")
    ap.add_argument("--belege", type=Path, help="manuell geprüfte Zuordnungen als JSON-Liste")
    ap.add_argument("--export", type=Path, help="neuer Ausgabeordner außerhalb des Repos; nur mit --belege")
    args = ap.parse_args()
    if bool(args.belege) != bool(args.export) or (args.entwurf and args.export):
        ap.error("--export und --belege zusammen oder stattdessen --entwurf")
    root = args.repo.resolve()
    try:
        stellen, regeln = inventory(root)
        if args.export:
            target = local_output(root, args.export)
            print(f"{export(root, target, args.belege, stellen, regeln)} Regelpaare exportiert; Repo unverändert.")
            return
        d = draft(stellen, regeln)
        if args.entwurf:
            with local_output(root, args.entwurf).open("x", encoding="utf-8") as f:
                f.write(json_text(d))
        print(f'{d["regelzahl"]} Regeln, {d["stellenzahl"]} Stellen, {d["anzahl_kandidaten"]} ungeprüfte Vorschläge. Repo unverändert.')
    except (OSError, ValueError, TypeError, yaml.YAMLError) as ex:
        ap.exit(1, f"Fehler: {ex}\n")


if __name__ == "__main__":
    main()
