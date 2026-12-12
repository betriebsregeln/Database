import contextlib
import io
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

from stellen_regeltypen_migrieren import main, umbenennen


class StellenRegeltypenMigrationTests(unittest.TestCase):
    def test_nur_obersten_schluessel_aendern(self):
        raw = ("---\r\nstellen_id: bs1\r\nregeltypen: # Beleg erhalten\r\n"
               "  - regeltyp: dienstvereinbarung\r\n"
               "    fundstelle: https://example.org/beleg\r\n"
               "    namensliste: {status: teilweise}\r\n"
               "    gilt_auch_fuer: [{auswahl: {regeltypen.regeltyp: dienstvereinbarung}}]\r\n"
               "hat_regeltypen_nicht: []\r\n---\r\n\r\nregeltypen: unverändert\r\n").encode()
        migrated = umbenennen(raw, "bs1")
        self.assertEqual(migrated, raw.replace(b"regeltypen:", b"hat_regeltypen:", 1))
        self.assertEqual(umbenennen(migrated, "bs1"), migrated)

    def test_json_frontmatter(self):
        raw = b'---\n{"stellen_id":"bs1","regeltypen":[]}\n---\n'
        self.assertEqual(umbenennen(raw, "bs1"), raw.replace(b'"regeltypen"', b'"hat_regeltypen"'))

    def test_markdown_und_verschachtelte_schluessel_bleiben_unveraendert(self):
        raw = b"---\nstellen_id: bs1\nnotiz: {regeltypen: []}\n---\nregeltypen: Kein YAML\n"
        self.assertEqual(umbenennen(raw, "bs1"), raw)

    def test_doppelte_felder_falsche_id_und_nicht_liste(self):
        for fields, reason in [
            (b"regeltypen: []\nhat_regeltypen: []", "zugleich"),
            (b"regeltypen: []\nregeltypen: []", "doppelt"),
            (b"hat_regeltypen: []\nhat_regeltypen: []", "doppelt"),
            (b"regeltypen: null", "Liste"),
        ]:
            with self.subTest(fields=fields), self.assertRaisesRegex(ValueError, reason):
                umbenennen(b"---\nstellen_id: bs1\n"+fields+b"\n---\n", "bs1")
        with self.assertRaisesRegex(ValueError, "Stellen-ID"):
            umbenennen(b"---\nstellen_id: bs2\nregeltypen: []\n---\n", "bs1")

    def test_vorschau_konflikt_schreiben_und_zweiter_durchlauf(self):
        raw = b"---\nstellen_id: bs1\nregeltypen: []\n---\n"
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            def git(*args):
                subprocess.run(["git", "-C", tmp, *args], check=True, capture_output=True)
            git("init", "-q")
            dir_ = root / "Stellen" / "00001-00400"
            dir_.mkdir(parents=True)
            first, conflict = dir_ / "bs1.md", dir_ / "bs2.md"
            first.write_bytes(raw)
            conflict.write_bytes(b"---\nstellen_id: bs2\nregeltypen: []\nhat_regeltypen: []\n---\n")
            git("add", "Stellen")
            git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "Start")
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as err:
                self.assertEqual(main(["--repo", tmp, "--schreiben"]), 2)
                self.assertIn("bs2.md", err.getvalue())
            self.assertEqual(first.read_bytes(), raw)
            git("rm", "Stellen/00001-00400/bs2.md")
            git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "Ohne Konflikt")
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(main(["--repo", tmp]), 0)
                self.assertIn("1 Stellendateien", out.getvalue())
                self.assertEqual(first.read_bytes(), raw)
                self.assertEqual(main(["--repo", tmp, "--schreiben"]), 0)
            self.assertEqual(first.read_bytes(), raw.replace(b"regeltypen", b"hat_regeltypen"))
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(main(["--repo", tmp]), 0)
                self.assertIn("0 Stellendateien", out.getvalue())
            with contextlib.redirect_stderr(io.StringIO()) as err:
                self.assertEqual(main(["--repo", tmp, "--schreiben"]), 2)
                self.assertIn("lokale Änderungen", err.getvalue())


if __name__ == "__main__":
    unittest.main()
