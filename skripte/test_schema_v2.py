import unittest
from copy import deepcopy
from pathlib import Path

from schema_v2 import pruefen_v2, schema_laden, stellentypen_doku_pruefen, trifft_geltungsauswahl_zu

URL="https://fragdenstaat.de/anfrage/test/"
BELEG={"fundstelle":URL,"abrufdatum":"2020-01-01","bemerkung":"Fund in § 1."}

class NeueForm(unittest.TestCase):
    def setUp(self):
        self.schema=schema_laden((Path(__file__).resolve().parents[1]/"PRUEFSCHEMA-V2.json").read_text())
        self.stelle={"stellen_id":"bs1","name":"Stelle","name.fundstelle":URL,
                     "name.abrufdatum":"2020-01-01","name.bemerkung":"Behördenprofil.",
                     "hat_regeltypen":[{"regeltyp":"dienstvereinbarung",**BELEG,
                                    "gilt_auch_fuer":[{"stellen_id":"bs2",**BELEG}]}]}
        self.rule={"dokument_id":"r1","regeltyp":"dienstvereinbarung","titel":"Regel",
                   "gilt_fuer":[{"stellen_id":"bs1",**BELEG}],
                   "gilt_nicht_fuer":[{"stellen_id":"bs2",**BELEG}]}
        for field in ("titel","regeltyp"):
            self.rule.update({field+"."+k:v for k,v in BELEG.items()})

    def pruefe(self, data, typ, alt=None):
        pruefen_v2(data, alt or {}, typ, self.schema, {"dienstvereinbarung":"vereinbarung"},
                   url_ok=lambda u:u.startswith("https://"), stelle_ok={"bs1","bs2"}.__contains__,
                   regel_ok={"r1","r2"}.__contains__, read_stelle=lambda x:self.stelle)

    def test_stelle_und_regel_mit_ausnahme(self):
        self.pruefe(self.stelle,"stelle")
        self.pruefe(self.rule,"regel")

    def test_unbekannte_tiefe_felder(self):
        self.stelle["hat_regeltypen"][0]["gilt_auch_fuer"][0]["quelle_alt"]=URL
        with self.assertRaisesRegex(ValueError,"nicht im Prüfschema"):
            self.pruefe(self.stelle,"stelle")

    def test_erlaubte_felder_werden_dynamisch_aus_dem_schema_gelesen(self):
        self.schema["stelle"]["felder"]["neues_feld"] = "text"
        self.schema["regel"]["felder"]["neues_feld"] = "text"
        self.stelle["neues_feld"] = "Wert"
        self.rule["neues_feld"] = "Wert"
        self.pruefe(self.stelle, "stelle")
        self.pruefe(self.rule, "regel")

    def test_neuer_beleg_ohne_datum(self):
        del self.stelle["hat_regeltypen"][0]["gilt_auch_fuer"][0]["abrufdatum"]
        with self.assertRaisesRegex(ValueError,"Abrufdatum"):
            self.pruefe(self.stelle,"stelle")

    def test_altbeleg_ohne_datum(self):
        del self.rule["titel.abrufdatum"]
        self.pruefe(self.rule,"regel",{"titelquelle":{"url":URL}})

    def test_ausnahme_ohne_weitergeltung(self):
        self.stelle["hat_regeltypen"][0]["gilt_auch_fuer"]=[]
        with self.assertRaisesRegex(ValueError,"sonst erfasste"):
            self.pruefe(self.rule,"regel")

    def test_unbelegte_regeltypen_sind_kein_datenfeld_mehr(self):
        self.stelle["regeltypen_unbelegt"] = [{"regeltyp": "dienstvereinbarung"}]
        with self.assertRaisesRegex(ValueError, "regeltypen_unbelegt.*nicht im Prüfschema"):
            self.pruefe(self.stelle, "stelle")

    def test_fehlender_typ_erlaubt_keine_weitergeltung(self):
        del self.stelle["hat_regeltypen"]
        with self.assertRaisesRegex(ValueError, "sonst erfasste"):
            self.pruefe(self.rule, "regel")

    def test_belegpflicht_an_regeldokument_bleibt_bestehen(self):
        del self.rule["regeltyp.fundstelle"]
        with self.assertRaisesRegex(ValueError, "regeltyp: Fundstelle"):
            self.pruefe(self.rule, "regel")

    def test_title_only_not_automatically_valid(self):
        del self.rule["gilt_fuer"]
        del self.rule["gilt_nicht_fuer"]
        self.pruefe(self.rule,"regel")

    def test_copy_path_is_not_a_filename(self):
        self.rule["volltext.link_zum_dokument_im_repo"]="../archiv/original.pdf"
        with self.assertRaisesRegex(ValueError,"kein Pfad"):
            self.pruefe(self.rule,"regel")

    def test_transkribierte_anlage_braucht_beleg(self):
        self.rule["anlagen"]=[{"bezeichnung":"Anlage 1","transkriptionsstatus":"vollstaendig"}]
        with self.assertRaisesRegex(ValueError,"Fundstelle"):
            self.pruefe(self.rule,"regel")


class Regelbeziehungen(unittest.TestCase):
    def setUp(self):
        self.schema = schema_laden((Path(__file__).resolve().parents[1] / "PRUEFSCHEMA-V2.json").read_text())
        self.mapping = {"dienstvereinbarung": "vereinbarung", **self.schema["regeltypen"]}
        self.rule = {"dokument_id": "r1", "regeltyp": "ergaenzung", "titel": "Ergänzung"}
        for field in ("titel", "regeltyp"):
            self.rule.update({f"{field}.{key}": val for key, val in BELEG.items()})
        self.target = {"dokument_id": "r2", **BELEG}

    def validate(self, old=None):
        pruefen_v2(self.rule, old or {}, "regel", self.schema, self.mapping,
                   url_ok=lambda u: u.startswith("https://"), stelle_ok=lambda x: False,
                   regel_ok={"r1", "r2", "r3"}.__contains__)

    def test_ergaenzung_braucht_mindestens_eine_hauptregel(self):
        self.assertEqual(self.mapping["ergaenzung"], "vereinbarung")
        for value in (None, []):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "mindestens eine Hauptregel"):
                if value is not None:
                    self.rule["ergaenzt"] = value
                self.validate()

    def test_mehrere_hauptregeln_mit_eigenen_anlagen_und_gueltigkeit(self):
        self.rule["ergaenzt"] = [self.target, {**self.target, "dokument_id": "r3"}]
        self.rule["anlagen"] = [{"bezeichnung": "Anlage 1", **BELEG}]
        self.rule["inkrafttreten"] = "2020-02-01"
        self.rule.update({f"inkrafttreten.{key}": val for key, val in BELEG.items()})
        self.validate()

    def test_ergaenzt_bei_anderen_regeltypen_verboten(self):
        for rows in ([], [self.target]):
            self.rule.update(regeltyp="dienstvereinbarung", ergaenzt=rows)
            with self.subTest(rows=rows), self.assertRaisesRegex(ValueError, "Nur beim Regeltyp ergaenzung"):
                self.validate()

    def test_vorlaeufiger_regeltyp_nicht_erlaubt(self):
        self.rule.update(regeltyp="ergaenzungsvereinbarung", ergaenzt=[self.target])
        with self.assertRaisesRegex(ValueError, "Nicht im Prüfschema dokumentierter Regeltyp"):
            self.validate()

    def test_beleg_je_hauptregel_auch_bei_bekannter_quelle(self):
        for key in BELEG:
            with self.subTest(key=key):
                self.rule["ergaenzt"] = [{k: v for k, v in self.target.items() if k != key}]
                with self.assertRaisesRegex(ValueError, "ergaenzt"):
                    self.validate(old={"titel.fundstelle": URL})

    def test_doppelte_fehlende_und_eigene_hauptregel(self):
        for targets in ([self.target, self.target], [{"dokument_id": "r9", **BELEG}],
                        [{"dokument_id": "r1", **BELEG}], [dict(BELEG)]):
            with self.subTest(targets=targets), self.assertRaisesRegex(ValueError, "ergaenzt"):
                self.rule["ergaenzt"] = targets
                self.validate()

    def test_beziehung_zu_ist_nicht_im_schema(self):
        self.rule.update(ergaenzt=[self.target], beziehung_zu=[{"typ": "aendert", **self.target}])
        with self.assertRaisesRegex(ValueError, "beziehung_zu"):
            self.validate()


class RegelbeziehungenImPullRequest(unittest.TestCase):
    def setUp(self):
        import shutil
        import tempfile
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        repo = Path(__file__).resolve().parents[1]
        for name in ("DATENFELDER.md", "PRUEFSCHEMA-V2.json"):
            shutil.copyfile(repo / name, self.root / name)
        self.git("init", "-q")
        self.regel("r2", "dienstvereinbarung")
        self.regel("r3", "dienstvereinbarung")
        self.commit()

    def git(self, *args):
        import subprocess
        return subprocess.check_output(["git", "-C", str(self.root), *args], text=True)

    def commit(self):
        self.git("add", "-A")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.org",
                 "commit", "-qm", "Fixture")

    def regel(self, rid, typ, **extra):
        import yaml
        path = self.root / "Vereinbarungen" / rid / "dokument.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        meta = {"dokument_id": rid, "titel": f"Test {rid}", "regeltyp": typ, **extra}
        for field in ("titel", "regeltyp"):
            meta.update({f"{field}.{key}": val for key, val in BELEG.items()})
        path.write_text("---\n" + yaml.safe_dump(meta, allow_unicode=True) + "---\n", encoding="utf-8")
        return path

    def test_check_erzeugt_einen_json_datensatz_mit_beiden_hauptregeln(self):
        import json
        from neue_regeln import pruefen
        rows = [{"dokument_id": target, **BELEG} for target in ("r2", "r3")]
        stelle = self.root / "Stellen/00001-00400/bs1.md"
        stelle.parent.mkdir(parents=True)
        stelle.write_text("---\nstellen_id: bs1\nname: Beispiel\n---\n")
        self.commit()  # unveränderte Bestandsstelle braucht noch keine Stellenart
        self.regel("r1", "ergaenzung", ergaenzt=rows, **{
            "gilt_fuer": [{"stellen_id": "bs1", "belege": [BELEG]}],
            "heutige_geltung": "gilt noch", "heutige_geltung.bestaetigt_am": "2020-01-01",
            "heutige_geltung.belege": [BELEG],
        })
        self.git("add", "-A")
        result = pruefen(self.root, "HEAD")
        self.assertEqual(len(result), 1)
        data = json.loads(next(iter(result.values())))["metadaten"]
        self.assertEqual(data["art"], "vereinbarung")
        self.assertEqual(data["ergaenzt"], rows)

    def test_referenzierte_hauptregel_kann_nicht_verschwinden(self):
        from neue_regeln import Formatfehler, pruefen
        self.regel("r1", "ergaenzung", ergaenzt=[{"dokument_id": "r2", **BELEG}])
        self.commit()
        self.git("rm", "-q", "Vereinbarungen/r2/dokument.md")
        with self.assertRaisesRegex(Formatfehler, "ergaenzt verweist weiterhin.*r2"):
            pruefen(self.root, "HEAD")


class BelegterRegeltypStatus(unittest.TestCase):
    def setUp(self):
        self.schema = schema_laden((Path(__file__).resolve().parents[1] / "PRUEFSCHEMA-V2.json").read_text())
        self.mapping = {"dienstvereinbarung": "vereinbarung", "rahmendienstvereinbarung": "vereinbarung",
                        "dienstanweisung": "weisung",
                        **self.schema["regeltypen"]}
        self.stelle = {"stellen_id": "bs1", "name": "Stelle",
                       **{f"name.{k}": value for k, value in BELEG.items()}}
        self.positiv = {"regeltyp": "dienstvereinbarung", **BELEG}
        self.negativ = {"regeltyp": "rahmendienstvereinbarung", **BELEG}

    def pruefe(self, old=None):
        pruefen_v2(self.stelle, old or {}, "stelle", self.schema, self.mapping,
                   url_ok=lambda u: u.startswith("https://"), stelle_ok={"bs2"}.__contains__,
                   regel_ok=lambda _: False)

    def test_drei_statuswerte_ohne_gespeichertes_unbekannt(self):
        from schema_v2 import regeltyp_status
        self.stelle.update(hat_regeltypen=[self.positiv], hat_regeltypen_nicht=[self.negativ])
        self.pruefe()
        self.assertEqual(regeltyp_status(self.stelle, "dienstvereinbarung"), "gilt")
        self.assertEqual(regeltyp_status(self.stelle, "rahmendienstvereinbarung"), "gilt_nicht")
        self.assertEqual(regeltyp_status(self.stelle, "dienstanweisung"), "unbekannt")
        self.assertEqual(regeltyp_status(self.stelle, "hausordnung"), "unbekannt")

    def test_fruehere_stellenliste_und_auswahl_sind_nicht_erlaubt(self):
        self.stelle["regeltypen"] = [self.positiv]
        with self.assertRaisesRegex(ValueError, "stelle.regeltypen: nicht im Prüfschema"):
            self.pruefe()
        del self.stelle["regeltypen"]
        self.stelle["hat_regeltypen"] = [{
            **self.positiv,
            "gilt_auch_fuer": [{"auswahl": {"regeltypen.regeltyp": "dienstvereinbarung"}, **BELEG}],
        }]
        with self.assertRaisesRegex(ValueError, "regeltypen.regeltyp: nicht im Prüfschema"):
            self.pruefe()

    def test_gleicher_typ_nicht_in_beiden_listen(self):
        self.stelle.update(hat_regeltypen=[self.positiv], hat_regeltypen_nicht=[self.positiv])
        with self.assertRaisesRegex(ValueError, "zugleich gelten und nicht gelten"):
            self.pruefe()

    def test_negativbeleg_braucht_fundstelle_datum_und_bemerkung(self):
        for key in BELEG:
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "hat_regeltypen_nicht"):
                self.stelle["hat_regeltypen_nicht"] = [
                    {k: v for k, v in self.negativ.items() if k != key}]
                self.pruefe(old=self.stelle)

    def test_keine_namensliste_oder_weitergeltung_am_negativen_eintrag(self):
        for key in ("namensliste", "gilt_auch_fuer"):
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, key):
                self.stelle["hat_regeltypen_nicht"] = [{**self.negativ, key: []}]
                self.pruefe()

    def test_doppelte_negativbelege(self):
        self.stelle["hat_regeltypen_nicht"] = [self.negativ] * 2
        with self.assertRaisesRegex(ValueError, "doppelt"):
            self.pruefe()

    def test_auswahl_zaehlt_nur_positivbelege(self):
        self.stelle.update(hat_regeltypen=[self.positiv], hat_regeltypen_nicht=[self.negativ])
        key = "hat_regeltypen.regeltyp"
        self.assertTrue(trifft_geltungsauswahl_zu({key: self.positiv["regeltyp"]}, self.stelle, bool))
        self.assertFalse(trifft_geltungsauswahl_zu({key: self.negativ["regeltyp"]}, self.stelle, bool))

    def test_weitergeltung_mit_neuer_positivliste_bleibt_lesbar(self):
        stelle = {"hat_regeltypen": [{**self.positiv, "gilt_auch_fuer": [{"stellen_id": "bs2", **BELEG}]}]}
        regel = {"dokument_id": "r1", "titel": "Regel", "regeltyp": "dienstvereinbarung",
                 "gilt_fuer": [{"stellen_id": "bs1", **BELEG}],
                 "gilt_nicht_fuer": [{"stellen_id": "bs2", **BELEG}],
                 **{f"{f}.{k}": v for f in ("titel", "regeltyp") for k, v in BELEG.items()}}
        pruefen_v2(regel, {}, "regel", self.schema, self.mapping, url_ok=bool,
                   stelle_ok=lambda _: True, regel_ok=lambda _: False, read_stelle=lambda _: stelle)


class Hausanordnung(unittest.TestCase):
    def test_hausanordnung_als_regel_und_regeltyp_einer_stelle(self):
        schema = schema_laden((Path(__file__).resolve().parents[1] / "PRUEFSCHEMA-V2.json").read_text())
        mapping = schema["regeltypen"]
        self.assertEqual(mapping["hausanordnung"], "weisung")
        opts = dict(url_ok=lambda u: u.startswith("https://"), stelle_ok=lambda x: True, regel_ok=lambda x:True)
        rule = {"dokument_id": "r1", "regeltyp": "hausanordnung", "titel": "Hausanordnung"}
        for k in ("titel", "regeltyp"):
            rule.update({f"{k}.{part}": val for part, val in BELEG.items()})
        pruefen_v2(rule, {}, "regel", schema, mapping, **opts)
        place = {"stellen_id": "bs1", "name": "Stelle", "hat_regeltypen": [{"regeltyp": "hausanordnung", **BELEG}]}
        place.update({f"name.{part}": val for part, val in BELEG.items()})
        pruefen_v2(place, {}, "stelle", schema, mapping, **opts)
        del place["hat_regeltypen"][0]["abrufdatum"]
        with self.assertRaisesRegex(ValueError, "Abrufdatum"):
            pruefen_v2(place, {}, "stelle", schema, mapping, **opts)


class Belehrungsinhalte(unittest.TestCase):
    def test_eigener_weisungstyp_mit_beleg(self):
        schema = schema_laden((Path(__file__).resolve().parents[1] / "PRUEFSCHEMA-V2.json").read_text())
        mapping = schema["regeltypen"]
        self.assertEqual(mapping["belehrungsinhalte"], "weisung")
        rule = {"dokument_id": "r1", "regeltyp": "belehrungsinhalte", "titel": "Belehrungsinhalte"}
        for k in ("titel", "regeltyp"):
            rule.update({f"{k}.{part}": val for part, val in BELEG.items()})
        opts = dict(url_ok=lambda u: u.startswith("https://"), stelle_ok=lambda x: True, regel_ok=lambda x: True)
        pruefen_v2(rule, {}, "regel", schema, mapping, **opts)
        del rule["regeltyp.fundstelle"]
        with self.assertRaisesRegex(ValueError, "regeltyp: Fundstelle"):
            pruefen_v2(rule, {}, "regel", schema, mapping, **opts)



class SchleswigHolsteinParagraf59(unittest.TestCase):
    def test_eigener_vereinbarungstyp_mit_beleg(self):
        schema = schema_laden((Path(__file__).resolve().parents[1] / "PRUEFSCHEMA-V2.json").read_text())
        mapping = schema["regeltypen"]
        typ = "schleswig_holstein_regelung_paragraf_59"
        self.assertEqual(mapping[typ], "vereinbarung")
        self.assertNotEqual(typ, "rahmendienstvereinbarung")
        self.assertNotEqual(typ, "hamburger_regelung_paragraf_93")
        rule = {"dokument_id": "r1", "regeltyp": typ, "titel": "Vereinbarung nach § 59 MBG Schleswig-Holstein"}
        for k in ("titel", "regeltyp"):
            rule.update({f"{k}.{part}": val for part, val in BELEG.items()})
        schema["quellendomains"].append("schleswig-holstein.de")
        rule["regeltyp.fundstelle"] = (
            "https://verkuendungsportal.schleswig-holstein.de/home/amtsblatt/"
            "ab_veroeffentlichungen/2025/09_September/2025-335"
        )
        opts = dict(url_ok=lambda u: u.startswith("https://"), stelle_ok=lambda x: True, regel_ok=lambda x: True)
        pruefen_v2(rule, {}, "regel", schema, mapping, **opts)
        del rule["regeltyp.fundstelle"]
        with self.assertRaisesRegex(ValueError, "regeltyp: Fundstelle"):
            pruefen_v2(rule, {}, "regel", schema, mapping, **opts)



class StellenartUndZustaendigkeit(unittest.TestCase):
    def setUp(self):
        self.schema = schema_laden((Path(__file__).resolve().parents[1] / "PRUEFSCHEMA-V2.json").read_text())
        self.mapping = {"dienstvereinbarung": "vereinbarung"}
        self.typ = {"bezeichnung": "Landesbehörde", **BELEG}
        self.place = {"stellen_id": "bs2", "name": "Landesamt", "ist_eine": [self.typ],
                      "fragdenstaat": {"jurisdiction": {"id": 16, "name": "Schleswig-Holstein"}}}
        self.place.update({"name." + k: v for k, v in BELEG.items()})
        self.selector = {"ist_eine": "Landesbehörde", "fragdenstaat.jurisdiction": "Schleswig-Holstein"}
        self.row = {"auswahl": self.selector, **BELEG}
        self.holder = {**self.place, "stellen_id": "bs1",
                       "hat_regeltypen": [{"regeltyp": "dienstvereinbarung", **BELEG,
                                       "gilt_auch_fuer": [self.row]}]}
        self.rule = {"dokument_id": "r1", "titel": "Vereinbarung", "regeltyp": "dienstvereinbarung",
                     "gilt_fuer": [{"stellen_id":"bs1", **BELEG}]}
        for k in ("titel", "regeltyp"):
            self.rule.update({f"{k}.{part}": val for part, val in BELEG.items()})
        self.opts = dict(url_ok=lambda u: u.startswith("https://"),
                         stelle_ok=lambda x: x in {"bs1", "bs2"}, regel_ok=lambda _: False,
                         read_stelle=lambda x: self.place if x == "bs2" else self.holder if x == "bs1" else {})

    def test_behoerdentyp_als_auswahl(self):
        feld = "fragdenstaat.classification.id"
        self.place["fragdenstaat"].update(id=50361, classification={"id": 330, "name": "Agentur für Arbeit"})
        self.row["auswahl"] = {feld: 330}
        links = self.holder["hat_regeltypen"][0]["gilt_auch_fuer"]
        links.append({"auswahl": {feld: 331}, **BELEG})
        def check():
            pruefen_v2(self.holder, {}, "stelle", self.schema, self.mapping, **self.opts)
        check()
        for value in [330, "330", 0, True]:
            links[1]["auswahl"][feld] = value
            with self.assertRaises(ValueError):
                check()
        links.pop()
        del self.place["fragdenstaat"]["classification"]["name"]
        with self.assertRaisesRegex(ValueError, "classification"):
            check()

    def test_stellentypen_doku_stimmt_mit_schema_ueberein(self):
        doc = (Path(__file__).resolve().parents[1] / "DATENFELDER.md").read_text(encoding="utf-8")
        stellentypen_doku_pruefen(doc, self.schema)
        stellentypen_doku_pruefen(doc.replace("`GmbH` |", "`GmbH`       |"), self.schema)
        with self.assertRaisesRegex(ValueError, "Zulässige Stellentypen"):
            stellentypen_doku_pruefen(doc.replace("| `Polizeidirektion` |", "| `Sonstiges` |"), self.schema)

    def test_polizeidirektion_und_ebene_brauchen_je_einen_beleg(self):
        self.place["ist_eine"] = [
            {"bezeichnung": "Untere Landesbehörde", **BELEG},
            {"bezeichnung": "Polizeidirektion", **BELEG},
        ]
        pruefen_v2(self.place, {}, "stelle", self.schema, self.mapping, **self.opts)
        del self.place["ist_eine"][1]["fundstelle"]
        with self.assertRaisesRegex(ValueError, r"ist_eine\[2\]: Fundstelle"):
            pruefen_v2(self.place, {}, "stelle", self.schema, self.mapping, **self.opts)

    def test_unbekannter_stellentyp_nur_als_unveraenderter_altwert(self):
        alt = deepcopy(self.place)
        alt["ist_eine"][0]["bezeichnung"] = "Alte Sonderbezeichnung"
        edited = deepcopy(alt)
        edited["name"] += " (neuer Name)"
        pruefen_v2(edited, alt, "stelle", self.schema, self.mapping, **self.opts)
        with self.assertRaisesRegex(ValueError, "Nicht dokumentierter Stellentyp"):
            pruefen_v2(edited, {}, "stelle", self.schema, self.mapping, **self.opts)
        edited["ist_eine"][0]["bezeichnung"] = "polizeidirektion"
        with self.assertRaisesRegex(ValueError, "Nicht dokumentierter Stellentyp"):
            pruefen_v2(edited, alt, "stelle", self.schema, self.mapping, **self.opts)

    def test_neues_auswahlkriterium_nutzt_dieselben_stellentypen(self):
        self.selector["ist_eine"] = "Polizeidirektion"
        pruefen_v2(self.holder, {}, "stelle", self.schema, self.mapping, **self.opts)
        self.selector["ist_eine"] = "Alte Auswahlbezeichnung"
        legacy = deepcopy(self.holder)
        with self.assertRaisesRegex(ValueError, r"auswahl.ist_eine: Nicht dokumentierter Stellentyp"):
            pruefen_v2(self.holder, {}, "stelle", self.schema, self.mapping, **self.opts)
        pruefen_v2(self.holder, legacy, "stelle", self.schema, self.mapping, **self.opts)

    def test_art_liste_verlangt_einzelbelege(self):
        pruefen_v2(self.place, {}, "stelle", self.schema, self.mapping, **self.opts)
        self.place["ist_eine"].append({"bezeichnung": " landesbehörde ", **BELEG})
        with self.assertRaisesRegex(ValueError, "doppelt"):
            pruefen_v2(self.place, {}, "stelle", self.schema, self.mapping, **self.opts)
        self.place["ist_eine"].pop()
        del self.typ["abrufdatum"]
        with self.assertRaisesRegex(ValueError, "Abrufdatum"):
            pruefen_v2(self.place, {}, "stelle", self.schema, self.mapping, **self.opts)

    def test_beide_kriterien_und_nur_exakte_werte(self):
        match = lambda place: trifft_geltungsauswahl_zu(self.selector, place, self.opts["url_ok"])
        self.assertTrue(match(self.place))
        self.assertTrue(match({**self.place, "fragdenstaat": {"jurisdiction": "schleswig-holstein"}}))
        for bad in [{"fragdenstaat": {"jurisdiction": {"name": "Hamburg"}}},
                    {"fragdenstaat": {}}, {"ist_eine": [{"bezeichnung": "Landesbehörde"}]},
                    {"ist_eine": [{"bezeichnung": "Gericht", **BELEG}]},
                    {"ist_eine": [{"bezeichnung": "keine Landesbehörde", **BELEG}]},
                    {"ist_eine": ["Landesbehörde"]}, {"ist_eine": None}]:
            self.assertFalse(match({**self.place, **bad}))

    def test_alternative_zur_id_und_mindestens_ein_kriterium(self):
        check = lambda: pruefen_v2(self.holder, {}, "stelle", self.schema, self.mapping, **self.opts)
        check()
        self.row["stellen_id"] = "bs2"
        with self.assertRaisesRegex(ValueError, "genau eine"):
            check()
        del self.row["stellen_id"]
        del self.selector["fragdenstaat.jurisdiction"]
        check()
        self.selector.clear()
        with self.assertRaisesRegex(ValueError, "mindestens ein"):
            check()

    def test_feldbeschraenkungen_und_eindeutigkeit(self):
        check = lambda: pruefen_v2(self.holder, {}, "stelle", self.schema, self.mapping, **self.opts)
        for field in ("name", "wikidata.P31", "fragdenstaat.parent", "namensliste.status", "regeltypen_unbelegt"):
            with self.subTest(field=field):
                self.selector[field] = "Beispiel"
                with self.assertRaisesRegex(ValueError, "nicht im Prüfschema"):
                    check()
                del self.selector[field]
        self.holder["hat_regeltypen"][0]["gilt_auch_fuer"].append(
            {"auswahl": {"fragdenstaat.jurisdiction":"schleswig-holstein", "ist_eine":" landesbehörde "}, **BELEG})
        with self.assertRaisesRegex(ValueError, "doppelt"):
            check()

    def test_fachwerte_und_keine_ableitung_bei_unbekanntem_regeltyp(self):
        selection = {"ist_eine": "Landesbehörde", "tarifbereiche.tarifbereich":"Beispiel",
                     "hat_regeltypen.regeltyp": "dienstvereinbarung"}
        candidate = {**self.place,
                     "tarifbereiche":[{"tarifbereich":"Beispiel", **BELEG}],
                     "hat_regeltypen_nicht":[{"regeltyp":"dienstanweisung", **BELEG}]}
        match = lambda: trifft_geltungsauswahl_zu(selection, candidate, self.opts["url_ok"])
        self.assertFalse(match())
        candidate["hat_regeltypen"]=[{"regeltyp":"dienstvereinbarung", **BELEG}]
        self.assertTrue(match())
        candidate["ist_eine"] = []
        self.assertFalse(match())
        self.assertFalse(trifft_geltungsauswahl_zu(
            {"name": "Landesamt"}, self.place, self.opts["url_ok"]))

    def test_nur_passender_regeltyp_und_ausnahmen(self):
        self.rule["gilt_nicht_fuer"] = [{"stellen_id": "bs2", **BELEG}]
        pruefen_v2(self.rule, {}, "regel", self.schema, self.mapping, **self.opts)
        self.rule["gilt_nicht_fuer"][0]["stellen_id"] = "bs1"
        with self.assertRaisesRegex(ValueError, "nur weitere"):
            pruefen_v2(self.rule, {}, "regel", self.schema, self.mapping, **self.opts)
        self.rule["gilt_nicht_fuer"][0]["stellen_id"] = "bs2"
        self.place["ist_eine"] = []
        with self.assertRaisesRegex(ValueError, "nur weitere"):
            pruefen_v2(self.rule, {}, "regel", self.schema, self.mapping, **self.opts)
        self.place["ist_eine"] = [self.typ]
        self.holder["hat_regeltypen"][0]["regeltyp"] = "tarifvertrag"
        with self.assertRaisesRegex(ValueError, "nur weitere"):
            pruefen_v2(self.rule, {}, "regel", self.schema, self.mapping, **self.opts)

    def test_regel_selbst_nimmt_keine_auswahl(self):
        self.rule["gilt_fuer"] = [self.row]
        with self.assertRaisesRegex(ValueError, "nicht im Prüfschema"):
            pruefen_v2(self.rule, {}, "regel", self.schema, self.mapping, **self.opts)

    def test_auswahl_braucht_eigenen_beleg_und_datum(self):
        for field in ("fundstelle", "abrufdatum"):
            value = self.row.pop(field)
            with self.assertRaisesRegex(ValueError, "Fundstelle|Abrufdatum"):
                pruefen_v2(self.holder, self.holder, "stelle", self.schema, self.mapping, **self.opts)
            self.row[field] = value

    def test_organisatorische_zuordnung_hat_eigenen_beleg_und_interne_ziel_id(self):
        def check():
            pruefen_v2(self.place, self.place, "stelle", self.schema, self.mapping, **self.opts)
        self.typ["bezeichnung"] = "Untere Landesbehörde"
        ref = {"stellen_id": "bs1", "beziehungsart": "geschaeftsbereich", **BELEG}
        self.typ["zugeordnet_zu"] = [ref]
        check()
        for field in ("fundstelle", "abrufdatum", "bemerkung"):
            v = ref.pop(field)
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "zugeordnet_zu"):
                check()
            ref[field] = v
        for bad in ("bs2", "bs999"):
            ref["stellen_id"] = bad
            with self.subTest(id=bad), self.assertRaisesRegex(ValueError, "zugeordnet_zu"):
                check()
        ref["stellen_id"] = "bs1"
        self.typ["zugeordnet_zu"].append(dict(ref))
        with self.assertRaisesRegex(ValueError, "doppelt"):
            check()

    def test_organisatorische_zuordnung_zu_fragdenstaat_zustaendigkeit(self):
        def check():
            pruefen_v2(self.place, {}, "stelle", self.schema, self.mapping, **self.opts)
        ref = {"fragdenstaat.jurisdiction": "Schleswig-Holstein", "beziehungsart": "zugehoerigkeit", **BELEG}
        self.typ["zugeordnet_zu"] = [ref, {"stellen_id": "bs1", "beziehungsart": "nachordnung", **BELEG}]
        check()
        for bad in ({**ref, "stellen_id":"bs1"}, {**BELEG}, {**ref, "fragdenstaat.jurisdiction":"  "}):
            self.typ["zugeordnet_zu"] = [bad]
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "zugeordnet_zu"):
                check()
        self.typ["zugeordnet_zu"] = [ref, {**ref, "fragdenstaat.jurisdiction":" schleswig-holstein "}]
        with self.assertRaisesRegex(ValueError, "doppelt"):
            check()
        for field in ("fundstelle", "abrufdatum", "bemerkung"):
            self.typ["zugeordnet_zu"] = [{k:v for k,v in ref.items() if k != field}]
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "zugeordnet_zu"):
                check()

    def test_organisatorische_zuordnung_erzeugt_keine_regelgeltung(self):
        self.holder["ist_eine"] = [{**self.typ, "zugeordnet_zu":[{"stellen_id":"bs2", **BELEG}]}]
        self.holder["hat_regeltypen"] = []
        self.rule["gilt_nicht_fuer"] = [{"stellen_id":"bs2", **BELEG}]
        with self.assertRaisesRegex(ValueError, "nur weitere"):
            pruefen_v2(self.rule, {}, "regel", self.schema, self.mapping, **self.opts)


if __name__=="__main__":
    unittest.main()
