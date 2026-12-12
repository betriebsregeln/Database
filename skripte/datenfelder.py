"""Liest die erlaubten Feldpfade und prüft Metadatenschlüssel."""
import json
import re
from collections import defaultdict

LESEFASSUNG = "DATENFELDER.md"
PRUEFSCHEMA = "PRUEFSCHEMA.md"  # Nur für historische Git-Basisstände.
PRUEFSCHEMA_JSON = "PRUEFSCHEMA-V2.json"


def pruefschema_datei(root):
    """Datei im vertrauenswürdigen Checkout auswählen."""
    schema = root / PRUEFSCHEMA
    return schema if schema.is_file() else root / LESEFASSUNG


ABSCHNITTE = ("Betriebsregel", "Stelle", "JSON-Hülle")
PFAD = re.compile(r"(?:[\w]+|\*)(?:\.(?:[\w]+|\*))*")


def altformat_schema(doc):
    """Lies die unveränderten Kompatibilitätsregeln aus dem technischen JSON."""
    if "altformat" not in doc:
        return None
    alt = doc["altformat"]
    if not isinstance(alt, dict) or set(alt) != {"feldpfade", "regeltypen"}:
        raise ValueError(f"{PRUEFSCHEMA_JSON}: Altformat unvollständig.")
    paths, types = alt["feldpfade"], alt["regeltypen"]
    if not isinstance(paths, dict) or set(paths) != set(ABSCHNITTE):
        raise ValueError(f"{PRUEFSCHEMA_JSON}: Ungültige Datensatzarten im Altformat.")
    schema = {}
    for typ, values in paths.items():
        if (not isinstance(values, list) or not values
                or any(not isinstance(p, str) or not PFAD.fullmatch(p) for p in values)
                or len(values) != len(set(values))):
            raise ValueError(f"{PRUEFSCHEMA_JSON}: Ungültige Altformat-Pfade für {typ}.")
        declared = {tuple(p.split(".")) for p in values}
        if any(parts[:i] not in declared for parts in declared for i in range(1, len(parts))):
            raise ValueError(f"{PRUEFSCHEMA_JSON}: Unvollständige Altformat-Pfade für {typ}.")
        schema[typ] = declared
    categories = {"vereinbarung", "weisung"}
    if (not isinstance(types, dict) or not all(isinstance(v, str) and v in categories for v in types.values())
            or set(types.values()) != categories
            or any(not re.fullmatch(r"[a-z][a-z0-9_]*", key) for key in types)):
        raise ValueError(f"{PRUEFSCHEMA_JSON}: Ungültige Regeltypen im Altformat.")
    return schema, types


def altformat_aus_checkout(root):
    path = root / PRUEFSCHEMA_JSON
    return altformat_schema(json.loads(path.read_text(encoding="utf-8"))) if path.is_file() else None


def feldschema(text, *, gruppe_erforderlich=False, gruppenregel_erforderlich=False):
    schema = {}
    abschnitte = (*ABSCHNITTE, "Gruppe") if gruppe_erforderlich or re.search(r"^### Feldpfade: Gruppe[ \t]*$", text, re.M) else ABSCHNITTE
    if gruppenregel_erforderlich or re.search(r"^### Feldpfade: Gruppenregel[ \t]*$", text, re.M):
        abschnitte = (*abschnitte, "Gruppenregel")
    for typ in abschnitte:
        title = f"### Feldpfade: {typ}"
        matches = re.findall(rf"^{re.escape(title)}[ \t]*\n(.*?)(?=^#{{1,3}} |\Z)", text, re.M | re.S)
        rows = re.findall(r"^\|\s*(`[^|]+)\|", matches[0], re.M) if len(matches) == 1 else []
        if not rows:
            raise ValueError(f"Tabelle für {typ} in DATENFELDER.md fehlt oder ist mehrdeutig.")
        declared = set()
        for row in rows:
            for field in row.strip().split(","):
                match = re.fullmatch(r"`([^`]+)`", field.strip())
                if not match or not PFAD.fullmatch(match[1]):
                    raise ValueError(f"Ungültiger Feldpfad für {typ}: {field!r}.")
                parts = tuple(match[1].split("."))
                if parts in declared:
                    raise ValueError(f"Doppelter Feldpfad für {typ}: {match[1]}.")
                declared.add(parts)
        schema[typ] = {path[:i] for path in declared for i in range(1, len(path) + 1)}
    return schema


def unbekannte_felder(data, allowed, *, json_huelle=False):
    """Ergibt Vergleichspfad (ohne Listennummer), Anzeige und Wert."""
    def walk(obj, path=(), display="", matched=(), depth=0):
        if depth > 64:
            raise ValueError("Metadaten sind zu tief verschachtelt.")
        if isinstance(obj, dict):
            for name, value in obj.items():
                target = path + (name,)
                shown = f"{display}.{name}" if display else name
                exact, wildcard = matched + (name,), matched + ("*",)
                if exact in allowed:
                    # Metadaten der JSON werden separat gegen das Regel-Schema geprüft.
                    if not (json_huelle and exact == ("metadaten",)):
                        yield from walk(value, target, shown, exact, depth + 1)
                elif wildcard in allowed:
                    yield from walk(value, target, shown, wildcard, depth + 1)
                else:
                    yield target, shown, value
        elif isinstance(obj, list):
            for i, value in enumerate(obj, 1):
                yield from walk(value, path, f"{display}[{i}]", matched, depth + 1)
    yield from walk(data)


def felder_pruefen(data, old, allowed, **options):
    legacy = defaultdict(list)
    for path, _, value in unbekannte_felder(old, allowed, **options):
        legacy[path].append(value)
    invalid = []
    for path, shown, value in unbekannte_felder(data, allowed, **options):
        for i, prior in enumerate(legacy[path]):
            if type(value) is type(prior) and value == prior:
                del legacy[path][i]
                break
        else:
            invalid.append(shown)
    if invalid:
        raise ValueError("Nicht in DATENFELDER.md dokumentierte Felder: " + ", ".join(sorted(set(invalid))))


def belegpflicht_aktiv(schema):
    keys = {("feldbelege", name) for name in ("felder", "fundstelle", "abrufdatum")}
    types = ("Betriebsregel", "Stelle") + (("Gruppe",) if "Gruppe" in schema else ())
    if any(("feldbelege",) in schema.get(typ, ()) for typ in types):
        if not all(keys <= schema.get(typ, set()) for typ in types):
            raise ValueError("DATENFELDER.md: Feldbelege für alle aktiven Datensatztypen vollständig definieren.")
        return True
    return False


def aussagen(data, typ):
    """Konkrete Blattwerte; interne Dokumentkennungen sind keine Quellenaussagen."""
    from json import dumps
    technical = {"Betriebsregel": {"dokument_id", "art"},
                 "Stelle": {"stellen_id"}, "Gruppe": {"gruppen_id"},
                 "Gruppenregel": {"dokument_id"}}[typ]

    def walk(value, path="", depth=0):
        if depth > 64:
            raise ValueError("Metadaten sind zu tief verschachtelt.")
        if isinstance(value, dict):
            for key, child in value.items():
                if not path and (key in technical or key == "feldbelege"):
                    continue
                if re.fullmatch(r"\w+", key):
                    target = f"{path}.{key}" if path else key
                else:
                    target = f"{path}[{dumps(key, ensure_ascii=False)}]"
                yield from walk(child, target, depth + 1)
        elif isinstance(value, list):
            for i, child in enumerate(value, 1):
                yield from walk(child, f"{path}[{i}]", depth + 1)
        elif value is not None and not (isinstance(value, str) and not value.strip()):
            yield path, value
    return dict(walk(data))


def feldbelege_pruefen(data, old, typ, url_gueltig, *, heute=None, automatisch=None, bemerkungspflicht=False):
    from datetime import date
    today = heute or date.today()
    current, previous = aussagen(data, typ), aussagen(old, typ)
    covered = set()
    prior_covered = {field for row in old.get("feldbelege", []) or []
                     if isinstance(row, dict) and isinstance(row.get("felder"), list)
                     for field in row["felder"] if isinstance(field, str)}
    rows = data.get("feldbelege", [])
    if not isinstance(rows, list):
        raise ValueError("feldbelege muss eine Liste sein.")
    alte_zeilen = list(old.get("feldbelege", []) or [])
    for i, row in enumerate(rows, 1):
        where = f"feldbelege[{i}]"
        basis_keys = {"felder", "fundstelle", "abrufdatum"}
        optional_keys = {"bemerkung"} if bemerkungspflicht else set()
        if not isinstance(row, dict) or not basis_keys <= set(row) <= basis_keys | optional_keys:
            raise ValueError(f"{where}: felder, fundstelle und abrufdatum sind Pflicht; unerlaubte Felder sind nicht zulässig.")
        identisch = row in alte_zeilen
        if identisch:
            alte_zeilen.remove(row)
        if "bemerkung" in row and (not isinstance(row["bemerkung"], str) or not row["bemerkung"].strip()):
            raise ValueError(f"{where}.bemerkung braucht eine kurze Erklärung.")
        if bemerkungspflicht and "bemerkung" not in row:
            pfade = row["felder"]
            unveraendert = (identisch and isinstance(pfade, list)
                            and all(isinstance(p, str) and p in previous and p in current
                                    and type(current[p]) is type(previous[p]) and current[p] == previous[p]
                                    for p in pfade))
            if not unveraendert:
                raise ValueError(f"{where}.bemerkung ist für neue oder geänderte Belege und belegte Werte Pflicht.")
        fields = row["felder"]
        if not isinstance(fields, list) or not fields or not all(isinstance(f, str) for f in fields):
            raise ValueError(f"{where}.felder braucht eine Liste konkreter Feldpfade.")
        if len(set(fields)) != len(fields):
            raise ValueError(f"{where}.felder enthält doppelte Feldpfade.")
        for field in fields:
            if field not in current:
                raise ValueError(f"{where}: {field} verweist nicht auf einen vorhandenen Wert.")
        if not url_gueltig(row["fundstelle"]):
            raise ValueError(f"{where}.fundstelle braucht einen HTTP(S)-Link.")
        day = row["abrufdatum"]
        if type(day) is date:
            day = day.isoformat()
        try:
            if not isinstance(day, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", day) or date.fromisoformat(day) > today:
                raise ValueError()
        except ValueError:
            raise ValueError(f"{where}.abrufdatum braucht ein gültiges Datum (JJJJ-MM-TT), nicht in der Zukunft.") from None
        covered.update(fields)
    needed = {field for field, value in current.items()
              if field in prior_covered or type(value) is not type(previous.get(field))
              or value != previous.get(field)}
    needed -= {field for field, value in (automatisch or {}).items()
               if field not in prior_covered and type(value) is type(current.get(field))
               and value == current.get(field)}
    if needed - covered:
        raise ValueError("Fundstelle und Abrufdatum fehlen für: " + ", ".join(sorted(needed - covered)))
