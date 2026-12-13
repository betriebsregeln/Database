import unittest
from copy import deepcopy
from pathlib import Path

from neue_regeln import geltungsvorgaben_geaendert, ist_beleg_url, lesen_md
from schema_v2 import pruefen_v2, schema_laden


def beleg(n=1):
    return {"fundstelle": f"https://fragdenstaat.de/anfrage/test-{n}/", "abrufdatum": "2025-01-02",
            "bemerkung": "Seite 1", "Belegart": "Bestätigung"}


def ziel(sid):
    return {"stellen_id": sid, "belege": [beleg()]}


class Beleglisten(unittest.TestCase):
    def test_nur_belegformat_ohne_geltungsaenderung(self):
        quelle = beleg()
        del quelle["Belegart"]
        kurz = {"fundstelle": quelle["fundstelle"], "bemerkung": "Liste"}
        alt = {"ist_eine": [{"bezeichnung": "Amt", **quelle}],
               "hat_regeltypen": [{"regeltyp": "dienstvereinbarung", **kurz,
                                   "namensliste": {"status": "teilweise", **kurz}}]}
        neu = {"ist_eine": [{"bezeichnung": "Amt", "belege": [quelle]}],
               "hat_regeltypen": [{"regeltyp": "dienstvereinbarung", "belege": [kurz],
                                   "namensliste": {"status": "teilweise", "belege": [kurz]}}]}
        self.assertFalse(geltungsvorgaben_geaendert(neu, alt))
        self.assertEqual(alt["ist_eine"][0]["fundstelle"], quelle["fundstelle"])
        for feld, wert in (("bezeichnung", "Ministerium"), ("belege", [beleg(2)]),
                           ("belege", [quelle, beleg(2)]), ("belege", [])):
            anders = deepcopy(neu)
            anders["ist_eine"][0][feld] = wert
            self.assertTrue(geltungsvorgaben_geaendert(anders, alt))
        anders = deepcopy(neu)
        anders["hat_regeltypen"][0]["namensliste"]["status"] = "vollstaendig"
        self.assertTrue(geltungsvorgaben_geaendert(anders, alt))
        self.assertTrue(geltungsvorgaben_geaendert({}, alt))
        self.assertTrue(geltungsvorgaben_geaendert({**neu, "fragdenstaat": {"jurisdiction": "Hamburg"}}, alt))

    def setUp(self):
        self.schema = schema_laden((Path(__file__).resolve().parents[1] / "PRUEFSCHEMA-V2.json").read_text())
        self.regel = {"dokument_id": "r1", "titel": "Test", "titel.belege": [beleg(), beleg(2)],
                      "regeltyp": "rahmendienstvereinbarung", "regeltyp.belege": [beleg()]}
        self.amt = {"bezeichnung": "Amt", "belege": [beleg()]}
        self.stelle = {"stellen_id": "bs1", "name": "Amt", "name.belege": [beleg()], "ist_eine": [self.amt]}
        self.stellen = {"bs1": self.stelle, "bs2": {"stellen_id": "bs2", "ist_eine": [{"bezeichnung": "Amt", "belege": [beleg()]}]}}

    def check(self, data, old=None):
        pruefen_v2(data, old or {}, "regel" if "titel" in data else "stelle", self.schema,
                   self.schema["regeltypen"], url_ok=ist_beleg_url, stelle_ok=self.stellen.__contains__,
                   regel_ok=lambda rid: rid == "r2", read_stelle=self.stellen.get)

    def test_jeder_beleg_zaehlt(self):
        self.check(self.regel)
        for key, value in (("Belegart", "Falsch"), ("fundstelle", "https://fragdenstaat.de.example.org/"),
                           ("fundstelle", "https://fragdenstaat.de/files/test.pdf"), ("abrufdatum", "2999-01-01"),
                           ("bemerkung", ""), ("fremd", "x")):
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.check({**self.regel, "titel.belege": [beleg(), {**beleg(2), key: value}]})
        for extra in ({"titel.belege": []}, {"titel.bemerkung": "Alt"}, {"sprache.belege": [beleg()]}):
            with self.assertRaises(ValueError):
                self.check({**self.regel, **extra})

    def test_bereitstellung(self):
        self.check({**self.regel, "bereitgestellt_von": [ziel("bs1"), ziel("bs2")]})
        for rows in ([], [ziel("bs3")], [ziel("bs1")]*2, [{"stellen_id": "bs1"}]):
            with self.assertRaises(ValueError):
                self.check({**self.regel, "bereitgestellt_von": rows})

    def test_anteile_und_richtung(self):
        ref = {**ziel("bs2"), "beziehungsart": "beteiligung", "kapitalanteil": 0, "stimmrechtsanteil": 12.5}
        self.amt["zugeordnet_zu"] = [ref, {**ziel("bs2"), "beziehungsart": "fachaufsicht"}]
        self.check(self.stelle)
        for extra in ({"kapitalanteil": 101}, {"kapitalanteil": -1}, {"stimmrechtsanteil": True},
                      {"kapitalanteil": "5%"}, {"beziehungsart": "nachordnung"}, {"beziehungsart": "falsch"},
                      {"beziehungsart": "zugehoerigkeit"}):
            self.amt["zugeordnet_zu"] = [{**ref, **extra}]
            with self.assertRaises(ValueError):
                self.check(self.stelle)

    def test_auch_unveraenderte_altzuordnung_braucht_beziehungsart(self):
        self.amt["zugeordnet_zu"] = [ziel("bs2")]
        alt = deepcopy(self.stelle)
        with self.assertRaisesRegex(ValueError, "beziehungsart"):
            self.check(self.stelle, alt)
        self.amt["zugeordnet_zu"][0]["belege"].append(beleg(2))
        with self.assertRaisesRegex(ValueError, "beziehungsart"):
            self.check(self.stelle, alt)

    def test_indirekte_geltung_und_ausnahmen(self):
        for link in (ziel("bs2"), {"auswahl": {"ist_eine": "Amt"}, "belege": [beleg()]}):
            typ = {"regeltyp": self.regel["regeltyp"], "belege": [beleg()], "gilt_auch_fuer": [link],
                   "namensliste": {"status": "vollstaendig", "belege": [beleg()]}}
            self.stelle["hat_regeltypen"] = [typ]
            self.check(self.stelle)
            self.check({**self.regel, "gilt_fuer": [ziel("bs1")], "gilt_nicht_fuer": [ziel("bs2")]})
            with self.assertRaisesRegex(ValueError, "bereits"):
                self.check({**self.regel, "gilt_fuer": [ziel("bs2"), ziel("bs1")]})
            self.check({**self.regel, "regeltyp": "dienstvereinbarung", "gilt_fuer": [ziel("bs1"), ziel("bs2")]})

    def test_status_und_tarifgebiet(self):
        status = {**self.regel, "heutige_geltung": "gilt noch", "heutige_geltung.belege": [beleg()]}
        with self.assertRaisesRegex(ValueError, "bestaetigt_am"):
            self.check(status)
        self.check({**status, "heutige_geltung.bestaetigt_am": "2025-01-01"})
        tarif = {**self.regel, "regeltyp": "tarifvertrag"}
        with self.assertRaisesRegex(ValueError, "tarifgebiet"):
            self.check(tarif)
        self.check({**tarif, "tarifgebiet": [{"gebiet": "Hamburg", "belege": [beleg()]}]})

    def test_dokumente(self):
        data, _ = lesen_md("""---
dokumente:
  - dokument_id: r1-d001
    bezeichnung: Original
    transkription: Test
    transkription_zuletzt_geprueft_am: 2025-01-01
    belege:
      - fundstelle: https://fragdenstaat.de/dokumente/1-test/
        abrufdatum: 2025-01-01
        bemerkung: Seite 1
---
""")
        self.check({**self.regel, **data})
        data["dokumente"][0]["dokument_id"] = "r2-d001"
        with self.assertRaisesRegex(ValueError, "dokument_id"):
            self.check({**self.regel, **data})
