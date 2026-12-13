from copy import deepcopy
from pathlib import Path
import unittest

from neue_regeln import lesen_md
from regeln_migrieren import migrieren, rendern
from schema_v2 import SCHEMA_V2, schema_laden


class RegelnMigrieren(unittest.TestCase):
    def setUp(self):
        self.schema = schema_laden((Path(__file__).resolve().parents[1] / SCHEMA_V2).read_text())
        self.schema["quellendomains"] = ["fragdenstaat.de"]
        self.beleg = {"fundstelle": "https://fragdenstaat.de/anfrage/test/#nachricht-1",
                      "bemerkung": "Seite 2"}
        self.alt = {"dokument_id": "r3", "titel": "Test", "regeltyp": "dienstvereinbarung",
                    "bereitgestellt_von": "bs1", "gilt_fuer": [{"stellen_id": "bs2", **self.beleg}]}
        for feld in ("titel", "regeltyp", "bereitgestellt_von"):
            self.alt.update({feld + "." + k: v for k, v in self.beleg.items()})

    def test_quellen_und_geltung_bleiben_getrennt(self):
        original = deepcopy(self.alt)
        neu = migrieren(self.alt, self.schema)
        self.assertEqual(self.alt, original)
        self.assertEqual(neu["titel.belege"], [self.beleg])
        self.assertEqual(neu["bereitgestellt_von"], [{"stellen_id": "bs1", "belege": [self.beleg]}])
        self.assertEqual(neu["gilt_fuer"], [{"stellen_id": "bs2", "belege": [self.beleg]}])
        self.assertEqual(neu, migrieren(neu, self.schema))

    def test_dokumente_und_anlagen(self):
        self.alt.update({"volltext." + k: v for k, v in self.beleg.items()})
        self.alt["anlagen"] = [{"bezeichnung": "Anlage", **self.beleg}]
        neu = migrieren(self.alt, self.schema)
        self.assertEqual([d["dokument_id"] for d in neu["dokumente"]], ["r3-d001", "r3-d002"])
        self.assertEqual(neu["dokumente"][1]["belege"], [self.beleg])
        self.assertEqual(neu, migrieren(neu, self.schema))

    def test_anlagen_mit_pdf_oder_ohne_quelle_bleiben_zusammen(self):
        self.alt["anlagen"] = [{"bezeichnung": "A", "link_zum_dokument_im_repo": "a.pdf", **self.beleg},
                               {"bezeichnung": "B", "bemerkung": "Fehlt"}]
        neu = migrieren(self.alt, self.schema)
        self.assertEqual(neu["anlagen"][0]["link_zum_dokument_im_repo"], "a.pdf")
        self.assertEqual(neu["anlagen"][1], self.alt["anlagen"][1])
        self.assertNotIn("dokumente", neu)

    def test_unklare_daten_nicht_ersetzen(self):
        for extra in ({"titel.belege": [self.beleg]}, {"titel.bemerkung": ""},
                      {"heutige_geltung": "gilt"}, {"titel.fundstelle": "https://example.org/"}):
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                migrieren({**self.alt, **extra}, self.schema)

    def test_subdomains_beider_quellenlisten(self):
        self.schema["quellendomains"] = {"fragdenstaat.de", "www.amt.example"}
        self.alt["titel.fundstelle"] = "https://a.b.amt.example/bericht"
        self.alt["regeltyp.fundstelle"] = "https://archiv.fragdenstaat.de/antwort"
        neu = migrieren(self.alt, self.schema)
        self.assertEqual(neu["titel.belege"][0]["fundstelle"], self.alt["titel.fundstelle"])
        self.alt["titel.fundstelle"] = "https://amt.example.org/bericht"
        with self.assertRaisesRegex(ValueError, "außerhalb"):
            migrieren(self.alt, self.schema)

    def test_markdown_bleibt_bytegleich(self):
        for eol in ("\n", "\r\n"):
            body = eol + "# Titel" + eol + "Text  " + eol + "---"
            text = eol.join(["---", "titel: Test", "---", body])
            neu = migrieren(self.alt, self.schema)
            result = rendern(text, lesen_md(text)[1], neu)
            self.assertEqual(lesen_md(result)[1][2], body)
            self.assertEqual(lesen_md(result)[0], neu)

    def test_kommentare_nicht_verlieren(self):
        text = "---\ntitel: Test # Hinweis\n---\n"
        with self.assertRaises(ValueError):
            rendern(text, lesen_md(text)[1], self.alt)
