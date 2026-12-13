import re
import unittest
from pathlib import Path

from neue_regeln import ist_beleg_url
from schema_v2 import SCHEMA_V2, pruefen_v2, schema_laden


ROOT = Path(__file__).resolve().parents[1]


def belege(host):
    return [{"fundstelle": f"https://{host}/wiki/Q246", "abrufdatum": "2026-01-01",
             "bemerkung": "Bezeichnung im Eintrag"}]


class QuellenTest(unittest.TestCase):
    def setUp(self):
        self.schema = schema_laden((ROOT / SCHEMA_V2).read_text())

    def pruefe(self, art, data):
        pruefen_v2(data, {}, art, self.schema, self.schema["regeltypen"],
                   url_ok=ist_beleg_url, stelle_ok=lambda _: False, regel_ok=lambda _: False)

    def test_quellentabelle(self):
        text = (ROOT / "DATENFELDER.md").read_text()
        block = text.split("## Zulässige Quellen\n", 1)[1].split("\n## ", 1)[0]
        domains = re.findall(r"^\|\s*([a-z0-9.-]+\.[a-z]+)\s*\|", block, re.M)
        self.assertCountEqual(domains, self.schema["quellendomains"])

    def test_allgemeine_quellen(self):
        for host in ("nord.dgb.de", "dgb.de", "www.igmetall.de", "www.dbb-hamburg.de"):
            with self.subTest(host=host):
                self.pruefe("regel", {"dokument_id": "r1", "titel": "Test", "titel.belege": belege(host),
                                     "regeltyp": "tarifvertrag", "regeltyp.belege": belege(host),
                                     "tarifgebiet": [{"gebiet": "Hamburg", "belege": belege(host)}]})

    def test_quellen_auch_bei_einzelbelegen(self):
        def stelle(host):
            proof = belege(host)[0]
            return {"stellen_id": "bs1", "name": "Test", **{"name." + k: v for k, v in proof.items()}}

        for host in ("www.aho.de", "chaos.jetzt", "www.gesetze-im-internet.de", "www.evg-online.org",
                     "www.bundesregierung.de", "www.neumuenster.de", "www.wikidata.org"):
            with self.subTest(host=host):
                self.pruefe("stelle", stelle(host))
                self.pruefe("stelle", {"stellen_id": "bs1", "name": "Test", "name.belege": belege(host)})
        with self.assertRaisesRegex(ValueError, "keine zulässige Quelle"):
            self.pruefe("stelle", stelle("fremd.example"))
        self.schema["quellendomains"].append("github.com")
        for host in ("github.com", "www.github.com"):
            with self.assertRaisesRegex(ValueError, "keine zulässige Quelle"):
                self.pruefe("stelle", stelle(host))
            with self.assertRaisesRegex(ValueError, "keine zulässige Quelle"):
                self.pruefe("stelle", {"stellen_id": "bs1", "name": "Test", "name.belege": belege(host)})

    def test_wikidata_fuer_stellennamen(self):
        for host in ("wikidata.org", "www.wikidata.org"):
            self.pruefe("stelle", {"stellen_id": "bs1", "name": "Volkswagen", "name.belege": belege(host),
                                  "wikidata": {"id": "Q246", "P31": ["Q4830453"]}})
        for host in ("wikidata.com", "wikidata.org.example.com", "keinwikidata.org", "dgb.de.example.com"):
            with self.subTest(host=host), self.assertRaisesRegex(ValueError, "keine zulässige Quelle"):
                self.pruefe("stelle", {"stellen_id": "bs1", "name": "Test", "name.belege": belege(host)})

    def test_keine_allgemeine_wikidata_freigabe(self):
        with self.assertRaisesRegex(ValueError, "keine zulässige Quelle"):
            self.pruefe("regel", {"dokument_id": "r1", "titel": "Test", "titel.belege": belege("wikidata.org"),
                                 "regeltyp": "dienstvereinbarung", "regeltyp.belege": belege("dgb.de")})
        with self.assertRaisesRegex(ValueError, "keine zulässige Quelle"):
            self.pruefe("stelle", {"stellen_id": "bs1", "name": "Test", "name.belege": belege("wikidata.org"),
                                  "hat_regeltypen": [{"regeltyp": "dienstvereinbarung",
                                                      "belege": belege("www.wikidata.org")}]})
