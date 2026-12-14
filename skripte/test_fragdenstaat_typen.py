import unittest
from fragdenstaat_typen import ergaenzen, typen
from neue_regeln import geltungsvorgaben_geaendert
from schema_v2 import trifft_geltungsauswahl_zu

FIELD = 'fragdenstaat.classification.id'
TYPE = {'id': 330, 'name': 'Agentur für Arbeit'}


class TypenTest(unittest.TestCase):
    def test_import(self):
        text = '---\nfragdenstaat:\n  id: 50361\n  name: Test\n---\nText\n'
        profiles = [{'id': 50361, 'classification': {**TYPE, 'slug': 'test'}}]
        updated = ergaenzen(text, typen(profiles))
        self.assertIn('Agentur für Arbeit', updated)
        self.assertNotIn('slug', updated)
        self.assertEqual(ergaenzen(updated, typen(profiles)), updated)
        self.assertEqual(ergaenzen(text, {}), text)
        with self.assertRaises(ValueError):
            ergaenzen(updated, {50361: {**TYPE, 'id': 331}})

    def test_match(self):
        fd = {'id': 50361, 'classification': TYPE, 'jurisdiction': 'Saarland'}
        place = {'fragdenstaat': fd}
        self.assertTrue(geltungsvorgaben_geaendert(place, {}))
        self.assertTrue(trifft_geltungsauswahl_zu({FIELD: 330}, place, bool))
        self.assertFalse(trifft_geltungsauswahl_zu({FIELD: 330}, {}, bool))
        self.assertFalse(trifft_geltungsauswahl_zu({FIELD: 330, 'fragdenstaat.jurisdiction': 'Bund'}, place, bool))
        for value in (True, '330', 0, 331):
            self.assertFalse(trifft_geltungsauswahl_zu({FIELD: value}, place, bool))
