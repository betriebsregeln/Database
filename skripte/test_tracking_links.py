import subprocess
import tempfile
import unittest
from pathlib import Path

from neue_regeln import Formatfehler, pruefen, tracking_links


CLEAN = "https://example.org/datei(2).pdf?page=1#abschnitt"
TRACKED = "https://example.org/datei(2).pdf?page=1&utm_source=chatgpt.com"


class TrackingLinks(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        source = Path(__file__).resolve().parents[1]
        for name in ("PRUEFSCHEMA.md", "PRUEFSCHEMA-V2.json"):
            (self.root / name).write_bytes((source / name).read_bytes())
        self.stelle = self.root / "Stellen/bs1.md"
        self.stelle.parent.mkdir()
        self.vorher = (
            "---\nstellen_id: bs1\nname: Beispiel\n"
            f"name.fundstelle: {TRACKED}\n"
            "name.abrufdatum: '2026-12-10'\nname.bemerkung: Behördenprofil.\n---\n"
        )
        self.stelle.write_text(self.vorher, encoding="utf-8")
        self.git("init", "-q")
        self.git("add", ".")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-qm", "Basis")

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.root), *args], text=True)

    def test_bestandslink_und_funktionaler_parameter_erlaubt(self):
        self.stelle.write_text(self.vorher + f"\n[Quelle]({CLEAN})\n", encoding="utf-8")
        self.assertEqual(pruefen(self.root, "HEAD"), {})

    def test_neuer_klickparameter_im_yaml(self):
        text = self.vorher.replace("utm_source=chatgpt.com", "GClId=abc")
        self.stelle.write_text(text, encoding="utf-8")
        with self.assertRaisesRegex(Formatfehler, r"Stellen/bs1.md:4:.*gclid.*entfernen"):
            pruefen(self.root, "HEAD")

    def test_neue_kopie_des_altlinks_im_regeltext_abgelehnt(self):
        rule = self.root / "Vereinbarungen/r1/dokument.md"
        rule.parent.mkdir(parents=True)
        rule.write_text(f"# Regel\n\n[Quelle]({TRACKED})\n", encoding="utf-8")
        self.git("add", ".")
        with self.assertRaisesRegex(Formatfehler, r"Vereinbarungen/r1/dokument.md:3:.*utm_source"):
            pruefen(self.root, "HEAD")

    def test_archiv_links_bleiben_ungeprueft(self):
        archived = self.root / "regeln.alt/Weisungen/r5/dokument.md"
        archived.parent.mkdir(parents=True)
        archived.write_text(TRACKED, encoding="utf-8")
        self.git("add", ".")
        self.assertEqual(pruefen(self.root, "HEAD"), {})

    def test_html_escape_und_prozentkodierter_key(self):
        text = "[Link](https://example.org/?page=1&amp;%55Tm_Campaign=test&FbClId=x)"
        self.assertEqual(list(tracking_links(text))[0][2], ["fbclid", "utm_campaign"])
        self.assertEqual(list(tracking_links(CLEAN + " https://example.org/utm_source=ok#utm_source=ok")), [])


if __name__ == "__main__":
    unittest.main()
