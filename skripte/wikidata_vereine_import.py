"""Erfasst deutsche Wikidata-Vereine und ihre abstrakten Mitgliedergruppen paarweise."""
import argparse
from collections import Counter, defaultdict
import csv
from html import escape
import json
from pathlib import Path
import re
import unicodedata

import yaml

from datenfelder import feldschema
from gruppengeltung import bemerkung_aktiv, gruppenmodell


LEGAL = {"Q9299236", "Q111085686", "Q444863"}
REGISTERED = "Q9299236"
Q = re.compile(r"Q[1-9][0-9]*\Z")
B = re.compile(r"bs([1-9][0-9]*)\.md\Z")
G = re.compile(r"g([1-9][0-9]*)\.md\Z")
LAW = "https://www.gesetze-im-internet.de/bgb/__57.html"
MEMBERS = "https://www.gesetze-im-internet.de/bgb/__32.html"


def name_key(value):
    name = unicodedata.normalize("NFKC", value).casefold()
    name = re.sub(r"\s+e\s*\.?\s*v\s*\.?$", "", name)
    return "".join(c for c in name if c.isalnum())


def parse(path):
    with path.open(encoding="utf-8") as file:
        if file.readline().strip() != "---":
            return {}
        lines = []
        for line in file:
            if line.strip() == "---":
                break
            lines.append(line)
    return yaml.load("".join(lines), Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader)) or {}


def gather(bindings):
    entities = {}
    for row in bindings:
        def value(key):
            return row.get(key, {}).get("value", "")
        qid = value("item").rsplit("/", 1)[-1]
        name = " ".join(value("name").split())
        if not Q.fullmatch(qid) or not name_key(name) or name == qid:
            continue
        entry = entities.setdefault(qid, {"names": set(), "forms": set(), "fds": set(),
                                           "closed": False, "abroad": False, "p31": False})
        entry["names"].add(name)
        form = value("form").rsplit("/", 1)[-1]
        if form in LEGAL:
            entry["forms"].add(form)
        if value("fds"):
            entry["fds"].add(value("fds"))
        for flag, key in [("closed", "closed"), ("abroad", "countryOther"), ("p31", "klasse")]:
            entry[flag] |= value(key) in {"true", "1"}
    return entities


def review(root, entities):
    by_q, by_name, bs_files, existing_groups = defaultdict(list), defaultdict(list), {}, set()
    for path in (root / "Stellen").rglob("bs*.md"):
        if not B.fullmatch(path.name):
            continue
        meta = parse(path)
        key = name_key(meta.get("name", "") or "")
        if key:
            by_name[key].append(path.stem)
        qid = meta.get("wikidata_id")
        if isinstance(qid, str) and Q.fullmatch(qid):
            by_q[qid].append((path.relative_to(root), meta))
        bs_files[path.stem] = path
    for path in (root / "Gruppen").glob("g*.md"):
        if G.fullmatch(path.name):
            meta = parse(path)
            if meta.get("art") == "geltungsgruppe" and re.match(r"^(Vereinsmitglieder|Mitglieder)(?:\b|:)",meta.get("name",""),re.I):
                existing_groups.add(meta.get("uebergeordnet_stellen_id"))
    names = Counter(name_key(next(iter(v["names"]))) for v in entities.values() if len(v["names"]) == 1)
    result = []
    for qid, row in entities.items():
        name = sorted(row["names"])[0]
        prior = by_q[qid]
        status = "neu"
        if row["closed"] or row["abroad"]:
            status = "aufgeloest_oder_widerspruechlicher_deutschlandbezug"
        elif len(row["names"]) != 1 or len(prior) > 1 or len(row["forms"]) > 1:
            status = "mehrdeutig"
        elif len(prior) == 1:
            p, meta = prior[0]
            status = "gruppe_bereits_vorhanden" if p.stem in existing_groups else "bestehende_stelle"
            if row["fds"] and set(row["fds"]) != {str(meta.get("fragdenstaat_id"))}:
                status = "fragdenstaat_zuordnung_pruefen"
        elif row["fds"]:
            status = "fragdenstaat_zuordnung_pruefen"
        elif names[name_key(name)] > 1 or name_key(name) in by_name:
            status = "namenskonflikt_pruefen"
        elif row["forms"] != {REGISTERED}:
            status = "vereinsform_oder_stammdaten_pruefen"
        result.append({"qid":qid,"name":name,"form":",".join(sorted(row["forms"])),"p31_verein":row["p31"],
                       "vorhandene_stelle":prior[0][0].as_posix() if len(prior)==1 else "",
                       "gruppenname":f"Vereinsmitglieder: {name}","status":status,
                       "fundstelle":f"https://www.wikidata.org/wiki/{qid}#"+("P1454" if row["forms"] else "P31")})
    return sorted(result,key=lambda r:(r["status"],"e.v." not in r["name"].casefold(),int(r["qid"][1:]))), bs_files


def write(root, path, meta, body):
    path = root / path
    if path.exists():
        raise ValueError(f"{path} ist schon belegt.")
    path.parent.mkdir(parents=True, exist_ok=True)
    data = yaml.safe_dump(meta, sort_keys=False, allow_unicode=True, width=1000)
    with path.open("x", encoding="utf-8") as file:
        file.write("---\n"+data+"---\n\n"+body+"\n")


def batch(root, rows, bs_files, day, limit, min_g, allowed):
    doc = root / "DATENFELDER.md"
    schema = feldschema(doc.read_text(encoding="utf-8")) if doc.is_file() else {}
    gruppe_neu = bool(schema) and gruppenmodell(schema)
    beleg_neu = bool(schema) and bemerkung_aktiv(schema)
    gruppen_quellen = not schema or ("quellen",) in schema.get("Gruppe", ())
    tag_quelle = not schema or ("hat_regeltypen", "quelle") in schema["Stelle"]

    def proof(fields, url, note):
        return {"felder": fields, "fundstelle": url, "abrufdatum": day,
                **({"bemerkung": note} if beleg_neu else {})}
    next_bs = max(int(bs[2:]) for bs in bs_files)+1
    next_g = max(min_g, max((int(G.fullmatch(p.name)[1])+1 for p in (root/"Gruppen").glob("g*.md") if G.fullmatch(p.name)),default=1))
    written = []
    for row in [r for r in rows if r["status"] in allowed][:limit]:
        q,name,status = row["qid"],row["name"],row["status"]
        src = f"https://www.wikidata.org/wiki/{q}"
        path = row["vorhandene_stelle"]
        if status == "neu":
            bs = "bs"+str(next_bs)
            start = ((next_bs-1)//400)*400+1
            path = f"Stellen/{start:05d}-{start+399:05d}/{bs}.md"
            next_bs += 1
            # Gesetzliche Pflicht belegt den Typ, nicht den Wortlaut, Stand oder ein konkretes Dokument.
            kind_fields = ["hat_regeltypen[1].regeltyp", "hat_regeltypen[1].regeltyp_sicherheit",
                           "namenslisten.vereinssatzung.regeltypen[1]"]
            if tag_quelle:
                kind_fields.append("hat_regeltypen[1].quelle")
            data = {"stellen_id":bs,"name":name,"wikidata_id":q,"zuordnung":"zugeordnet","zuletzt_abgeglichen":day,
                    "hat_regeltypen":[{"regeltyp":"vereinssatzung","regeltyp_sicherheit":"sicher",
                                       **({"quelle": LAW} if tag_quelle else {})}],
                    "namenslisten":{"vereinssatzung":{"regeltypen":["vereinssatzung"],"nachweise":{}}},
                    "feldbelege":[proof(["name","wikidata_id","zuordnung","zuletzt_abgeglichen"], src,
                                          "Über den Wikidata-Eintrag als Verein identifiziert."),
                                  proof(kind_fields, LAW, "§ 57 BGB verlangt eine Satzung; die konkrete Fassung ist nicht belegt.")]}
            if row["p31_verein"]:
                data["ist_eine"] = ["Q48204"]
                data["feldbelege"].append(proof(["ist_eine[1]"], src + "#P31", "Wikidata nennt direkt die Klasse Verein."))
            write(root,path,data,f"# {escape(name)}\n\n[Rechtsform laut Wikidata]({src}#P1454). Keine Aussage zur Gemeinnützigkeit, Informationspflicht oder zu einer konkreten Satzungsfassung.")
        else:
            bs = Path(path).stem
        g = "g"+str(next_g)
        next_g += 1
        relation = {"stellen_ids": [bs]} if gruppe_neu else {"uebergeordnet_stellen_id": bs}
        name_fields = ["name", "stellen_ids[1]" if gruppe_neu else "uebergeordnet_stellen_id"]
        role_fields = ["art"]
        if gruppen_quellen:
            name_fields.append("quellen[1]")
            role_fields.append("quellen[2]")
        group = {"gruppen_id":g,"name":row["gruppenname"],"art":"geltungsgruppe", **relation,
                 **({"quellen": [row["fundstelle"], MEMBERS]} if gruppen_quellen else {}),
                 "feldbelege":[proof(name_fields, row["fundstelle"],
                                      "Die Vereinsgruppe gehört zum belegten Verein; ihr Name ist redaktionell gebildet."),
                               proof(role_fields, MEMBERS,
                                     "§ 32 BGB beschreibt Vereinsmitglieder; er belegt keine konkrete Mitgliedschaft.")]}
        write(root,f"Gruppen/{g}.md",group,f"# {escape(row['gruppenname'])}\n\nAbstrakte Gruppe der Vereinsmitglieder der [zugeordneten Stelle](../{path}). Keine Einzelpersonen, Mitgliedszahlen oder Geltungszuordnungen.")
        written.append({"wiki":q,"stelle":path,"gruppe":f"Gruppen/{g}.md"})
    return written


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,required=True)
    p.add_argument("--wikidata",type=Path,required=True)
    p.add_argument("--abrufdatum",required=True)
    p.add_argument("--pruefliste",type=Path,required=True)
    p.add_argument("--manifest",type=Path)
    p.add_argument("--schreiben",type=int,default=0,help="Maximale Paarzahl; standardmäßig keine Datensätze schreiben")
    p.add_argument("--erste-gruppen-id",type=int,default=1)
    p.add_argument("--nur-neue",action="store_true")
    args=p.parse_args()
    from datetime import date
    date.fromisoformat(args.abrufdatum)
    if args.schreiben < 0: p.error("--schreiben muss positiv sein")
    entities=gather(json.loads(args.wikidata.read_text())["results"]["bindings"])
    rows, files=review(args.root,entities)
    if not rows: raise SystemExit("Keine auswertbaren Daten.")
    with args.pruefliste.open("w",encoding="utf-8-sig",newline="") as file:
        writer=csv.DictWriter(file,fieldnames=[*rows[0],"abrufdatum"],delimiter=";")
        writer.writeheader()
        for row in rows:
            writer.writerow({**{k:"'"+v if isinstance(v,str) and v.startswith(("=", "+", "-", "@")) else v for k,v in row.items()},"abrufdatum":args.abrufdatum})
    done=batch(args.root,rows,files,args.abrufdatum,args.schreiben,args.erste_gruppen_id,
               {"neu"} if args.nur_neue else {"neu","bestehende_stelle"}) if args.schreiben else []
    if args.manifest: args.manifest.write_text(json.dumps(done,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps({"wikidata_eintraege":len(entities),"status":Counter(r["status"] for r in rows),
                      "geschriebene_gruppen":len(done)},ensure_ascii=False))


if __name__=="__main__":
    main()
