"""Small, source-labelled Wikidata profile; does not decide tariff applicability."""
import re
from urllib.parse import urlsplit, parse_qsl

ENTITY = re.compile(r"Q[1-9][0-9]*\Z")
DECIMAL = re.compile(r"[+-]?[0-9]{1,22}(?:\.[0-9]{1,20})?\Z")
DATE = re.compile(r"[+-][0-9]{4,16}-[0-9]{2}-[0-9]{2}T00:00:00Z\Z")
FIELDS = {
    "rechtsform": ("P1454", "entity"),
    "amtlicher_name": ("P1448", "name"),
    "kurzname": ("P1813", "name"),
    "sitz": ("P159", "entity"),
    "website": ("P856", "url"),
    "land": ("P17", "entity"),
    "uebergeordnet": ("P749", "entity"),
    "aufsicht": ("P797", "entity"),
    "mitglied_in": ("P463", "entity"),
    "eigentuemer": ("P127", "entity"),
    "aufgeloest": ("P576", "date"),
    "fragdenstaat_id": ("P6744", "id"),
}
TEMPORAL = {"P580": "seit", "P582": "bis", "P585": "stand"}

def active(claims):
    preferred = [c for c in claims if c.get("rank") == "preferred"]
    return preferred or [c for c in claims if c.get("rank") == "normal"]

def value_of(snak, kind):
    if not isinstance(snak, dict) or snak.get("snaktype") != "value":
        return None
    v = (snak.get("datavalue") or {}).get("value")
    if kind == "entity":
        q = v.get("id") if isinstance(v, dict) else None
        return q if isinstance(q, str) and ENTITY.fullmatch(q) else None
    if kind == "name":
        if isinstance(v, dict) and v.get("language") in {"de", "en"} and isinstance(v.get("text"), str) and v["text"].strip() and len(v["text"]) <= 500:
            return {"text": v["text"], "sprache": v["language"]}
        return None
    if kind == "date":
        if isinstance(v, dict) and type(v.get("precision")) is int and 9 <= v["precision"] <= 11 and isinstance(v.get("time"), str) and DATE.fullmatch(v["time"]):
            return {"zeit": v["time"], "genauigkeit": v["precision"]}
        return None
    if kind == "quantity":
        if not isinstance(v, dict) or not isinstance(v.get("amount"), str) or not DECIMAL.fullmatch(v["amount"]):
            return None
        unit = v.get("unit")
        if not isinstance(unit, str) or not (unit == "1" or re.fullmatch(r"https?://www\.wikidata\.org/entity/Q[1-9][0-9]*", unit)):
            return None
        return {"wert": v["amount"], "einheit": unit}
    if not isinstance(v, str):
        return None
    if kind == "id":
        return v if re.fullmatch(r"[1-9][0-9]{0,11}", v) else None
    if kind == "url":
        try:
            u = urlsplit(v)
            if len(v) <= 1500 and u.scheme == "https" and u.hostname and not u.username and not u.password and not any(re.search(r"token|auth|secret|signature|passwort|password", k, re.I) for k, _ in parse_qsl(u.query)):
                return v
        except ValueError:
            pass
    return None

def some_values(values, kind):
    clean = []
    for snak in values:
        value = value_of(snak, kind)
        if value is not None and value not in clean:
            clean.append(value)
    return clean

def public_profile(entity, fallback):
    q = entity.get("id") or fallback
    assert isinstance(q, str) and ENTITY.fullmatch(q)
    claims = entity.get("claims") or {}
    result = {}
    for field, (prop, kind) in FIELDS.items():
        rows = []
        for claim in active(claims.get(prop, [])):
            v = value_of(claim.get("mainsnak"), kind)
            if v is None:
                continue
            row = {"wert": v, "quelle": f"https://www.wikidata.org/wiki/{q}#{prop}"}
            qual = claim.get("qualifiers") or {}
            for qualifiers, key in TEMPORAL.items():
                values = some_values(qual.get(qualifiers, []), "date")
                if values:
                    row[key] = values
            if prop == "P127":
                # Preserve the estimate, unit and its link to this particular owner. Never guess a percentage.
                values = some_values(qual.get("P1107", []), "quantity")
                if values:
                    row["anteil"] = values
            if row not in rows:
                rows.append(row)
        if rows:
            result[field] = rows
    return result
