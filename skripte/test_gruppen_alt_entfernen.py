import subprocess
import tempfile
import unittest
from pathlib import Path, PurePosixPath

from neue_regeln import gruppen_alt_entfernen_pruefen


class GruppenAltEntfernenTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.git("init", "-q")
        self.write("Gruppen/g1.md", "gruppen_id: g1\n")
        self.write("Gruppenregeln/gr1/dokument.md", "gruppen_id: g1\n")
        self.git("add", ".")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-qm", "Basis")

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.root), *args], text=True)

    def write(self, name, yaml):
        target = self.root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("---\n" + yaml + "---\n")

    def remove_both(self):
        self.git("rm", "-rq", "Gruppen", "Gruppenregeln")

    def test_beide_ordner_koennen_weg(self):
        self.remove_both()
        self.assertEqual(gruppen_alt_entfernen_pruefen(self.root, "HEAD", {}), [])

    def test_ein_ordner_allein_bleibt_geschuetzt(self):
        self.git("rm", "-rq", "Gruppen")
        self.assertIn("gemeinsam", gruppen_alt_entfernen_pruefen(self.root, "HEAD", {})[0])

    def test_kein_umbau_oder_neuer_gruppeneintrag(self):
        self.write("Gruppen/g2.md", "gruppen_id: g2\n")
        self.git("add", ".")
        self.assertIn("vollständig", gruppen_alt_entfernen_pruefen(self.root, "HEAD", {})[0])

    def test_aktive_regel_mit_gruppenverweis_blockiert(self):
        self.remove_both()
        folder = PurePosixPath("Regeln/r1")
        doc = folder / "dokument.md"
        self.write(str(doc), "gilt_fuer:\n- gruppen_id: g1\n")
        self.assertIn("aktiver Gruppenverweis",
                      gruppen_alt_entfernen_pruefen(self.root, "HEAD", {folder: {doc}})[0])

    def test_stellenbezug_ist_kein_gruppenbezug(self):
        self.remove_both()
        folder = PurePosixPath("Regeln/r1")
        doc = folder / "dokument.md"
        self.write(str(doc), "gilt_fuer:\n- stellen_id: bs1\n")
        self.assertEqual(gruppen_alt_entfernen_pruefen(self.root, "HEAD", {folder: {doc}}), [])

    def test_aktive_stelle_mit_gruppenverweis_blockiert(self):
        self.remove_both()
        self.write("Stellen/00001-00400/bs1.md", "gruppen_ids: [g1]\n")
        self.git("add", ".")
        self.assertIn("aktiver Gruppenverweis", gruppen_alt_entfernen_pruefen(self.root, "HEAD", {})[0])


if __name__ == "__main__":
    unittest.main()
