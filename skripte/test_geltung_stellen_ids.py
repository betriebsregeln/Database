import unittest
from geltung_stellen_ids import umstellen
from neue_regeln import geltungsbelege

class GeltungStellenIds(unittest.TestCase):
    def test_exact_metadata_change_only(self):
        old = '---\ndokument_id: br7\ngilt_fuer:\n  - fragdenstaat_id: 85 # alte Nummer\n    fundstelle: https://example.org/pdf\ntitelquelle: {fragdenstaat_id: 85}\n---\n\n# Original\n'
        new, count = umstellen(old, {85:'bs62'})
        self.assertEqual(count, 1)
        self.assertEqual(new, old.replace('- fragdenstaat_id: 85','- stellen_id: bs62'))
        self.assertEqual(umstellen(new, {85:'bs62'}), (new,0))
        with self.assertRaisesRegex(ValueError,'eindeutige'):
            umstellen(old, {})
    def test_no_new_external_id(self):
        x={'fragdenstaat_id':85,'fundstelle':'https://example.org/1','begruendung':'Test'}
        with self.assertRaisesRegex(ValueError,'stellen_id'):
            geltungsbelege({'gilt_fuer':[x]})
        del x['fragdenstaat_id']
        self.assertEqual(list(geltungsbelege({'gilt_fuer':[{**x,'stellen_id':'bs100'}]})),['bs100'])
