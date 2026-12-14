import subprocess
import tempfile
import unittest
from pathlib import Path

from neue_regeln import Formatfehler, pruefen, tracking_links


CLEAN = "https://dgb.de/datei(2).pdf?page=1#abschnitt"
TRACKED = "https://dgb.de/datei(2).pdf?page=1&utm_source=chatgpt.com"


class TrackingLinks(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        source = Path(__file__).resolve().parents[1]
        for name in ("DATENFELDER.md", "PRUEFSCHEMA-V2.json"):
            (self.root / name).write_bytes((source / name).read_bytes())
        self.stelle = self.root / "Stellen/bs1.md"
        self.stelle.parent.mkdir()
        self.vorher = (
            "---\nstellen_id: bs1\nname: Beispiel\n"
            f"name.fundstelle: {TRACKED}\n"
            "name.abrufdatum: '2026-12-10'\nname.bemerkung: Behördenprofil.\n"
            "ist_eine:\n- bezeichnung: Staatliche Stelle\n  belege:\n"
            "  - fundstelle: https://fragdenstaat.de/anfrage/amt/\n"
            "    abrufdatum: '2025-01-01'\n    bemerkung: Behördenprofil.\n---\n"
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

    def test_archiv_dateien_gehoeren_nicht_mehr_ins_aktive_repo(self):
        archived = self.root / "regeln.alt/Weisungen/r5/dokument.md"
        archived.parent.mkdir(parents=True)
        archived.write_text(TRACKED, encoding="utf-8")
        self.git("add", ".")
        with self.assertRaisesRegex(Formatfehler, "nicht in den aktiven V2-Bestand"):
            pruefen(self.root, "HEAD")

    def test_fds_media_in_vorschlagsliste_wird_abgewiesen(self):
        queue = self.root / "vorschlaege.json"
        queue.write_text(r'{"fundstellen":["https:\/\/\u006dedia.frag-den-staat.de/files/test.pdf"]}')
        self.git("add", "vorschlaege.json")
        with self.assertRaisesRegex(Formatfehler, r"vorschlaege.json:1:.*Direktlink"):
            pruefen(self.root, "HEAD")

    def test_fds_media_in_titelbeleg_wird_abgewiesen(self):
        rule = self.root / "Vereinbarungen/r1/dokument.md"
        rule.parent.mkdir(parents=True)
        rule.write_text("---\ntitel.fundstelle: https://MEDIA.frag-den-staat.de/files/test.pdf\n---\n", encoding="utf-8")
        self.git("add", "Vereinbarungen")
        with self.assertRaisesRegex(Formatfehler, r"dokument.md:2:.*Direktlink"):
            pruefen(self.root, "HEAD")

    def test_fds_files_im_archiv_wird_abgewiesen(self):
        archived = self.root / "regeln.alt/Weisungen/r5/dokument.md"
        archived.parent.mkdir(parents=True)
        archived.write_text("[Quelle](https://fragdenstaat.de/files/foi/1/test.pdf)", encoding="utf-8")
        self.git("add", "regeln.alt")
        with self.assertRaisesRegex(Formatfehler, r"regeln.alt/Weisungen/r5/dokument.md:1:.*Direktlink"):
            pruefen(self.root, "HEAD")

    def test_fds_dokument_und_anhangsvorschau_erlaubt(self):
        queue = self.root / "vorschlaege.json"
        queue.write_text('{"fundstellen":["https://fragdenstaat.de/dokumente/123-test/?page=1",'
                         '"https://fragdenstaat.de/anfrage/test/123/anhang/test.pdf"]}')
        self.git("add", "vorschlaege.json")
        self.assertEqual(pruefen(self.root, "HEAD"), {})

    def test_html_escape_und_prozentkodierter_key(self):
        text = "[Link](https://example.org/?page=1&amp;%55Tm_Campaign=test&FbClId=x)"
        self.assertEqual(list(tracking_links(text))[0][2], ["fbclid", "utm_campaign"])
        self.assertEqual(list(tracking_links(CLEAN + " https://example.org/utm_source=ok#utm_source=ok")), [])


if __name__ == "__main__":
    unittest.main()
