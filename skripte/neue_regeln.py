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


def neue_dateien(root, folder, members, mapping, generated_ok, stellen):
    md, js = (folder / f"dokument.{ext}" for ext in ("md", "json"))
    if md not in members:
        raise Formatfehler("dokument.md fehlt; sie ist die Quelle für dokument.json.")
    source = lesen(root, md)
    meta, marker = lesen_md(source)
    art = feldformat(meta, folder, mapping)
    bereitstellung_pruefen(root, meta, stellen)
    has_art = "art" in meta
    if has_art and (not generated_ok or meta["art"] != art):
        raise Formatfehler("art nicht eintragen; GitHub Actions leitet es aus regeltyp ab.")
    body = marker[2].replace("\r\n", "\n").lstrip("\n")
    if js in members:
        existing = json.loads(lesen(root, js), object_pairs_hook=json_mapping)
        if not isinstance(existing, dict) or not isinstance(existing.get("metadaten"), dict):
            raise Formatfehler("dokument.json braucht ein metadaten-Objekt.")
        if "art" in existing["metadaten"] and not generated_ok:
            raise Formatfehler("art auch in dokument.json nicht eintragen.")
        if existing["metadaten"] != meta or existing.get("text_markdown") != body:
            raise Formatfehler("dokument.json und dokument.md stimmen nicht überein; JSON entfernen oder aus Markdown neu erzeugen.")
    else:
        existing = {"schema_version": 1, "metadaten": meta, "text_markdown": body,
                    "bilder": sorted(p.relative_to(folder).as_posix() for p in members
                                    if len(p.parts) >= 4 and p.parts[2] == "bilder"
                                    and p.suffix.lower() in BILDER)}
    result = {}
    if not has_art:
        line = "\r\n" if source.startswith("---\r\n") else "\n"
        pos = marker.end(1)
        result[md] = source[:pos] + line + f"art: {art}" + source[pos:]
    if not has_art or js not in members:
        result[js] = json.dumps({**existing, "metadaten": {**meta, "art": art}},
                                ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    return result


def pruefen(root, base, generated_ok=False, mapping=None):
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
    result, errors = {}, []
    for folder, members in sorted(folders.items()):
        is_new = folder not in prior
        if not is_new and not (changed & members):
            continue
        try:
            if len(owners[folder.name]) > 1:
                matches = ", ".join(str(p) for p in sorted(owners[folder.name]))
                raise Formatfehler(f"dokument_id {folder.name} ist doppelt: {matches}.")
            if is_new:
                result.update(neue_dateien(root, folder, members, mapping, generated_ok, stellen))
            else:
                # Keine neue Pflicht für Altdaten, aber geänderte Dateien dürfen
                # keine fremde ID aufnehmen und damit ein Duplikat erzeugen.
                for path in sorted(changed & members):
                    if path not in {folder / "dokument.md", folder / "dokument.json"}:
                        continue
                    raw = lesen(root, path)
                    data = lesen_md(raw)[0] if path.suffix == ".md" else json.loads(raw)["metadaten"]
                    identifier = data.get("dokument_id")
                    if identifier != folder.name:
                        raise Formatfehler(f"{path.name}: dokument_id darf nicht geändert werden.")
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
