"""Prüft neue Betriebsregeln und erzeugt die abgeleitete Ablagekategorie."""
import argparse
import json
import re
import subprocess
from collections import Counter, defaultdict
from datetime import date
from html import unescape
from pathlib import Path, PurePosixPath
from urllib.parse import parse_qsl, urlsplit

import yaml

from datenfelder import (LESEFASSUNG, PRUEFSCHEMA, aussagen, belegpflicht_aktiv,
                         feldbelege_pruefen, feldschema, felder_pruefen, pruefschema_datei)
from schema_v2 import (SCHEMA_V2, belegte_regeltypen, domainname, format_v2, fragdenstaat_typ_id, fragdenstaat_zustaendigkeit, pruefen_v2,
                       schema_laden, stellentypen_doku_pruefen)
from stellengeltung import regelgeltung, stellenmodell, weitergeltung
from gruppengeltung import Gruppennetz, bemerkung_aktiv, gruppenmodell


KATEGORIEN = {"Vereinbarungen": "vereinbarung", "Weisungen": "weisung"}
ID = re.compile(r"(?:br|r)[1-9][0-9]*")
NEW_ID = re.compile(r"r[1-9][0-9]*")

def regel_id_schluessel(value):
    """Altes und neues Präfix reservieren dieselbe Nummer."""
    return value[1:] if value.startswith("br") and ID.fullmatch(value) else value
STELLEN_ID = re.compile(r"bs[1-9][0-9]*")
GRUPPEN_ID = re.compile(r"g[1-9][0-9]*")
FRONTMATTER = re.compile(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|\Z)(.*)\Z", re.S)
BILDER = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".avif"}


class Formatfehler(ValueError):
    pass


def geltungsvorgaben_geaendert(meta, old):
    def als_belegliste(obj):
        if isinstance(obj, list):
            return [als_belegliste(item) for item in obj]
        if not isinstance(obj, dict):
            return obj
        felder = ("fundstelle", "abrufdatum", "bemerkung")
        if "belege" in obj:
            return obj
        wert = {k: als_belegliste(v) for k, v in obj.items()}
        if "fundstelle" in wert and "bemerkung" in wert:
            wert["belege"] = [{k: wert.pop(k) for k in felder if k in wert}]
        return wert

    def geaendert(neu, alt):
        return neu != alt and neu != als_belegliste(alt)

    return (geaendert(belegte_regeltypen(meta), belegte_regeltypen(old))
            or bool(old.get("geltung_auch_fuer"))
            or geaendert(meta.get("ist_eine"), old.get("ist_eine"))
            or geaendert(meta.get("tarifbereiche"), old.get("tarifbereiche"))
            or fragdenstaat_typ_id(meta) != fragdenstaat_typ_id(old)
            or fragdenstaat_zustaendigkeit(meta) != fragdenstaat_zustaendigkeit(old))


def transkriptionsdatum_pruefen(meta, text):
    tr = meta.get("transkription")
    if not isinstance(tr, dict) or "zuletzt_geprueft_am" not in tr:
        return
    wert = tr["zuletzt_geprueft_am"]
    try:
        if not isinstance(wert, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", wert):
            raise ValueError()
        date.fromisoformat(wert)
    except ValueError as ex:
        raise Formatfehler("transkription.zuletzt_geprueft_am braucht ein gültiges Datum (JJJJ-MM-TT).") from ex
    original = meta.get("original")
    try:
        url = urlsplit(original) if isinstance(original, str) else None
        original_ok = url is not None and url.scheme == "https" and bool(url.hostname)
    except ValueError:
        original_ok = False
    if meta.get("haupttext_status") != "transkribiert" or not text.strip() or not original_ok:
        raise Formatfehler("Ein Transkriptionsprüfdatum braucht einen vollständig transkribierten Haupttext und einen HTTPS-Originallink.")


class Loader(getattr(yaml, "CSafeLoader", yaml.SafeLoader)):
    """Datum bleibt Text, damit YAML und JSON übereinstimmen."""
    yaml_implicit_resolvers = {
        k: [(tag, regex) for tag, regex in v if tag != "tag:yaml.org,2002:timestamp"]
        for k, v in yaml.SafeLoader.yaml_implicit_resolvers.items()
    }

    def construct_mapping(self, node, deep=False):
        result = {}
        for key_node, value_node in node.value:
            key = self.construct_object(key_node, deep=deep)
            if not isinstance(key, str) or key in result:
                raise Formatfehler("YAML-Schlüssel müssen eindeutige Zeichenketten sein.")
            result[key] = self.construct_object(value_node, deep=deep)
        return result


def json_mapping(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise Formatfehler(f"Doppelter JSON-Schlüssel: {key}")
        result[key] = value
    return result


def typen_aus_tabelle(text):
    """Die Tabelle in DATENFELDER.md ist die einzige Liste der erlaubten Typen."""
    section = re.search(r"^### (?:Werte für den Regeltyp|Zulässige Regeltypen)\s*$\n(.*?)(?=^#{1,3} |\Z)", text, re.M | re.S)
    if not section:
        raise Formatfehler("Regeltyp-Tabelle in DATENFELDER.md fehlt.")
    mapping, categories = {}, set()
    for category, values in re.findall(r"^\| `(vereinbarung|weisung)` \| (.+?) \|[ \t]*$", section[1], re.M):
        if category in categories:
            raise Formatfehler(f"Doppelte Kategorie in der Regeltyp-Tabelle: {category}")
        categories.add(category)
        items = [re.fullmatch(r"`([a-z][a-z0-9_]*)`", x.strip()) for x in values.split(",")]
        if not all(items):
            raise Formatfehler("Ungültige Einträge in der Regeltyp-Tabelle.")
        for item in items:
            regeltyp = item[1]
            if regeltyp in mapping:
                raise Formatfehler(f"Mehrdeutiger Regeltyp: {regeltyp}")
            mapping[regeltyp] = category
    if categories != set(KATEGORIEN.values()):
        raise Formatfehler("Unvollständige Regeltyp-Tabelle.")
    return mapping


def git_paths(root, *args):
    data = subprocess.check_output(["git", "-C", str(root), *args])
    return [PurePosixPath(p) for p in data.decode().split("\0") if p]


def regel_ordner(paths):
    result = defaultdict(set)
    for p in paths:
        if len(p.parts) >= 3 and p.parts[0] in KATEGORIEN:
            if ID.fullmatch(p.parts[1]) or p.name in {"dokument.md", "dokument.json"}:
                result[PurePosixPath(*p.parts[:2])].add(p)
    return result


def lesen(root, path):
    f = root / path
    for part in (f, f.parent, f.parent.parent):
        if part.is_symlink():
            raise Formatfehler(f"{path}: symbolische Links sind für Regeln nicht erlaubt.")
    return f.read_bytes().decode("utf-8")


def lesen_md(text):
    match = FRONTMATTER.fullmatch(text)
    if not match:
        raise Formatfehler("dokument.md braucht YAML-Frontmatter zwischen zwei --- Zeilen.")
    data = yaml.load(match[1], Loader=Loader)
    if not isinstance(data, dict):
        raise Formatfehler("YAML-Frontmatter muss ein Objekt sein.")
    return data, match


def entferne_altfeld_bereitstellung(raw):
    """Mechanische Bereinigung; alle übrigen Bytes bleiben erhalten."""
    meta, marker = lesen_md(raw)
    keys = [k for k in meta if k == "bereitgestellt_von" or k.startswith("bereitgestellt_von.")]
    if not keys:
        return raw
    # YAML-Zeilenmarken erfassen auch umgebrochene Werte und Listen.
    spans = set()
    for key, value in yaml.compose(marker[1], Loader=Loader).value:
        if key.value not in keys:
            continue
        if key.start_mark.column != 0:
            raise Formatfehler("Feldentfernung erwartet ein Feld auf oberster Ebene.")
        ende = max(key.start_mark.line + 1, value.end_mark.line + (value.end_mark.column > 0))
        spans.update(range(key.start_mark.line, ende))
    front = "".join(line for i, line in enumerate(marker[1].splitlines(keepends=True)) if i not in spans)
    neu = raw[:marker.start(1)] + front + raw[marker.end(1):]
    if not spans or lesen_md(neu)[0] != {k: v for k, v in meta.items() if k not in keys}:
        raise Formatfehler("Feldentfernung würde weitere Daten ändern.")
    return neu


def pruefe_reine_feldentfernung(vorher, nachher):
    try:
        ergebnis = entferne_altfeld_bereitstellung(vorher)
    except Formatfehler:
        return False
    return vorher != ergebnis and nachher == ergebnis


def ist_beleg_url(wert):
    if (not isinstance(wert, str) or not wert
            or any(c.isspace() or ord(c) < 33 or ord(c) == 127 for c in wert)
            or "\\" in wert):
        return False
    try:
        parts = urlsplit(wert)
        return bool(parts.scheme in ("https", "http") and parts.hostname
                    and parts.username is None and parts.password is None
                    and (parts.port is None or 1 <= parts.port <= 65535))
    except ValueError:
        return False


TRACKING_URL = re.compile(r"""https?://[^\s<>"'`\[\]{}]+""", re.IGNORECASE)
CLICK_TRACKER = {"gclid", "dclid", "fbclid", "msclkid", "gbraid", "wbraid", "ttclid", "twclid", "yclid"}


FDS_TEXTDATEIEN = {".md", ".markdown", ".json", ".jsonl", ".yaml", ".yml", ".txt",
                   ".csv", ".tsv", ".html", ".htm", ".xml"}
FDS_DIREKTLINK = re.compile(
    r"""(?:(?:https?:)?//)(?:media\.(?:frag-den-staat\.de|fragdenstaat\.de|fds)\.?(?=[/:?#\s<>"'\x60)\],;]|$)"""
    r"""|(?:www\.)?fragdenstaat\.de\.?/files(?:/|[?#]|$))""",
    re.IGNORECASE,
)
ASCII_JSON_ESCAPE = re.compile(r"\\(?:/|u00([0-7][0-9a-f]{1}))", re.IGNORECASE)


def fds_direktlinks_pruefen(root, base):
    """Prüft FragDenStaat-Links in allen geänderten Textdaten, auch in Vorschlägen."""
    paths = git_paths(root, "diff", "--diff-filter=ACMT", "--name-only", "--no-renames", "-z", base, "--")
    for path in sorted(paths):
        if path.suffix.lower() not in FDS_TEXTDATEIEN:
            continue
        file = root / path
        if file.is_symlink():
            raise Formatfehler(f"{path}: Textdaten dürfen keine symbolischen Links sein.")
        for zeile, line in enumerate(lesen(root, path).splitlines(), 1):
            # JSON kann Schrägstriche und ASCII-Zeichen als Escapes schreiben.
            decoded = ASCII_JSON_ESCAPE.sub(lambda match: chr(int(match[1], 16)) if match[1] else "/", line)
            if FDS_DIREKTLINK.search(unescape(decoded)):
                raise Formatfehler(
                    f"{path}:{zeile}: FragDenStaat-Direktlink entfernen; "
                    "die öffentliche Dokument- oder Anhangsvorschau auf fragdenstaat.de verlinken."
                )


def tracking_links(text):
    """Erfasst HTTP(S)-Links in YAML und Markdown einschließlich HTML-Entities."""
    for zeile, line in enumerate(text.splitlines(), 1):
        for match in TRACKING_URL.finditer(unescape(line)):
            url = match[0].rstrip(".,;:!?")
            # Markdown umschließt Links häufig mit Klammern; URL-interne Paare bleiben erhalten.
            while url.endswith(")") and url.count(")") > url.count("("):
                url = url[:-1]
            try:
                keys = {key.lower() for key, _ in parse_qsl(urlsplit(url).query, keep_blank_values=True)}
            except ValueError:
                continue  # Ungültige Beleg-URLs meldet die separate Formatprüfung.
            tracker = sorted(key for key in keys if key.startswith("utm_") or key in CLICK_TRACKER)
            if tracker:
                yield zeile, url, tracker


def tracking_links_pruefen(root, base, paths):
    for path in sorted(paths):
        try:
            aktuell = lesen(root, path)
        except FileNotFoundError:
            continue
        try:
            vorher = git_blob(root, base, path)
        except subprocess.CalledProcessError:
            vorher = ""
        bestand = Counter(url for _, url, _ in tracking_links(vorher))
        for zeile, url, tracker in tracking_links(aktuell):
            if bestand[url]:
                bestand[url] -= 1
            else:
                raise Formatfehler(
                    f"{path}:{zeile}: Tracking-Parameter ({', '.join(tracker)}) aus dem Link entfernen; "
                    "fachlich nötige Parameter (z. B. page) beibehalten."
                )


def kanonischer_beleg(meta, *feldpfade):
    """Erster vollständiger Standardbeleg für einen konkreten Pfad."""
    rows = meta.get("feldbelege")
    if not isinstance(rows, list):
        return None
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("felder"), list):
            continue
        if not set(feldpfade).intersection(x for x in row["felder"] if isinstance(x, str)):
            continue
        url, day, note = (row.get(k) for k in ("fundstelle", "abrufdatum", "bemerkung"))
        if not ist_beleg_url(url) or not isinstance(note, str) or not note.strip():
            continue
        try:
            if type(day) is date:
                day = day.isoformat()
            if (not isinstance(day, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", day)
                    or date.fromisoformat(day) > date.today()):
                continue
        except ValueError:
            continue
        return {"fundstelle": url, "abrufdatum": day, "bemerkung": note}
    return None


def regeltyp_nachweis_pruefen(meta, alt=None, *, kanonisch=False):
    if alt is not None and all(meta.get(k) == alt.get(k) for k in (
            "regeltyp", "regeltyp_sicherheit", "regeltyp_beleg", "original")):
        return
    sicherheit = meta.get("regeltyp_sicherheit")
    if sicherheit is not None and sicherheit not in ("sicher", "unsicher"):
        raise Formatfehler("regeltyp_sicherheit muss sicher oder unsicher sein.")
    if sicherheit != "sicher":
        return
    if kanonisch and kanonischer_beleg(meta, "regeltyp"):
        return
    beleg = meta.get("regeltyp_beleg")
    if isinstance(beleg, dict):
        if beleg.get("art") == "dokument":
            if ist_beleg_url(meta.get("original")):
                return
            raise Formatfehler("regeltyp_sicherheit: sicher mit Belegart dokument braucht einen Original-Link.")
        if ist_beleg_url(beleg.get("quelle")):
            return
    raise Formatfehler("regeltyp_sicherheit: sicher braucht einen Link in regeltyp_beleg.quelle "
                       "oder einen Original-Link bei Belegart dokument. Ohne Beleg: unsicher.")


def feldformat(meta, folder, mapping, *, stellenaktiv=False):
    if not NEW_ID.fullmatch(folder.name) or meta.get("dokument_id") != folder.name:
        raise Formatfehler("dokument_id: Neue Regeln brauchen eine r-ID, die dem Ordnernamen entspricht; br-IDs sind nicht erlaubt.")
    title = meta.get("titel")
    if not isinstance(title, str) or not title.strip():
        raise Formatfehler("titel fehlt oder ist leer.")
    typ = meta.get("regeltyp")
    if not isinstance(typ, str) or typ not in mapping:
        raise Formatfehler("regeltyp fehlt oder steht nicht in DATENFELDER.md.")
    if not stellenaktiv and meta.get("regeltyp_sicherheit") not in ("sicher", "unsicher"):
        raise Formatfehler("regeltyp_sicherheit muss sicher oder unsicher sein.")
    art = mapping[typ]
    if art != KATEGORIEN[folder.parts[0]]:
        target = next(k for k, v in KATEGORIEN.items() if v == art)
        raise Formatfehler(f"regeltyp {typ} gehört nach {target}/.")
    return art


def fragdenstaat_domains(root, base):
    treffer = subprocess.run(
        ["git", "grep", "-l", "-z", "-F", "url", base, "--", "Stellen/*.md"],
        cwd=root, stdout=subprocess.PIPE)
    if treffer.returncode == 1:
        return set()
    treffer.check_returncode()
    pfade = [entry for entry in treffer.stdout.split(b"\0")
             if re.fullmatch(rb"[^:\n]+:Stellen/(?:[^/\n]+/)?bs[0-9]+\.md", entry)]
    daten = subprocess.check_output(["git", "cat-file", "--batch"], cwd=root,
                                    input=b"".join(path + b"\n" for path in pfade))
    domains = set()
    pos = 0
    for pfad in pfade:
        ende = daten.index(b"\n", pos)
        _, typ, size = daten[pos:ende].split()
        pos = ende + 1
        raw = daten[pos:pos+int(size)]
        pos += int(size) + 1
        if typ != b"blob" or not raw.startswith(b"---"):
            continue
        try:
            meta, _ = lesen_md(raw.decode("utf-8"))
        except (ValueError, yaml.YAMLError) as exc:
            raise Formatfehler(f"{pfad.decode()}: Stellenprofil nicht lesbar.") from exc
        profil = meta.get("fragdenstaat")
        if not isinstance(profil, dict) or type(profil.get("id")) is not int or profil["id"] <= 0:
            continue
        url = profil.get("url")
        if ist_beleg_url(url):
            host = domainname(urlsplit(url).hostname)
            if host:
                domains.add(host)
    return domains


def quellen_erweitern(schema, root, base):
    if "quellendomains" in schema:
        schema["quellendomains"] = set(schema["quellendomains"]) | fragdenstaat_domains(root, base)


def stellen_index(root):
    index = defaultdict(list)
    for path in git_paths(root, "ls-files", "-z", "--", "Stellen"):
        if (len(path.parts) == 3 and path.suffix == ".md"
                and STELLEN_ID.fullmatch(path.stem)):
            index[path.stem].append(path)
    return index


def gruppenherausgabe_pruefen(root, meta):
    gruppe = meta.get("gruppen_id")
    if not isinstance(gruppe, str) or not GRUPPEN_ID.fullmatch(gruppe):
        raise Formatfehler("gruppen_id braucht eine vorhandene Gruppen-ID (g…).")
    pfad = PurePosixPath(f"Gruppen/{gruppe}.md")
    if not (root / pfad).is_file() or lesen_md(lesen(root, pfad))[0].get("gruppen_id") != gruppe:
        raise Formatfehler(f"Herausgebende Gruppe {gruppe} wurde nicht gefunden.")


def json_lesen(raw):
    obj = json.loads(raw, object_pairs_hook=json_mapping)
    if not isinstance(obj, dict) or not isinstance(obj.get("metadaten"), dict):
        raise Formatfehler("dokument.json braucht ein metadaten-Objekt.")
    if "bilder" in obj and not isinstance(obj["bilder"], list):
        raise Formatfehler("dokument.json: bilder muss eine Liste sein.")
    return obj


def git_blob(root, ref, path):
    return subprocess.check_output(
        ["git", "-C", str(root), "show", f"{ref}:{path}"],
        stderr=subprocess.DEVNULL,
    ).decode("utf-8")


def body_markdown(marker):
    return marker[2].replace("\r\n", "\n").lstrip("\n")


def bildpfade(folder, members):
    return {p.relative_to(folder).as_posix() for p in members
            if len(p.parts) >= 4 and p.parts[2] == "bilder"
            and p.suffix.lower() in BILDER}


def json_erzeugen(meta, body, folder, members, previous=None, prior_members=()):
    # Legacy-Informationen außerhalb der aus Markdown abgeleiteten Felder erhalten.
    previous = previous or {}
    tracked, removed = bildpfade(folder, members), bildpfade(folder, prior_members) - bildpfade(folder, members)
    old_images = [x for x in previous.get("bilder", []) if not isinstance(x, str) or x not in removed]
    return {"schema_version": 1, **previous, "metadaten": meta, "text_markdown": body,
            "bilder": old_images + [x for x in sorted(tracked) if x not in old_images]}


def json_datei(result, path, current, expected):
    if current != expected:
        result[path] = json.dumps(expected, ensure_ascii=False, indent=2, allow_nan=False) + "\n"


def neue_dateien(root, folder, members, mapping, generated_ok, stellen, generated_from, *, kanonisch=False, stellenaktiv=False):
    md, js = (folder / f"dokument.{ext}" for ext in ("md", "json"))
    if md not in members:
        raise Formatfehler("dokument.md fehlt; sie ist die Quelle für dokument.json.")
    source = lesen(root, md)
    meta, marker = lesen_md(source)
    art = feldformat(meta, folder, mapping, stellenaktiv=stellenaktiv)
    regeltyp_nachweis_pruefen(meta, kanonisch=kanonisch)
    if "gruppen_id" in meta:
        gruppenherausgabe_pruefen(root, meta)
    has_art = "art" in meta
    prior_json = None
    if generated_from:
        try:
            prior_json = json_lesen(git_blob(root, generated_from, js))
        except subprocess.CalledProcessError:
            pass  # Diese Regel kam erst nach dem letzten Bot-Commit hinzu.
    if has_art and (meta["art"] != art or not (generated_ok or (prior_json and prior_json["metadaten"].get("art") == art))):
        raise Formatfehler("art nicht eintragen; GitHub Actions leitet es aus regeltyp ab.")
    body = body_markdown(marker)
    existing = json_lesen(lesen(root, js)) if js in members else None
    prior_members = git_paths(root, "ls-tree", "-r", "--name-only", "-z", generated_from,
                              "--", folder.as_posix()) if prior_json is not None else ()
    expected = json_erzeugen({**meta, "art": art}, body, folder, members,
                             prior_json or existing, prior_members)
    if existing is not None and not generated_ok:
        if prior_json is None:
            if "art" in existing["metadaten"]:
                raise Formatfehler("art auch in dokument.json nicht eintragen.")
            if existing["metadaten"] != meta or existing.get("text_markdown") != body:
                raise Formatfehler("Nur dokument.md bearbeiten. Die von Hand angelegte JSON stimmt nicht überein.")
        elif existing not in (prior_json, expected):
            raise Formatfehler("Nur dokument.md bearbeiten. Die JSON wurde zusätzlich manuell verändert.")
    result = {}
    if not has_art:
        line = "\r\n" if source.startswith("---\r\n") else "\n"
        pos = marker.end(1)
        candidate = source[:pos] + line + f"art: {art}" + source[pos:]
        try:
            checked, repaired_marker = lesen_md(candidate)
        except (Formatfehler, yaml.YAMLError):
            header = yaml.safe_dump({**meta, "art": art}, sort_keys=False, allow_unicode=True,
                                    width=1000000).rstrip("\n").replace("\n", line)
            candidate = "---" + line + header + source[marker.end(1):]
            checked, repaired_marker = lesen_md(candidate)
        if checked != {**meta, "art": art} or repaired_marker[2] != marker[2]:
            raise Formatfehler("art konnte nicht verlustfrei ergänzt werden.")
        result[md] = candidate
    json_datei(result, js, existing, expected)
    return result


def reparatur_alter_import(raw, previous, meta, marker, folder):
    """Erlaubt nur die reine YAML-Formatreparatur eines alten Bot-Imports."""
    old = FRONTMATTER.fullmatch(raw)
    if old is None:
        raise Formatfehler("Alter Markdown-Kopf ist beschädigt.")
    shape = re.fullmatch(r"(\{[^\r\n]+\})\r?\nart: (weisung|vereinbarung)", old[1])
    if not shape or shape[2] != KATEGORIEN.get(folder.parts[0]):
        raise Formatfehler("Alter Markdown-Kopf hat nicht das bekannte Importformat.")
    recovered, _ = lesen_md("---\n" + shape[1] + "\n---\n")
    if "art" in recovered:
        raise Formatfehler("Doppeltes art im alten Import.")
    recovered["art"] = shape[2]
    if (recovered != previous["metadaten"] or recovered != meta
            or previous.get("text_markdown") != body_markdown(old)
            or old[2] != marker[2]):
        raise Formatfehler("Formatreparatur und inhaltliche Änderungen getrennt prüfen.")
    return recovered, old


def vorhandene_dateien(root, base, folder, members, prior_members, *, kanonisch=False):
    md, js = (folder / f"dokument.{ext}" for ext in ("md", "json"))
    if md not in members:
        raise Formatfehler("dokument.md fehlt; die JSON kann nicht ohne sie geführt werden.")
    meta, marker = lesen_md(lesen(root, md))
    if meta.get("dokument_id") != folder.name:
        raise Formatfehler("dokument.md: dokument_id darf nicht geändert werden.")
    previous = json_lesen(git_blob(root, base, js)) if js in prior_members else None
    old_meta, mark = {}, None
    if md in prior_members:
        old_source = git_blob(root, base, md)
        try:
            old_meta, mark = lesen_md(old_source)
        except (Formatfehler, yaml.YAMLError):
            if previous is None:
                raise
            old_meta, mark = reparatur_alter_import(old_source, previous, meta, marker, folder)
    regeltyp_nachweis_pruefen(meta, old_meta, kanonisch=kanonisch)
    if previous is not None:
        if md not in prior_members:
            raise Formatfehler("Der Altbestand hat nur JSON. Altdaten vor der Umstellung in Markdown prüfen.")
        differences = [k for k in old_meta.keys() | previous["metadaten"].keys()
                       if k not in old_meta or k not in previous["metadaten"]
                       or old_meta[k] != previous["metadaten"][k]]
        unresolved = sorted(k for k in differences if k not in meta
                            or k not in previous["metadaten"] or meta[k] != previous["metadaten"][k])
        if unresolved or (previous.get("text_markdown") != body_markdown(mark)
                          and previous.get("text_markdown") != body_markdown(marker)):
            raise Formatfehler("Altbestand weicht ab; vor der Synchronisierung abgleichen: "
                               + ", ".join(unresolved or ["text_markdown"]))
    expected = json_erzeugen(meta, body_markdown(marker), folder, members, previous, prior_members)
    existing = json_lesen(lesen(root, js)) if js in members else None
    if existing is not None and existing not in (previous, expected):
        raise Formatfehler("Nur dokument.md bearbeiten. Die JSON wurde zusätzlich manuell verändert.")
    result = {}
    json_datei(result, js, existing, expected)
    return result


def ist_stellendatei(path):
    return (len(path.parts) in (2, 3) and path.parts[0] == "Stellen"
            and path.suffix == ".md" and STELLEN_ID.fullmatch(path.stem))


NAMENSLISTEN_KEYS = {
    "dienstvereinbarung": "dienstvereinbarungen",
    "rahmendienstvereinbarung": "rahmendienstvereinbarungen",
    "einzelrahmendienstvereinbarung": "einzelrahmendienstvereinbarungen",
    "betriebsvereinbarung": "betriebsvereinbarungen",
    "gesamtbetriebsvereinbarung": "gesamtbetriebsvereinbarungen",
    "konzernbetriebsvereinbarung": "konzernbetriebsvereinbarungen",
    "integrationsvereinbarung": "integrationsvereinbarungen",
    "inklusionsvereinbarung": "inklusionsvereinbarungen",
    "dienstanweisung": "dienstanweisungen", "dienstvorschrift": "dienstvorschriften",
    "organisationsverfuegung": "organisationsverfuegungen",
    "richtlinie": "richtlinien", "leitlinie": "leitlinien", "erlass": "erlasse",
    "verwaltungsvorschrift": "verwaltungsvorschriften", "tarifvertrag": "tarifvertraege",
}
NAMENSLISTEN_TYPEN = {wert: typ for typ, wert in NAMENSLISTEN_KEYS.items()}
UNBEKANNTE_LISTE = {"alle_titel_bekannt": None, "bekannt_seit": None,
                    "quelle": None, "bemerkung": None}


def schluessel(wert):
    if not isinstance(wert, str):
        raise Formatfehler("Regeltyp und Namenslistenschlüssel müssen Text sein.")
    wert = wert.strip().lower().replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    key = re.sub(r"[^a-z0-9]+", "_", wert).strip("_")
    if not key:
        raise Formatfehler("Ein Regeltyp darf nicht leer sein.")
    return key


STANDARD_BUENDEL = {
    "dienstvereinbarungen": ("dienstvereinbarung", "rahmendienstvereinbarung", "einzelrahmendienstvereinbarung"),
    "betriebsvereinbarungen": ("betriebsvereinbarung", "gesamtbetriebsvereinbarung", "konzernbetriebsvereinbarung"),
    "dienstanweisungen": ("dienstanweisung", "organisationsverfuegung"),
}
STANDARD_FUER_TYP = {typ: key for key, typen in STANDARD_BUENDEL.items() for typ in typen}


def regeltyp_id(wert):
    k = schluessel(wert)
    if k in {"hamburger_regelungen_paragraf_93", "93_hamburger_regelung"}:
        return "hamburger_regelung_paragraf_93"
    return NAMENSLISTEN_TYPEN.get(k, k)


def typen_index(meta):
    typen = meta.get("hat_regeltypen", [])
    if not isinstance(typen, list):
        raise Formatfehler("hat_regeltypen muss eine Liste von Regeltypen sein.")
    result = {}
    for entry in typen:
        if not isinstance(entry, dict):
            raise Formatfehler("Jeder Eintrag unter hat_regeltypen braucht ein Feld regeltyp.")
        k = regeltyp_id(entry.get("regeltyp"))
        if k in result:
            raise Formatfehler(f"Doppelter Regeltyp: {k}")
        result[k] = entry
    return result


def namenslisten_normalisieren(meta):
    """Überführe Altlisten je Regeltyp; Nachweise gelten nie für weitere Bündelmitglieder."""
    listen = meta.get("namenslisten")
    if listen is None:
        return {}
    if not isinstance(listen, dict):
        raise Formatfehler("namenslisten muss ein Objekt mit einem Eintrag je Namensliste sein.")
    result, alt = {}, []
    normalized_keys = set()
    for raw, entry in listen.items():
        key = schluessel(raw)
        if key in normalized_keys:
            raise Formatfehler(f"Mehrdeutige Namenslistenschlüssel: {raw}.")
        normalized_keys.add(key)
        if entry is not None and not isinstance(entry, dict):
            raise Formatfehler(f"namenslisten.{raw} muss ein Objekt sein.")
        if entry is None or ("regeltypen" not in entry and "nachweise" not in entry):
            alt.append((raw, regeltyp_id(raw), entry))
            continue
        members = entry.get("regeltypen")
        if not isinstance(members, list) or not members:
            raise Formatfehler(f"namenslisten.{raw}.regeltypen braucht mindestens einen Regeltyp.")
        ids = [regeltyp_id(v) for v in members]
        if len(set(ids)) != len(ids):
            raise Formatfehler(f"namenslisten.{raw}.regeltypen enthält Duplikate.")
        proofs = entry.get("nachweise", {})
        if not isinstance(proofs, dict):
            raise Formatfehler(f"namenslisten.{raw}.nachweise muss ein Objekt sein.")
        by_type = {}
        for typ, proof in proofs.items():
            ident = regeltyp_id(typ)
            if ident not in ids or ident in by_type or not isinstance(proof, dict):
                raise Formatfehler(f"namenslisten.{raw}.nachweise.{typ} ist nicht eindeutig einem Regeltyp zugeordnet.")
            by_type[ident] = proof
        result[raw] = {**entry, "regeltypen": ids, "nachweise": by_type}
    for raw, typ, source in alt:
        if raw in result:
            raise Formatfehler(f"Doppelte Namensliste: {raw}.")
        key = STANDARD_FUER_TYP.get(typ, raw)
        existing = [k for k, row in result.items() if typ in row["regeltypen"]]
        key = existing[0] if existing else key
        row = result.setdefault(key, {"regeltypen": list(STANDARD_BUENDEL.get(key, (typ,))), "nachweise": {}})
        if typ not in row["regeltypen"]:
            row["regeltypen"].append(typ)
        if source and any(v is not None for v in source.values()):
            if typ in row["nachweise"] and row["nachweise"][typ] != source:
                raise Formatfehler(f"Widersprüchliche Nachweise für {typ}.")
            row["nachweise"][typ] = source
    listen_nach_typ(result)
    return result


def listen_nach_typ(listen):
    index = {}
    for key, row in listen.items():
        for typ in row["regeltypen"]:
            if typ in index:
                raise Formatfehler(f"Zu {typ} gibt es zwei mögliche Namenslisten: {index[typ]} und {key}.")
            index[typ] = key
    return index


def stellen_belege_ausrichten(jetzt, aktualisiert):
    """Halte bestehende Standardbelege beim Bot-Umsortieren bei ihrer Aussage."""
    before = aussagen(jetzt, "Stelle")
    after = aussagen({**jetzt, **aktualisiert}, "Stelle")
    prior = list(typen_index(jetzt))
    final = list(typen_index(aktualisiert))
    index = {typ: i for i, typ in enumerate(final, 1)}
    result = []
    for row in jetzt.get("feldbelege", []):
        fields = []
        for field in row["felder"]:
            m = re.fullmatch(r"hat_regeltypen\[([1-9][0-9]*)\](\..+)", field)
            if m:
                typ = prior[int(m[1]) - 1]
                target = f"hat_regeltypen[{index[typ]}]{m[2]}" if typ in index else None
            elif field.startswith("namenslisten") and ".regeltypen[" in field:
                prefix = field.rsplit("[", 1)[0] + "["
                typ = regeltyp_id(before[field])
                target = next((k for k, v in after.items()
                               if k.startswith(prefix) and regeltyp_id(v) == typ), None)
            else:
                target = field if field in after else None
            if target is not None and target not in fields:
                fields.append(target)
        if fields:
            result.append({**row, "felder": fields})
    return result


def stelle_synchronisieren(vorher, jetzt, *, kanonisch=False):
    alt_typen, typen = typen_index(vorher), typen_index(jetzt)
    alte_listen = namenslisten_normalisieren(vorher)
    listen = namenslisten_normalisieren(jetzt)
    alt_index, index = listen_nach_typ(alte_listen), listen_nach_typ(listen)
    for typ, alt_typ in alt_typen.items():
        alt_key, key = alt_index.get(typ), index.get(typ)
        if typ not in typen and key is not None:
            row = listen[key]
            if alt_key is None or row["nachweise"].get(typ) != alte_listen[alt_key]["nachweise"].get(typ):
                raise Formatfehler(f"{key} wurde bearbeitet und zugleich der Regeltyp entfernt.")
            row["regeltypen"].remove(typ)
            row["nachweise"].pop(typ, None)
            if not row["regeltypen"]:
                del listen[key]
        elif typ in typen and alt_key is not None and key is None:
            if typen[typ] != alt_typ:
                raise Formatfehler(f"{typ} wurde bearbeitet und zugleich aus der Namensliste entfernt.")
            typen.pop(typ)
    if not typen:
        raise Formatfehler("hat_regeltypen braucht mindestens einen Eintrag. Der letzte Regeltyp kann nicht allein entfernt werden.")

    index = listen_nach_typ(listen)
    for typ in typen:
        if typ in index:
            continue
        key = STANDARD_FUER_TYP.get(typ, NAMENSLISTEN_KEYS.get(typ, typ))
        if key not in listen:
            members = [x for x in STANDARD_BUENDEL.get(key, (typ,)) if x not in index]
            listen[key] = {"regeltypen": members, "nachweise": {}}
        elif typ not in listen[key]["regeltypen"]:
            listen[key]["regeltypen"].append(typ)
        index = listen_nach_typ(listen)
    original_positions = {typ: i for i, typ in enumerate(typen_index(jetzt), 1)}
    for typ, eintrag in typen.items():
        alt = alt_typen.get(typ, {})
        sicherheit = eintrag.get("regeltyp_sicherheit")
        quelle = eintrag.get("quelle")
        if typ in alt_typen and sicherheit == alt.get("regeltyp_sicherheit") and quelle == alt.get("quelle"):
            continue
        if sicherheit is not None and sicherheit not in ("sicher", "unsicher"):
            raise Formatfehler(f"hat_regeltypen.{typ}: regeltyp_sicherheit muss sicher oder unsicher sein.")
        if sicherheit == "sicher":
            if kanonisch:
                pfad = f"hat_regeltypen[{original_positions[typ]}]"
                if not kanonischer_beleg(jetzt, pfad + ".regeltyp", pfad + ".regeltyp_sicherheit"):
                    raise Formatfehler(f"hat_regeltypen.{typ}: sicher braucht einen Standardbeleg in feldbelege.")
            elif not ist_beleg_url(quelle):
                raise Formatfehler(f"hat_regeltypen.{typ}: sicher braucht einen Link in quelle. "
                                   "Ohne Beleg: unsicher.")
    updates = {"hat_regeltypen": list(typen.values()), "namenslisten": listen}
    if kanonisch and "feldbelege" in jetzt:
        updates["feldbelege"] = stellen_belege_ausrichten(jetzt, updates)
    return updates


def yaml_abschnitte_setzen(raw, before, mark, updates):
    changes = {k: v for k, v in updates.items() if before.get(k) != v}
    if not changes:
        return raw
    header = mark[1]
    mapping = yaml.compose(header, Loader=yaml.SafeLoader)
    nodes = {key.value: (key, value) for key, value in mapping.value}
    newline = "\r\n" if raw.startswith("---\r\n") else "\n"
    edits = []
    for key, value in changes.items():
        rendered = yaml.safe_dump({key: value}, allow_unicode=True, sort_keys=False, width=1000000).rstrip("\n").replace("\n", newline)
        if key in nodes:
            start, end = nodes[key]
            left, right = start.start_mark.index, end.end_mark.index
            # Blockwerte können genau am nächsten Top-Level-Feld enden.
            if right < len(header) and header[:right].endswith("\n"):
                rendered += newline
            edits.append((left, right, rendered))
        else:
            edits.append((len(header), len(header), newline + rendered))
    for left, right, rendered in sorted(edits, key=lambda x: (x[0], x[1]), reverse=True):
        header = header[:left] + rendered + header[right:]
    text = "---" + newline + header + raw[mark.end(1):]
    actual, new_mark = lesen_md(text)
    if actual != {**before, **changes} or new_mark[2] != mark[2]:
        raise Formatfehler("Namenslisten konnten nicht sicher ergänzt werden; keine Datei wurde geschrieben.")
    return text


def fragdenstaat_nummer(value):
    if type(value) not in (str, int) or not re.fullmatch(r"[1-9][0-9]{0,11}", str(value)):
        return None
    return int(value)


def zuordnungen(meta, strict=False):
    """Lesbare Bestandslinks vergleichen, ohne ungeänderte Altlasten umzuschreiben."""
    rows = meta.get("gilt_fuer")
    if rows is None:
        return {}
    if not isinstance(rows, list):
        if strict:
            raise Formatfehler("gilt_fuer muss eine Liste von Zuordnungen sein.")
        return {}
    indexed = defaultdict(list)
    for row in rows:
        key = row.get("stellen_id") if isinstance(row, dict) else None
        if not isinstance(key, str) or not STELLEN_ID.fullmatch(key) or "fragdenstaat_id" in row:
            if strict:
                raise Formatfehler("gilt_fuer braucht je Zuordnung eine gültige stellen_id (bs-Nummer), keine fragdenstaat_id.")
            continue
        indexed[key].append(row)
    return indexed


def geltungsbelege(meta):
    links = zuordnungen(meta, strict=True)
    if not links:
        raise Formatfehler("gilt_fuer: Mindestens eine belegte Stelle ist Pflicht.")
    for number, rows in links.items():
        if len(rows) != 1:
            raise Formatfehler(f"gilt_fuer: Stellen-ID {number} ist mehrfach eingetragen.")
        row = rows[0]
        extra = row.get("weitere_fundstellen", [])
        if (not ist_beleg_url(row.get("fundstelle")) or not isinstance(row.get("begruendung"), str)
                or not row["begruendung"].strip() or not isinstance(extra, list)
                or not all(ist_beleg_url(x) for x in extra)):
            raise Formatfehler(f"gilt_fuer: Stellen-ID {number} braucht Begründung und gültige Fundstellen-Links.")
    return links


def regeltyp_aus_geltung(meta, alt, folder, mapping, *, kanonisch=False):
    if meta.get("regeltyp_sicherheit") != "sicher":
        return []
    typ = meta.get("regeltyp")
    prev = alt.get("regeltyp_sicherheit") == "sicher" and alt.get("regeltyp") == typ
    if prev and meta.get("gilt_fuer") == alt.get("gilt_fuer"):
        return []
    old_links = zuordnungen(alt)
    links = zuordnungen(meta, strict=meta.get("gilt_fuer") != alt.get("gilt_fuer"))
    candidates = []
    for number, rows in links.items():
        unchanged = rows == old_links.get(number)
        if prev and unchanged:
            continue
        if len(rows) != 1:
            raise Formatfehler(f"gilt_fuer: Stellen-ID {number} ist mehrfach eingetragen.")
        row = rows[0]
        source, extra = row.get("fundstelle"), row.get("weitere_fundstellen", [])
        if (not ist_beleg_url(source) or not isinstance(row.get("begruendung"), str)
                or not row["begruendung"].strip() or not isinstance(extra, list)
                or not all(ist_beleg_url(x) for x in extra)):
            if unchanged:
                continue  # Historische Zuordnung beim Ändern der Einstufung nicht als belegt behandeln.
            raise Formatfehler(f"gilt_fuer: Stellen-ID {number} braucht Begründung und gültige Fundstellen-Links.")
        if not isinstance(typ, str) or mapping.get(typ) != KATEGORIEN[folder.parts[0]]:
            raise Formatfehler("gilt_fuer: Regeltyp fehlt oder passt nicht zur Ablage.")
        regeltyp_nachweis_pruefen(meta, kanonisch=kanonisch)  # Kein Bestandsschutz für neue Folgeänderungen.
        candidates.append((number, typ, source, folder.name))
    return candidates


def alte_stellen_ids(root):
    """Nur für die einmalige, verlustfreie Migration alter Verweise."""
    aliases = defaultdict(set)
    for path in git_paths(root, "ls-files", "-z", "--", "Stellen"):
        if not ist_stellendatei(path) or not (root / path).exists():
            continue
        marker = FRONTMATTER.fullmatch(lesen(root, path))
        if not marker:
            continue
        raw = re.search(r"""(?m)^fragdenstaat_id:[ 	]*['"]?([1-9][0-9]{0,11})['"]?[ 	]*$""", marker[1])
        if not raw:
            continue
        try:
            meta = yaml.load(marker[1], Loader=Loader)
        except (ValueError, yaml.YAMLError):
            # Eine mögliche, aber nicht verifizierte Stelle darf kein eindeutiger Treffer werden.
            aliases[int(raw[1])].add(None)
            continue
        if isinstance(meta, dict) and meta.get("stellen_id") == path.stem and fragdenstaat_nummer(meta.get("fragdenstaat_id")) == int(raw[1]):
            aliases[int(raw[1])].add(path.stem)
        else:
            aliases[int(raw[1])].add(None)
    return {num: next(iter(targets)) for num, targets in aliases.items() if len(targets) == 1 and None not in targets}


def scope_migrieren(rows, aliases):
    if not isinstance(rows, list):
        return None
    rebuilt = []
    for row in rows:
        if not isinstance(row, dict):
            return None
        r = row.copy()
        if "fragdenstaat_id" in r:
            key = aliases.get(fragdenstaat_nummer(r.pop("fragdenstaat_id")))
            if key is None or ("stellen_id" in r and r["stellen_id"] != key):
                return None
            r["stellen_id"] = key
        if not isinstance(r.get("stellen_id"), str) or not STELLEN_ID.fullmatch(r["stellen_id"]):
            return None
        rebuilt.append(r)
    if len({r["stellen_id"] for r in rebuilt}) != len(rebuilt):
        return None
    return rebuilt



def stellen_aenderungen(root, base, zu_ergaenzen=None, felder=None, *, belegpflicht=False, vorlage=None, bemerkungspflicht=False, ausgelassen=()):
    zu_ergaenzen = zu_ergaenzen or {}
    if felder is None:
        felder = feldschema(pruefschema_datei(root).read_text(encoding="utf-8"))["Stelle"]
    changed = {p for p in git_paths(root, "diff", "--diff-filter=AM", "--name-only",
                                   "--no-renames", "-z", base, "--", "Stellen")
               if ist_stellendatei(p)} | zu_ergaenzen.keys()
    changed -= set(ausgelassen)
    output, errors = {}, []
    if not changed:
        return output, errors
    known = {p.stem: p for p in git_paths(root, "ls-tree", "-r", "--name-only", "-z",
                                         base, "--", "Stellen") if ist_stellendatei(p)}
    for path in sorted(changed):
        try:
            raw = lesen(root, path)
            now, marker = lesen_md(raw)
            if now.get("stellen_id") != path.stem:
                raise Formatfehler("stellen_id muss zum Dateinamen passen.")
            old_path = known.get(path.stem)
            previous_raw = git_blob(root, base, old_path) if old_path else ""
            inferred = zu_ergaenzen.get(path, {})
            if previous_raw == raw and not inferred:
                continue  # Nur umgezogen: keine neue inhaltliche Anforderung.
            old = lesen_md(previous_raw)[0] if previous_raw else {}
            felder_pruefen(now, old, felder)
            if belegpflicht:
                # Nur von einem verifizierten Bot-Commit tatsächlich erzeugte
                # Blätter übernehmen. Spätere Änderungen daran sind Handarbeit.
                automatisch = {}
                if vorlage:
                    try:
                        erzeugt = lesen_md(git_blob(root, vorlage, path))[0]
                        manuell = lesen_md(git_blob(root, vorlage + "^1", path))[0]
                    except subprocess.CalledProcessError:
                        pass
                    else:
                        before = aussagen(manuell, "Stelle")
                        automatisch = {
                            field: value for field, value in aussagen(erzeugt, "Stelle").items()
                            if field.startswith(("hat_regeltypen[", "namenslisten."))
                            and (type(value) is not type(before.get(field)) or value != before.get(field))
                        }
                feldbelege_pruefen(now, old, "Stelle", ist_beleg_url, automatisch=automatisch,
                                    bemerkungspflicht=bemerkungspflicht)
            combined = now
            kanonisch = ("hat_regeltypen", "quelle") not in felder
            if inferred:
                current_types, old_types = typen_index(now), typen_index(old)
                current_lists = listen_nach_typ(namenslisten_normalisieren(now))
                old_lists = listen_nach_typ(namenslisten_normalisieren(old))
                for typ, entry in inferred.items():
                    if ((typ in old_types and typ not in current_types)
                            or (typ in old_lists and typ not in current_lists)):
                        raise Formatfehler(f"{typ} wird im PR entfernt und zugleich durch eine belegte Zuordnung benötigt. Bitte auflösen.")
                    if typ in current_types:
                        continue  # Explizite Einstufungen nicht überschreiben.
                    if kanonisch:
                        proof = entry.get("feldbeleg")
                        if not proof:
                            continue  # Kein Abrufdatum erfinden.
                        if combined is now:
                            combined = {**now, "feldbelege": list(now.get("feldbelege", []))}
                        pos = len(current_types) + 1
                        pfad = f"hat_regeltypen[{pos}]"
                        combined["feldbelege"].append(
                            {"felder": [pfad + ".regeltyp", pfad + ".regeltyp_sicherheit"], **proof})
                        entry = {k: entry[k] for k in ("regeltyp", "regeltyp_sicherheit")}
                    current_types[typ] = entry
                combined = {**combined, "hat_regeltypen": list(current_types.values())}
            updates = stelle_synchronisieren(old, combined, kanonisch=kanonisch)
            updated = yaml_abschnitte_setzen(raw, now, marker, updates)
            if updated != raw:
                felder_pruefen(lesen_md(updated)[0], old, felder)
            if inferred:
                # Dieselbe Stellenprüfung auch gegen das tatsächlich erzeugte YAML ausführen.
                generated, _ = lesen_md(updated)
                if stelle_synchronisieren(old, generated, kanonisch=kanonisch) != updates:
                    raise Formatfehler("Die erneut geprüfte Stelle ist nicht konsistent.")
                listed = listen_nach_typ(namenslisten_normalisieren(generated))
                if not inferred.keys() <= typen_index(generated).keys() or not inferred.keys() <= listed.keys():
                    raise Formatfehler("Aus gilt_fuer abgeleitete Regeltypen oder Namenslisten fehlen.")
            if updated != raw:
                output[path] = updated
        except (ValueError, KeyError, TypeError, OSError, yaml.YAMLError) as exc:
            errors.append(f"{path}: {exc}")
    return output, errors


def fehlende_stellen_pruefen(root, base, folders):
    """Verhindert verwaiste Regelverweise, wenn eine Stelle gelöscht wird."""
    deleted = git_paths(root, "diff", "--diff-filter=D", "--name-only", "--no-renames", "-z", base, "--", "Stellen")
    deleted = [p for p in deleted if ist_stellendatei(p)]
    if not deleted:
        return []
    still_here = stellen_index(root)
    removed = {p.stem for p in deleted if not still_here.get(p.stem)}
    if not removed:
        return []
    legacy_removed = defaultdict(set)
    for p in deleted:
        if p.stem not in removed:
            continue
        try:
            old_meta = lesen_md(git_blob(root, base, p))[0]
        except (ValueError, yaml.YAMLError):
            continue
        old_id = fragdenstaat_nummer(old_meta.get("fragdenstaat_id"))
        if old_id is not None:
            legacy_removed[old_id].add(p.stem)
    errors = []
    for folder, members in folders.items():
        path = folder / "dokument.md"
        if path not in members:
            continue
        raw = lesen(root, path)
        marker = FRONTMATTER.fullmatch(raw)
        if not marker or "gilt_fuer" not in marker[1]:
            continue
        try:
            meta = lesen_md(raw)[0]
        except (ValueError, yaml.YAMLError):
            continue
        rows = meta.get("gilt_fuer")
        if not isinstance(rows, list):
            continue
        referenced = set()
        for row in rows:
            if not isinstance(row, dict):
                continue
            bs = row.get("stellen_id")
            if isinstance(bs, str) and bs in removed:
                referenced.add(bs)
            if "stellen_id" not in row:
                referenced.update(legacy_removed.get(fragdenstaat_nummer(row.get("fragdenstaat_id")), ()))
        if referenced:
            errors.append(f"{folder.name}: kann {', '.join(sorted(referenced))} nicht löschen; die Regel verweist weiterhin unter gilt_fuer darauf.")
    return errors


def gruppen_aenderungen_pruefen(root, base, felder, *, belegpflicht=False,
                                 bemerkungspflicht=False, gruppenaktiv=False):
    """Prüft Gruppendateien und gewährt Alt-Feld-Schutz nach der Umstellung."""
    errors = []
    paths = git_paths(root, "diff", "--diff-filter=AMTUC", "--name-only",
                      "--no-renames", "-z", base, "--", "Gruppen")
    for path in sorted(set(paths)):
        if path == PurePosixPath("Gruppen/README.md"):
            continue
        try:
            if len(path.parts) != 2 or path.suffix != ".md" or not GRUPPEN_ID.fullmatch(path.stem):
                raise Formatfehler("Gruppendatei muss unter Gruppen/gN.md liegen.")
            if felder is None:
                raise Formatfehler("Gruppenfelder zuerst in DATENFELDER.md auf main freigeben.")
            meta, _ = lesen_md(lesen(root, path))
            old = {}
            if belegpflicht or gruppenaktiv:
                existing = set(git_paths(root, "ls-tree", "-r", "--name-only", "-z", base, "--", str(path)))
                old = lesen_md(git_blob(root, base, path))[0] if path in existing else {}
            felder_pruefen(meta, old if gruppenaktiv else {}, felder)
            if belegpflicht:
                feldbelege_pruefen(meta, old, "Gruppe", ist_beleg_url,
                                   bemerkungspflicht=bemerkungspflicht)
            if meta.get("gruppen_id") != path.stem:
                raise Formatfehler("gruppen_id muss zum Dateinamen passen.")
            for key in ("name", "art"):
                value = meta.get(key)
                if not isinstance(value, str) or not value.strip():
                    raise Formatfehler(f"{key} muss ausgefüllt sein.")
            if ("quellen",) in felder:
                urls = meta.get("quellen")
                if not isinstance(urls, list) or not urls or not all(ist_beleg_url(u) for u in urls):
                    raise Formatfehler("quellen braucht mindestens einen gültigen öffentlichen Link.")
            parent = meta.get("uebergeordnet_stellen_id")
            if parent is not None and (not isinstance(parent, str) or not STELLEN_ID.fullmatch(parent)):
                raise Formatfehler("uebergeordnet_stellen_id braucht eine gültige BS-ID.")
        except (ValueError, KeyError, TypeError, OSError, yaml.YAMLError) as ex:
            errors.append(f"{path}: {ex}")
    return errors


def gruppenregel_typen(doc):
    section = re.search(r"^### Werte für den Gruppenregeltyp[ \t]*$\n(.*?)(?=^#{1,3} |\Z)", doc, re.M | re.S)
    values = re.findall(r"^\| `([a-z][a-z0-9_]*)` \| .+? \|[ \t]*$", section[1], re.M) if section else []
    if not values or len(set(values)) != len(values):
        raise Formatfehler("DATENFELDER.md: Gruppenregeltypen fehlen oder sind doppelt.")
    return set(values)


def gruppen_alt_entfernen_pruefen(root, base, folders):
    """Erlaubt ausschließlich das gemeinsame Entfernen beider Gruppen-Altordner."""
    bereiche = ("Gruppen", "Gruppenregeln")
    changed = set(git_paths(root, "diff", "--name-only", "--no-renames", "-z", base, "--", *bereiche))
    if not changed:
        return []
    previous = set(git_paths(root, "ls-tree", "-r", "--name-only", "-z", base, "--", *bereiche))
    now = set(git_paths(root, "ls-files", "-z", "--", *bereiche))
    if now or changed != previous or {p.parts[0] for p in previous} != set(bereiche):
        return ["Gruppen-Altdaten dürfen nur vollständig und gemeinsam aus Gruppen/ und Gruppenregeln/ entfernt werden."]

    felder = {"gruppen_id", "gruppen_ids", "gilt_fuer", "gilt_nicht_fuer",
              "gilt_fuer_gruppen", "gilt_nicht_fuer_gruppen"}

    def gruppen_id(value):
        if isinstance(value, str):
            return bool(GRUPPEN_ID.fullmatch(value))
        if isinstance(value, list):
            return any(gruppen_id(x) for x in value)
        if isinstance(value, dict):
            return gruppen_id(value.get("gruppen_id")) or gruppen_id(value.get("gruppen_ids"))
        return False

    docs = {folder / "dokument.md" for folder, paths in folders.items() if folder / "dokument.md" in paths}
    docs.update(path for path in git_paths(root, "ls-files", "-z", "--", "Stellen") if ist_stellendatei(path))
    errors = []
    for path in sorted(docs):
        try:
            raw = lesen(root, path)
            mark = FRONTMATTER.fullmatch(raw)
            if not mark:
                raise ValueError("kein lesbarer YAML-Kopf")
            if not any(k in mark[1] for k in felder):
                continue
            meta, _ = lesen_md(raw)
            if any(gruppen_id(meta.get(k)) for k in felder):
                errors.append(f"{path}: aktiver Gruppenverweis muss vor dem Entfernen der Gruppen aufgelöst werden.")
        except (ValueError, KeyError, TypeError, OSError, yaml.YAMLError) as ex:
            errors.append(f"{path}: Gruppenverweise konnten nicht geprüft werden: {ex}")
    return errors


def gruppenregeln_pruefen(root, base, allowed, type_doc, *, gruppenaktiv=False, bemerkungspflicht=False):
    directory = "Gruppenregeln"
    changed = set(git_paths(root, "diff", "--name-only", "--no-renames", "-z", base, "--", directory))
    deleted_groups = {p.stem for p in git_paths(root, "diff", "--diff-filter=D", "--name-only",
                                                "-z", base, "--", "Gruppen")}
    if not changed and not deleted_groups:
        return []
    paths = set(git_paths(root, "ls-files", "-z", "--", directory)) - {PurePosixPath(directory + "/README.md")}
    old_paths = set(git_paths(root, "ls-tree", "-r", "--name-only", "-z", base, "--", directory))
    errors = []
    for path in sorted(paths):
        if len(path.parts) != 3 or not re.fullmatch(r"gr[1-9][0-9]*", path.parent.name) or path.name not in {"dokument.md", "dokument.json"}:
            errors.append(f"{path}: Gruppenregeln liegen als dokument.md und dokument.json in einem grN-Ordner.")
    for folder in sorted({p.parent for p in paths if len(p.parts) == 3}):
        md, js = (folder / f"dokument.{ext}" for ext in ("md", "json"))
        if not deleted_groups and not (changed & {md, js}):
            continue
        try:
            if allowed is None:
                raise Formatfehler("DATENFELDER.md braucht das Schema für Gruppenregeln.")
            if not {md, js} <= paths:
                raise Formatfehler("dokument.md und dokument.json sind zusammen erforderlich.")
            meta, mark = lesen_md(lesen(root, md))
            if gruppenaktiv and md not in old_paths:
                raise Formatfehler("Neue Regeln auch bei Gruppen-Herausgabe unter Vereinbarungen/ oder Weisungen/ mit r-ID erfassen.")
            felder_pruefen(meta, {}, allowed)
            if meta.get("dokument_id") != folder.name:
                raise Formatfehler("dokument_id muss zum grN-Ordner passen.")
            if not isinstance(meta.get("titel"), str) or not meta["titel"].strip():
                raise Formatfehler("titel fehlt.")
            if meta.get("regeltyp") not in gruppenregel_typen(type_doc):
                raise Formatfehler("regeltyp ist für Gruppenregeln nicht dokumentiert.")
            group = meta.get("gruppen_id")
            if not isinstance(group, str) or not GRUPPEN_ID.fullmatch(group):
                raise Formatfehler("gruppen_id muss eine gN-ID sein.")
            group_path = PurePosixPath(f"Gruppen/{group}.md")
            if not (root / group_path).is_file() or lesen_md(lesen(root, group_path))[0].get("gruppen_id") != group:
                raise Formatfehler(f"Herausgebende Gruppe {group} wurde nicht gefunden.")
            if meta.get("original_status") != "nur_verlinkt" or not ist_beleg_url(meta.get("original")):
                raise Formatfehler("Ein öffentliches Original und original_status: nur_verlinkt sind erforderlich.")
            old = lesen_md(git_blob(root, base, md))[0] if md in old_paths else {}
            feldbelege_pruefen(meta, old, "Gruppenregel", ist_beleg_url, bemerkungspflicht=bemerkungspflicht)
            expected = {"schema_version": 1, "metadaten": meta, "text_markdown": body_markdown(mark), "bilder": []}
            if json_lesen(lesen(root, js)) != expected:
                raise Formatfehler("dokument.json stimmt nicht mit dokument.md überein.")
        except (ValueError, KeyError, TypeError, OSError, yaml.YAMLError) as ex:
            errors.append(f"{folder}: {ex}")
    return errors


def gruppengeltung_vorhanden(meta):
    rows = meta.get("gilt_fuer")
    return "gilt_nicht_fuer" in meta or isinstance(rows, list) and any(isinstance(r, str) for r in rows)


def neue_regelwerte_pruefen(meta, alt):
    if ("titelquelle" in meta and (meta.get("titelquelle") != alt.get("titelquelle")
            or "titelquelle" not in alt) and not isinstance(meta["titelquelle"], dict)):
        raise Formatfehler("titelquelle ist nur noch ein Objekt für Namenslistenkontext; Titel-URL unter feldbelege.")
    if (meta.get("heutige_geltung") != alt.get("heutige_geltung")
            and isinstance(meta.get("heutige_geltung"), str)
            and meta["heutige_geltung"].strip().casefold() in {"ungeprüft", "ungeprueft", "nicht geprüft"}):
        raise Formatfehler("heutige_geltung ohne Beleg weglassen; nicht „ungeprüft“ eintragen.")


def regeltyp_aus_gruppengeltung(meta, folder, mapping, targets, gruppennetz, *, kanonisch_stelle=False):
    """Erfasst einen belegten Typ an einer Stelle, niemals Gesamtgeltung."""
    if meta.get("regeltyp_sicherheit") != "sicher":
        return []
    typ = meta.get("regeltyp")
    if not isinstance(typ, str) or mapping.get(typ) != KATEGORIEN[folder.parts[0]]:
        raise Formatfehler("gilt_fuer: Regeltyp fehlt oder passt nicht zur Ablage.")
    regeltyp_nachweis_pruefen(meta, kanonisch=True)
    result = []
    for i, gid in enumerate(meta["gilt_fuer"], 1):
        proof = kanonischer_beleg(meta, f"gilt_fuer[{i}]")
        if proof:
            source = proof if kanonisch_stelle else proof["fundstelle"]
            result.extend((sid, typ, source, folder.name) for sid in targets[gid]
                          if gruppennetz.belegter_stellenpfad(gid, sid, ist_beleg_url))
    return result


def gruppenbezuege_pruefen(root, base, folders, gruppen, graph, changed, deleted_stellen, stellen):
    """Änderungen an einer Elternkante können unveränderte Regeln betreffen."""
    affected = {p.stem for p in changed if len(p.parts) == 2 and GRUPPEN_ID.fullmatch(p.stem)}
    removed_stellen = {p.stem for p in deleted_stellen if not stellen.get(p.stem)}
    for gid, meta in gruppen.items():
        direct = meta.get("stellen_ids")
        if (isinstance(meta.get("uebergeordnet_stellen_id"), str)
                and meta["uebergeordnet_stellen_id"] in removed_stellen):
            affected.add(gid)
        if isinstance(direct, list) and any(isinstance(x, str) and x in removed_stellen for x in direct):
            affected.add(gid)
    descendants = defaultdict(set)
    for gid, meta in gruppen.items():
        parent = meta.get("teilgruppe_von")
        if isinstance(parent, str):
            descendants[parent].add(gid)
    queue = list(affected)
    # Regeln einer vorigen oder neuen Obergruppe können ohne eigenen Diff
    # ebenfalls betroffen sein (etwa eine Ausnahme nach einer Umhängung).
    old_parents = set()
    for path in changed:
        if path.stem not in affected:
            continue
        try:
            old_meta = lesen_md(git_blob(root, base, path))[0]
        except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError, yaml.YAMLError):
            continue
        parent = old_meta.get("teilgruppe_von")
        if isinstance(parent, str):
            old_parents.add(parent)
    while queue:
        for child in descendants[queue.pop()] - affected:
            affected.add(child)
            queue.append(child)
    ancestor_seeds = set(old_parents)
    ancestor_seeds.update(gruppen[gid].get("teilgruppe_von") for gid in affected & gruppen.keys()
                          if isinstance(gruppen[gid].get("teilgruppe_von"), str))
    ancestor_queue = list(ancestor_seeds)
    while ancestor_queue:
        parent = gruppen.get(ancestor_queue.pop(), {}).get("teilgruppe_von")
        if isinstance(parent, str) and parent not in ancestor_seeds:
            ancestor_seeds.add(parent)
            ancestor_queue.append(parent)
    affected.update(ancestor_seeds)
    errors = []
    for gid in sorted(affected & gruppen.keys()):
        try:
            graph.stellen(gid)
        except (ValueError, KeyError, TypeError) as ex:
            errors.append(f"Gruppen/{gid}.md: {ex}")
    if not affected:
        return errors
    for folder, members in folders.items():
        path = folder / "dokument.md"
        if path not in members:
            continue
        try:
            raw = lesen(root, path)
            marker = FRONTMATTER.fullmatch(raw)
            if not marker or not any(re.search(rf"(?<![\\w]){gid}(?![\\w])", marker[1]) for gid in affected):
                continue
            meta = lesen_md(raw)[0]
            publisher = meta.get("gruppen_id")
            if isinstance(publisher, str) and publisher in affected:
                graph.daten(publisher)
            if not gruppengeltung_vorhanden(meta):
                continue
            refs = {item for k in ("gilt_fuer", "gilt_nicht_fuer") if isinstance(meta.get(k), list)
                    for item in meta[k] if isinstance(item, str)}
            if refs & affected:
                graph.geltung(meta)
        except (ValueError, KeyError, TypeError, OSError, yaml.YAMLError) as ex:
            errors.append(f"{path}: {ex}")
    return errors


def pruefen(root, base, generated_ok=False, mapping=None, generated_from=None, trusted_generated_head=None):
    # Auch beim lokalen Lauf gilt die Basis, nie eine im PR geänderte Erlaubnisliste.
    v2_path = PurePosixPath(SCHEMA_V2)
    v2 = (schema_laden(git_blob(root, base, v2_path))
          if git_paths(root, "ls-tree", "--name-only", "-z", base, "--", SCHEMA_V2) else None)
    nur_v2 = bool(v2 and "regeltypen" in v2)
    schema_path, doc = None, ""
    if nur_v2:
        schema = {art: set() for art in ("Betriebsregel", "Stelle", "JSON-Hülle")}
        legacy_mapping = v2["regeltypen"]
    else:
        schema_path = PurePosixPath(LESEFASSUNG)
        if git_paths(root, "ls-tree", "--name-only", "-z", base, "--", PRUEFSCHEMA):
            schema_path = PurePosixPath(PRUEFSCHEMA)
        doc = git_blob(root, base, schema_path)
        schema = feldschema(doc)
        legacy_mapping = typen_aus_tabelle(doc) if mapping is None else mapping
    belegpflicht = belegpflicht_aktiv(schema)
    stellenaktiv = stellenmodell(schema)
    gruppenaktiv = not stellenaktiv and gruppenmodell(schema)
    bemerkungspflicht = bemerkung_aktiv(schema)
    if mapping is None:
        mapping = legacy_mapping
    if v2:
        if git_paths(root, "diff", "--diff-filter=D", "--name-only", "-z", base, "--", SCHEMA_V2):
            raise Formatfehler(f"{SCHEMA_V2}: aktives Prüfschema darf nicht gelöscht werden.")
        schema_geaendert = git_paths(root, "diff", "--name-only", "-z", base, "--", SCHEMA_V2)
        if schema_geaendert or git_paths(root, "diff", "--name-only", "-z", base, "--", LESEFASSUNG):
            raw_schema = lesen(root, v2_path) if schema_geaendert else None
            vorgeschlagen = json.loads(raw_schema) if raw_schema is not None else v2
            lesefassung = lesen(root, PurePosixPath(LESEFASSUNG))
            if nur_v2 and "regeltypen" not in vorgeschlagen:
                raise Formatfehler(f"{SCHEMA_V2}: V2-Regeltyp-Zuordnung darf nicht entfernt werden.")
            if "regeltypen" in vorgeschlagen:
                if typen_aus_tabelle(lesefassung) != vorgeschlagen["regeltypen"]:
                    raise Formatfehler(f"{LESEFASSUNG}: Regeltypen stimmen nicht mit {SCHEMA_V2} überein.")
            zur_doku = schema_laden(raw_schema) if raw_schema is not None else v2
            stellentypen_doku_pruefen(lesefassung, zur_doku)
            if "regeltypen" in zur_doku:
                if not nur_v2 and zur_doku["regeltypen"] != {**legacy_mapping, **v2.get("typen_ergaenzung", {})}:
                    raise Formatfehler(f"{SCHEMA_V2}: Bei der Umstellung bleiben die zulässigen Regeltypen gleich.")
        # Live-V2 verwendet ausschließlich den vollständigen Katalog vom Basiscommit.
        mapping = v2["regeltypen"] if nur_v2 else {**mapping, **v2.get("typen_ergaenzung", {})}
    folders = regel_ordner(git_paths(root, "ls-files", "-z", "--", *KATEGORIEN))
    prior = regel_ordner(git_paths(root, "ls-tree", "-r", "--name-only", "-z", base, "--", *KATEGORIEN))
    changed = set(git_paths(root, "diff", "--name-only", "--no-renames", "-z", base, "--", *KATEGORIEN))
    owners = defaultdict(set)
    # IDs bestehender Ordner bleiben reserviert, auch wenn ein PR den Altordner löscht.
    for folder in folders.keys() | prior.keys():
        owners[regel_id_schluessel(folder.name)].add(folder)
    gruppenpfade, stellenloeschungen = set(), []
    if gruppenaktiv:
        gruppenpfade = set(git_paths(root, "diff", "--name-only", "--no-renames", "-z", base, "--", "Gruppen"))
        stellenloeschungen = [p for p in git_paths(root, "diff", "--diff-filter=D", "--name-only",
                               "--no-renames", "-z", base, "--", "Stellen") if ist_stellendatei(p)]
    stellenpfade = [p for p in git_paths(root, "diff", "--name-only", "--no-renames",
                   "-z", base, "--", "Stellen") if ist_stellendatei(p)] if stellenaktiv or v2 else []
    if v2 and (changed or stellenpfade):
        quellen_erweitern(v2, root, base)
    regel_markdown = {p for members in regel_ordner(changed).values() for p in members if p.suffix == ".md"}
    fds_direktlinks_pruefen(root, base)
    if nur_v2 and git_paths(root, "diff", "--diff-filter=AMTUC", "--name-only",
                             "--no-renames", "-z", base, "--", "Gruppen", "Gruppenregeln", "regeln.alt"):
        raise Formatfehler("Alte Gruppen- und Archivdaten gehören nicht in den aktiven V2-Bestand.")
    tracking_links_pruefen(root, base, regel_markdown | set(stellenpfade))
    stellen = stellen_index(root) if changed or gruppenpfade or stellenloeschungen or stellenpfade else {}
    gruppe_meta = {}
    if gruppenaktiv and (changed or gruppenpfade or stellenloeschungen):
        for path in git_paths(root, "ls-files", "-z", "--", "Gruppen"):
            if len(path.parts) == 2 and path.suffix == ".md" and GRUPPEN_ID.fullmatch(path.stem):
                try:
                    gruppe_meta[path.stem] = lesen_md(lesen(root, path))[0]
                except (ValueError, KeyError, TypeError, OSError, yaml.YAMLError):
                    pass  # Fehlende/ungültige Referenzen werden bei Verwendung gemeldet.

    def read_stelle(sid):
        paths = stellen.get(sid, [])
        if len(paths) != 1:
            return {}
        try:
            meta = lesen_md(lesen(root, paths[0]))[0]
            return meta if meta.get("stellen_id") == sid else {}
        except (ValueError, KeyError, TypeError, OSError, yaml.YAMLError):
            return {}

    def valid_stelle(sid):
        return bool(read_stelle(sid))

    gruppennetz = Gruppennetz(gruppe_meta.get, valid_stelle)
    aliases = None
    result, errors, candidates = {}, [], []
    references = defaultdict(set)
    places_v2 = set()
    v2_defaults_changed = set()
    erneut_geltend = set()
    live_ids = defaultdict(int)
    regelpfade = {}
    for folder, members in folders.items():
        if folder / "dokument.md" in members:
            live_ids[folder.name] += 1
            regelpfade[folder.name] = folder / "dokument.md"

    def v2_stelle_ok(sid):
        return valid_stelle(sid)

    def v2_regel_ok(rid):
        return live_ids[rid] == 1

    def v2_regel_lesen(rid):
        if not v2_regel_ok(rid):
            return {}
        meta = lesen_md(lesen(root, regelpfade[rid]))[0]
        return meta if meta.get("dokument_id") == rid else {}

    def altmeta(path):
        try:
            return lesen_md(git_blob(root, base, path))[0]
        except (subprocess.CalledProcessError, Formatfehler, yaml.YAMLError):
            return {}

    if v2:
        for path in stellenpfade:
            if not (root / path).is_file():
                continue
            try:
                meta = lesen_md(lesen(root, path))[0]
                old = altmeta(path)
                if nur_v2 or format_v2(meta, "stelle"):
                    if meta.get("stellen_id") != path.stem:
                        raise Formatfehler("stellen_id muss zum Dateinamen passen.")
                    pruefen_v2(meta, old, "stelle", v2, mapping, url_ok=ist_beleg_url,
                               stelle_ok=v2_stelle_ok, regel_ok=v2_regel_ok, bei_bearbeitung=True)
                    places_v2.add(path)
                    if geltungsvorgaben_geaendert(meta, old):
                        v2_defaults_changed.add(path.stem)
                elif nur_v2 or not old or format_v2(old, "stelle"):
                    raise Formatfehler("Neue oder bereits umgestellte Stellen brauchen das neue Datenformat.")
            except (ValueError, KeyError, TypeError, OSError, yaml.YAMLError) as ex:
                errors.append(f"{path}: {ex}")

    for folder, members in sorted(folders.items()):
        is_new = folder not in prior
        if not is_new and not (changed & (members | prior[folder])):
            continue
        try:
            if len(owners[regel_id_schluessel(folder.name)]) > 1:
                matches = ", ".join(str(p) for p in sorted(owners[regel_id_schluessel(folder.name)]))
                raise Formatfehler(f"dokument_id {folder.name} ist doppelt: {matches}.")
            if v2:
                md, js = (folder / f"dokument.{ext}" for ext in ("md", "json"))
                if md not in members:
                    raise Formatfehler("dokument.md fehlt.")
                meta, marker = lesen_md(lesen(root, md))
                old = altmeta(md)
                if nur_v2 or format_v2(meta, "regel"):
                    if meta.get("dokument_id") != folder.name:
                        raise Formatfehler("dokument_id muss zum Ordnernamen passen.")
                    pflege = is_new or bool(changed & ((members | prior[folder]) - {js}))
                    reine_bereinigung = (
                        not is_new and md in prior[folder] and md in changed
                        and "bereitgestellt_von" not in v2["regel"]["felder"]
                        and not (changed & ((members | prior[folder]) - {md, js}))
                        and set(members) == set(prior[folder])
                        and pruefe_reine_feldentfernung(git_blob(root, base, md), lesen(root, md))
                    )
                    if not reine_bereinigung:
                        pruefen_v2(meta, old, "regel", v2, mapping, url_ok=ist_beleg_url,
                                   stelle_ok=v2_stelle_ok, regel_ok=v2_regel_ok, read_stelle=read_stelle,
                                   read_regel=v2_regel_lesen, bei_bearbeitung=pflege)
                    if (pflege and "pflicht_bei_bearbeitung" in v2
                            and meta.get("heutige_geltung") == "gilt noch"
                            and old.get("heutige_geltung") != "gilt noch"):
                        erneut_geltend.add(meta["dokument_id"])
                    pdfs = [meta.get("volltext.link_zum_dokument_im_repo"),
                            *(a.get("link_zum_dokument_im_repo") for a in meta.get("anlagen", []))]
                    for pdf in filter(None, pdfs):
                        if folder / "dokumente" / pdf not in members:
                            raise Formatfehler(f"PDF-Kopie dokumente/{pdf} fehlt im Regelordner.")
                    art = mapping[meta["regeltyp"]]
                    if KATEGORIEN[folder.parts[0]] != art:
                        raise Formatfehler("Regeltyp passt nicht zur Ablage.")
                    previous = json_lesen(git_blob(root, base, js)) if js in prior.get(folder, ()) else None
                    existing = json_lesen(lesen(root, js)) if js in members else None
                    expected = json_erzeugen({**meta, "art": art}, body_markdown(marker), folder,
                                             members, previous, prior.get(folder, ()))
                    if existing is not None and existing not in (previous, expected) and not generated_ok:
                        raise Formatfehler("Nur dokument.md bearbeiten. JSON wird automatisch erzeugt.")
                    json_datei(result, js, existing, expected)
                    continue
                if nur_v2 or is_new or format_v2(old, "regel"):
                    raise Formatfehler("Neue oder bereits umgestellte Regeln brauchen das neue Datenformat.")
            if is_new:
                result.update(neue_dateien(root, folder, members, mapping, generated_ok, stellen,
                                           generated_from, kanonisch=gruppenaktiv or stellenaktiv, stellenaktiv=stellenaktiv))
            else:
                result.update(vorhandene_dateien(root, base, folder, members, prior[folder],
                                                  kanonisch=gruppenaktiv or stellenaktiv))
            md = folder / "dokument.md"
            if md in changed:
                meta, marker = lesen_md(lesen(root, md))
                transkriptionsdatum_pruefen(meta, body_markdown(marker))
                old = old_for_fields = {}
                if md in prior.get(folder, ()):
                    try:
                        old = old_for_fields = lesen_md(git_blob(root, base, md))[0]
                    except (Formatfehler, yaml.YAMLError):
                        # vorhandene_dateien hat die reine Format-Reparatur bereits geprüft.
                        old = meta
                # Ein unlesbarer Altstand ist keine Erlaubnis für neue Felder.
                felder_pruefen(meta, old_for_fields, schema["Betriebsregel"])
                if belegpflicht:
                    feldbelege_pruefen(meta, old_for_fields, "Betriebsregel", ist_beleg_url,
                                       bemerkungspflicht=bemerkungspflicht)
                if gruppenaktiv:
                    neue_regelwerte_pruefen(meta, old)
                if meta.get("gruppen_id") is not None:
                    gruppenherausgabe_pruefen(root, meta)
                changed_scope = (is_new or meta.get("gilt_fuer") != old.get("gilt_fuer")) and not (
                    meta.get("gruppen_id") is not None and meta.get("gilt_fuer") in (None, [])
                )
                old_rows = old.get("gilt_fuer")
                canonical_old = old
                canonical_meta = meta
                status_changed = (meta.get("regeltyp"), meta.get("regeltyp_sicherheit")) != (old.get("regeltyp"), old.get("regeltyp_sicherheit"))
                if stellenaktiv:
                    scope_fields = ("gilt_fuer", "gilt_nicht_fuer", "geltung_einschraenkungen")
                    scope_edit = is_new or any(meta.get(k) != old.get(k) for k in scope_fields)
                    rows = meta.get("gilt_fuer")
                    modern = isinstance(rows, list) and any(isinstance(v, str) and v.startswith("bs") for v in rows)
                    if scope_edit or (modern and status_changed):
                        regelgeltung(meta, mapping, read_stelle, valid_stelle)
                group_scope = gruppenaktiv and (is_new or any(
                    meta.get(k) != old.get(k) or (k in meta) != (k in old)
                    for k in ("gilt_fuer", "gilt_nicht_fuer")) or gruppengeltung_vorhanden(meta))
                if group_scope:
                    targets = gruppennetz.geltung(meta)
                    if is_new or changed_scope or status_changed:
                        candidates.extend(regeltyp_aus_gruppengeltung(
                            meta, folder, mapping, targets, gruppennetz,
                            kanonisch_stelle=("hat_regeltypen", "quelle") not in schema["Stelle"]))
                if not stellenaktiv and not group_scope and (changed_scope or status_changed) and isinstance(old_rows, list) and any(isinstance(r, dict) and "fragdenstaat_id" in r for r in old_rows):
                    if aliases is None:
                        aliases = alte_stellen_ids(root)
                    old_canonical = scope_migrieren(old_rows, aliases)
                    if old_canonical is not None:
                        canonical_old = {**old, "gilt_fuer": old_canonical}
                        # Unveränderte Altverweise werden nur für die Leselogik abgebildet.
                        if not changed_scope:
                            canonical_meta = {**meta, "gilt_fuer": old_canonical}
                if changed_scope and not group_scope and not stellenaktiv:
                    rows = meta.get("gilt_fuer")
                    pure_migration = not is_new and bool(rows) and rows == canonical_old.get("gilt_fuer")
                    for number in (zuordnungen(meta, strict=True) if pure_migration else geltungsbelege(meta)):
                        references[number].add(folder.name)
                if not stellenaktiv and not group_scope and ("hat_regeltypen", "quelle") in schema["Stelle"]:
                    candidates.extend(regeltyp_aus_geltung(canonical_meta, canonical_old, folder, mapping,
                                                           kanonisch=gruppenaktiv))
            js = folder / "dokument.json"
            if js in members:
                current_json = json_lesen(lesen(root, js))
                previous_json = json_lesen(git_blob(root, base, js)) if js in prior.get(folder, ()) else {}
                felder_pruefen(current_json, previous_json, schema["JSON-Hülle"], json_huelle=True)
                felder_pruefen(current_json["metadaten"], previous_json.get("metadaten", {}),
                               schema["Betriebsregel"])
        except (ValueError, KeyError, TypeError, OSError, yaml.YAMLError) as ex:
            errors.append(f"{folder}: {ex}")
    if gruppenaktiv and (gruppenpfade or stellenloeschungen):
        errors.extend(gruppenbezuege_pruefen(root, base, folders, gruppe_meta, gruppennetz,
                                           gruppenpfade, stellenloeschungen, stellen))
    inferred = defaultdict(dict)
    if (references or candidates) and not errors:
        matches = {}
        for bs in set(references) | {x[0] for x in candidates}:
            targets = stellen.get(bs, [])
            if len(targets) == 1:
                try:
                    if lesen_md(lesen(root, targets[0]))[0].get("stellen_id") != bs:
                        targets = []
                except (ValueError, yaml.YAMLError):
                    targets = []
            matches[bs] = targets
        for number, rules in sorted(references.items()):
            if len(matches[number]) != 1:
                errors.append(f"{', '.join(sorted(rules))}: Für Stellen-ID {number} gibt es keine eindeutige Stelle unter Stellen/.")
        for number, typ, source, rule in candidates:
            targets = matches[number]
            if len(targets) != 1:
                if number not in references:
                    errors.append(f"{rule}: Für Stellen-ID {number} gibt es keine eindeutige Stelle unter Stellen/.")
                continue
            proof = {"regeltyp": typ, "regeltyp_sicherheit": "sicher"}
            note = f"Abgeleitet aus der belegten Geltung von {rule}."
            if isinstance(source, dict):
                proof["feldbeleg"] = {**source, "bemerkung": f"{note} {source['bemerkung']}"}
            else:
                proof.update(quelle=source, bemerkung=note)
            inferred[targets[0]].setdefault(typ, proof)
    if not errors:
        errors.extend(fehlende_stellen_pruefen(root, base, folders))
    if v2:
        weggefallene_regeln = {folder.name for folder, members in prior.items()
                               if folder / "dokument.md" in members and not v2_regel_ok(folder.name)}
        if weggefallene_regeln or erneut_geltend:
            for folder, members in folders.items():
                path = folder / "dokument.md"
                if path not in members or path in changed:
                    continue
                try:
                    raw = lesen(root, path)
                    marker = FRONTMATTER.fullmatch(raw)
                    if not marker or not (
                            (weggefallene_regeln and "ergaenzt" in marker[1]) or
                            (erneut_geltend and "ersetzt" in marker[1])):
                        continue
                    meta = lesen_md(raw)[0]
                    for bezug in meta.get("ersetzt", []):
                        if bezug["dokument_id"] in erneut_geltend:
                            errors.append(f"{path}: ersetzt nennt {bezug['dokument_id']}, "
                                          "die jetzt als „gilt noch“ eingetragen ist.")
                    for bezug in meta.get("ergaenzt", []):
                        if bezug["dokument_id"] in weggefallene_regeln:
                            errors.append(f"{path}: ergaenzt verweist weiterhin auf "
                                          f"die weggefallene Regel {bezug['dokument_id']}.")
                except (ValueError, KeyError, TypeError, OSError, yaml.YAMLError) as ex:
                    errors.append(f"{path}: Regelbeziehungen konnten nicht geprüft werden: {ex}")
        deleted_new = {p.stem for p in stellenpfade if not valid_stelle(p.stem)}
        if v2_defaults_changed or deleted_new:
            # Betroffene unveränderte Regeln dürfen durch Änderungen an Stellen
            # keine ungültigen Referenzen oder entfallenen Ausnahmen bekommen.
            impact = v2_defaults_changed | deleted_new
            for folder, members in folders.items():
                path = folder / "dokument.md"
                if path not in members or path in changed:
                    continue
                try:
                    raw = lesen(root, path)
                    marker = FRONTMATTER.fullmatch(raw)
                    if not marker or not any(re.search(rf"(?<![\w]){sid}(?![\w])", marker[1]) for sid in impact):
                        continue
                    meta = lesen_md(raw)[0]
                    if format_v2(meta, "regel"):
                        pruefen_v2(meta, meta, "regel", v2, mapping, url_ok=ist_beleg_url,
                                   stelle_ok=v2_stelle_ok, regel_ok=v2_regel_ok, read_stelle=read_stelle)
                except (ValueError, KeyError, TypeError, OSError, yaml.YAMLError) as ex:
                    errors.append(f"{path}: {ex}")
        if deleted_new:
            for sid, paths in stellen.items():
                if len(paths) != 1 or paths[0] in places_v2:
                    continue
                body = lesen(root, paths[0])
                if not any(k in body for k in ("gilt_auch_fuer", "zugeordnet_zu")) or not any(x in body for x in deleted_new):
                    continue
                try:
                    place = read_stelle(sid)
                    if format_v2(place, "stelle"):
                        pruefen_v2(place, place, "stelle", v2, mapping, url_ok=ist_beleg_url,
                                   stelle_ok=v2_stelle_ok, regel_ok=v2_regel_ok)
                except (ValueError, KeyError, TypeError, OSError, yaml.YAMLError) as ex:
                    errors.append(f"{paths[0]}: {ex}")
    if stellenaktiv:
        affected_defaults = set()
        deleted_ids = set()
        for path in stellenpfade:
            try:
                if path in places_v2:
                    continue
                if not (root / path).is_file():
                    if not valid_stelle(path.stem):
                        deleted_ids.add(path.stem)
                    continue
                meta = lesen_md(lesen(root, path))[0]
                links = weitergeltung(meta, mapping, valid_stelle)
                if links:
                    affected_defaults.add(path.stem)
                try:
                    old_stelle = lesen_md(git_blob(root, base, path))[0]
                    if old_stelle.get("geltung_auch_fuer"):
                        affected_defaults.add(path.stem)
                except subprocess.CalledProcessError:
                    pass
            except (ValueError, KeyError, TypeError, OSError, yaml.YAMLError) as ex:
                errors.append(f"{path}: {ex}")
        if deleted_ids:
            for sid, paths in stellen.items():
                if len(paths) != 1 or "geltung_auch_fuer" not in lesen(root, paths[0]):
                    continue
                try:
                    weitergeltung(read_stelle(sid), mapping, valid_stelle)
                except ValueError as ex:
                    errors.append(f"{paths[0]}: {ex}")
        if affected_defaults or deleted_ids:
            for folder, members in folders.items():
                path = folder / "dokument.md"
                if path not in members:
                    continue
                try:
                    meta = lesen_md(lesen(root, path))[0]
                except (ValueError, KeyError, TypeError, OSError, yaml.YAMLError):
                    continue
                scope = meta.get("gilt_fuer")
                if isinstance(scope, list) and all(isinstance(sid, str) for sid in scope):
                    if (affected_defaults | deleted_ids).intersection(scope):
                        try:
                            regelgeltung(meta, mapping, read_stelle, valid_stelle)
                        except ValueError as ex:
                            errors.append(f"{path}: {ex}")
        errors.extend(gruppen_alt_entfernen_pruefen(root, base, folders))
    if not errors and not nur_v2:
        updates, place_errors = stellen_aenderungen(root, base, inferred, schema["Stelle"],
            belegpflicht=belegpflicht, vorlage=trusted_generated_head or generated_from,
            bemerkungspflicht=bemerkungspflicht, ausgelassen=places_v2)
        result.update(updates)
        errors.extend(place_errors)
    errors.extend(gruppen_aenderungen_pruefen(root, base, schema.get("Gruppe"), belegpflicht=belegpflicht,
                                          bemerkungspflicht=bemerkungspflicht, gruppenaktiv=gruppenaktiv))
    gruppen_schema, gruppen_doc = schema.get("Gruppenregel"), doc
    if not errors:
        if schema_path and git_paths(root, "diff", "--name-only", "-z", base, "--", str(schema_path)):
            try:
                proposed = lesen(root, schema_path)
                proposed_schema = feldschema(proposed)
                proposed_stellen = stellenmodell(proposed_schema)
                if proposed_stellen and not stellenaktiv:
                    data_changes = changed or git_paths(root, "diff", "--name-only", "-z", base,
                                                         "--", "Stellen", "Gruppen", "Gruppenregeln")
                    if data_changes:
                        raise ValueError("Schemaschritt und Änderungen am Datenbestand getrennt einreichen.")
                elif not proposed_stellen:
                    proposed_schema = feldschema(proposed, gruppe_erforderlich="Gruppe" in schema,
                                                  gruppenregel_erforderlich="Gruppenregel" in schema)
                    if stellenaktiv:
                        raise ValueError("Stellen-Geltungsprüfung nicht über die Feldliste abschalten.")
                if "Gruppenregel" in proposed_schema:
                    gruppenregel_typen(proposed)
                    # Nur die Einführung eines separaten Datensatztyps. Bereits
                    # aktive Schemas bleiben für Änderungen an Daten auf main fixiert.
                    if gruppen_schema is None:
                        gruppen_schema, gruppen_doc = proposed_schema["Gruppenregel"], proposed
                if not belegpflicht_aktiv(proposed_schema) and belegpflicht:
                    raise ValueError("Belegpflicht nicht durch Entfernen der Feldpfade deaktivieren.")
                if gruppenaktiv and not proposed_stellen and not gruppenmodell(proposed_schema):
                    raise ValueError("Gruppen-Geltungsprüfung nicht über die Feldliste abschalten.")
                if not proposed_stellen:
                    gruppenmodell(proposed_schema)
                if bemerkungspflicht and not bemerkung_aktiv(proposed_schema):
                    raise ValueError("Beleg-Bemerkung nicht über die Feldliste abschalten.")
                bemerkung_aktiv(proposed_schema)
                typen_aus_tabelle(proposed)
            except (ValueError, OSError) as ex:
                errors.append(f"{schema_path}: {ex}")
    if not errors:
        errors.extend(gruppenregeln_pruefen(root, base, gruppen_schema, gruppen_doc,
                                           gruppenaktiv=gruppenaktiv, bemerkungspflicht=bemerkungspflicht))
    if errors:
        raise Formatfehler("\n".join(errors))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--basis", required=True, help="Git-Commit vor der Einführung oder PR-Basis")
    parser.add_argument("--schreiben", action="store_true", help="abgeleitete Dateien in den lokalen Checkout schreiben")
    args = parser.parse_args()
    root = Path.cwd()
    try:
        result = pruefen(root, args.basis, generated_ok=args.schreiben)
        if args.schreiben:
            for path, data in result.items():
                (root / path).write_bytes(data.encode("utf-8"))
    except (Formatfehler, OSError, subprocess.CalledProcessError) as ex:
        parser.exit(1, f"Prüfung fehlgeschlagen:\n{ex}\n")
    print(f"Regelprüfung erfolgreich. {len(result)} abgeleitete Dateien"
          f"{' geschrieben' if args.schreiben else ' geprüft, nicht geschrieben'}.")


if __name__ == "__main__":
    main()
