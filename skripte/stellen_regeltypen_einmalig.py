from collections import Counter
import os
from pathlib import Path
import re
import subprocess
import yaml

FRAME = re.compile(rb"\A---(\r?\n)(.*?)(\r?\n---)(?=\r?\n|\Z)", re.S)
ID = re.compile(r"bs[1-9][0-9]*")

def prepare(path, raw):
    match = FRAME.match(raw)
    if not match:
        raise ValueError(f"{path}: kein YAML-Kopf")
    meta = yaml.load(match[2].decode("utf-8"), Loader=yaml.CSafeLoader)
    if not isinstance(meta, dict) or meta.get("stellen_id") != path.stem:
        raise ValueError(f"{path}: unerwartete Stellen-ID")
    if "hat_regeltypen" in meta:
        return None, ("bereits_liste" if isinstance(meta["hat_regeltypen"], list) else "bereits_anderer_wert")
    pos = match.end(2)
    added = match[1] + b"hat_regeltypen: []"
    new = raw[:pos] + added + raw[pos:]
    result = yaml.load(FRAME.match(new)[2].decode("utf-8"), Loader=yaml.CSafeLoader)
    if result != {**meta, "hat_regeltypen": []} or new[:pos] + new[pos + len(added):] != raw:
        raise ValueError(f"{path}: Prüfvergleich fehlgeschlagen")
    return new, "ergaenzt"

def main():
    listed = subprocess.check_output(["git", "ls-files", "-z", "--", "Stellen"])
    paths = [Path(p) for p in os.fsdecode(listed).split("\0") if p]
    counts = Counter()
    changes = {}
    seen = set()
    for path in paths:
        if len(path.parts) not in (2, 3) or path.suffix != ".md" or not ID.fullmatch(path.stem):
            continue
        if path.is_symlink() or path.parent.is_symlink() or path.stem in seen:
            raise ValueError(f"{path}: Link oder doppelte ID")
        seen.add(path.stem)
        data, state = prepare(path, path.read_bytes())
        counts[state] += 1
        if data is not None:
            changes[path] = data
    if not seen or not changes:
        raise ValueError("Keine ergänzbaren Stellen gefunden.")
    for path, data in changes.items():
        path.write_bytes(data)
    written = set(os.fsdecode(subprocess.check_output(
        ["git", "diff", "--name-only", "-z"])).strip("\0").split("\0"))
    if written != {str(p) for p in changes}:
        raise ValueError("Der Diff enthält unerwartete Dateien.")
    print("MIGRATION " + " ".join(f"{key}={counts[key]}" for key in
          ("ergaenzt", "bereits_liste", "bereits_anderer_wert")) + f" gesamt={len(seen)}")

if __name__ == "__main__":
    main()
