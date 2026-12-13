"""Generate static rule detail routes for GitHub Pages."""
import gzip
import json
import re
import sys
from pathlib import Path

RULE_ID = re.compile(r"(?:br|r)([1-9][0-9]{0,8})")


def build_routes(dist: Path) -> set[str]:
    template = (dist / "regel.html").read_text(encoding="utf-8")
    if "<head>" not in template:
        raise ValueError("Regel-Seitenvorlage enthält keinen <head>-Abschnitt.")
    route_template = template.replace("<head>", '<head><base href="../">', 1)

    with gzip.open(dist / "regeln-daten.json.gz", "rt", encoding="utf-8") as data_file:
        entries = json.load(data_file)["eintraege"]

    routes = set()
    for entry in entries:
        match = RULE_ID.fullmatch(entry.get("dokument_id", ""))
        if not match:
            continue
        route = f"r{match.group(1)}"
        if route in routes:
            raise ValueError(f"Doppelte Regelroute: {route}")
        routes.add(route)
        route_dir = dist / route
        route_dir.mkdir(parents=True, exist_ok=True)
        page = route_template.replace('href="#', f'href="./{route}/#')
        (route_dir / "index.html").write_text(page, encoding="utf-8")
    return routes


if __name__ == "__main__":
    build_routes(Path(sys.argv[1]) if len(sys.argv) > 1 else Path("dist"))
