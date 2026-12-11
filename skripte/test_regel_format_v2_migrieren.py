import tempfile
import unittest
from pathlib import Path

from regel_format_v2_migrieren import Blockiert, durchlauf, umstellen
from neue_regeln import lesen_md

ROOT=Path(__file__).resolve().parents[1]
DATE="2026-12-08"
URL="https://example.org/quelle"

class Migration(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        for fname in ("PRUEFSCHEMA.md","PRUEFSCHEMA-V2.json"):
            (self.root/fname).write_bytes((ROOT/fname).read_bytes())
        self.rule=self.root/"Vereinbarungen/r1/dokument.md"
        self.rule.parent.mkdir(parents=True)
        place=self.root/"Stellen/00001-00400/bs1.md"
        place.parent.mkdir(parents=True)
        place.write_text('---\nstellen_id: bs1\nfragdenstaat_id: 45\n---\n')
        self.meta={"dokument_id":"r1","titel":"Dienstvereinbarung zum Test",
                   "original":URL,"original_abrufdatum":DATE}
        self.mapping={"dienstvereinbarung":"vereinbarung"}
        self.stellen={"bs1":{"stellen_id":"bs1"}}

    def runmeta(self, meta):
        return umstellen(meta,"# Wortlaut",self.rule.parent,self.stellen,{"45":"bs1"},self.mapping)

    def test_explicit_type_and_origin(self):
        m,_=self.runmeta(self.meta)
        self.assertEqual(m["regeltyp"],"dienstvereinbarung")
        self.assertEqual(m["regeltyp.fundstelle"],URL)

    def test_informal_type_mention_not_enough(self):
        with self.assertRaisesRegex(Blockiert,"Regeltyp"):
            self.runmeta({**self.meta,"titel":"Ergänzung zur Dienstvereinbarung"})

    def test_title_list_is_not_scope(self):
        m,notes=self.runmeta({**self.meta,"gilt_fuer":[{"fragdenstaat_id":45,"fundstelle":URL,
                                                         "begruendung":"In der Namensliste aufgeführt."}]})
        self.assertNotIn("gilt_fuer",m)
        self.assertTrue(any("Titelliste" in n for n in notes))

    def test_unresolved_scope_cannot_be_silently_removed(self):
        with self.assertRaisesRegex(Blockiert,"nicht eindeutig"):
            self.runmeta({**self.meta,"gilt_fuer":[{"fragdenstaat_id":9}]})

    def test_no_download_link_for_attachment(self):
        with self.assertRaisesRegex(Blockiert,"Keine übernehmbare"):
            self.runmeta({**self.meta,"anlagen":[{"name":"Anlage","quelle":"https://media.fragdenstaat.de/a.pdf"}]})

    def test_dry_run_and_byte_identical_text(self):
        original=(f'---\r\ndokument_id: r1\r\ntitel: Dienstvereinbarung zum Test\r\n'
                  f'original: {URL}\r\noriginal_abrufdatum: "{DATE}"\r\n'
                  '---\r\n# Original\r\nBeispiel  \r\n').encode()
        self.rule.write_bytes(original)
        self.assertEqual(durchlauf(self.root)["status"],{"migrierbar":1})
        self.assertEqual(self.rule.read_bytes(),original)
        output=self.root/"isoliert"
        output.mkdir()
        self.assertEqual(durchlauf(self.root,output)["status"],{"migrierbar":1})
        target=(output/self.rule.relative_to(self.root)).read_bytes()
        self.assertEqual(lesen_md(target.decode())[1][2],lesen_md(original.decode())[1][2])
        self.assertEqual(self.rule.read_bytes(),original)


if __name__=="__main__":
    unittest.main()
