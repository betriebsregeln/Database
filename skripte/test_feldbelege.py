import subprocess
import tempfile
import unittest
from pathlib import Path

from datenfelder import feldbelege_pruefen
from neue_regeln import Formatfehler, ist_beleg_url, lesen_md, pruefen
from wikidata_p31_import import importieren


URL = "https://example.org/quelle"
DAY = "2026-12-10"


def belege(*fields):
    return [{"felder": list(fields), "fundstelle": URL, "abrufdatum": DAY}]


class BelegTests(unittest.TestCase):
    def test_jeder_listenwert_und_false_und_null(self):
        value = {"gilt_fuer": [{"stellen_id": "bs1"}, {"stellen_id": "bs2"}],
                 "false": False, "zero": 0, "leer": None}
        value["feldbelege"] = belege("gilt_fuer[1].stellen_id", "false")
        with self.assertRaisesRegex(ValueError, r"gilt_fuer\[2\].stellen_id, zero"):
            feldbelege_pruefen(value, {}, "Betriebsregel", ist_beleg_url)
        value["feldbelege"] = belege("gilt_fuer[1].stellen_id", "gilt_fuer[2].stellen_id", "false", "zero")
        feldbelege_pruefen(value, {}, "Betriebsregel", ist_beleg_url)

    def test_quelle_und_datum_und_bezug(self):
        for key, bad, message in (("fundstelle", "file:///test", "fundstelle"),
                                  ("abrufdatum", "2025-02-29", "abrufdatum"),
                                  ("abrufdatum", "9999-12-31", "abrufdatum"),
                                  ("felder", ["unbekannt"], "vorhandenen Wert")):
            with self.subTest(key=key):
                row = {**belege("name")[0], key: bad}
                with self.assertRaisesRegex(ValueError, message):
                    feldbelege_pruefen({"name": "Name", "feldbelege": [row]}, {}, "Stelle", ist_beleg_url)

    def test_altbestand_und_beleg_entfernen(self):
        alt = {"name": "Alt"}
        feldbelege_pruefen(alt, alt, "Stelle", ist_beleg_url)
        with self.assertRaisesRegex(ValueError, "name"):
            feldbelege_pruefen(alt, {**alt, "feldbelege": belege("name")}, "Stelle", ist_beleg_url)

    def test_git_pr_von_main_und_p31_import(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            git = lambda *a: subprocess.check_output(["git", "-C", tmp, *a], text=True)
            git("init", "-q")
            git("config", "user.email", "test@example.org")
            git("config", "user.name", "Test")
            schema = root / "DATENFELDER.md"
            schema.write_bytes((Path(__file__).resolve().parents[1] / "DATENFELDER.md").read_bytes())
            path = root / "Stellen/00001-00400/bs1.md"
            path.parent.mkdir(parents=True)
            old = ("---\nstellen_id: bs1\nname: Beispiel\nwikidata_id: Q1\n"
                   "hat_regeltypen: [{regeltyp: tarifvertrag, regeltyp_sicherheit: unsicher}]\n"
                   "namenslisten: {tarifvertraege: {regeltypen: [tarifvertrag], nachweise: {}}}\n"
                   "---\n# Originaler Text\n")
            path.write_text(old)
            git("add", ".")
            git("commit", "-qm", "base")
            base = git("rev-parse", "HEAD").strip()
            path.write_text(old.replace("name: Beispiel", "name: Anders"))
            git("add", ".")
            with self.assertRaisesRegex(Formatfehler, "Fundstelle und Abrufdatum fehlen für: name"):
                pruefen(root, base)
            path.write_text(old)
            snap = {"abgerufen_am": DAY, "stellen": {"Q1": ["Q3", "Q2"]}, "revisionen": {"Q1": 42}}
            patches, skipped = importieren(root, snap)
            self.assertEqual(skipped, {})
            updated = next(iter(patches.values()))
            self.assertTrue(updated.endswith("# Originaler Text\n"))
            data, _ = lesen_md(updated)
            self.assertEqual(data["ist_eine"], ["Q2", "Q3"])
            self.assertIn("oldid=42#P31", data["feldbelege"][0]["fundstelle"])
            path.write_text(updated)
            git("add", ".")
            self.assertEqual(pruefen(root, base), {})
            self.assertEqual(importieren(root, snap)[1], {"bereits_erfasst": 1})
            second = path.with_name("bs2.md")
            second.write_text(old.replace("bs1", "bs2"))
            self.assertEqual(importieren(root, snap)[1], {"mehrdeutige_wikidata_id": 2})


if __name__ == "__main__":
    unittest.main()
