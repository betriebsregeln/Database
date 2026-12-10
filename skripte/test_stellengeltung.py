import unittest

from datenfelder import belegpflicht_aktiv, feldbelege_pruefen
from stellengeltung import regelgeltung, stellenmodell, weitergeltung


class StellengeltungTest(unittest.TestCase):
    def setUp(self):
        self.typ = "rahmendienstvereinbarung"
        self.data = {f"bs{i}": {"stellen_id": f"bs{i}"} for i in range(1, 5)}
        self.link = lambda n: {"regeltyp": self.typ, "stellen_id": f"bs{n}"}
        self.data["bs1"]["geltung_auch_fuer"] = [self.link(2), self.link(3)]
        self.data["bs3"]["geltung_auch_fuer"] = [self.link(4)]
        self.rule = {"regeltyp": self.typ, "gilt_fuer": ["bs1"], "gilt_nicht_fuer": ["bs2"]}

    def resolve(self):
        return regelgeltung(self.rule, {self.typ}, self.data.__getitem__, self.data.__contains__)

    def test_nur_eine_ebene_und_stellenausnahme(self):
        self.assertEqual(self.resolve(), {"bs1", "bs3"})

    def test_ausnahme_nur_bei_sonst_erfasster_stelle(self):
        self.rule["gilt_nicht_fuer"] = ["bs4"]
        with self.assertRaisesRegex(ValueError, "sonst erfasste"):
            self.resolve()

    def test_ausnahme_teil_personenkreis_bleibt_sichtbar(self):
        self.rule["geltung_einschraenkungen"] = [{"stellen_id":"bs3", "beschreibung":"Azubis ausgenommen"}]
        self.assertIn("bs3", self.resolve())

    def test_weitergeltung_keine_selbstverweise_und_dubletten(self):
        for rows in ([self.link(1)], [self.link(2), self.link(2)], [self.link(9)]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                weitergeltung({"stellen_id":"bs1", "geltung_auch_fuer":rows}, {self.typ}, self.data.__contains__)

    def test_weitergeltung_braucht_belege(self):
        with self.assertRaisesRegex(ValueError, "geltung_auch_fuer"):
            feldbelege_pruefen(self.data["bs1"], {}, "Stelle", lambda url: True)

    def test_schema_nicht_ohne_feldbelege(self):
        schema = {
            "Betriebsregel": {("gilt_fuer",), ("gilt_nicht_fuer",),
                              ("geltung_einschraenkungen","stellen_id"),
                              ("geltung_einschraenkungen","beschreibung")},
            "Stelle": {("geltung_auch_fuer","regeltyp"), ("geltung_auch_fuer","stellen_id")},
        }
        self.assertTrue(stellenmodell(schema))
        schema["Stelle"].add(("feldbelege",))
        with self.assertRaises(ValueError):
            belegpflicht_aktiv(schema)
