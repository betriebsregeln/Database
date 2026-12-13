"""Die Freigaben stammen aus dem Basiscommit, nicht aus dem PR."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from neue_regeln import Formatfehler, pruefen, typen_aus_tabelle

REPO = Path(__file__).resolve().parents[1]


class GetrenntesPruefschema(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.schema = self.root / "PRUEFSCHEMA-V2.json"
        self.schema.write_bytes((REPO / self.schema.name).read_bytes())
        self.doku = self.root / "DATENFELDER.md"
        self.doku.write_bytes((REPO / self.doku.name).read_bytes())
        self.git("init", "-q")
        self.commit()

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.root), *args], text=True)

    def commit(self):
        self.git("add", ".")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.org",
                 "commit", "-qm", "Vertrauenswürdige Basis")

    def test_loeschen_der_alten_markdown_datei_ist_moeglich(self):
        legacy = self.root / "PRUEFSCHEMA.md"
        legacy.write_text("# Nicht mehr als Prüfschema gelesen\n")
        self.commit()
        legacy.unlink()
        self.assertEqual(pruefen(self.root, "HEAD"), {})

    def test_aktives_json_schema_darf_nicht_entfernt_werden(self):
        self.schema.unlink()
        with self.assertRaisesRegex(Formatfehler, "aktives Prüfschema darf nicht gelöscht werden"):
            pruefen(self.root, "HEAD")

    def test_v2_regeltypen_muessen_erhalten_und_dokumentiert_bleiben(self):
        original = self.schema.read_text()
        for change, message in (
            (lambda d: d.pop("regeltypen"), "darf nicht entfernt werden"),
            (lambda d: d["regeltypen"].update(unbelegt="weisung"), "stimmen nicht"),
        ):
            with self.subTest(change=change):
                doc = json.loads(original)
                change(doc)
                self.schema.write_text(json.dumps(doc))
                with self.assertRaisesRegex(Formatfehler, message):
                    pruefen(self.root, "HEAD")

    def test_regeltypen_identisch_zur_doku(self):
        self.assertEqual(json.loads(self.schema.read_text())["regeltypen"],
                         typen_aus_tabelle(self.doku.read_text()))

    def test_geaenderte_altformat_datensaetze_werden_direkt_gegen_v2_geprueft(self):
        files = {
            "Stellen/bs1.md": "---\nstellen_id: bs1\nname: Beispiel\n---\n",
            "Vereinbarungen/r1/dokument.md": "---\ndokument_id: r1\ntitel: Beispiel\nregeltyp: dienstvereinbarung\n---\n",
        }
        for path, data in files.items():
            f = self.root / path
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(data)
        self.commit()
        for path in files:
            with (self.root / path).open("a") as f:
                f.write("Änderung.\n")
        with self.assertRaisesRegex(Formatfehler, r"(?s)Stellen/bs1.*name: Fundstelle und Bemerkung fehlen.*Vereinbarungen/r1.*titel: Fundstelle und Bemerkung fehlen"):
            pruefen(self.root, "HEAD")

    def test_beleglisten_bleiben_im_export_erhalten(self):
        stelle = self.root / "Stellen/00001-00400/bs1.md"
        stelle.parent.mkdir(parents=True)
        beleg = {"fundstelle": "https://fragdenstaat.de/anfrage/test/", "abrufdatum": "2025-01-02",
                 "bemerkung": "Seite 1", "Belegart": "Bestätigung"}
        meta = {"stellen_id": "bs1", "name": "Test", "name.belege": [beleg]}
        stelle.write_text("---\n" + json.dumps(meta) + "\n---\n")
        regel = self.root / "Vereinbarungen/r1/dokument.md"
        regel.parent.mkdir(parents=True)
        meta = {"dokument_id": "r1", "titel": "Test", "regeltyp": "dienstvereinbarung",
                "titel.belege": [beleg, {**beleg, "Belegart": "Ergänzung", "bemerkung": "Seite 2"}],
                "regeltyp.belege": [beleg], "bereitgestellt_von": [{"stellen_id": "bs1", "belege": [beleg]}]}
        regel.write_text("---\n" + json.dumps(meta) + "\n---\n")
        self.git("add", ".")
        result = pruefen(self.root, "HEAD")
        self.assertEqual(len(result), 1)
        self.assertEqual(json.loads(next(iter(result.values())))["metadaten"], {**meta, "art": "vereinbarung"})

    def test_neues_altarchiv_wird_abgelehnt(self):
        archive = self.root / "regeln.alt"
        archive.mkdir()
        (archive / "Test.md").write_text("# Test")
        self.git("add", "regeln.alt")
        with self.assertRaisesRegex(Formatfehler, "nicht in den aktiven V2-Bestand"):
            pruefen(self.root, "HEAD")


if __name__ == "__main__":
    unittest.main()
