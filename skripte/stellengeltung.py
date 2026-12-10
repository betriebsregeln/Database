"""Prüft direkte und einmalig abgeleitete Stellenzuordnungen."""
from gruppengeltung import SID, ids


def stellenmodell(schema):
    regel, stelle = schema["Betriebsregel"], schema["Stelle"]
    required = {("geltung_auch_fuer", key) for key in ("regeltyp", "stellen_id")}
    if not any(path[0] == "geltung_auch_fuer" for path in stelle):
        return False
    if not required <= stelle or not {("gilt_fuer",), ("gilt_nicht_fuer",),
            ("geltung_einschraenkungen", "stellen_id"),
            ("geltung_einschraenkungen", "beschreibung")} <= regel:
        raise ValueError("Stellen-Geltungsfelder müssen vollständig dokumentiert sein.")
    if "Gruppe" in schema or "Gruppenregel" in schema or ("gilt_fuer", "stellen_id") in regel:
        raise ValueError("Das neue Stellenmodell darf nicht mit dem alten Geltungsschema gemischt werden.")
    return True


def weitergeltung(meta, typen, valid):
    rows = meta.get("geltung_auch_fuer", [])
    if not isinstance(rows, list):
        raise ValueError("geltung_auch_fuer muss eine Liste sein.")
    result = set()
    for pos, row in enumerate(rows, 1):
        field = f"geltung_auch_fuer[{pos}]"
        if not isinstance(row, dict) or set(row) != {"regeltyp", "stellen_id"}:
            raise ValueError(f"{field} braucht regeltyp und stellen_id.")
        typ, sid = row["regeltyp"], row["stellen_id"]
        if not isinstance(typ, str) or typ not in typen:
            raise ValueError(f"{field}: unbekannter Regeltyp.")
        if (not isinstance(sid, str) or not SID.fullmatch(sid)
                or sid == meta.get("stellen_id") or not valid(sid)):
            raise ValueError(f"{field}: Ziel muss eine andere, vorhandene Stellen-ID sein.")
        if (typ, sid) in result:
            raise ValueError(f"{field}: doppelte Weitergeltung.")
        result.add((typ, sid))
    return result


def regelgeltung(meta, typen, read, valid):
    direct = ids(meta.get("gilt_fuer"), SID, "gilt_fuer", required=True)
    exclusions = ids(meta.get("gilt_nicht_fuer", []), SID, "gilt_nicht_fuer")
    if set(direct) & set(exclusions):
        raise ValueError("Eine Stelle darf nicht direkt ein- und zugleich ausgeschlossen sein.")
    typ = meta.get("regeltyp")
    if not isinstance(typ, str) or typ not in typen:
        raise ValueError("regeltyp fehlt oder steht nicht in DATENFELDER.md.")
    eligible = set(direct)
    for sid in direct:
        if not valid(sid):
            raise ValueError(f"gilt_fuer: Stelle {sid} fehlt oder ist nicht eindeutig.")
        eligible.update(target for row_typ, target in weitergeltung(read(sid), typen, valid)
                        if row_typ == typ)
    if not set(exclusions) <= eligible:
        raise ValueError("gilt_nicht_fuer darf nur sonst erfasste Stellen ausnehmen.")
    result = eligible - set(exclusions)
    restrictions = meta.get("geltung_einschraenkungen", [])
    if not isinstance(restrictions, list):
        raise ValueError("geltung_einschraenkungen muss eine Liste sein.")
    seen = set()
    for row in restrictions:
        sid = row.get("stellen_id") if isinstance(row, dict) else None
        desc = row.get("beschreibung") if isinstance(row, dict) else None
        if (not isinstance(sid, str) or sid not in result or sid in seen
                or not isinstance(desc, str) or not desc.strip()):
            raise ValueError("geltung_einschraenkungen braucht je erfasster Stelle eine Beschreibung.")
        seen.add(sid)
    return result
