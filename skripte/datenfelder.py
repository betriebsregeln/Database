"""Liest die erlaubten Feldpfade aus DATENFELDER.md und prüft Metadatenschlüssel."""
import re
from collections import defaultdict

ABSCHNITTE = ("Betriebsregel", "Stelle", "JSON-Hülle")
PFAD = re.compile(r"(?:[\w]+|\*)(?:\.(?:[\w]+|\*))*")


def feldschema(text, *, gruppe_erforderlich=False):
    schema = {}
    abschnitte = (*ABSCHNITTE, "Gruppe") if gruppe_erforderlich or re.search(r"^### Feldpfade: Gruppe[ \t]*$", text, re.M) else ABSCHNITTE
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
