"""Erstellt prüfbare Vorschläge, schreibt weder Stellen noch Gruppen."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import yaml

CLASSES = {
    "Q4830453": "Unternehmen (business)", "Q6881511": "Unternehmen (enterprise)",
    "Q783794": "Gesellschaft", "Q17990971": "Öffentliches Unternehmen",
    "Q249556": "Eisenbahnunternehmen", "Q270791": "Staatliches Unternehmen",
}
QID = re.compile(r"Q[1-9][0-9]*\Z")
BS = re.compile(r"bs[1-9][0-9]*\Z")
G = re.compile(r"g[1-9][0-9]*\Z")
ENDPOINT = "https://qlever.dev/api/wikidata"
REPO = "https://github.com/betriebsregeln/Database/blob/"


def header(path):
    with path.open(encoding="utf-8") as f:
        if f.readline().strip() != "---":
            return {}
        lines = []
        for line in f:
            if line.strip() == "---":
                break
            lines.append(line)
        else:
            raise ValueError(f"Unvollständiger YAML-Kopf: {path}")
    metadata = yaml.safe_load("".join(lines))
    if not isinstance(metadata, dict):
        raise ValueError(f"Kein Metadatenobjekt: {path}")
    return metadata


def records(root):
    candidates = defaultdict(list)
    existing = set()
    for path in (root / "Gruppen").glob("g*.md"):
        if G.fullmatch(path.stem):
            data = header(path)
            # Eine spezifische Geltungsgruppe (z. B. „… im Anwendungsbereich“)
            # ersetzt keine allgemeine Gruppe für die ganze Belegschaft.
            if (data.get("art") == "geltungsgruppe"
                    and re.match(r"^(Beschäftigte|Mitarbeitende|Belegschaft) (von|der|des|bei) ", data.get("name", ""), re.I)
                    and not re.search(r"im Anwendungsbereich|nur |sofern|\b(Abteilung|Standort|Referat|Geschäftsbereich)\b", data.get("name", ""), re.I)):
                existing.add(data.get("uebergeordnet_stellen_id"))
    for path in sorted((root / "Stellen").rglob("bs*.md")):
        if not BS.fullmatch(path.stem):
            continue
        data = header(path)
        qid = data.get("wikidata_id")
        if (data.get("stellen_id") == path.stem and isinstance(qid, str) and QID.fullmatch(qid)
                and isinstance(data.get("name"), str) and data["name"].strip()):
            candidates[qid].append((path.relative_to(root).as_posix(), data))
    return candidates, existing


def fetch_batch(ids):
    if not ids or not all(QID.fullmatch(qid) for qid in ids):
        raise ValueError("Keine gültige Wikidata-ID-Liste.")
    want = " ".join(f"wd:{qid}" for qid in ids)
    classes = " ".join(f"wd:{qid}" for qid in CLASSES)
    query = f"""PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
SELECT DISTINCT ?item ?class ?closed WHERE {{
 VALUES ?item {{ {want} }}
 VALUES ?class {{ {classes} }}
 ?item wdt:P31 ?class .
 BIND(EXISTS {{ ?item wdt:P576 ?date }} AS ?closed)
}}"""
    # Kleine, voneinander unabhängige GET-Blöcke; keine Einzelabfragen je Stelle.
    req = Request(ENDPOINT + "?" + urlencode({"query": query}), headers={
        "Accept": "application/sparql-results+json",
        "User-Agent": "Betriebsregeln-Beschaeftigtengruppen/1.0 (+https://github.com/betriebsregeln/Database)",
    })
    for trial in range(3):
        try:
            with urlopen(req, timeout=30) as f:
                rows = json.load(f)["results"]["bindings"]
            result = []
            for row in rows:
                entity = row["item"]["value"].rsplit("/", 1)[-1]
                category = row["class"]["value"].rsplit("/", 1)[-1]
                closed = row["closed"]["value"]
                if entity not in ids or category not in CLASSES or closed not in {"1", "0", "true", "false"}:
                    raise ValueError("Unerwartete Antwort.")
                result.append((entity, category, closed in {"1", "true"}))
            return result
        except (OSError, ValueError, KeyError) as ex:
            if trial == 2:
                raise RuntimeError(f"Wikidata-Block nicht vollständig: {ids[0]} ({ex})") from ex
            time.sleep(2**trial)


def propose(candidates, existing, results, today, revision):
    matched = defaultdict(set)
    closed = set()
    for qid, category, dissolved in results:
        if category in CLASSES and qid in candidates:
            matched[qid].add(category)
            if dissolved:
                closed.add(qid)
    out, reasons = [], Counter()
    seen_bs = set()
    for qid, types in matched.items():
        records = candidates[qid]
        if len(records) != 1:
            reasons["mehrdeutige_wikidata_id"] += 1
            continue
        path, meta = records[0]
        bsid = meta["stellen_id"]
        if qid in closed:
            reasons["aufloesung_in_wikidata"] += 1
            continue
        if bsid in existing or bsid in seen_bs:
            reasons["gruppe_bereits_vorhanden_oder_stelle_doppelt"] += 1
            continue
        seen_bs.add(bsid)
        name = " ".join(meta["name"].split())
        out.append({
            "stellen_id": bsid, "stelle": name, "gruppenname": f"Beschäftigte von {name}",
            "art": "geltungsgruppe", "uebergeordnet_stellen_id": bsid, "wikidata_id": qid,
            "direkte_p31": ", ".join(sorted(types)),
            "klassen": "; ".join(CLASSES[q] for q in sorted(types)),
            "fundstelle": f"https://www.wikidata.org/wiki/{qid}#P31",
            "abrufdatum": today, "stelle_github": REPO + revision + "/" + path,
            "status": "Vorschlag",
        })
    return sorted(out, key=lambda row: int(row["stellen_id"][2:])), dict(reasons)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--revision", required=True, help="Git-Commit des geprüften Repositoriums")
    parser.add_argument("--out", required=True, type=Path, help="Zielordner nur für Prüfdateien")
    parser.add_argument("--batch-size", default=440, type=int)
    args = parser.parse_args()
    if not re.fullmatch(r"[a-f0-9]{40}", args.revision) or not 1 <= args.batch_size <= 600:
        parser.error("Git-Revision (40 Hex-Zeichen) und Blockgröße von 1–600 angeben.")
    candidates, existing = records(args.root)
    ids = sorted(candidates)
    print(f"{len(ids)} Wikidata-IDs", flush=True)
    batches = [ids[i:i+args.batch_size] for i in range(0, len(ids), args.batch_size)]
    results = []
    with ThreadPoolExecutor(max_workers=3) as pool:
        for i, batch in enumerate(pool.map(fetch_batch, batches), 1):
            results.extend(batch)
            if i % 10 == 0:
                print(f"{i}/{len(batches)} Blöcke geprüft", flush=True)
    date = datetime.now(timezone.utc).date().isoformat()
    rows, skipped = propose(candidates, existing, results, date, args.revision)
    args.out.mkdir(parents=True, exist_ok=True)
    report = {"revision": args.revision, "abgerufen_am": date, "abgleich": ENDPOINT,
              "wikidata_ids_geprueft": len(ids), "vorschlaege": len(rows),
              "ausgelassen": skipped, "klassen": CLASSES, "daten": rows}
    (args.out / "Beschaeftigtengruppen.json").write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n")
    if rows:
        with (args.out / "Beschaeftigtengruppen.csv").open("w", newline="", encoding="utf-8-sig") as file:
            csv_writer = csv.DictWriter(file, fieldnames=rows[0].keys(), delimiter=";")
            csv_writer.writeheader()
            for row in rows:
                # Quell-Texte nie als Formel in einer Tabellenkalkulation öffnen.
                csv_writer.writerow({k: "'"+v if v.startswith(("=", "+", "-", "@", "\t", "\r")) else v for k,v in row.items()})
    print(json.dumps({k:v for k,v in report.items() if k != "daten"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
