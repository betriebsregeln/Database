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


def neue_stellen_fehler(root, base):
    added = [p for p in git_paths(root, "diff", "--diff-filter=A", "--name-only",
                                 "--no-renames", "-z", base, "--", "Stellen")
             if ist_stellendatei(p)]
    if not added:
        return []
    known_ids = {p.stem for p in git_paths(root, "ls-tree", "-r", "--name-only", "-z",
                                          base, "--", "Stellen") if ist_stellendatei(p)}
    errors = []
    for path in sorted(added):
        if path.stem in known_ids:
            continue  # Alte Stellen werden nicht allein durch Verschieben prüfpflichtig.
        try:
            meta, _ = lesen_md(lesen(root, path))
            if "hat_regeltypen" not in meta:
                raise Formatfehler("hat_regeltypen fehlt. Wenn noch kein Typ erfasst ist: hat_regeltypen: []")
            if not isinstance(meta["hat_regeltypen"], list):
                raise Formatfehler("hat_regeltypen muss eine Liste sein (auch [] ist erlaubt).")
        except (ValueError, KeyError, TypeError, OSError, yaml.YAMLError) as exc:
            errors.append(f"{path}: {exc}")
    return errors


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
    result, errors = {}, neue_stellen_fehler(root, base)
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
