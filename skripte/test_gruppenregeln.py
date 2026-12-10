import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

import neue_regeln as app
from schema_testhilfe import klassischer_stand


class GruppenregelnTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        repo = Path(__file__).resolve().parents[1]
        (self.root / "DATENFELDER.md").write_text(klassischer_stand((repo / "DATENFELDER.md").read_text()))
        (self.root / "Gruppen").mkdir()
        shutil.copy(repo / "Gruppen/g8.md", self.root / "Gruppen")
        self.git("init", "-q")
        self.git("config", "user.email", "test@example.org")
        self.git("config", "user.name", "Test")
        self.git("add", ".")
        self.git("commit", "-qm", "Freigegebene Felder und Gruppen")
        self.base = self.git("rev-parse", "HEAD").strip()
        shutil.copytree(repo / "Gruppenregeln", self.root / "Gruppenregeln")
        self.git("add", ".")

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.root), *args], text=True)

    def modify(self, text, field):
        path = self.root / "Gruppenregeln/gr1/dokument.md"
        path.write_text(path.read_text().replace(text, field))
        self.git("add", ".")

    def test_import_erhaelt_gruppenbezug_und_beleg(self):
        self.assertEqual(app.pruefen(self.root, self.base), {})

    def test_neues_feld_kann_sich_nicht_selbst_freigeben(self):
        docs = self.root / "DATENFELDER.md"
        docs.write_text(docs.read_text().replace(
            "`original_status` | Kennung, Typ",
            "`original_status`, `neues_feld` | Kennung, Typ"))
        self.modify("titel:", "neues_feld: wert\ntitel:")
        with self.assertRaisesRegex(app.Formatfehler, "neues_feld"):
            app.pruefen(self.root, self.base)

    def test_gruppe_muss_existieren(self):
        self.modify("gruppen_id: g8", "gruppen_id: g9")
        with self.assertRaisesRegex(app.Formatfehler, "Herausgebende Gruppe g9"):
            app.pruefen(self.root, self.base)

    def test_beleg_je_feld(self):
        self.modify("  - gruppen_id\n", "")
        with self.assertRaisesRegex(app.Formatfehler, "Fundstelle und Abrufdatum fehlen für: gruppen_id"):
            app.pruefen(self.root, self.base)

    def test_json_muss_identisch_sein(self):
        path = self.root / "Gruppenregeln/gr2/dokument.json"
        data = json.loads(path.read_text())
        data["metadaten"]["titel"] = "Anderer Titel"
        path.write_text(json.dumps(data))
        self.git("add", ".")
        with self.assertRaisesRegex(app.Formatfehler, "stimmt nicht"):
            app.pruefen(self.root, self.base)


if __name__ == "__main__":
    unittest.main()
