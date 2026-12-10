"""Validiert belegte Gruppenbeziehungen und den Geltungsbereich einer Regel."""
import re

GID = re.compile(r"g[1-9][0-9]*")
SID = re.compile(r"bs[1-9][0-9]*")


def ids(value, pattern, field, *, required=False):
    if (not isinstance(value, list) or (required and not value)
            or not all(isinstance(item, str) and pattern.fullmatch(item) for item in value)
            or len(set(value)) != len(value)):
        raise ValueError(f"{field} braucht eine Liste eindeutiger {pattern.pattern.split('[')[0]}-IDs"
                         + (" (mindestens eine)." if required else "."))
    return value


def gruppenmodell(schema):
    """Aktivierung ausschließlich anhand der Schemafelder der vertrauten Basis."""
    regel, gruppe = schema["Betriebsregel"], schema.get("Gruppe", set())
    markers = (("gilt_nicht_fuer",) in regel, ("teilgruppe_von",) in gruppe,
               ("stellen_ids",) in gruppe)
    if any(markers) and (not all(markers) or ("gilt_fuer",) not in regel
                         or ("gilt_fuer", "stellen_id") in regel):
        raise ValueError("DATENFELDER.md: flachen Gruppen-Geltungsbereich und Gruppenfelder gemeinsam umstellen.")
    return all(markers)


def bemerkung_aktiv(schema):
    key = ("feldbelege", "bemerkung")
    typen = [t for t in ("Betriebsregel", "Stelle", "Gruppe", "Gruppenregel")
             if ("feldbelege",) in schema.get(t, ())]
    enabled = [key in schema[t] for t in typen]
    if any(enabled) and not all(enabled):
        raise ValueError("DATENFELDER.md: Feldbeleg-Bemerkung für alle Datensatztypen gemeinsam einführen.")
    return any(enabled)


class Gruppennetz:
    def __init__(self, read, valid_stelle):
        self.read = read
        self.valid_stelle = valid_stelle
        self._data = {}
        self._known_stellen = {}

    def daten(self, gid):
        if not isinstance(gid, str) or not GID.fullmatch(gid):
            raise ValueError(f"Ungültige Gruppen-ID: {gid!r}.")
        if gid not in self._data:
            meta = self.read(gid)
            if meta is None or meta.get("gruppen_id") != gid:
                raise ValueError(f"Gruppe {gid} fehlt oder ihre ID passt nicht zum Dateinamen.")
            self._data[gid] = meta
        return self._data[gid]

    def kette(self, gid):
        path = [gid]
        seen = {gid}
        while "teilgruppe_von" in self.daten(path[-1]):
            parent = self.daten(path[-1])["teilgruppe_von"]
            if not isinstance(parent, str) or not GID.fullmatch(parent):
                raise ValueError(f"{path[-1]}: teilgruppe_von erwartet eine g-ID.")
            if parent in seen:
                raise ValueError("Kreis in Gruppenhierarchie: " + " → ".join(path + [parent]) + ".")
            path.append(parent)
            seen.add(parent)
        return path[1:]

    def stellen(self, gid):
        chain = [gid, *self.kette(gid)]
        result, constraint = [], []
        for current in reversed(chain):
            meta = self.daten(current)
            direct = meta.get("stellen_ids", [])
            # Eine dokumentierte alte direkte Stelle bleibt lesbar; nie als
            # Beschäftigtengruppe o. Ä. umdeuten. Nur ein Format pro Gruppe.
            legacy = meta.get("uebergeordnet_stellen_id")
            if legacy is not None:
                if "stellen_ids" in meta:
                    raise ValueError(f"{current}: stellen_ids und alte Stellenzuordnung nicht gleichzeitig verwenden.")
                direct = [legacy]
            direct = ids(direct, SID, f"{current}.stellen_ids")
            for sid in direct:
                if sid not in self._known_stellen:
                    self._known_stellen[sid] = self.valid_stelle(sid)
                if not self._known_stellen[sid]:
                    raise ValueError(f"{current}: Stelle {sid} ist nicht eindeutig vorhanden.")
            if direct and constraint and not set(direct) <= set(constraint):
                raise ValueError(f"{current}: direkte Stellen liegen außerhalb der belegten Obergruppe.")
            constraint = direct or constraint
            result = direct or (result if len(result) == 1 else [])
        return result

    def belegter_stellenpfad(self, gid, sid, url_ok):
        """Refuse auto-inference from legacy/unattested edges."""
        for current in [gid, *self.kette(gid)]:
            meta = self.daten(current)
            direct = meta.get("stellen_ids", [])
            if sid in direct:
                field = f"stellen_ids[{direct.index(sid) + 1}]"
            elif "teilgruppe_von" in meta:
                field = "teilgruppe_von"
            else:
                return False
            if not any(isinstance(row, dict) and field in row.get("felder", ())
                       and url_ok(row.get("fundstelle")) and isinstance(row.get("bemerkung"), str)
                       and row["bemerkung"].strip() for row in meta.get("feldbelege", ())):
                return False
            if sid in direct:
                return True
        return False

    def geltung(self, meta):
        yes = ids(meta.get("gilt_fuer"), GID, "gilt_fuer", required=True)
        no = ids(meta.get("gilt_nicht_fuer", []), GID, "gilt_nicht_fuer")
        yes_set, no_set = set(yes), set(no)
        if yes_set & no_set:
            raise ValueError("Dieselbe Gruppe darf nicht in gilt_fuer und gilt_nicht_fuer stehen.")
        parents = {gid: set(self.kette(gid)) for gid in yes + no}
        for gid in no:
            if not parents[gid] & yes_set:
                raise ValueError(f"gilt_nicht_fuer: {gid} ist keine Teilgruppe einer eingeschlossenen Gruppe.")
        for gid in yes:
            if parents[gid] & no_set:
                raise ValueError(f"gilt_fuer: {gid} liegt unter einer ausgeschlossenen Gruppe.")
        # Nur eingeschlossene Gruppen ergeben Stellenvorschläge.
        return {gid: self.stellen(gid) for gid in yes}
