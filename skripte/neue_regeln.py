"""Prüft neue Betriebsregeln und erzeugt die abgeleitete Ablagekategorie."""
import argparse
import json
import re
import subprocess
from collections import defaultdict
from pathlib import Path, PurePosixPath

import yaml


KATEGORIEN = {"Vereinbarungen": "vereinbarung", "Weisungen": "weisung"}
ID = re.compile(r"br[1-9][0-9]*")
STELLEN_ID = re.compile(r"bs[1-9][0-9]*")
FRONTMATTER = re.compile(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|\Z)(.*)\Z", re.S)
BILDER = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".avif"}


class Formatfehler(ValueError):
    pass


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
    section = re.search(r"^### Werte für den Regeltyp\s*$\n(.*?)(?=^#{1,3} |\Z)", text, re.M | re.S)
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


def feldformat(meta, folder, mapping):
    if not ID.fullmatch(folder.name) or meta.get("dokument_id") != folder.name:
        raise Formatfehler("dokument_id muss eine br-ID sein und zum Ordnernamen passen.")
    title = meta.get("titel")
    if not isinstance(title, str) or not title.strip():
        raise Formatfehler("titel fehlt oder ist leer.")
    typ = meta.get("regeltyp")
    if not isinstance(typ, str) or typ not in mapping:
        raise Formatfehler("regeltyp fehlt oder steht nicht in DATENFELDER.md.")
    if meta.get("regeltyp_sicherheit") not in ("sicher", "unsicher"):
        raise Formatfehler("regeltyp_sicherheit muss sicher oder unsicher sein.")
    art = mapping[typ]
    if art != KATEGORIEN[folder.parts[0]]:
        target = next(k for k, v in KATEGORIEN.items() if v == art)
        raise Formatfehler(f"regeltyp {typ} gehört nach {target}/.")
    return art


def stellen_index(root):
    index = defaultdict(list)
    for path in git_paths(root, "ls-files", "-z", "--", "Stellen"):
        if (len(path.parts) == 3 and path.suffix == ".md"
                and STELLEN_ID.fullmatch(path.stem)):
            index[path.stem].append(path)
    return index


def bereitstellung_pruefen(root, meta, stellen):
    bs = meta.get("bereitgestellt_von")
    if not isinstance(bs, str) or not STELLEN_ID.fullmatch(bs):
        raise Formatfehler("bereitgestellt_von braucht eine BS-ID (z. B. bs62), keine FragDenStaat-ID.")
    matches = stellen.get(bs, [])
    if len(matches) != 1:
        raise Formatfehler(f"bereitgestellt_von: {bs} ist unter Stellen/ nicht eindeutig vorhanden.")
    if lesen_md(lesen(root, matches[0]))[0].get("stellen_id") != bs:
        raise Formatfehler(f"bereitgestellt_von: stellen_id in {matches[0]} passt nicht zu {bs}.")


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


def neue_dateien(root, folder, members, mapping, generated_ok, stellen, generated_from):
    md, js = (folder / f"dokument.{ext}" for ext in ("md", "json"))
    if md not in members:
        raise Formatfehler("dokument.md fehlt; sie ist die Quelle für dokument.json.")
    source = lesen(root, md)
    meta, marker = lesen_md(source)
    art = feldformat(meta, folder, mapping)
    bereitstellung_pruefen(root, meta, stellen)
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
        result[md] = source[:pos] + line + f"art: {art}" + source[pos:]
    json_datei(result, js, existing, expected)
    return result


def vorhandene_dateien(root, base, folder, members, prior_members):
    md, js = (folder / f"dokument.{ext}" for ext in ("md", "json"))
    if md not in members:
        raise Formatfehler("dokument.md fehlt; die JSON kann nicht ohne sie geführt werden.")
    meta, marker = lesen_md(lesen(root, md))
    if meta.get("dokument_id") != folder.name:
        raise Formatfehler("dokument.md: dokument_id darf nicht geändert werden.")
    previous = json_lesen(git_blob(root, base, js)) if js in prior_members else None
    if previous is not None:
        if md not in prior_members:
            raise Formatfehler("Der Altbestand hat nur JSON. Altdaten vor der Umstellung in Markdown prüfen.")
        old_meta, mark = lesen_md(git_blob(root, base, md))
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


def typen_index(meta):
    typen = meta.get("hat_regeltypen", [])
    if not isinstance(typen, list):
        raise Formatfehler("hat_regeltypen muss eine Liste von Regeltypen sein.")
    result = {}
    for entry in typen:
        if not isinstance(entry, dict):
            raise Formatfehler("Jeder Eintrag unter hat_regeltypen braucht ein Feld regeltyp.")
        k = schluessel(entry.get("regeltyp"))
        k = NAMENSLISTEN_TYPEN.get(k, k)
        if k in result:
            raise Formatfehler(f"Doppelter Regeltyp: {k}")
        result[k] = entry
    return result


def listen_index(meta):
    listen = meta.get("namenslisten")
    if listen is None:
        return {}, {}
    if not isinstance(listen, dict):
        raise Formatfehler("namenslisten muss ein Objekt mit einem Eintrag je Regeltyp sein.")
    index = {}
    for raw in listen:
        k = schluessel(raw)
        if k in index:
            raise Formatfehler(f"Mehrdeutige Namenslistenschlüssel: {index[k]} und {raw}.")
        index[k] = raw
    return listen, index


def zugehoerige_liste(typ, index):
    standard = NAMENSLISTEN_KEYS.get(typ, typ)
    kandidaten = {index[k] for k in (typ, standard) if k in index}
    if len(kandidaten) > 1:
        raise Formatfehler(f"Zu {typ} gibt es zwei mögliche Namenslisten. Bitte eindeutig zuordnen.")
    return next(iter(kandidaten), None)


def stelle_synchronisieren(vorher, jetzt):
    alt_typen, typen = typen_index(vorher), typen_index(jetzt)
    alte_listen, alt_index = listen_index(vorher)
    listen, index = listen_index(jetzt)
    listen = listen.copy()
    # Eine frühere Zuordnung ist der Beleg für eine beabsichtigte Löschung.
    # Altlisten ohne zugehörigen Regeltyp werden nie nebenbei gelöscht.
    for typ in alt_typen:
        alt_key = zugehoerige_liste(typ, alt_index)
        akt_key = zugehoerige_liste(typ, index)
        if typ not in typen and akt_key is not None:
            if alt_key is None or listen[akt_key] != alte_listen[alt_key]:
                raise Formatfehler(f"{akt_key} wurde bearbeitet und zugleich der Regeltyp entfernt. Bitte eine Änderung auswählen.")
            listen.pop(akt_key)
        elif typ in typen and alt_key is not None and akt_key is None:
            if typen[typ] != alt_typen[typ]:
                raise Formatfehler(f"{typ} wurde bearbeitet und zugleich die Namensliste entfernt. Bitte eine Änderung auswählen.")
            typen.pop(typ)

    if not typen:
        raise Formatfehler("hat_regeltypen braucht mindestens einen Eintrag. Der letzte Regeltyp kann nicht allein entfernt werden.")

    _, index = listen_index({"namenslisten": listen})
    for typ in typen:
        k = zugehoerige_liste(typ, index)
        if k is None:
            k = NAMENSLISTEN_KEYS.get(typ, typ)
            listen[k] = UNBEKANNTE_LISTE.copy()
            index[k] = k
        elif listen[k] is None:
            listen[k] = UNBEKANNTE_LISTE.copy()
        elif not isinstance(listen[k], dict):
            raise Formatfehler(f"namenslisten.{k} muss ein Objekt sein.")
    return {"hat_regeltypen": list(typen.values()), "namenslisten": listen}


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
        rendered = yaml.safe_dump({key: value}, allow_unicode=True, sort_keys=False).rstrip("\n").replace("\n", newline)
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


def stellen_aenderungen(root, base):
    changed = [p for p in git_paths(root, "diff", "--diff-filter=AM", "--name-only",
                                   "--no-renames", "-z", base, "--", "Stellen")
               if ist_stellendatei(p)]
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
            if previous_raw == raw:
                continue  # Nur umgezogen: keine neue inhaltliche Anforderung.
            old = lesen_md(previous_raw)[0] if previous_raw else {}
            updated = yaml_abschnitte_setzen(raw, now, marker, stelle_synchronisieren(old, now))
            if updated != raw:
                output[path] = updated
        except (ValueError, KeyError, TypeError, OSError, yaml.YAMLError) as exc:
            errors.append(f"{path}: {exc}")
    return output, errors


def pruefen(root, base, generated_ok=False, mapping=None, generated_from=None):
    if mapping is None:
        mapping = typen_aus_tabelle((root / "DATENFELDER.md").read_text(encoding="utf-8"))
    folders = regel_ordner(git_paths(root, "ls-files", "-z", "--", *KATEGORIEN))
    prior = regel_ordner(git_paths(root, "ls-tree", "-r", "--name-only", "-z", base, "--", *KATEGORIEN))
    changed = set(git_paths(root, "diff", "--name-only", "--no-renames", "-z", base, "--", *KATEGORIEN))
    owners = defaultdict(set)
    # IDs bestehender Ordner bleiben reserviert, auch wenn ein PR den Altordner löscht.
    for folder in folders.keys() | prior.keys():
        owners[folder.name].add(folder)
    stellen = stellen_index(root) if folders.keys() - prior.keys() else {}
    result, errors = stellen_aenderungen(root, base)
    for folder, members in sorted(folders.items()):
        is_new = folder not in prior
        if not is_new and not (changed & (members | prior[folder])):
            continue
        try:
            if len(owners[folder.name]) > 1:
                matches = ", ".join(str(p) for p in sorted(owners[folder.name]))
                raise Formatfehler(f"dokument_id {folder.name} ist doppelt: {matches}.")
            if is_new:
                result.update(neue_dateien(root, folder, members, mapping, generated_ok, stellen,
                                           generated_from))
            else:
                result.update(vorhandene_dateien(root, base, folder, members, prior[folder]))
        except (ValueError, KeyError, TypeError, OSError, yaml.YAMLError) as ex:
            errors.append(f"{folder}: {ex}")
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
