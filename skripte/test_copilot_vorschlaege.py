import base64
import json
import subprocess
import tempfile
import unittest
from contextlib import chdir
from pathlib import Path

from copilot_vorschlaege import prepare


class Ablehnungen(unittest.TestCase):
    def test_gemischter_pr(self):
        with tempfile.TemporaryDirectory() as tmp, chdir(tmp):
            def git(*args):
                return subprocess.check_output(["git", *args]).decode().strip()

            def save(path, text):
                file = Path(path)
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text(text)

            def commit():
                git("add", ".")
                git("-c", "user.name=Test", "-c", "user.email=t@example.org", "commit", "-qm", "test")
                return git("rev-parse", "HEAD")

            git("init", "-q")
            place = "Stellen/00001-00400/bs1.md"
            rule = "Weisungen/r3/dokument.md"
            archive = "Weisungen/r3/dokument.json"
            good = "Weisungen/r4/dokument.md"
            save(place, "original\n")
            save("vorschlaege.json", '{"schema_version":1,"vorschlaege":[{"id":"alt"}]}')
            base = commit()
            for path in [place, rule, archive, good]:
                save(path, "neu\n")
            head = commit()
            notes = {key: [(p, "Widerspruch", "https://example.test/review")] for key, p in [("bs1", place), ("r3", rule)]}
            changes = prepare(7, base, head, notes)
            added = {r["path"]: base64.b64decode(r["contents"]) for r in changes["additions"]}
            self.assertEqual(set(added), {place, "vorschlaege.json"})
            self.assertEqual(added[place], b"original\n")
            self.assertEqual({row["path"] for row in changes["deletions"]}, {rule, archive})
            old, *new = json.loads(added["vorschlaege.json"])["vorschlaege"]
            self.assertEqual(old["id"], "alt")
            self.assertEqual(len(new), 2)
            self.assertTrue(all(v["status"] == "von_copilot_abgelehnt" and v["commit"] == head for v in new))
