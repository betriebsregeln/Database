import json
from pathlib import Path
import tempfile
import unittest

from neue_regeln import Formatfehler, ID, feldformat, regel_id_schluessel
from regel_ids_migrationsplan import plan
from regeln_im_pr import RULE_PATH


class MigrationsplanTests(unittest.TestCase):
    def make(self, root, category, rule_id, json_id=None):
        d = root / category / rule_id
        d.mkdir()
        (d / "dokument.md").write_text(f"---\ndokument_id: {rule_id}\n---\n", encoding="utf-8")
        (d / "dokument.json").write_text(json.dumps({"metadaten": {"dokument_id": json_id or rule_id}}), encoding="utf-8")
        return d

    def folders(self, directory):
        root = Path(directory)
        for k in ("Vereinbarungen", "Weisungen"):
            (root / k).mkdir()
        return root

    def test_nummer_bleibt_und_dateien_unveraendert(self):
        with tempfile.TemporaryDirectory() as d:
            root = self.folders(d)
            old = self.make(root, "Vereinbarungen", "br93")
            self.make(root, "Weisungen", "r4")
            out = plan(root)
            self.assertEqual(len(out["verschiebungen"]), 1)
            self.assertEqual(out["verschiebungen"][0]["pfad_neu"], "Vereinbarungen/r93")
            self.assertTrue(old.is_dir())
            self.assertEqual(out["blocker"], [])

    def test_kollision_und_unpassende_json_id(self):
        with tempfile.TemporaryDirectory() as d:
            root = self.folders(d)
            self.make(root, "Vereinbarungen", "br7", json_id="br8")
            self.make(root, "Weisungen", "r7")
            self.assertEqual(len(plan(root)["blocker"]), 2)

    def test_kompatible_technische_schluessel(self):
        for rule_id in ("br1", "r1"):
            self.assertTrue(ID.fullmatch(rule_id))
            self.assertTrue(RULE_PATH.fullmatch(f"Vereinbarungen/{rule_id}/dokument.md"))
            self.assertEqual(regel_id_schluessel(rule_id), "r1")
        for rule_id in ("gr1", "bs1", "g1", "r01"):
            self.assertFalse(ID.fullmatch(rule_id))

    def test_br_fuer_neue_regeln_verboten(self):
        with self.assertRaisesRegex(Formatfehler, "br-IDs sind nicht erlaubt"):
            feldformat({"dokument_id": "br1"}, Path("Vereinbarungen/br1"), {})
