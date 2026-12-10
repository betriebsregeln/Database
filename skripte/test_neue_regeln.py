import json
import subprocess
import tempfile
import unittest
from pathlib import Path

import neue_regeln as app
from schema_testhilfe import klassischer_stand

class TranskriptionsdatumTest(unittest.TestCase):
    def test_gueltig_nur_mit_volltext_und_original(self):
        meta = {"haupttext_status": "transkribiert", "original": "https://example.org/doc.pdf",
                "transkription": {"zuletzt_geprueft_am": "2024-02-29"}}
        app.transkriptionsdatum_pruefen(meta, "Originaltext")
        app.transkriptionsdatum_pruefen({}, "")
        for ungueltig in (None, "2025-02-29", "2024-2-29", "gestern"):
            with self.assertRaisesRegex(app.Formatfehler, "JJJJ-MM-TT"):
                app.transkriptionsdatum_pruefen({**meta, "transkription": {"zuletzt_geprueft_am": ungueltig}}, "Text")
        for aenderung, inhalt in (({}, " "), ({"original": None}, "Text"), ({"haupttext_status": "teilweise_transkribiert"}, "Text")):
            with self.assertRaisesRegex(app.Formatfehler, "vollständig"):
                app.transkriptionsdatum_pruefen({**meta, **aenderung}, inhalt)


class NeueRegelnTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.git("init", "-q")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "user.name", "Test")
        schema = Path(__file__).resolve().parents[1] / "DATENFELDER.md"
        self.put("DATENFELDER.md", "".join(line for line in klassischer_stand(schema.read_text()).splitlines(keepends=True)
                                               if not line.startswith("| `feldbelege.felder`")))
        self.put("Stellen/00001-00400/bs62.md", "---\nstellen_id: bs62\nfragdenstaat_id: 85\n---\n")
        self.put("Vereinbarungen/r1/dokument.md", "---\ndokument_id: r1\nart: vereinbarung\n---\n")
        self.put("Vereinbarungen/r1/dokument.json", json.dumps({
            "schema_version": 1, "metadaten": {"dokument_id": "r1", "art": "vereinbarung"},
            "text_markdown": "", "bilder": []
        }))
        self.git("add", ".")
        self.git("commit", "-qm", "Ausgangsbestand")
        self.base = self.git("rev-parse", "HEAD").strip()

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.root), *args], text=True)

    def put(self, path, text):
        output = self.root / path
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(text)

    def rule(self, folder="Weisungen/r2", typ="dienstanweisung", extra="",
             identifier="r2", title="Neue Anweisung", certainty="unsicher", provider="bs62", default_scope=True):
        if default_scope and "gilt_fuer:" not in extra:
            extra += "gilt_fuer: [{stellen_id: bs62, begruendung: Geltung, fundstelle: https://example.org/regel.pdf}]\n"
        self.put(f"{folder}/dokument.md",
                 f"---\ndokument_id: {identifier}\ntitel: {title}\nregeltyp: {typ}\nregeltyp_sicherheit: {certainty}\n"
                 f"bereitgestellt_von: {provider}\n{extra}---\n\n## Text\n")
        self.git("add", ".")

    def zuordnung(self, number=62, fundstelle="https://example.org/regel.pdf#page=1", certainty="sicher"):
        self.rule(certainty=certainty, extra=(
            "regeltyp_beleg: {quelle: https://example.org/regel.pdf}\n"
            f"gilt_fuer: [{{stellen_id: bs{number}, begruendung: Stelle ausdrücklich erfasst, "
            f"fundstelle: '{fundstelle}', weitere_fundstellen: [https://example.org/behörde]}}]\n"
        ))

    def test_transkriptionspruefdatum_wird_an_markdown_text_geprueft(self):
        self.rule(extra="haupttext_status: transkribiert\noriginal: https://example.org/regel.pdf\n"
                        "transkription: {zuletzt_geprueft_am: '2026-12-10'}\n")
        result = app.pruefen(self.root, self.base)
        self.assertIn("2026-12-10", str(result))
        path = self.root / "Weisungen/r2/dokument.md"
        self.put("Weisungen/r2/dokument.md", path.read_text().replace("## Text\n", ""))
        with self.assertRaisesRegex(app.Formatfehler, "vollständig"):
            app.pruefen(self.root, self.base)

    def test_gruppe_prueft_felder_aus_main(self):
        record = ("---\ngruppen_id: g1\nname: Arbeitsgruppe\nart: organisationseinheit\n"
                  "quellen: [https://example.org/beleg]\n---\n\n# Arbeitsgruppe\n")
        self.put("Gruppen/g1.md", record)
        self.git("add", ".")
        self.assertEqual(app.pruefen(self.root, self.base), {})
        self.put("DATENFELDER.md", (self.root / "DATENFELDER.md").read_text()
                 .replace("`gruppen_id`,", "`gruppen_id`, `neues_feld`,"))
        self.put("Gruppen/g1.md", record.replace("art: organisationseinheit", "art: organisationseinheit\nneues_feld: wert"))
        with self.assertRaisesRegex(app.Formatfehler, "Gruppen/g1.md:.*neues_feld"):
            app.pruefen(self.root, self.base)

    def test_neues_gruppenfeld_wird_nach_doku_freigabe_dynamisch_erlaubt(self):
        p = self.root / "DATENFELDER.md"
        self.put("DATENFELDER.md", p.read_text().replace("`gruppen_id`,", "`gruppen_id`, `freigegebener_zusatz`,"))
        self.git("add", "DATENFELDER.md")
        self.git("commit", "-qm", "Dokumentiertes Feld auf main")
        approved = self.git("rev-parse", "HEAD").strip()
        self.put("Gruppen/g1.md", "---\ngruppen_id: g1\nname: Arbeitsgruppe\nart: organisationseinheit\n"
                 "quellen: [https://example.org/beleg]\nfreigegebener_zusatz: Nachweis\n---\n")
        self.git("add", "Gruppen/g1.md")
        self.assertEqual(app.pruefen(self.root, approved), {})

    def test_gruppen_id_muss_zur_datei_passen(self):
        self.put("Gruppen/g1.md", "---\ngruppen_id: g2\nname: Team\nart: organisationseinheit\nquellen: [https://example.org]\n---\n")
        self.git("add", ".")
        with self.assertRaisesRegex(app.Formatfehler, "gruppen_id muss"):
            app.pruefen(self.root, self.base)

    def test_dokumentations_pr_darf_feldtabelle_nicht_entfernen(self):
        p = self.root / "DATENFELDER.md"
        self.put("DATENFELDER.md", p.read_text().replace("### Feldpfade: Gruppe", "### Gruppenbeispiel"))
        with self.assertRaisesRegex(app.Formatfehler, "DATENFELDER.md:.*Gruppe"):
            app.pruefen(self.root, self.base)

    def test_unbekannte_neue_felder_in_regel(self):
        for contents, key in [
            ("extra_feld: null\n", "extra_feld"),
            ("regeltyp_beleg: {tipfehler: falsch}\n", r"regeltyp_beleg.tipfehler"),
            ("anlagen: [{nummer: '1', testfeld: falsch}]\n", r"anlagen\[1\].testfeld"),
            ("titel: {unbekannt: falsch}\n", "YAML-Schlüssel"),
        ]:
            with self.subTest(contents=contents):
                self.rule(extra=contents)
                with self.assertRaisesRegex(app.Formatfehler, key):
                    app.pruefen(self.root, self.base)

    def test_schema_nicht_im_selben_daten_pr_aufweichen(self):
        path = self.root / "DATENFELDER.md"
        self.put(path, path.read_text().replace("`dokument_id`,", "`dokument_id`, `neues_feld`,"))
        self.rule(extra="neues_feld: test\n")
        with self.assertRaisesRegex(app.Formatfehler, "neues_feld"):
            app.pruefen(self.root, self.base)

    def test_unbekanntes_feld_in_json_huelle(self):
        self.rule()
        self.put("Weisungen/r2/dokument.json", json.dumps({
            "metadaten": app.lesen_md((self.root / "Weisungen/r2/dokument.md").read_text())[0],
            "text_markdown": "## Text\n", "freies_feld": 42,
        }))
        self.git("add", ".")
        with self.assertRaisesRegex(app.Formatfehler, "freies_feld"):
            app.pruefen(self.root, self.base)

    def test_unbekannte_altfelder_nur_unveraendert_erlaubt(self):
        path = Path("Stellen/00001-00400/bs62.md")
        stelle = ("---\nstellen_id: bs62\nname: Alt\n"
                  "hat_regeltypen: [{regeltyp: dienstanweisung}]\n"
                  "altdaten: Erstimport\n---\n")
        self.put(path, stelle)
        self.git("commit", "-qam", "Altdaten")
        self.put(path, stelle.replace("name: Alt", "name: Neu"))
        self.assertIn(path, app.pruefen(self.root, "HEAD"))
        self.put(path, stelle.replace("altdaten: Erstimport", "altdaten: Geändert"))
        with self.assertRaisesRegex(app.Formatfehler, "altdaten"):
            app.pruefen(self.root, "HEAD")

    def test_namenslisten_schluessel_dynamisch_felder_darunter_nicht(self):
        path = Path("Stellen/00001-00400/bs63.md")
        source = ("---\nstellen_id: bs63\nhat_regeltypen: [{regeltyp: dienstvorschrift}]\n"
                  "namenslisten:\n  individuell:\n    regeltypen: [dienstvorschrift]\n"
                  "    nachweise:\n      dienstvorschrift: {alle_titel_bekannt: false}\n---\n")
        self.put(path, source)
        self.git("add", ".")
        self.assertEqual(app.pruefen(self.root, self.base), {})
        self.put(path, source.replace("alle_titel_bekannt: false", "alle_titel_bekannt: false, extra: ja"))
        with self.assertRaisesRegex(app.Formatfehler, r"namenslisten.individuell.nachweise.dienstvorschrift.extra"):
            app.pruefen(self.root, self.base)

    def test_geltung_ergaenzt_unbearbeitete_stelle_und_namensliste(self):
        path = Path("Stellen/00001-00400/bs62.md")
        self.zuordnung()
        out = app.pruefen(self.root, self.base)
        meta, _ = app.lesen_md(out[path])
        self.assertEqual(meta["hat_regeltypen"], [{
            "regeltyp": "dienstanweisung", "regeltyp_sicherheit": "sicher",
            "quelle": "https://example.org/regel.pdf#page=1",
            "bemerkung": "Abgeleitet aus der belegten Geltung von r2.",
        }])
        self.assertEqual(meta["namenslisten"]["dienstanweisungen"], {
            "regeltypen": ["dienstanweisung", "organisationsverfuegung"], "nachweise": {}
        })
        self.assertEqual(set(out), {path, Path("Weisungen/r2/dokument.md"), Path("Weisungen/r2/dokument.json")})
        for dest, content in out.items():
            self.put(dest, content)
        self.git("add", ".")
        self.assertEqual(app.pruefen(self.root, self.base, generated_ok=True), {})

    def test_zuordnung_ergaenzt_liste_ohne_expliziten_typ_zu_ueberschreiben(self):
        path = Path("Stellen/00001-00400/bs62.md")
        self.put(path, "---\nstellen_id: bs62\nfragdenstaat_id: 85\n"
                       "hat_regeltypen: [{regeltyp: dienstanweisung, regeltyp_sicherheit: unsicher}]\n---\n")
        self.git("commit", "-qam", "Redaktionelle Einstufung")
        self.zuordnung()
        meta, _ = app.lesen_md(app.pruefen(self.root, "HEAD")[path])
        self.assertEqual(meta["hat_regeltypen"], [{"regeltyp": "dienstanweisung", "regeltyp_sicherheit": "unsicher"}])
        self.assertIn("dienstanweisung", meta["namenslisten"]["dienstanweisungen"]["regeltypen"])

    def test_zuordnung_unsicher_oder_fehlender_beleg(self):
        path = Path("Stellen/00001-00400/bs62.md")
        self.zuordnung(certainty="unsicher")
        self.assertNotIn(path, app.pruefen(self.root, self.base))
        self.zuordnung(fundstelle="§ 2")
        with self.assertRaisesRegex(app.Formatfehler, "Fundstellen-Links"):
            app.pruefen(self.root, self.base)

    def test_zuordnung_braucht_eindeutige_stelle(self):
        self.zuordnung(number=86)
        with self.assertRaisesRegex(app.Formatfehler, "86.*keine eindeutige Stelle"):
            app.pruefen(self.root, self.base)
        for path in ("Stellen/00001-00400/bs63.md", "Stellen/00401-00800/bs63.md"):
            self.put(path, "---\nstellen_id: bs63\n---\n")
        self.git("add", ".")
        self.zuordnung(number=63)
        with self.assertRaisesRegex(app.Formatfehler, "bs63.*keine eindeutige Stelle"):
            app.pruefen(self.root, self.base)

    def test_neue_belegte_zuordnung_einer_bestehenden_regel(self):
        path = Path("Stellen/00001-00400/bs62.md")
        self.rule(certainty="sicher", extra="art: weisung\nregeltyp_beleg: {quelle: https://example.org/regel.pdf}\n", default_scope=False)
        self.git("commit", "-qm", "Regel im Bestand")
        doc = self.root / "Weisungen/r2/dokument.md"
        self.put("Weisungen/r2/dokument.md", doc.read_text().replace("Neue Anweisung", "Anderer Titel"))
        self.assertNotIn(path, app.pruefen(self.root, "HEAD"))
        self.put("Weisungen/r2/dokument.md", doc.read_text().replace("art: weisung", "art: weisung\n"
                 "gilt_fuer: [{stellen_id: bs62, begruendung: Geltung, fundstelle: https://example.org/a}]"))
        self.assertIn(path, app.pruefen(self.root, "HEAD"))

    def test_sichere_neue_regel_braucht_expliziten_beleg(self):
        for extra in ("", "regeltyp_beleg: {rechtsgrundlage: Test}\n",
                      "regeltyp_beleg: {quelle: ftp://example.org/pdf}\n",
                      "regeltyp_beleg: {art: dokument}\n"):
            self.rule(certainty="sicher", extra=extra)
            with self.assertRaisesRegex(app.Formatfehler, "sicher.*Link"):
                app.pruefen(self.root, self.base)
        for extra in ("regeltyp_beleg: {quelle: https://example.org/liste}\n",
                      "regeltyp_beleg: {art: dokument}\noriginal: https://example.org/regel.pdf\n"):
            self.rule(certainty="sicher", extra=extra)
            self.assertTrue(app.pruefen(self.root, self.base))

    def test_stelle_sicher_nur_mit_quelle_altstand_bleibt_erhalten(self):
        alt = {"hat_regeltypen": [{"regeltyp": "tarifvertrag", "regeltyp_sicherheit": "sicher"}]}
        self.assertTrue(app.stelle_synchronisieren(alt, alt))
        with self.assertRaisesRegex(app.Formatfehler, "tarifvertrag: sicher braucht"):
            app.stelle_synchronisieren({}, alt)
        for status, quelle in (("unsicher", None), ("sicher", "https://example.org/tarif.pdf#page=14")):
            neu = {"hat_regeltypen": [dict(alt["hat_regeltypen"][0], regeltyp_sicherheit=status, quelle=quelle)]}
            self.assertTrue(app.stelle_synchronisieren({}, neu))
        with self.assertRaisesRegex(app.Formatfehler, "sicher oder unsicher"):
            app.stelle_synchronisieren({}, {"hat_regeltypen": [{"regeltyp": "tarifvertrag", "regeltyp_sicherheit": "nicht_sicher"}]})

    def test_entfernter_regelbeleg_und_ungeaenderter_altstand(self):
        alt = {"regeltyp": "dienstanweisung", "regeltyp_sicherheit": "sicher"}
        app.regeltyp_nachweis_pruefen(dict(alt, titel="Neuer Titel"), alt)
        alt["regeltyp_beleg"] = {"quelle": "https://example.org/liste"}
        with self.assertRaisesRegex(app.Formatfehler, "sicher braucht"):
            app.regeltyp_nachweis_pruefen(dict(alt, regeltyp_beleg={}), alt)

    def test_new_stelle_requires_at_least_one_regeltyp(self):
        path = "Stellen/00001-00400/bs63.md"
        for value in ("", "hat_regeltypen: null\n", "hat_regeltypen: dienstvereinbarung\n", "hat_regeltypen: []\n"):
            self.put(path, f"---\nstellen_id: bs63\n{value}---\n")
            self.git("add", ".")
            with self.assertRaisesRegex(app.Formatfehler, r"bs63.md: hat_regeltypen"):
                app.pruefen(self.root, self.base)

    def test_list_added_for_new_stelle_and_unrelated_data_preserved(self):
        path = Path("Stellen/00001-00400/bs63.md")
        self.put(path, "---\nstellen_id: bs63\n# bleibt erhalten\nname: Beispiel\nhat_regeltypen:\n  - regeltyp: dienstvereinbarung\ntransparenzvorschriften: {vorschriften: []}\n---\nText\n")
        self.git("add", ".")
        output = app.pruefen(self.root, self.base)[path]
        self.assertIn("# bleibt erhalten", output)
        self.assertIn("transparenzvorschriften: {vorschriften: []}", output)
        meta, mark = app.lesen_md(output)
        self.assertEqual(mark[2], "Text\n")
        self.assertEqual(meta["namenslisten"]["dienstvereinbarungen"],
                         {"regeltypen": list(app.STANDARD_BUENDEL["dienstvereinbarungen"]), "nachweise": {}})
        self.put(path, output)
        self.git("add", ".")
        self.assertEqual(app.pruefen(self.root, self.base), {})

    def test_edited_stelle_requires_regeltyp_but_untouched_stelle_does_not(self):
        self.assertEqual(app.pruefen(self.root, self.base), {})
        self.put("Stellen/00001-00400/bs62.md", "---\nstellen_id: bs62\nname: Neu\n---\n")
        self.git("add", ".")
        with self.assertRaisesRegex(app.Formatfehler, "mindestens"):
            app.pruefen(self.root, self.base)

    def test_removed_rule_type_removes_its_list_only(self):
        a,b = ({"regeltyp": t} for t in ("dienstvereinbarung","betriebsvereinbarung"))
        lists = {"dienstvereinbarungen": {"alle_titel_bekannt": True},
                 "betriebsvereinbarungen": {"quelle": "belegt"},
                 "dienstvorschriften": {"bemerkung": "unverbundene Altliste"}}
        previous = {"hat_regeltypen": [a,b], "namenslisten": lists}
        result = app.stelle_synchronisieren(previous,{**previous,"hat_regeltypen":[b]})
        self.assertEqual(result["hat_regeltypen"], [b])
        group = result["namenslisten"]["dienstvereinbarungen"]
        self.assertEqual(group["regeltypen"], ["rahmendienstvereinbarung", "einzelrahmendienstvereinbarung"])
        self.assertEqual(group["nachweise"], {})
        self.assertEqual(result["namenslisten"]["betriebsvereinbarungen"]["nachweise"]["betriebsvereinbarung"], lists["betriebsvereinbarungen"])
        self.assertEqual(result["namenslisten"]["dienstvorschriften"]["nachweise"]["dienstvorschrift"], lists["dienstvorschriften"])

    def test_removed_list_removes_its_type_and_keeps_remaining_list(self):
        path = Path("Stellen/00001-00400/bs62.md")
        old = ("---\nstellen_id: bs62\nnamenslisten:\n  dienstvereinbarungen: {alle_titel_bekannt: true}\n"
               "  betriebsvereinbarungen: {quelle: Test}\nhat_regeltypen:\n"
               " - regeltyp: dienstvereinbarung\n - regeltyp: betriebsvereinbarung\nname: Beispiel\n---\nText\n")
        self.put(path,old)
        self.git("add", ".")
        self.git("commit", "-qm", "Bestand mit Namenslisten")
        base = self.git("rev-parse","HEAD").strip()
        self.put(path,old.replace("  dienstvereinbarungen: {alle_titel_bekannt: true}\n",""))
        self.git("add", ".")
        out = app.pruefen(self.root,base)[path]
        meta,mark = app.lesen_md(out)
        self.assertEqual(meta["hat_regeltypen"], [{"regeltyp":"betriebsvereinbarung"}])
        self.assertEqual(meta["namenslisten"]["betriebsvereinbarungen"]["nachweise"],
                         {"betriebsvereinbarung": {"quelle":"Test"}})
        self.assertEqual(meta["name"], "Beispiel")
        self.assertEqual(mark[2], "Text\n")

    def test_last_type_cannot_be_removed_and_custom_type_can_get_list(self):
        a = {"regeltyp":"§ 93 Hamburger Regelung"}
        old = {"hat_regeltypen":[a], "namenslisten":{"93_hamburger_regelung":{"quelle":"Test"}}}
        with self.assertRaisesRegex(app.Formatfehler, "mindestens"):
            app.stelle_synchronisieren(old,{"hat_regeltypen":[a],"namenslisten":{}})
        now = app.stelle_synchronisieren({},{"hat_regeltypen":[a]})
        self.assertIn("hamburger_regelung_paragraf_93", now["namenslisten"])

    def test_namenslisten_migration_conserves_scope_and_proof(self):
        proof = {"alle_titel_bekannt": True, "bekannt_seit": "2026-02-13", "quelle": "Test"}
        old = {"namenslisten": {"dienstvereinbarungen": proof, "dienstvorschriften": app.UNBEKANNTE_LISTE}}
        result = app.namenslisten_normalisieren(old)
        self.assertEqual(result["dienstvereinbarungen"]["nachweise"], {"dienstvereinbarung": proof})
        self.assertEqual(result["dienstvorschriften"], {"regeltypen": ["dienstvorschrift"], "nachweise": {}})
        self.assertEqual(app.namenslisten_normalisieren({"namenslisten": result}), result)

    def test_namenslisten_checks_explicit_members(self):
        for v in ({"regeltypen": []}, {"regeltypen": "dienstvereinbarung"},
                  {"regeltypen": ["dienstvereinbarung", "dienstvereinbarungen"]},
                  {"regeltypen": ["dienstvereinbarung"], "nachweise": {"erlass": {}}}):
            with self.assertRaises(app.Formatfehler):
                app.namenslisten_normalisieren({"namenslisten": {"dienstvereinbarungen": v}})


    def test_no_scope_and_removal_of_last_scope(self):
        self.rule(default_scope=False)
        with self.assertRaisesRegex(app.Formatfehler, "Mindestens eine belegte Stelle"):
            app.pruefen(self.root, self.base)
        self.zuordnung(certainty="unsicher", number=86)
        with self.assertRaisesRegex(app.Formatfehler, "keine eindeutige Stelle"):
            app.pruefen(self.root, self.base)
        self.rule()
        for path, data in app.pruefen(self.root, self.base).items():
            self.put(path, data)
        self.git("add", ".")
        self.git("commit", "-qm", "Regel mit Zuordnung")
        path = "Weisungen/r2/dokument.md"
        self.put(path, "".join(line for line in (self.root / path).read_text().splitlines(True)
                               if not line.startswith("gilt_fuer:")))
        with self.assertRaisesRegex(app.Formatfehler, "Mindestens eine belegte Stelle"):
            app.pruefen(self.root, "HEAD")

    def test_sichere_alte_zuordnung_bleibt_fuer_ableitung_lesbar(self):
        path = Path("Weisungen/r2/dokument.md")
        place = Path("Stellen/00001-00400/bs62.md")
        self.rule(certainty="unsicher", extra="art: weisung\ngilt_fuer: [{fragdenstaat_id: 85, begruendung: Geltung, fundstelle: https://example.org/a}]\n")
        self.git("commit", "-qm", "Legacy")
        before = (self.root / path).read_text()
        self.put(path, before.replace("regeltyp_sicherheit: unsicher", "regeltyp_sicherheit: sicher\nregeltyp_beleg: {quelle: https://example.org/a}"))
        result = app.pruefen(self.root, "HEAD")
        self.assertIn(place, result)
        self.assertIn("fragdenstaat_id: 85", (self.root / path).read_text())

    def test_stelle_koennen_wir_nicht_mit_bestandsverweisen_loeschen(self):
        for kind in ("fragdenstaat_id: 85", "stellen_id: bs62"):
            with self.subTest(kind=kind):
                path = Path("Vereinbarungen/r1/dokument.md")
                self.put(path, "---\ndokument_id: r1\nart: vereinbarung\ngilt_fuer: [{" + kind + "}]\n---\n")
                self.git("add", ".")
                self.git("commit", "-qm", "Legacy-Geltungsverweis")
                target = Path("Stellen/00001-00400/bs62.md")
                saved = (self.root / target).read_text()
                self.git("rm", "-q", str(target))
                with self.assertRaisesRegex(app.Formatfehler, "r1.*kann bs62 nicht löschen"):
                    app.pruefen(self.root, "HEAD")
                self.put(target, saved)
                self.git("add", ".")

    def test_art_and_json_only_generated_by_the_normalizer(self):
        self.rule()
        generated = app.pruefen(self.root, self.base)
        md, js = (Path(f"Weisungen/r2/dokument.{e}") for e in ("md", "json"))
        self.assertNotIn("art:", (self.root / md).read_text())
        j = json.loads(generated[js])
        self.assertEqual(j["metadaten"]["art"], "weisung")
        self.assertEqual(j["text_markdown"], "## Text\n")
        self.assertEqual(app.lesen_md(generated[md])[0], j["metadaten"])
        for path, body in generated.items():
            self.put(path, body)
        self.git("add", ".")
        self.assertEqual(app.pruefen(self.root, self.base, generated_ok=True), {})
        with self.assertRaisesRegex(app.Formatfehler, "art nicht"):
            app.pruefen(self.root, self.base)

    def test_old_rule_does_not_need_new_fields(self):
        self.put("Vereinbarungen/r1/dokument.md", "---\ndokument_id: r1\nart: vereinbarung\n---\n\nAlte Regel.\n")
        self.git("add", ".")
        changes = app.pruefen(self.root, self.base)
        self.assertEqual(set(map(str, changes)), {"Vereinbarungen/r1/dokument.json"})
        self.assertEqual(json.loads(next(iter(changes.values())))["text_markdown"], "Alte Regel.\n")

    def test_markdown_metadata_and_images_are_regenerated(self):
        self.put("Vereinbarungen/r1/dokument.md", "---\ndokument_id: r1\nart: vereinbarung\ntitel: Titel neu\n---\n\nText\n")
        self.put("Vereinbarungen/r1/bilder/abb.svg", "<svg/>")
        self.git("add", ".")
        d = json.loads(app.pruefen(self.root, self.base)[Path("Vereinbarungen/r1/dokument.json")])
        self.assertEqual(d["metadaten"]["titel"], "Titel neu")
        self.assertEqual(d["bilder"], ["bilder/abb.svg"])

    def test_json_only_manual_edit_rejected(self):
        self.put("Vereinbarungen/r1/dokument.json",
                 '{"metadaten":{"dokument_id":"r1","art":"vereinbarung"},"text_markdown":"Handarbeit"}')
        self.git("add", ".")
        with self.assertRaisesRegex(app.Formatfehler, "manuell verändert"):
            app.pruefen(self.root, self.base)

    def test_legacy_difference_does_not_get_overwritten(self):
        path = "Vereinbarungen/r1/dokument.json"
        j = json.loads((self.root / path).read_text())
        j["metadaten"]["alte_notiz"] = "Nur in JSON"
        self.put(path, json.dumps(j))
        self.git("add", ".")
        self.git("commit", "-qm", "Legacy-Abweichung")
        base = self.git("rev-parse", "HEAD").strip()
        self.put("Vereinbarungen/r1/dokument.md", "---\ndokument_id: r1\nart: vereinbarung\n---\nNeuer Text")
        self.git("add", ".")
        with self.assertRaisesRegex(app.Formatfehler, "alte_notiz"):
            app.pruefen(self.root, base)

    def test_new_rule_can_be_edited_after_trusted_bot_commit(self):
        self.rule()
        generated = app.pruefen(self.root, self.base)
        for path, data in generated.items():
            self.put(path, data)
        self.git("add", ".")
        self.git("commit", "-qm", "Bot-Stand")
        bot_commit = self.git("rev-parse", "HEAD").strip()
        p = Path("Weisungen/r2/dokument.md")
        self.put(p, (self.root / p).read_text().replace("## Text", "## Aktualisiert"))
        self.git("add", ".")
        result = app.pruefen(self.root, self.base, generated_from=bot_commit)
        self.assertEqual(set(map(str, result)), {"Weisungen/r2/dokument.json"})
        self.assertEqual(json.loads(next(iter(result.values())))["text_markdown"], "## Aktualisiert\n")

    def test_invalid_missing_fields_and_wrong_folder(self):
        path = "Weisungen/r2/dokument.md"
        self.rule()
        raw = (self.root / path).read_text()
        for field in ("dokument_id", "titel", "regeltyp", "regeltyp_sicherheit", "bereitgestellt_von"):
            with self.subTest(field=field):
                self.put(path, "".join(line for line in raw.splitlines(keepends=True)
                                      if not line.startswith(f"{field}:")))
                with self.assertRaisesRegex(app.Formatfehler, field):
                    app.pruefen(self.root, self.base)
        for args in ({"typ": "dienstvereinbarung"}, {"certainty": "offen"}, {"title": '""'},
                     {"extra": "art: null\n"}, {"typ": "unbekannt"},
                     {"extra": "titel: Zweiter Titel\n"}):
            with self.subTest(args=args):
                self.rule(**args)
                with self.assertRaises(app.Formatfehler):
                    app.pruefen(self.root, self.base)

    def test_duplicate_between_directories(self):
        self.rule("Weisungen/r1", identifier="r1")
        with self.assertRaisesRegex(app.Formatfehler, "doppelt"):
            app.pruefen(self.root, self.base)

    def test_existing_id_cannot_be_changed_into_duplicate(self):
        self.rule()
        self.put("Vereinbarungen/r1/dokument.md", "---\ndokument_id: r2\n---\n")
        self.git("add", ".")
        with self.assertRaisesRegex(app.Formatfehler, "dokument_id darf nicht geändert"):
            app.pruefen(self.root, self.base)

    def test_art_in_supplied_json_is_rejected(self):
        self.rule(typ="richtlinie")
        self.put("Weisungen/r2/dokument.json", '{"metadaten":{"art":"weisung"}}')
        self.git("add", ".")
        with self.assertRaisesRegex(app.Formatfehler, "art auch in dokument.json"):
            app.pruefen(self.root, self.base)

    def test_provider_must_be_an_existing_bs_id(self):
        for provider in ("85", "bs0", "BS62", "bs00062", "bs999", "null", "[bs62]"):
            with self.subTest(provider=provider):
                self.rule(provider=provider)
                with self.assertRaisesRegex(app.Formatfehler, "bereitgestellt_von"):
                    app.pruefen(self.root, self.base)

    def test_provider_metadata_must_match_file(self):
        self.put("Stellen/00001-00400/bs62.md", "---\nstellen_id: bs63\n---\n")
        self.rule()
        with self.assertRaisesRegex(app.Formatfehler, "passt nicht"):
            app.pruefen(self.root, self.base)

    def test_typed_hamburg_agreement(self):
        self.rule("Vereinbarungen/r2", typ="hamburger_regelung_paragraf_93", certainty="unsicher")
        files = app.pruefen(self.root, self.base)
        json_text = files[Path("Vereinbarungen/r2/dokument.json")]
        self.assertEqual(json.loads(json_text)["metadaten"]["art"], "vereinbarung")


if __name__ == "__main__":
    unittest.main()
