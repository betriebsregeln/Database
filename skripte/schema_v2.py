"""Prüfung des neuen Markdown-Formats anhand des Schemas vom Basiscommit."""
from ipaddress import ip_address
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


def domainname(host):
    if not isinstance(host, str) or not host:
        return None
    host = host.lower().removesuffix(".")
    try:
        return str(ip_address(host))
    except ValueError:
        pass
    try:
        host = host.encode("idna").decode("ascii")
    except UnicodeError:
        return None
    labels = host.split(".")
    if len(labels) < 2 or len(host) > 253 or labels[-1].isdigit():
        return None
    if all(re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label) for label in labels):
        return host
    return None


def domain_erlaubt(host, domains):
    name = domainname(host)
    if not name:
        return False
    if ":" in name or name.replace(".", "").isdigit():
        return name in domains
    labels = name.split(".")
    for i in range(len(labels) - 1):
        kandidat = ".".join(labels[i:])
        if kandidat in domains or "www." + kandidat in domains:
            return True
    return False


def quelle_erlaubt(url, domains):
    parts = urlparse(url)
    host = domainname(parts.hostname)
    if not host or not domain_erlaubt(host, domains):
        return False
    if domain_erlaubt(host, {"media.fragdenstaat.de", "media.frag-den-staat.de", "media.fds"}):
        return False
    return not (host in {"fragdenstaat.de", "www.fragdenstaat.de"} and
                parts.path.lower().split("/")[:2] == ["", "files"])


def schema_laden(raw):
    doc = json.loads(raw)
    if doc.get("version") != 2 or not all(doc.get(k, {}).get("felder") for k in ("regel", "stelle")):
        raise ValueError(f"{SCHEMA_V2}: Schema unvollständig.")
    if "regeltypen" in doc:
        werte = doc["regeltypen"]
        arten = {"vereinbarung", "weisung"}
        if (not isinstance(werte, dict) or not werte
                or any(not re.fullmatch(r"[a-z][a-z0-9_]*", typ)
                       or not isinstance(art, str) or art not in arten for typ, art in werte.items())
                or set(werte.values()) != arten):
            raise ValueError(f"{SCHEMA_V2}: ungültige Zuordnung der V2-Regeltypen.")
    if "stellentypen" in doc:
        werte = doc["stellentypen"]
        if (not isinstance(werte, list) or not werte
                or any(not isinstance(wert, str) or not wert or wert != wert.strip() for wert in werte)
                or len({auswahlwert(wert) for wert in werte}) != len(werte)):
            raise ValueError(f"{SCHEMA_V2}: stellentypen müssen eine eindeutige, nichtleere Liste sein.")

    if "belegliste" in doc:
        domains = doc.get("quellendomains")
        if not isinstance(domains, list) or not all(domainname(d) for d in domains):
            raise ValueError(f"{SCHEMA_V2}: Ungültige Quellendomains.")
        doc["quellendomains"] = [domainname(d) for d in domains]

    pflege = doc.get("pflicht_bei_bearbeitung")
    if pflege is not None:
        erwartet = {"regel", "stelle", "gilt_fuer_ausnahmen", "zentrale_zuordnungen", "tarifbereiche"}
        if not isinstance(pflege, dict) or set(pflege) != erwartet:
            raise ValueError(f"{SCHEMA_V2}: Ungültige Pflichtregeln für Bearbeitungen.")

        def namensliste(werte):
            return (isinstance(werte, list) and
                    all(isinstance(wert, str) and wert and wert == wert.strip() for wert in werte)
                    and len({auswahlwert(wert) for wert in werte}) == len(werte))

        for art in ("regel", "stelle"):
            felder = pflege[art]
            if not namensliste(felder) or any(k not in doc[art]["felder"] for k in felder):
                raise ValueError(f"{SCHEMA_V2}: Unbekanntes Pflichtfeld für {art}.")
        typen = doc.get("regeltypen", {})
        ausnahmen = pflege["gilt_fuer_ausnahmen"]
        if (not namensliste(ausnahmen) or any(t not in typen for t in ausnahmen)
                or not namensliste(pflege["tarifbereiche"])):
            raise ValueError(f"{SCHEMA_V2}: Ungültige Tarifbereiche oder Geltungsausnahmen.")
        zentral = pflege["zentrale_zuordnungen"]
        if not isinstance(zentral, dict):
            raise ValueError(f"{SCHEMA_V2}: Zentrale Zuordnungen müssen nach Regeltyp gegliedert sein.")
        for typ, regeln in zentral.items():
            if typ not in typen or not isinstance(regeln, dict):
                raise ValueError(f"{SCHEMA_V2}: Ungültiger Regeltyp für zentrale Zuordnungen.")
            for rid, eintraege in regeln.items():
                if not re.fullmatch(IDs["regelid"], rid) or not isinstance(eintraege, list) or not eintraege:
                    raise ValueError(f"{SCHEMA_V2}: {typ}/{rid} braucht belegte zentrale Stellen.")
                form_pruefen(eintraege, doc["regel"]["felder"]["gilt_fuer"] | {
                    "eintrag": {"typ": "objekt", "felder": {
                        "stellen_id": "stellenid", "belege": doc["belegliste"]
                    }}
                }, f"{typ}/{rid}", typen, lambda url: quelle_erlaubt(url, doc["quellendomains"]))
                if len({r.get("stellen_id") for r in eintraege}) != len(eintraege) or any(
                        not r.get("stellen_id") or not r.get("belege") or any(
                            not all(b.get(k) for k in ("fundstelle", "abrufdatum", "bemerkung"))
                            for b in r["belege"]) for r in eintraege):
                    raise ValueError(f"{SCHEMA_V2}: {typ}/{rid} braucht eindeutige Stellen und vollständige Belege.")

    def aufloesen(spec):
        if spec == "belegliste":
            if "belegliste" not in doc:
                raise ValueError(f"{SCHEMA_V2}: Definition für Beleglisten fehlt.")
            return doc["belegliste"]
        if isinstance(spec, dict):
            return {k: aufloesen(v) for k, v in spec.items()}
        if isinstance(spec, list):
            return [aufloesen(v) for v in spec]
        return spec

    wikidata = doc["stelle"]["felder"].get("wikidata", {})
    if isinstance(wikidata, dict) and "quellendomains" in wikidata:
        domains = wikidata["quellendomains"]
        if not isinstance(domains, list) or not all(domainname(d) for d in domains):
            raise ValueError(f"{SCHEMA_V2}: Ungültige Wikidata-Quellendomains.")
        wikidata["quellendomains"] = [domainname(d) for d in domains]

    for art in ("regel", "stelle"):
        doc[art]["felder"] = aufloesen(doc[art]["felder"])
    return doc


def stellentypen_doku_pruefen(text, schema):
    """Prüft die Lesefassung gegen die technische Werteliste, erteilt keine Freigaben."""
    if "stellentypen" not in schema:
        return
    sections = re.findall(r"^### Zulässige Stellentypen[ \t]*\n(.*?)(?=^#{1,3} |\Z)", text, re.M | re.S)
    values = re.findall(r"^\|[ \t]*`([^`]+)`[ \t]*\|", sections[0], re.M) if len(sections) == 1 else []
    if values != schema["stellentypen"]:
        raise ValueError("DATENFELDER.md: Tabelle 'Zulässige Stellentypen' stimmt nicht mit "
                         f"{SCHEMA_V2} überein.")


def format_v2(meta, art):
    if art == "regel":
        return any(isinstance(k, str) and "." in k for k in meta)
    return any(k in meta for k in ("name.fundstelle", "name.belege", "fragdenstaat", "wikidata", "regeltypen", "hat_regeltypen", "hat_regeltypen_nicht", "tarifbereiche", "ist_eine"))


def positive_regeltypen_feld(stelle):
    """Die alte V2-Liste bleibt für bestehende Daten und Clients lesbar."""
    return "hat_regeltypen" if "hat_regeltypen" in stelle else "regeltypen"


def belegte_regeltypen(stelle):
    return stelle.get(positive_regeltypen_feld(stelle), [])


def regeltyp_status(stelle, regeltyp):
    """Direkter Status; Weitergeltung und Namenslistenstand sind getrennt."""
    if any(row.get("regeltyp") == regeltyp for row in belegte_regeltypen(stelle)):
        return "gilt"
    if any(row.get("regeltyp") == regeltyp for row in stelle.get("hat_regeltypen_nicht", [])):
        return "gilt_nicht"
    return "unbekannt"


def form_pruefen(value, spec, path, mapping, url_ok):
    def fail(expectation):
        raise ValueError(f"{path}: {expectation}.")
    if isinstance(spec, dict):
        typ = spec["typ"]
        if typ == "auswahl":
            if value not in spec["werte"]:
                fail("Unzulässiger Wert")
        elif typ == "objekt":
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
    if spec == "dokumentteil":
        if not isinstance(value, str) or not re.fullmatch(r"r[1-9][0-9]*-d[0-9]+", value):
            fail("Dokumenten-ID im Format r…-d… erwartet")
        return
    if spec == "prozent":
        if type(value) not in (int, float) or not 0 <= value <= 100:
            fail("Prozentzahl zwischen 0 und 100 erwartet")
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


def fragdenstaat_typ_id(stelle):
    fd = stelle.get("fragdenstaat") if isinstance(stelle, dict) else None
    typ = fd.get("classification") if isinstance(fd, dict) else None
    wert = typ.get("id") if isinstance(typ, dict) else None
    return wert if type(wert) is int and wert > 0 else None


def trifft_geltungsauswahl_zu(auswahl, stelle, url_ok):
    """Alle gesetzten Kriterien müssen exakt passen; Listeneinträge brauchen Belege."""
    if not auswahl:
        return False

    def belegt(row, datum_pflicht=False):
        if not isinstance(row, dict):
            return False
        if "belege" in row:
            proofs = row["belege"]
            return isinstance(proofs, list) and bool(proofs) and all(
                isinstance(proof, dict) and "belege" not in proof and belegt(proof, datum_pflicht)
                for proof in proofs)
        url, tag = row.get("fundstelle"), row.get("abrufdatum")
        if not (isinstance(url, str) and url_ok(url) and auswahlwert(row.get("bemerkung"))):
            return False
        if not tag:
            return not datum_pflicht
        try:
            return isinstance(tag, str) and bool(DATES.fullmatch(tag)) and date.fromisoformat(tag) <= date.today()
        except ValueError:
            return False

    listen = {"ist_eine": ("ist_eine", "bezeichnung"),
              "tarifbereiche.tarifbereich": ("tarifbereiche", "tarifbereich"),
              "regeltypen.regeltyp": (positive_regeltypen_feld(stelle), "regeltyp"),
              "hat_regeltypen.regeltyp": (positive_regeltypen_feld(stelle), "regeltyp")}
    for feld, wert in auswahl.items():
        if feld == "fragdenstaat.classification.id":
            if type(wert) is not int or wert != fragdenstaat_typ_id(stelle):
                return False
            continue
        wert = auswahlwert(wert)
        if not wert:
            return False
        if feld == "fragdenstaat.jurisdiction":
            passt = wert == auswahlwert(fragdenstaat_zustaendigkeit(stelle))
        elif feld in listen:
            liste, schluessel = listen[feld]
            rows = stelle.get(liste)
            passt = isinstance(rows, list) and any(
                belegt(row, datum_pflicht=feld == "ist_eine") and
                wert == auswahlwert(row.get(schluessel)) for row in rows
            )
        else:
            return False
        if not passt:
            return False
    return True


def pruefen_v2(meta, old, art, schema, mapping, *, url_ok, stelle_ok, regel_ok,
               read_stelle=None, read_regel=None, bei_bearbeitung=False):
    spec = schema[art]
    form_pruefen(meta, {"typ":"objekt", "felder":spec["felder"]}, art, mapping, url_ok)
    for k in spec["pflicht"]:
        if k not in meta:
            raise ValueError(f"{art}.{k}: Pflichtfeld fehlt.")
    pflege = schema.get("pflicht_bei_bearbeitung", {}) if bei_bearbeitung else {}
    # Altbelege ohne Datum nur übernehmen, wenn diese URL bereits im
    # Basisdatensatz nachgewiesen war. Bei unveränderten V2-Belegen gilt dies weiter.
    old_urls = set(alte_nachweise(old))

    def quelle(url, path):
        if not quelle_erlaubt(url, schema["quellendomains"]):
            raise ValueError(f"{path}: keine zulässige Quelle oder direkter Download.")

        if domain_erlaubt(urlparse(url).hostname, {"github.com"}):
            raise ValueError(f"{path}: GitHub ist keine zulässige Quelle.")

    def belegt(row, path, datum_pflicht=False, *, feld=None):
        if "belege" in row:
            if any(k in row for k in ("fundstelle", "abrufdatum", "bemerkung")):
                raise ValueError(f"{path}: Einzelbeleg und Belegliste nicht mischen.")
            if not row["belege"]:
                raise ValueError(f"{path}.belege: Mindestens ein Beleg erforderlich.")
            for i, proof in enumerate(row["belege"], 1):
                name = f"{path}.belege[{i}]"
                belegt(proof, name, feld=path)
            return
        if datum_pflicht and not row.get("abrufdatum"):
            raise ValueError(f"{path}: Abrufdatum fehlt.")
        if not row.get("fundstelle") or not row.get("bemerkung"):
            raise ValueError(f"{path}: Fundstelle und Bemerkung fehlen.")
        if row.get("abrufdatum") and date.fromisoformat(row["abrufdatum"]) > date.today():
            raise ValueError(f"{path}: Abrufdatum liegt in der Zukunft.")
        if not row.get("abrufdatum") and row["fundstelle"] not in old_urls:
            raise ValueError(f"{path}: Abrufdatum für neuen Beleg fehlt.")

        if feld is not None or schema.get("einzelbelege_pruefen"):
            if art == "stelle" and (feld or path) == "name":
                domains = spec["felder"].get("wikidata", {}).get("quellendomains", ())
                if quelle_erlaubt(row["fundstelle"], domains):
                    return
            quelle(row["fundstelle"], path)

    for k in spec["skalare_mit_beleg"]:
        proof = {suffix: meta[k+"."+suffix] for suffix in ("fundstelle","abrufdatum","bemerkung","belege")
                 if k+"."+suffix in meta}
        if k in meta:
            belegt(proof, k)
        elif proof:
            raise ValueError(f"{k}: Beleg ohne zugehörigen Wert.")

    for k in pflege.get(art, ()):
        if not meta.get(k):
            raise ValueError(f"{art}.{k}: Pflichtfeld bei neuen und bearbeiteten Datensätzen.")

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
        fd = meta.get("fragdenstaat", {})
        if "classification" in fd and ("id" not in fd or not {"id", "name"} <= fd["classification"].keys()):
            raise ValueError("fragdenstaat.classification braucht eine Behörden-ID sowie Typ-ID und Typname.")
        stellentypen = schema.get("stellentypen")

        def typenwert_pruefen(wert, altwerte, pfad):
            if stellentypen is not None and wert not in stellentypen and wert not in altwerte:
                raise ValueError(f"{pfad}: Nicht dokumentierter Stellentyp {wert!r}; "
                                 "siehe DATENFELDER.md#zulässige-stellentypen.")

        def alte_objekte(parent, feld):
            liste = parent.get(feld)
            return (row for row in liste if isinstance(row, dict)) if isinstance(liste, list) else ()

        alte_stellentypen = {row["bezeichnung"] for row in alte_objekte(old, "ist_eine")
                            if isinstance(row.get("bezeichnung"), str)}
        alte_auswahlen = {}
        for row in alte_objekte(old, positive_regeltypen_feld(old)):
            if not isinstance(row.get("regeltyp"), str):
                continue
            alte_auswahlen[row["regeltyp"]] = {
                link["auswahl"]["ist_eine"] for link in alte_objekte(row, "gilt_auch_fuer")
                if isinstance(link.get("auswahl"), dict)
                and isinstance(link["auswahl"].get("ist_eine"), str)
            }
        belegte_stellenarten = set()
        for row, p in eintraege(meta, "ist_eine", "bezeichnung", "ist_eine"):
            artname = auswahlwert(row["bezeichnung"])
            if artname in belegte_stellenarten:
                raise ValueError(f"{p}.bezeichnung: doppelt.")
            belegte_stellenarten.add(artname)
            belegt(row, p, datum_pflicht=True)
            zuordnungen = set()
            for i, ref in enumerate(row.get("zugeordnet_zu", []), 1):
                q = f"{p}.zugeordnet_zu[{i}]"
                sid = ref.get("stellen_id")
                jurisdiction = ref.get("fragdenstaat.jurisdiction")
                if bool(sid) == bool(jurisdiction):
                    raise ValueError(f"{q}: genau eine Stellen-ID oder FragDenStaat-Zuständigkeit erwartet.")
                beziehungsart = ref.get("beziehungsart")
                artfelder = spec["felder"]["ist_eine"]["eintrag"]["felder"]
                if not beziehungsart and "beziehungsart" in artfelder["zugeordnet_zu"]["eintrag"]["felder"]:
                    raise ValueError(f"{q}.beziehungsart: Pflichtfeld fehlt.")
                if beziehungsart and (beziehungsart == "zugehoerigkeit") != bool(jurisdiction):
                    raise ValueError(f"{q}: Ziel passt nicht zur Beziehungsart.")
                if beziehungsart != "beteiligung" and ("kapitalanteil" in ref or "stimmrechtsanteil" in ref):
                    raise ValueError(f"{q}: Anteile nur bei Beteiligung erlaubt.")
                ziel = (beziehungsart, sid, auswahlwert(jurisdiction) if jurisdiction else None)
                if ziel in zuordnungen:
                    raise ValueError(f"{q}: Zuordnung doppelt.")
                zuordnungen.add(ziel)
                belegt(ref, q, datum_pflicht=True)
                if sid == meta["stellen_id"]:
                    raise ValueError(f"{q}: Eine Stelle kann sich nicht selbst zugeordnet sein.")
                if sid and not stelle_ok(sid):
                    raise ValueError(f"{q}: Stelle {sid} fehlt oder ist nicht eindeutig.")
        for row, p in eintraege(meta, "ist_eine", "bezeichnung", "ist_eine"):
            typenwert_pruefen(row["bezeichnung"], alte_stellentypen, f"{p}.bezeichnung")
        if "regeltypen" in meta and "hat_regeltypen" in meta:
            raise ValueError("hat_regeltypen: Nicht gleichzeitig mit dem bisherigen Feld regeltypen verwenden.")
        positivfeld = positive_regeltypen_feld(meta)
        for row,p in eintraege(meta,positivfeld,"regeltyp",positivfeld):
            belegt(row,p)
            targets, selections = set(), set()
            for i, link in enumerate(row.get("gilt_auch_fuer", []), 1):
                q = f"{p}.gilt_auch_fuer[{i}]"
                sid, selector = link.get("stellen_id"), link.get("auswahl")
                if bool(sid) == (selector is not None):
                    raise ValueError(f"{q}: genau eine Stellen-ID oder Auswahl erwartet.")
                belegt(link, q, datum_pflicht=selector is not None)
                if sid:
                    if sid in targets:
                        raise ValueError(f"{q}.stellen_id: doppelt.")
                    if not stelle_ok(sid):
                        raise ValueError(f"{q}: Stelle {sid} fehlt oder ist nicht eindeutig.")
                    targets.add(sid)
                else:
                    if not selector:
                        raise ValueError(f"{q}.auswahl: mindestens ein Kriterium erforderlich.")
                    if {"regeltypen.regeltyp", "hat_regeltypen.regeltyp"} <= selector.keys():
                        raise ValueError(f"{q}.auswahl: dasselbe Regeltyp-Kriterium nicht doppelt verwenden.")
                    key = tuple(sorted(
                        ("hat_regeltypen.regeltyp" if k == "regeltypen.regeltyp" else k, v if type(v) is int else auswahlwert(v))
                        for k, v in selector.items()))
                    if key in selections:
                        raise ValueError(f"{q}.auswahl: doppelt.")
                    selections.add(key)
            for i, link in enumerate(row.get("gilt_auch_fuer", []), 1):
                selector = link.get("auswahl") or {}
                if "ist_eine" in selector:
                    typenwert_pruefen(selector["ist_eine"], alte_auswahlen.get(row["regeltyp"], ()),
                                      f"{p}.gilt_auch_fuer[{i}].auswahl.ist_eine")
            if meta["stellen_id"] in targets:
                raise ValueError(f"{p}: gilt_auch_fuer enthält die Stelle selbst.")
            names=row.get("namensliste")
            if names is not None:
                if "status" not in names:
                    raise ValueError(f"{p}.namensliste.status: fehlt.")
                if names["status"]!="unbekannt" or any(k in names for k in ("fundstelle","belege","abrufdatum","bemerkung")):
                    belegt(names,p+".namensliste")
                for req,q in eintraege(names,"anfragen","url",p+".namensliste.anfragen"):
                    if req.get("reaktion") and not req.get("antwort"):
                        raise ValueError(f"{q}: Reaktion braucht einen Antwortlink.")
        belegte_typen = {row["regeltyp"] for row in belegte_regeltypen(meta)}
        for row, p in eintraege(meta, "hat_regeltypen_nicht", "regeltyp", "hat_regeltypen_nicht"):
            typ = row["regeltyp"]
            if typ in belegte_typen:
                raise ValueError(f"{p}.regeltyp: derselbe Regeltyp darf nicht zugleich gelten und nicht gelten.")
            belegt(row, p, datum_pflicht=True)
            vorschau(row, p)
        for row,p in eintraege(meta,"tarifbereiche","tarifbereich","tarifbereiche"):
            belegt(row,p)
            if pflege and row["tarifbereich"] not in pflege["tarifbereiche"]:
                raise ValueError(f"{p}.tarifbereich: nicht in der Liste der zulässigen Tarifbereiche.")
        return

    direct=stellenliste(meta,"gilt_fuer","gilt_fuer")
    zentral = set()
    if pflege:
        zugeordnet = pflege["zentrale_zuordnungen"].get(meta["regeltyp"], {}).get(meta["dokument_id"])
        if zugeordnet:
            zentral = stellenliste({"gilt_fuer": zugeordnet}, "gilt_fuer", "zentrale_zuordnung")
        if not direct and not zentral and meta["regeltyp"] not in pflege["gilt_fuer_ausnahmen"]:
            raise ValueError("gilt_fuer: mindestens eine belegte Stelle erforderlich.")
        if "tarifgebiet" in meta:
            raise ValueError("tarifgebiet: Altformat. Bei Bearbeitung auf tarifbereiche umstellen.")
        if meta["regeltyp"] == "tarifvertrag" and not meta.get("tarifbereiche"):
            raise ValueError("tarifbereiche: mindestens ein zugelassener Tarifbereich ist Pflicht.")
    for row, path in eintraege(meta, "tarifbereiche", "tarifbereich", "tarifbereiche"):
        belegt({"belege": row.get("belege", [])}, path)
        if pflege and row["tarifbereich"] not in pflege["tarifbereiche"]:
            raise ValueError(f"{path}.tarifbereich: nicht in der Liste der zulässigen Tarifbereiche.")
    excluded=stellenliste(meta,"gilt_nicht_fuer","gilt_nicht_fuer")
    possible=zentral - direct
    if read_stelle and (excluded or len(direct) > 1):
        for sid in direct:
            place=read_stelle(sid)
            targets = (direct | excluded) - {sid}
            for row in belegte_regeltypen(place):
                if row.get("regeltyp")==meta["regeltyp"]:
                    for link in row.get("gilt_auch_fuer", []):
                        if link.get("stellen_id") in targets:
                            possible.add(link["stellen_id"])
                        elif link.get("auswahl"):
                            possible.update(target for target in targets - possible if target != sid
                                            and trifft_geltungsauswahl_zu(link["auswahl"], read_stelle(target), url_ok))
            possible.update(row["stellen_id"] for row in place.get("geltung_auch_fuer",[])
                            if row.get("regeltyp")==meta["regeltyp"] and row.get("stellen_id") in targets)
    if direct & possible and (meta.get("gilt_fuer") != old.get("gilt_fuer") or meta["regeltyp"] != old.get("regeltyp")):
        raise ValueError(f"gilt_fuer: {sorted(direct & possible)} bereits durch gilt_auch_fuer erfasst.")
    if excluded & direct or excluded - possible:
        raise ValueError("gilt_nicht_fuer: nur weitere, sonst erfasste Stellen ausnehmen.")
    for key, item_key in (("tarifgebiet","gebiet"),("ersetzt","dokument_id"),("ersetzt_durch","dokument_id")):
        for row,p in eintraege(meta,key,item_key,key):
            belegt(row,p)
            if item_key=="dokument_id" and (row[item_key]==meta["dokument_id"] or not regel_ok(row[item_key])):
                raise ValueError(f"{p}: Bezug braucht eine andere, vorhandene Regel.")
            if pflege and key == "ersetzt":
                if read_regel is None:
                    raise ValueError(f"{p}: Status der Vorgängerregel konnte nicht geprüft werden.")
                ziel = read_regel(row[item_key])
                if not ziel:
                    raise ValueError(f"{p}: Vorgängerregel konnte nicht gelesen werden.")
                if ziel.get("heutige_geltung") == "gilt noch":
                    raise ValueError(f"{p}: {row[item_key]} steht noch auf „gilt noch“.")
    if meta["regeltyp"] == "ergaenzung":
        if not meta.get("ergaenzt"):
            raise ValueError("ergaenzt: Eine Ergänzung braucht mindestens eine Hauptregel.")
    elif "ergaenzt" in meta:
        raise ValueError("ergaenzt: Nur beim Regeltyp ergaenzung erlaubt.")

    for row, path in eintraege(meta, "ergaenzt", "dokument_id", "ergaenzt"):
        rid = row["dokument_id"]
        if rid == meta["dokument_id"] or not regel_ok(rid):
            raise ValueError(f"{path}.dokument_id: Bezug braucht eine andere, vorhandene Regel.")
        belegt(row, path, datum_pflicht=True)
        vorschau(row, path)
    if "heutige_geltung.bestaetigt_am" in spec["felder"]:
        status = meta.get("heutige_geltung")
        tag = meta.get("heutige_geltung.bestaetigt_am")
        if status not in (None, "gilt noch", "gilt nicht mehr") and (pflege or status != old.get("heutige_geltung")):
            raise ValueError("heutige_geltung: Unbekannter Status.")
        if tag and (not status or date.fromisoformat(tag) > date.today()):
            raise ValueError("heutige_geltung.bestaetigt_am: Status fehlt oder Datum liegt in der Zukunft.")
        if status == "gilt noch" and not tag:
            raise ValueError("heutige_geltung.bestaetigt_am: Pflicht bei fortbestehender Geltung.")
    if not pflege and meta["regeltyp"] == "tarifvertrag" and not meta.get("tarifgebiet") and (
            old.get("regeltyp") != "tarifvertrag" or old.get("tarifgebiet")):
        raise ValueError("tarifgebiet: Pflicht für Tarifverträge.")
    for row, path in eintraege(meta, "dokumente", "dokument_id", "dokumente"):
        if not row["dokument_id"].startswith(meta["dokument_id"] + "-"):
            raise ValueError(f"{path}.dokument_id: Dokument muss zur Regel gehören.")
        if "dokumentenlink" in row:
            quelle(row["dokumentenlink"], path)
        tag = row.get("transkription_zuletzt_geprueft_am")
        if tag and (not row.get("transkription") or date.fromisoformat(tag) > date.today()):
            raise ValueError(f"{path}: Transkription fehlt oder Prüfdatum liegt in der Zukunft.")
        belegt({"belege": row.get("belege", [])}, path)
    for row,p in eintraege(meta,"anlagen","bezeichnung","anlagen"):
        if "belege" in row or row.get("fundstelle") or row.get("link_zum_dokument_im_repo") or row.get("transkriptionsstatus") in {"teilweise","vollstaendig"}:
            belegt(row,p)
        vorschau(row,p)
    full={k.removeprefix("volltext."):v for k,v in meta.items() if k.startswith("volltext.")}
    if "belege" in full or full.get("fundstelle") or full.get("link_zum_dokument_im_repo") or full.get("transkriptionsstatus") in {"teilweise","vollstaendig"}:
        belegt(full,"volltext")
    vorschau(full,"volltext")
