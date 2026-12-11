"""Die Lesefassung kann geändert werden, aber nicht das vertrauenswürdige Schema umgangen werden."""
import subprocess
import tempfile
import unittest
from pathlib import Path

from neue_regeln import Formatfehler, pruefen


class GetrenntesPruefschema(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        source = Path(__file__).resolve().parents[1]
        self.schema = (source / "PRUEFSCHEMA.md").read_text(encoding="utf-8")
        (self.root / "DATENFELDER.md").write_text(self.schema, encoding="utf-8")
        (self.root / "PRUEFSCHEMA.md").write_text(self.schema, encoding="utf-8")
        self.git("init", "-q")
        self.git("add", ".")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.org",
                 "commit", "-qm", "Vertrauenswürdige Basis")

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.root), *args], text=True)

    def test_lesefassung_ohne_tabellen_ist_erlaubt(self):
        (self.root / "DATENFELDER.md").write_text("# Lesefassung\n", encoding="utf-8")
        self.assertEqual(pruefen(self.root, "HEAD"), {})

    def test_entferntes_pruefschema_wird_abgelehnt(self):
        (self.root / "PRUEFSCHEMA.md").unlink()
        with self.assertRaisesRegex(Formatfehler, "PRUEFSCHEMA.md"):
            pruefen(self.root, "HEAD")

    def test_leeres_pruefschema_wird_abgelehnt(self):
        (self.root / "PRUEFSCHEMA.md").write_text("# Ohne Tabellen\n", encoding="utf-8")
        with self.assertRaisesRegex(Formatfehler, "PRUEFSCHEMA.md"):
            pruefen(self.root, "HEAD")


if __name__ == "__main__":
    unittest.main()
