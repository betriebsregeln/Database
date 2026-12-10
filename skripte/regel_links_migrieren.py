"""Ändert nur gültige repo-interne Linkziele zu verschobenen Regeln."""
import argparse
import json
from pathlib import Path, PurePosixPath
import posixpath
import re

CATEGORIES=("Vereinbarungen","Weisungen")
ID=re.compile(r"r[1-9]\d*\Z")
WEB=r"https://(?:github\.com/betriebsregeln/Database/blob/main|raw\.githubusercontent\.com/betriebsregeln/Database/main)/"
ABSOLUTE=re.compile(r'(?P<base>'+WEB+r')(?P<category>Vereinbarungen|Weisungen)/(?P<id>br[1-9]\d*)(?=/)')
RELATIVE=re.compile(r'(\]\(<?)(?P<path>(?:(?:\.\.?|[a-zA-Z0-9_-]+)/)*br[1-9]\d*/[^\s<>)]*)')


def rule_map(root):
    return {f"{category}/b{p.name}":f"{category}/{p.name}"
            for category in CATEGORIES for p in (root/category).iterdir()
            if p.is_dir() and not p.is_symlink() and ID.fullmatch(p.name)}


def rewrite(value, file_path, mapping):
    def absolute(m):
        key=m['category']+'/'+m['id']
        return m['base']+mapping[key] if key in mapping else m[0]
    def relative(m):
        path=m['path']
        left,right=re.split(r'(?<=/)br(?=[1-9]\d*/)|^br(?=[1-9]\d*/)',path,maxsplit=1)
        key=posixpath.normpath(posixpath.join(str(PurePosixPath(file_path).parent),left+'br'+right.split('/',1)[0]))
        if key not in mapping:
            return m[0]
        return m[1]+left+"r"+right
    value=ABSOLUTE.sub(absolute,value)
    return RELATIVE.sub(relative,value)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,default=Path.cwd())
    parser.add_argument("--schreiben",action="store_true")
    args=parser.parse_args()
    root=args.root
    mapping=rule_map(root)
    if not mapping:
        raise SystemExit("Keine migrierten Regelordner gefunden.")
    n=0
    scan=list(root.glob("*.md"))
    for name in (*CATEGORIES,"Stellen","Gruppen","Gruppenregeln"):
        scan.extend((root/name).rglob("*.md"))
        scan.extend((root/name).rglob("*.json"))
    for p in scan:
        if p.is_symlink():
            raise SystemExit("Symbolischer Link; Kopie prüfen.")
        before=p.read_bytes()
        if b"br" not in before: continue
        rel=p.relative_to(root).as_posix()
        after=rewrite(before.decode("utf-8"),rel,mapping).encode()
        if before==after: continue
        if p.suffix==".json":
            json.loads(after)
        n+=1
        if args.schreiben: p.write_bytes(after)
    print(f"{n} Dateien mit internen Linkänderungen")


if __name__=="__main__":
    main()
