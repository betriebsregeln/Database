import unittest
from regel_links_migrieren import rewrite


class RegelLinksTests(unittest.TestCase):
    def test_interne_links_behalten_das_neue_praefix(self):
        target = {"Vereinbarungen/br360": "Vereinbarungen/r360"}
        self.assertEqual(
            rewrite("[Regel](../Vereinbarungen/br360/dokument.md#geltung)", "Gruppen/README.md", target),
            "[Regel](../Vereinbarungen/r360/dokument.md#geltung)",
        )
        self.assertEqual(
            rewrite("[Regel](br360/dokument.md)", "Vereinbarungen/README.md", target),
            "[Regel](r360/dokument.md)",
        )
        pinned = "https://github.com/betriebsregeln/Database/blob/abc123/Vereinbarungen/br360/dokument.md"
        self.assertEqual(rewrite(pinned, "README.md", target), pinned)
