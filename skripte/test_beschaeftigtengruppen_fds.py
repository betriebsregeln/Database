from unittest import TestCase

from beschaeftigtengruppen_fds import propose

REV = "a" * 40


def place(number, name, fds=None, folder="test"):
    return f"Stellen/{folder}/bs{number}.md", {
        "stellen_id": f"bs{number}", "name": name, "fragdenstaat_id": fds,
    }


def group(number, name):
    return {"art": "geltungsgruppe", "name": name,
            "uebergeordnet_stellen_id": f"bs{number}"}


class FragDenStaatGruppenTest(TestCase):
    def test_id_erzeugt_nur_abstrakten_und_ungeprueften_vorschlag(self):
        run = propose([place(1, "Beispiel", "12"), place(2, "Ohne ID"),
                       place(3, "Ungültig", True), place(4, "Ohne Wikidata", 44)], [], REV)
        self.assertEqual([x["stellen_id"] for x in run["vorschlaege"]], ["bs1", "bs4"])
        row = run["vorschlaege"][0]
        self.assertEqual(row["gruppenname"], "Beschäftigte von Beispiel")
        self.assertEqual(row["uebergeordnet_stellen_id"], "bs1")
        self.assertEqual(row["status"], "vorschlag_ungeprueft")
        self.assertNotIn("gilt_fuer", row)
        self.assertNotIn("fundstelle", row)

    def test_doppelte_fragdenstaat_und_stellen_ids_werden_nicht_vorgeschlagen(self):
        run = propose([place(1, "A", 12), place(2, "B", "12"),
                       place(3, "C", 13), place(3, "C", 14, folder="doppelt")], [], REV)
        self.assertFalse(run["vorschlaege"])
        self.assertEqual(run["ausgelassen"], {"mehrdeutige_id": 4})

    def test_bestehende_und_untergruppen_getrennt_pruefen(self):
        run = propose([place(1, "Stelle am Standort X", 12), place(2, "Stelle B", 13),
                       place(3, "Stelle C", 14)],
                      [group(1, "Mitarbeitende der Stelle am Standort X"),
                       group(2, "Beschäftigte im Anwendungsbereich von Z")], REV)
        self.assertEqual([x["stellen_id"] for x in run["vorschlaege"]], ["bs3"])
        self.assertEqual([x["stellen_id"] for x in run["pruefbedarf"]], ["bs2"])
        self.assertEqual(run["ausgelassen"]["allgemeine_gruppe_bereits_vorhanden"], 1)
