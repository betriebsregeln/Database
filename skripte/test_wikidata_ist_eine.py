import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from wikidata_ist_eine import batches, direct_classes, snapshot, store_ids, main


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

    def test_scanner_current_and_legacy_ids(self):
        with tempfile.TemporaryDirectory() as root:
            base = Path(root) / "Stellen" / "00001-00400"
            base.mkdir(parents=True)
            fixtures = [
                "wikidata: {id: Q1478016}",
                "wikidata_id: Q42",
                "wikidata: {id: Q42}\nwikidata_id: Q42",
                "wikidata: {id: Q23}\nwikidata_id: invalid",
                "wikidata: {id: Q0}\nwikidata_id: Q24",
                "wikidata: {id: null}",
                "wikidata: Q999",
                "name: Ohne Wikidata",
            ]
            for index, fixture in enumerate(fixtures, 1):
                (base / f"bs{index}.md").write_text(f"---\n{fixture}\n---\n", encoding="utf-8")
            self.assertEqual(store_ids(Path(root)), {"Q1478016", "Q42", "Q23", "Q24"})

    def test_conflict_aborts_before_api_and_preserves_output(self):
        with tempfile.TemporaryDirectory() as root:
            base = Path(root) / "Stellen"
            base.mkdir()
            (base / "bs158.md").write_text(
                "---\nwikidata: {id: Q1478016}\nwikidata_id: Q42\n---\n", encoding="utf-8")
            out = Path(root) / "ist-eine.json"
            original = b'{"stellen":{"Q42":["Q2"]}}\n'
            out.write_bytes(original)
            with patch("sys.argv", ["wikidata_ist_eine", "--root", root, "--out", str(out)]), \
                    patch("wikidata_ist_eine.snapshot") as snapshot_mock:
                with self.assertRaisesRegex(ValueError, r"bs158\.md.*Q1478016 / Q42"):
                    main()
                snapshot_mock.assert_not_called()
            self.assertEqual(out.read_bytes(), original)

    def test_main_reads_current_format_and_writes_profile(self):
        with tempfile.TemporaryDirectory() as root:
            base = Path(root) / "Stellen"
            base.mkdir()
            (base / "bs158.md").write_text("---\nwikidata:\n  id: Q1478016\n---\n", encoding="utf-8")
            out = Path(root) / "ist-eine.json"

            def get(ids, prop):
                for key in ids:
                    yield key, ({"claims": {"P31": [claim("Q2")],
                                            "P1454": [claim("Q3")]}, "lastrevid": 42}
                                if prop == "claims|info" else {"labels": {"de": {"value": "Behörde"}}})

            with patch("sys.argv", ["wikidata_ist_eine", "--root", root, "--out", str(out)]), \
                    patch("wikidata_ist_eine.snapshot", side_effect=lambda ids: snapshot(ids, get)):
                main()
            data = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(data["stellen"], {"Q1478016": ["Q2"]})
            self.assertEqual(data["revisionen"], {"Q1478016": 42})
            self.assertEqual(data["stellenfelder"]["Q1478016"]["rechtsform"][0]["wert"], "Q3")


if __name__ == "__main__":
    unittest.main()
