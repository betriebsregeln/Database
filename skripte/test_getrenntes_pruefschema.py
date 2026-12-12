"""Die Freigaben stammen aus dem Basiscommit, nicht aus dem PR."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from datenfelder import altformat_schema, feldschema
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

    def test_kompatibilitaetsregeln_duerfen_nicht_verschwinden_oder_aufweichen(self):
        original = self.schema.read_text()
        for change in (lambda d: d.pop("altformat"),
                       lambda d: d["altformat"]["regeltypen"].update(unbelegt="weisung")):
            with self.subTest(change=change):
                doc = json.loads(original)
                change(doc)
                self.schema.write_text(json.dumps(doc))
                with self.assertRaisesRegex(Formatfehler, "Kompatibilitätsregeln"):
                    pruefen(self.root, "HEAD")

    def test_regeln_sind_identisch_zum_historischen_markdown(self):
        # Vor dem Entfernen vergleicht der Test die Kompatibilitätsdaten direkt
        # mit der alten Datei. Danach ist die technische JSON-Fassung maßgeblich.
        legacy = REPO / "PRUEFSCHEMA.md"
        if not legacy.exists():
            self.skipTest("Alte Datei planmäßig nicht mehr im Checkout.")
        old = legacy.read_text()
        self.assertEqual(altformat_schema(json.loads(self.schema.read_text())),
                         (feldschema(old), typen_aus_tabelle(old)))


if __name__ == "__main__":
    unittest.main()
