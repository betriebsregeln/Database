"""Public Wikidata P31 snapshot for the editorial UI; never edits Stelle files."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import yaml

from wikidata_profile import public_profile

QID = re.compile(r"Q[1-9][0-9]*\Z")
FILE = re.compile(r"bs[1-9][0-9]*\.md\Z")
API = "https://www.wikidata.org/w/api.php"
FEATURED = {"Q99935030": "Oberste Bundesbehörde"}


def qid(value):
    return isinstance(value, str) and QID.fullmatch(value) is not None


def store_ids(root):
    ids = set()
    for path in (root / "Stellen").rglob("bs*.md"):
        if not FILE.fullmatch(path.name):
            continue
        with path.open(encoding="utf-8") as file:
            if file.readline().strip() != "---":
                continue
            lines = []
            for line in file:
                if line.rstrip() == "---":
                    break
                lines.append(line)
            else:
                raise ValueError(f"Unvollständiger YAML-Kopf: {path}")
        meta = yaml.safe_load("".join(lines))
        if not isinstance(meta, dict):
            raise ValueError(f"Kein YAML-Objekt: {path}")
        # V2 stores the Q-ID in wikidata.id; accept the old field as a fallback.
        wikidata = meta.get("wikidata")
        current = wikidata.get("id") if isinstance(wikidata, dict) else None
        legacy = meta.get("wikidata_id")
        if qid(current) and qid(legacy) and current != legacy:
            raise ValueError(f"Widersprüchliche Wikidata-IDs in {path}: {current} / {legacy}")
        value = current if qid(current) else legacy
        if qid(value):
            ids.add(value)
    return ids


def api(params):
    url = API + "?" + urlencode({"action": "wbgetentities", "format": "json", "redirects": "yes", "maxlag": 5, **params})
    req = Request(url, headers={
        "User-Agent": "Betriebsregeln-Wikidata-P31/1.0 (https://github.com/betriebsregeln/Database)",
        "Accept": "application/json",
    })
    for attempt in range(5):
        delay = 2 ** (attempt + 1)
        try:
            with urlopen(req, timeout=40) as response:
                data = json.load(response)
            if "entities" in data:
                return data
            if data.get("error", {}).get("code") not in {"maxlag", "ratelimited", "readonly"}:
                raise RuntimeError(f"Unerwartete Wikidata-Antwort: {data.get('error', {}).get('code')}")
        except HTTPError as exc:
            if exc.code not in {429, 500, 502, 503, 504}:
                raise
            try:
                delay = max(delay, int(exc.headers.get("Retry-After", "0")))
            except ValueError:
                pass
            if delay > 90:
                raise
        except (URLError, TimeoutError):
            if attempt == 4:
                raise
        if attempt != 4:
            time.sleep(delay)
    raise RuntimeError("Wikidata ist vorübergehend nicht verfügbar; letzter Datenstand bleibt erhalten.")


def direct_classes(entity):
    claims = entity.get("claims", {}).get("P31", [])
    preferred = [claim for claim in claims if claim.get("rank") == "preferred"]
    active = preferred or [claim for claim in claims if claim.get("rank") == "normal"]
    values = set()
    for claim in active:
        snak = claim.get("mainsnak") or {}
        value = (snak.get("datavalue") or {}).get("value")
        if snak.get("snaktype") == "value" and isinstance(value, dict) and qid(value.get("id")):
            values.add(value["id"])
    return sorted(values)


def batches(ids, props, read=api, pause=time.sleep):
    ids = sorted(ids)
    for begin in range(0, len(ids), 40):
        if begin:
            pause(0.35)
        group = ids[begin:begin + 40]
        data = read({"ids": "|".join(group), "props": props, **({"languages": "de|en"} if props == "labels" else {})})
        redirects = {r["from"]: r["to"] for r in data.get("redirects", [])}
        for source in group:
            target = source
            seen = set()
            while target in redirects and target not in seen:
                seen.add(target)
                target = redirects[target]
            entity = data["entities"].get(target)
            if not isinstance(entity, dict):
                raise ValueError(f"Unvollständige API-Antwort für {source}")
            yield source, entity


def snapshot(ids, get=batches):
    rows, profile, revisions = {}, {}, {}
    for key, entity in get(ids, "claims|info"):
        if "missing" in entity:
            continue
        rows[key] = direct_classes(entity)
        revision = entity.get("lastrevid")
        if type(revision) is int and revision > 0:
            revisions[key] = revision
        profile[key] = public_profile(entity, key)
    if set(rows) - ids or len(rows) < len(ids) * 0.9:
        raise ValueError("Zu viele Wikidata-Einträge fehlen; letzter Datenstand bleibt erhalten.")
    class_ids = set(FEATURED).union(*(set(row) for row in rows.values()))
    labels = {}
    for key, entity in get(class_ids, "labels"):
        raw = entity.get("labels", {})
        label = raw.get("de", {}).get("value") or FEATURED.get(key) or raw.get("en", {}).get("value") or key
        labels[key] = label
    return {"schema": 1, "abgerufen_am": datetime.now(timezone.utc).date().isoformat(),
            "klassen": labels, "stellen": rows, "stellenfelder": profile, "revisionen": revisions}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--previous", type=Path)
    args = parser.parse_args()
    ids = store_ids(args.root)
    if not ids:
        raise SystemExit("Keine Wikidata-IDs gefunden.")
    data = snapshot(ids)
    nonempty = sum(bool(values) for values in data["stellen"].values())
    if not nonempty:
        raise SystemExit("Keine P31-Werte gefunden; letzter Datenstand bleibt erhalten.")
    if args.previous and args.previous.exists():
        prev = json.loads(args.previous.read_text(encoding="utf-8"))
        if nonempty < 0.8 * sum(bool(values) for values in prev["stellen"].values()):
            raise SystemExit("Mehr als 20 % weniger P31-Einträge; letzter Datenstand bleibt erhalten.")
    args.out.write_text(json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"{len(ids)} Q-IDs geprüft, {nonempty} mit P31, {len(data['klassen'])} Klassen.")


if __name__ == "__main__":
    main()
