import json
import subprocess
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

from neue_regeln import Formatfehler, pruefen
from schema_v2 import pruefen_v2, schema_laden

REPO = Path(__file__).resolve().parents[1]
PROOF = {"fundstelle": "https://fragdenstaat.de/anfrage/beispiel/",
         "abrufdatum": "2025-01-02", "bemerkung": "Beispielbeleg"}
PLACE = {"stellen_id": "bs1", "belege": [PROOF]}
RULE = {"dokument_id": "r1", "titel": "Beispiel", "regeltyp": "dienstvereinbarung",
        "titel.belege": [PROOF], "regeltyp.belege": [PROOF]}
COMPLETE = {**RULE, "gilt_fuer": [PLACE],
            "heutige_geltung": "gilt noch", "heutige_geltung.belege": [PROOF],
            "heutige_geltung.bestaetigt_am": "2025-01-01"}


class PflichtBeiBearbeitung(unittest.TestCase):
    def setUp(self):
        self.raw = (REPO / "PRUEFSCHEMA-V2.json").read_text()
        self.schema = schema_laden(self.raw)
        self.typ = "hamburger_regelung_paragraf_93"

    def check(self, data, *, bearbeitet=True, target_status="gilt nicht mehr", art="regel", old=None):
        pruefen_v2(data, old or {}, art, self.schema, self.schema["regeltypen"],
                   url_ok=lambda u: u.startswith("https://"), stelle_ok={"bs1", "bs2"}.__contains__,
                   regel_ok={"r1", "r2"}.__contains__, bei_bearbeitung=bearbeitet,
                   read_regel=lambda rid: {"dokument_id": rid, "heutige_geltung": target_status})

    def test_bestand_unveraendert_aber_pflicht_fuer_neu_und_geaendert(self):
        self.check(RULE, bearbeitet=False, old=RULE)
        self.check(COMPLETE)
        for key in ("heutige_geltung", "gilt_fuer"):
            with self.subTest(key=key):
                data = {k: v for k, v in COMPLETE.items() if k != key}
                if key == "heutige_geltung":
                    data.pop("heutige_geltung.belege")
                    data.pop("heutige_geltung.bestaetigt_am")
                with self.assertRaisesRegex(ValueError, key):
                    self.check(data, old=RULE)

    def test_altwert_fuer_geltung_darf_nicht_fortgeschrieben_werden(self):
        data = {**COMPLETE, "heutige_geltung": "ungeprüft"}
        with self.assertRaisesRegex(ValueError, "Unbekannter Status"):
            self.check(data, old=data)

    def test_zentrale_ausnahme_nur_fuer_belegte_konkrete_regel(self):
        rule = {**COMPLETE, "regeltyp": self.typ}
        del rule["gilt_fuer"]
        with self.assertRaisesRegex(ValueError, "gilt_fuer"):
            self.check(rule)
        doc = json.loads(self.raw)
        doc["pflicht_bei_bearbeitung"]["zentrale_zuordnungen"][self.typ]["r2"] = [PLACE]
        self.schema = schema_laden(json.dumps(doc))
        with self.assertRaisesRegex(ValueError, "gilt_fuer"):
            self.check(rule)
        self.check({**rule, "dokument_id": "r2"})
        doc["pflicht_bei_bearbeitung"]["zentrale_zuordnungen"][self.typ]["r2"] = [{"stellen_id": "bs1", "belege": []}]
        with self.assertRaisesRegex(ValueError, "vollständige Belege"):
            schema_laden(json.dumps(doc))

    def test_tarifvertrag_ausnahme_mit_belegtem_bereich(self):
        rule = {**COMPLETE, "regeltyp": "tarifvertrag"}
        del rule["gilt_fuer"]
        with self.assertRaisesRegex(ValueError, "tarifbereiche"):
            self.check(rule)
        rule["tarifbereiche"] = [{"tarifbereich": "Beispielbereich", "belege": [PROOF]}]
        with self.assertRaisesRegex(ValueError, "nicht in der Liste"):
            self.check(rule)
        self.schema["pflicht_bei_bearbeitung"]["tarifbereiche"].append("Beispielbereich")
        self.check(rule)
        with self.assertRaisesRegex(ValueError, "Altformat"):
            self.check({**rule, "tarifgebiet": [{"gebiet": "Alt", "belege": [PROOF]}]})

    def test_ersetzt_mit_noch_geltendem_vorgaenger(self):
        rule = {**COMPLETE, "ersetzt": [{"dokument_id": "r2", "belege": [PROOF]}]}
        self.check(rule)
        with self.assertRaisesRegex(ValueError, "r2 steht noch"):
            self.check(rule, target_status="gilt noch")

    def test_stelle_ist_eine_nur_bei_bearbeitung(self):
        data = {"stellen_id": "bs1", "name": "Beispiel", "name.belege": [PROOF]}
        self.check(data, art="stelle", bearbeitet=False, old=data)
        with self.assertRaisesRegex(ValueError, "ist_eine"):
            self.check(data, art="stelle", old=data)


class PflichtImPullRequest(unittest.TestCase):
    def test_diff_einer_bestandsregel_aktiviert_pflicht_auch_bei_reinem_textedit(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)

            def git(*args):
                subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True)

            git("init", "-q")
            for name in ("DATENFELDER.md", "PRUEFSCHEMA-V2.json"):
                (root / name).write_bytes((REPO / name).read_bytes())
            path = root / "Vereinbarungen/r1/dokument.md"
            path.parent.mkdir(parents=True)
            data = "---\n" + json.dumps(RULE) + "\n---\n"
            path.write_text(data)
            git("add", ".")
            git("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-qm", "Bestand")
            self.assertEqual(pruefen(root, "HEAD"), {})
            path.write_text(data + "\nEin Textabsatz wurde ergänzt.\n")
            with self.assertRaisesRegex(Formatfehler, "heutige_geltung"):
                pruefen(root, "HEAD")
            path.write_text(data)
            neu = root / "Vereinbarungen/r2/dokument.md"
            neu.parent.mkdir()
            neu.write_text("---\n" + json.dumps({**RULE, "dokument_id": "r2"}) + "\n---\n")
            git("add", ".")
            with self.assertRaisesRegex(Formatfehler, "r2.*heutige_geltung"):
                pruefen(root, "HEAD")

    def test_bestandsnachfolger_blockiert_neue_geltungszusage_fuer_vorgaenger(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)

            def git(*args):
                subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True)

            def schreiben(path, meta):
                path = root / path
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("---\n" + json.dumps(meta) + "\n---\n")

            git("init", "-q")
            for name in ("DATENFELDER.md", "PRUEFSCHEMA-V2.json"):
                (root / name).write_bytes((REPO / name).read_bytes())
            schreiben("Stellen/00001-00400/bs1.md", {"stellen_id": "bs1", "name": "Bestandsstelle"})
            schreiben("Vereinbarungen/r1/dokument.md", RULE)
            schreiben("Vereinbarungen/r2/dokument.md", {
                **RULE, "dokument_id": "r2", "ersetzt": [{"dokument_id": "r1", "belege": [PROOF]}]})
            git("add", ".")
            git("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-qm", "Bestand")
            schreiben("Vereinbarungen/r1/dokument.md", COMPLETE)
            with self.assertRaisesRegex(Formatfehler, "r2/dokument.md: ersetzt nennt r1"):
                pruefen(root, "HEAD")

    def test_isolierte_entfernung_erlaubt_keine_weitere_datenaenderung(self):
        import yaml
        from neue_regeln import entferne_altfeld_bereitstellung
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)

            def git(*args):
                subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True)

            git("init", "-q")
            for name in ("DATENFELDER.md", "PRUEFSCHEMA-V2.json"):
                (root / name).write_bytes((REPO / name).read_bytes())
            path = root / "Vereinbarungen/r1/dokument.md"
            path.parent.mkdir(parents=True)
            data = "---\n" + yaml.safe_dump({**RULE, "bereitgestellt_von": "bs1"}) + "---\n\nOriginaltext.\n"
            path.write_text(data)
            git("add", ".")
            git("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-qm", "Bestand")
            neu = entferne_altfeld_bereitstellung(data)
            path.write_text(neu)
            result = pruefen(root, "HEAD")
            self.assertEqual(len(result), 1)
            saved = json.loads(next(iter(result.values())))
            self.assertNotIn("bereitgestellt_von", saved["metadaten"])
            self.assertEqual(saved["text_markdown"], "Originaltext.\n")
            path.write_text(neu.replace("Originaltext.", "Geändert."))
            with self.assertRaisesRegex(Formatfehler, "heutige_geltung"):
                pruefen(root, "HEAD")
