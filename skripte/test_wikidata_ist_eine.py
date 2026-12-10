from pathlib import Path
import tempfile
import unittest

from wikidata_ist_eine import batches, direct_classes, snapshot, store_ids


def claim(value, rank="normal", snaktype="value"):
    return {"rank": rank, "mainsnak": {"snaktype": snaktype, "datavalue": {"value": {"id": value}}}}


class TestP31(unittest.TestCase):
    def test_best_rank_and_duplicates(self):
        data = {"claims": {"P31": [claim("Q2"), claim("Q3", "deprecated"), claim("Q4", "preferred"), claim("Q4", "preferred")]}}
        self.assertEqual(direct_classes(data), ["Q4"])

    def test_novalue_is_not_class(self):
        data = {"claims": {"P31": [claim("Q2"), claim("Q3", "preferred", "novalue")]}}
        self.assertEqual(direct_classes(data), [])

    def test_redirect(self):
        def read(params):
            self.assertEqual(params["ids"], "Q1")
            return {"redirects": [{"from": "Q1", "to": "Q2"}], "entities": {"Q2": {"id": "Q2"}}}
        self.assertEqual(list(batches({"Q1"}, "claims", read)), [("Q1", {"id": "Q2"})])

    def test_incomplete_response_raises(self):
        with self.assertRaises(ValueError):
            list(batches({"Q1"}, "claims", lambda _: {"entities": {}}))

    def test_snapshot_labels(self):
        def get(ids, prop):
            for key in ids:
                yield key, ({"claims": {"P31": [claim("Q2")]}, "lastrevid": 42} if prop == "claims|info" else
                            {"labels": {"de": {"value": "Behörde"}}} if key == "Q2" else {})
        result = snapshot({"Q1"}, get)
        self.assertEqual(result["revisionen"], {"Q1": 42})
        self.assertEqual(result["klassen"], {"Q2": "Behörde", "Q99935030": "Oberste Bundesbehörde"})
        self.assertEqual(result["stellen"], {"Q1": ["Q2"]})

    def test_yaml_scanner_ignores_local_classes(self):
        with tempfile.TemporaryDirectory() as root:
            base = Path(root) / "Stellen" / "00001-00400"
            base.mkdir(parents=True)
            (base / "bs1.md").write_text("---\nwikidata_id: 'Q42'\nist_eine: [Q2]\n---\n", encoding="utf-8")
            (base / "bs2.md").write_text("---\nwikidata_id: null\n---\n", encoding="utf-8")
            self.assertEqual(store_ids(Path(root)), {"Q42"})


if __name__ == "__main__":
    unittest.main()
