"""Prüfung des neuen Markdown-Formats anhand des Schemas vom Basiscommit."""
import json
import re
from unicodedata import normalize
from datetime import date
from urllib.parse import urlparse

SCHEMA_V2 = "PRUEFSCHEMA-V2.json"
DATES = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
IDs = {"stellenid": r"bs[1-9][0-9]*", "regelid": r"r[1-9][0-9]*",
       "qid": r"Q[1-9][0-9]*", "email": r"[^\s@]+@[^\s@]+\.[^\s@]+"}
ENUMS = {"transkriptionsstatus": {"nicht_transkribiert", "teilweise", "vollstaendig"},
         "listenstatus": {"vollstaendig", "teilweise", "unbekannt"}}


def schema_laden(raw):
    doc = json.loads(raw)
    if doc.get("version") != 2 or not all(doc.get(k, {}).get("felder") for k in ("regel", "stelle")):
        raise ValueError(f"{SCHEMA_V2}: Schema unvollständig.")
    return doc


def format_v2(meta, art):
    if art == "regel":
        return any(isinstance(k, str) and "." in k for k in meta)
    return any(k in meta for k in ("name.fundstelle", "fragdenstaat", "wikidata", "regeltypen", "regeltypen_unbelegt", "tarifbereiche", "ist_eine"))


def form_pruefen(value, spec, path, mapping, url_ok):
    def fail(expectation):
        raise ValueError(f"{path}: {expectation}.")
    if isinstance(spec, dict):
        typ = spec["typ"]
        if typ == "objekt":
            if not isinstance(value, dict):
                fail("Objekt erwartet")
            for key, child in value.items():
                if key not in spec["felder"]:
                    raise ValueError(f"{path}.{key}: nicht im Prüfschema erlaubt.")
                form_pruefen(child, spec["felder"][key], f"{path}.{key}", mapping, url_ok)
        elif typ == "liste":
            if not isinstance(value, list):
                fail("Liste erwartet")
            for i, child in enumerate(value, 1):
                form_pruefen(child, spec["eintrag"], f"{path}[{i}]", mapping, url_ok)
        elif typ == "beliebig_definiert":
            for variant in spec["varianten"]:
                try:
                    form_pruefen(value, variant, path, mapping, url_ok)
                    return
                except ValueError:
                    pass
            fail("Keines der erlaubten Formate passt")
        else:
            fail("Unbekannte Schemaregel")
        return
    if spec == "positive_int":
        if type(value) is not int or value < 1:
            fail("Positive ganze Zahl erwartet")
        return
    if not isinstance(value, str) or not value.strip():
        fail("Nichtleerer Text erwartet")
    if spec == "url" and not url_ok(value):
        fail("Öffentliche Fundstelle als URL erwartet")
    if spec == "datum":
        try:
            date.fromisoformat(value)
            if not DATES.fullmatch(value):
                fail("Tatsächliches Datum im Format JJJJ-MM-TT erwartet")
        except ValueError:
            fail("Tatsächliches Datum im Format JJJJ-MM-TT erwartet")
    if spec in IDs and not re.fullmatch(IDs[spec], value):
        fail(f"Ungültig für {spec}")
    if spec in ENUMS and value not in ENUMS[spec]:
        fail("Unbekannter Status")
    if spec == "regeltyp" and value not in mapping:
        fail("Nicht im Prüfschema dokumentierter Regeltyp")
    if spec == "pdf" and (not re.fullmatch(r"[^/\\\x00-\x1f]+\.pdf", value, re.I) or value.strip() != value):
        fail("Nur PDF-Dateiname aus dokumente/, kein Pfad")


def alte_nachweise(meta, depth=0):
    if depth > 64:
        raise ValueError("Altdaten sind zu tief verschachtelt.")
    if isinstance(meta, str):
        if meta.startswith(("http://", "https://")):
            yield meta
    elif isinstance(meta, dict):
        for v in meta.values():
            yield from alte_nachweise(v, depth+1)
    elif isinstance(meta, list):
        for v in meta:
            yield from alte_nachweise(v, depth+1)


def eintraege(meta, key, unique, path):
    seen = set()
    for i, row in enumerate(meta.get(key, []), 1):
        field = f"{path}[{i}]"
        if unique not in row:
            raise ValueError(f"{field}.{unique}: fehlt.")
        if row[unique] in seen:
            raise ValueError(f"{field}.{unique}: doppelt.")
        seen.add(row[unique])
        yield row, field


def auswahlwert(value):
    """Vergleich von vollständigen Bezeichnungen, ohne Teiltreffer."""
    return normalize("NFC", value.strip()).casefold() if isinstance(value, str) else ""


def fragdenstaat_zustaendigkeit(stelle):
    fd = stelle.get("fragdenstaat")
    value = fd.get("jurisdiction") if isinstance(fd, dict) else None
    return value.get("name") if isinstance(value, dict) else value


def trifft_geltungsauswahl_zu(auswahl, stelle, url_ok):
    """Nur eine belegte Stellenart UND dieselbe gespeicherte Zuständigkeit zählen."""
    art = auswahlwert(auswahl.get("ist_eine"))
    zust = auswahlwert(auswahl.get("fragdenstaat.jurisdiction"))
    if not art or not zust or zust != auswahlwert(fragdenstaat_zustaendigkeit(stelle)):
        return False
    rows = stelle.get("ist_eine")
    if not isinstance(rows, list):
        return False
    for row in rows:
        if not isinstance(row, dict) or art != auswahlwert(row.get("bezeichnung")):
            continue
        tag = row.get("abrufdatum")
        if (isinstance(row.get("fundstelle"), str) and url_ok(row["fundstelle"])
                and auswahlwert(row.get("bemerkung")) and isinstance(tag, str) and DATES.fullmatch(tag)):
            try:
                if date.fromisoformat(tag) <= date.today():
                    return True
            except ValueError:
                pass
    return False


def pruefen_v2(meta, old, art, schema, mapping, *, url_ok, stelle_ok, regel_ok, read_stelle=None):
    spec = schema[art]
    form_pruefen(meta, {"typ":"objekt", "felder":spec["felder"]}, art, mapping, url_ok)
    for k in spec["pflicht"]:
        if k not in meta:
            raise ValueError(f"{art}.{k}: Pflichtfeld fehlt.")
    # Altbelege ohne Datum nur übernehmen, wenn diese URL bereits im
    # Basisdatensatz nachgewiesen war. Bei unveränderten V2-Belegen gilt dies weiter.
    old_urls = set(alte_nachweise(old))
    def belegt(row, path):
        if not row.get("fundstelle") or not row.get("bemerkung"):
            raise ValueError(f"{path}: Fundstelle und Bemerkung fehlen.")
        if row.get("abrufdatum") and date.fromisoformat(row["abrufdatum"]) > date.today():
            raise ValueError(f"{path}: Abrufdatum liegt in der Zukunft.")
        if not row.get("abrufdatum") and row["fundstelle"] not in old_urls:
            raise ValueError(f"{path}: Abrufdatum für neuen Beleg fehlt.")

    for k in spec["skalare_mit_beleg"]:
        proof = {suffix:meta.get(k+"."+suffix) for suffix in ("fundstelle","abrufdatum","bemerkung")}
        if k in meta:
            belegt(proof, k)
        elif any(proof.values()):
            raise ValueError(f"{k}: Beleg ohne zugehörigen Wert.")

    def stellenliste(parent, key, path):
        out = set()
        for row, name in eintraege(parent, key, "stellen_id", path):
            belegt(row, name)
            if not stelle_ok(row["stellen_id"]):
                raise ValueError(f"{name}: Stelle {row['stellen_id']} fehlt oder ist nicht eindeutig.")
            out.add(row["stellen_id"])
        return out

    def vorschau(row, path):
        source = row.get("fundstelle")
        if source:
            x = urlparse(source)
            if x.hostname == "media.fragdenstaat.de" or (
                    x.hostname == "fragdenstaat.de" and x.path.startswith("/files/")):
                raise ValueError(f"{path}: FragDenStaat-Vorschau statt Direktdownload verlinken.")

    if art == "stelle":
        belegte_stellenarten = set()
        for row, p in eintraege(meta, "ist_eine", "bezeichnung", "ist_eine"):
            artname = auswahlwert(row["bezeichnung"])
            if artname in belegte_stellenarten:
                raise ValueError(f"{p}.bezeichnung: doppelt.")
            belegte_stellenarten.add(artname)
            if not row.get("abrufdatum"):
                raise ValueError(f"{p}: Abrufdatum für Stellenart fehlt.")
            belegt(row, p)
        for row,p in eintraege(meta,"regeltypen","regeltyp","regeltypen"):
            belegt(row,p)
            targets = stellenliste(row,"gilt_auch_fuer",p+".gilt_auch_fuer")
            if meta["stellen_id"] in targets:
                raise ValueError(f"{p}: gilt_auch_fuer enthält die Stelle selbst.")
            names=row.get("namensliste")
            if names is not None:
                if "status" not in names:
                    raise ValueError(f"{p}.namensliste.status: fehlt.")
                if names["status"]!="unbekannt" or names.get("fundstelle"):
                    belegt(names,p+".namensliste")
                for req,q in eintraege(names,"anfragen","url",p+".namensliste.anfragen"):
                    if req.get("reaktion") and not req.get("antwort"):
                        raise ValueError(f"{q}: Reaktion braucht einen Antwortlink.")
        belegte_typen = {row["regeltyp"] for row in meta.get("regeltypen", [])}
        for row, p in eintraege(meta, "regeltypen_unbelegt", "regeltyp", "regeltypen_unbelegt"):
            if row["regeltyp"] in belegte_typen:
                raise ValueError(f"{p}.regeltyp: bereits unter regeltypen belegt.")
        for row,p in eintraege(meta,"tarifbereiche","tarifbereich","tarifbereiche"):
            belegt(row,p)
        return

    if meta.get("bereitgestellt_von") and not stelle_ok(meta["bereitgestellt_von"]):
        raise ValueError("bereitgestellt_von: Stelle fehlt oder ist nicht eindeutig.")
    direct, selectors, seen = set(), [], set()
    for i, row in enumerate(meta.get("gilt_fuer", []), 1):
        p = f"gilt_fuer[{i}]"
        direct_id, selector = row.get("stellen_id"), row.get("auswahl")
        if bool(direct_id) == (selector is not None):
            raise ValueError(f"{p}: genau eine Stellen-ID oder Auswahl erwartet.")
        belegt(row, p)
        if selector is not None:
            if not row.get("abrufdatum"):
                raise ValueError(f"{p}: Abrufdatum für Auswahl fehlt.")
            fields = ("ist_eine", "fragdenstaat.jurisdiction")
            if set(selector) != set(fields):
                raise ValueError(f"{p}.auswahl: Stellenart und FragDenStaat-Zuständigkeit sind beide erforderlich.")
            pair = tuple(auswahlwert(selector[k]) for k in fields)
            if pair in seen:
                raise ValueError(f"{p}.auswahl: doppelt.")
            seen.add(pair)
            selectors.append(selector)
        else:
            if direct_id in direct:
                raise ValueError(f"{p}.stellen_id: doppelt.")
            if not stelle_ok(direct_id):
                raise ValueError(f"{p}: Stelle {direct_id} fehlt oder ist nicht eindeutig.")
            direct.add(direct_id)
    excluded=stellenliste(meta,"gilt_nicht_fuer","gilt_nicht_fuer")
    possible=set()
    if read_stelle:
        for sid in direct:
            place=read_stelle(sid)
            for row in place.get("regeltypen",[]):
                if row.get("regeltyp")==meta["regeltyp"]:
                    possible.update(x["stellen_id"] for x in row.get("gilt_auch_fuer",[]))
            possible.update(row["stellen_id"] for row in place.get("geltung_auch_fuer",[])
                            if row.get("regeltyp")==meta["regeltyp"])
    if selectors and read_stelle:
        possible.update(sid for sid in excluded if any(
            trifft_geltungsauswahl_zu(selector, read_stelle(sid), url_ok) for selector in selectors
        ))
    if excluded & direct or excluded - possible:
        raise ValueError("gilt_nicht_fuer: nur weitere, sonst erfasste Stellen ausnehmen.")
    for key, item_key in (("tarifgebiet","gebiet"),("ersetzt","dokument_id"),("ersetzt_durch","dokument_id")):
        for row,p in eintraege(meta,key,item_key,key):
            belegt(row,p)
            if item_key=="dokument_id" and (row[item_key]==meta["dokument_id"] or not regel_ok(row[item_key])):
                raise ValueError(f"{p}: Bezug braucht eine andere, vorhandene Regel.")
    for row,p in eintraege(meta,"anlagen","bezeichnung","anlagen"):
        if row.get("fundstelle") or row.get("link_zum_dokument_im_repo") or row.get("transkriptionsstatus") in {"teilweise","vollstaendig"}:
            belegt(row,p)
        vorschau(row,p)
    full={k.removeprefix("volltext."):v for k,v in meta.items() if k.startswith("volltext.")}
    if full.get("fundstelle") or full.get("link_zum_dokument_im_repo") or full.get("transkriptionsstatus") in {"teilweise","vollstaendig"}:
        belegt(full,"volltext")
    vorschau(full,"volltext")
