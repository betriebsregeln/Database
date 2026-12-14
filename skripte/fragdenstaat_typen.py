"""Ergänzt Behördentypen aus lokalen FragDenStaat-PublicBody-Antworten."""
import argparse
import json
from pathlib import Path
import re
import yaml


def typen(profiles):
    result = {}
    for profile in profiles:
        key, typ = profile['id'], profile.get('classification')
        if typ is None:
            continue
        if (type(key) is not int or key <= 0 or not isinstance(typ, dict)
                or type(typ.get('id')) is not int or typ['id'] <= 0
                or not isinstance(typ.get('name'), str) or not typ['name'].strip()):
            raise ValueError(f'Ungültiges Behördenprofil {key}')
        value = {'id': typ['id'], 'name': typ['name'].strip()}
        if result.setdefault(key, value) != value:
            raise ValueError(f'Widersprüchliche Profile für {key}')
    return result


def ergaenzen(text, katalog):
    if not text.startswith('---\n'):
        raise ValueError('YAML-Kopf fehlt')
    header, sep, body = text[4:].partition('\n---')
    data = yaml.safe_load(header)
    fd = data.get('fragdenstaat') or {}
    key = fd.get('id')
    if type(key) is not int or key not in katalog:
        return text
    typ = katalog[key]
    if 'classification' in fd:
        if fd['classification'] != typ:
            raise ValueError(f'Abweichender Behördentyp für {key}')
        return text
    line = re.search(r'^fragdenstaat: *\n( +)(?=\S)', header, re.M)
    if not line or not sep:
        raise ValueError(f'Unerwartetes YAML-Format für {key}')
    pos = line.end()
    updated = header[:pos] + 'classification: ' + json.dumps(typ, ensure_ascii=False) + '\n' + line[1] + header[pos:]
    fd['classification'] = typ
    if yaml.safe_load(updated) != data:
        raise ValueError(f'Unerwartete YAML-Änderung für {key}')
    return '---\n' + updated + sep + body


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dateien', nargs='+', type=Path)
    parser.add_argument('--schreiben', action='store_true')
    args = parser.parse_args()
    profiles = []
    for path in args.dateien:
        payload = json.loads(path.read_text(encoding='utf-8'))
        profiles.extend(payload.get('objects', [payload]))
    katalog = typen(profiles)
    changes = {}
    for path in sorted(Path('Stellen').rglob('bs*.md')):
        raw = path.read_bytes()
        if b'fragdenstaat:' not in raw:
            continue
        text = raw.decode()
        updated = ergaenzen(text, katalog)
        if updated != text:
            changes[path] = updated
            print(path)
    print(len(changes), 'Änderungen' if args.schreiben else 'Vorschläge')
    if args.schreiben:
        for path, text in changes.items():
            path.write_bytes(text.encode())


if __name__ == '__main__':
    main()
