import gzip
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from build_pages_routes import build_routes


class PagesRoutesTest(unittest.TestCase):
    def test_builds_public_rule_routes_with_root_relative_assets(self):
        with TemporaryDirectory() as temporary:
            dist = Path(temporary)
            (dist / "regel.html").write_text(
                '<html><head><title>Regel</title></head><body><a href="#haupt">Inhalt</a></body></html>',
                encoding="utf-8",
            )
            with gzip.open(dist / "regeln-daten.json.gz", "wt", encoding="utf-8") as data:
                json.dump({"eintraege": [
                    {"dokument_id": "r42"},
                    {"dokument_id": "br43"},
                    {"dokument_id": "gr7"},
                ]}, data)

            routes = build_routes(dist)

            self.assertEqual(routes, {"r42", "r43"})
            self.assertIn(
                '<head><base href="../"><title>',
                (dist / "r42" / "index.html").read_text(encoding="utf-8"),
            )
            self.assertIn('href="./r42/#haupt"', (dist / "r42" / "index.html").read_text(encoding="utf-8"))
            self.assertFalse((dist / "gr7").exists())
