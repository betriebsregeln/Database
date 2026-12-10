import unittest
from beschaeftigtengruppen import propose


def place(bs, name):
    return [(f"Stellen/{bs}.md", {"stellen_id": bs, "name": name})]


class VorschlaegeTest(unittest.TestCase):
    def test_mehrere_p31_nur_ein_vorschlag_und_beleg(self):
        matches = [("Q9322","Q249556",False), ("Q9322","Q270791",False)]
        rows, skipped = propose({"Q9322": place("bs1","Deutsche Bahn")}, set(),
                                matches,"2026-12-10","a"*40)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["uebergeordnet_stellen_id"], "bs1")
        self.assertIn("Q249556", rows[0]["direkte_p31"])
        self.assertEqual(rows[0]["fundstelle"], "https://www.wikidata.org/wiki/Q9322#P31")
        self.assertNotIn("gilt_fuer", rows[0])
        self.assertFalse(skipped)

    def test_keine_organisationen_ohne_erlaubte_klasse(self):
        rows, counts = propose({"Q1": place("bs1","Beispiel")},set(),
                               [("Q1","Q43229",False)],"2026-12-10","a"*40)
        self.assertEqual((rows, counts), ([], {}))

    def test_bestehende_und_aufgeloeste_und_mehrdeutige_sind_ausgeschlossen(self):
        rows, counts = propose(
            {"Q1":place("bs1","Alt"),"Q2":place("bs2","Geschlossen"),
             "Q3":place("bs3","Doppel")+place("bs4","Doppel")},
            {"bs1"},
            [("Q1","Q783794",False),("Q2","Q4830453",True),("Q3","Q4830453",False)],
            "2026-12-10","a"*40)
        self.assertFalse(rows)
        self.assertEqual(sum(counts.values()),3)

if __name__ == "__main__":
    unittest.main()
