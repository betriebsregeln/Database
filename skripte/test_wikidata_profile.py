import unittest
from wikidata_profile import public_profile
def snak(v):
    return {"snaktype":"value","datavalue":{"value":v}}
def make(value,rank="normal",**q):
    return {"rank":rank,"mainsnak":snak(value),"qualifiers":{k:[snak(v)] for k,v in q.items()}}
class Profile(unittest.TestCase):
    def test_owner_links_are_individual(self):
        rows=public_profile({"claims":{"P127":[
          make({"id":"Q21"},P1107={"amount":"+0.6","unit":"1"}),
          make({"id":"Q22"}),
        ],"P749":[make({"id":"Q33"},rank="deprecated"),make({"id":"Q34"})],
          "P1454":[make({"id":"Q35"})]}}, "Q10")
        self.assertEqual(rows["eigentuemer"][0]["anteil"],[{"wert":"+0.6","einheit":"1"}])
        self.assertTrue(rows["eigentuemer"][0]["quelle"].endswith("#P127"))
        self.assertNotIn("anteil",rows["eigentuemer"][1])
        self.assertEqual(rows["uebergeordnet"][0]["wert"],"Q34")
        self.assertEqual(rows["rechtsform"][0]["wert"],"Q35")
        self.assertNotIn("tarif_gewerkschaften",rows)
    def test_explicit_vals_only_and_dates(self):
        rows=public_profile({"id":"Q20","claims":{
          "P1448":[make({"text":"Firmenname GmbH","language":"de"},P580={"time":"+2000-00-00T00:00:00Z","precision":9})],
          "P856":[make("https://example.org/"),make("https://example.org/?token=do-not-expose"),make("javascript:alert(1)")],
          "P6744":[make("012"),make("42")]}}, "Q10")
        self.assertEqual(rows["amtlicher_name"][0]["seit"],[{"zeit":"+2000-00-00T00:00:00Z","genauigkeit":9}])
        self.assertEqual(rows["website"],[{"wert":"https://example.org/","quelle":"https://www.wikidata.org/wiki/Q20#P856"}])
        self.assertEqual(rows["fragdenstaat_id"][0]["wert"],"42")
