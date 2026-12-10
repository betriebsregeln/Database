import os
import unittest
from pathlib import PurePosixPath
from unittest.mock import patch, call
import regeln_im_pr as app


class PrTest(unittest.TestCase):
    def setUp(self):
        self.base, self.head, self.generated = ("a"*40, "b"*40, "c"*40)
        self.event = {"number": 42, "pull_request": {"head": {"sha": self.head}}}
        self.pr = {
            "state": "open", "base": {"sha": self.base, "ref": "main"},
            "head": {"sha": self.head, "ref": "neue-regel", "repo": {"full_name": app.REPO}},
        }
        self.latest = {**self.pr, "head": {**self.pr["head"], "sha": self.generated}}
        self.md = PurePosixPath("Vereinbarungen/br99999/dokument.md")
        self.addCleanup(patch.stopall)
        patch.object(app, "namenswechsel_pruefen", return_value=False).start()
        self.state = patch.object(app, "pr_state", side_effect=[self.pr, self.latest]).start()
        self.status = patch.object(app, "status").start()
        patch.object(app, "main_tip", return_value=self.base).start()
        self.normalized = patch.object(app, "already_normalized", return_value=False).start()
        self.write = patch.object(app, "commit_rule_files", return_value=self.generated).start()
        self.validate = patch.object(app, "pruefen", return_value={self.md: "art: vereinbarung"}).start()
        self.git = patch.object(app, "git", side_effect=["", "d"*40, f"{self.base} {self.head}", "", ""]).start()
        patch.object(app.Path, "read_text", return_value="Vertrauenswürdige Tabelle").start()
        self.mapping = patch.object(app, "typen_aus_tabelle", return_value={"dienstvereinbarung": "vereinbarung"}).start()
        self.anchor = patch.object(app, "letzter_bot_commit", return_value=None).start()

    def test_write_only_to_pr_head_and_mark_new_tip(self):
        app.process(self.event)
        self.write.assert_called_once_with("neue-regel", self.head, {self.md: "art: vereinbarung"})
        self.status.assert_has_calls([
            call(self.head, "pending", "Regeldateien werden geprüft."),
            call(self.generated, "success", "Regeldateien automatisch erzeugt und geprüft."),
        ])
        self.assertEqual(self.validate.call_args.kwargs["mapping"], self.mapping.return_value)
        self.assertFalse(self.validate.call_args.kwargs["generated_ok"])

    def test_waits_until_commit_is_visible_in_pr_api(self):
        self.state.side_effect = [self.pr, self.pr, self.latest]
        with patch.object(app.time, "sleep") as pause:
            app.process(self.event)
        pause.assert_called_once_with(2)
        self.assertEqual(self.status.call_args.args[:2], (self.generated, "success"))

    def test_fork_with_new_rule_cannot_get_write(self):
        self.pr["head"]["repo"]["full_name"] = "fork/Database"
        with self.assertRaisesRegex(SystemExit, "Fork"):
            app.process(self.event)
        self.write.assert_not_called()
        self.assertEqual(self.status.call_args.args[1], "failure")

    def test_fork_with_no_new_rule_can_pass(self):
        self.pr["head"]["repo"]["full_name"] = "fork/Database"
        self.state.side_effect = [self.pr, self.pr]
        self.validate.return_value = {}
        app.process(self.event)
        self.write.assert_not_called()
        self.assertEqual(self.status.call_args.args[:2], (self.head, "success"))

    def test_stale_head_cannot_get_write(self):
        self.event["pull_request"]["head"]["sha"] = "f"*40
        app.process(self.event)
        self.status.assert_not_called()
        self.write.assert_not_called()

    def test_generated_tip_can_be_checked_again(self):
        self.normalized.return_value = True
        self.validate.return_value = {}
        self.state.side_effect = [self.pr, self.pr]
        app.process(self.event)
        self.write.assert_not_called()
        self.status.assert_called_once_with(self.head, "success", "Regeldateien automatisch erzeugt und geprüft.")
        self.assertTrue(self.validate.call_args.kwargs["generated_ok"])


class AusgabePfadTest(unittest.TestCase):
    def test_graphql_allows_stellen_markdown_but_not_other_files(self):
        path = PurePosixPath("Stellen/02001-02400/bs2137.md")
        sha = "a" * 40
        result = {"data": {"createCommitOnBranch": {"commit": {"oid": sha}}}}
        with patch.object(app, "api", return_value=result) as api:
            self.assertEqual(app.commit_rule_files("entwurf", sha, {path: "namenslisten:"}), sha)
            additions = api.call_args.args[1]["variables"]["input"]["fileChanges"]["additions"]
            self.assertEqual(additions[0]["path"], path.as_posix())
            with self.assertRaisesRegex(app.Formatfehler, "Unerwarteter Ausgabepfad"):
                app.commit_rule_files("entwurf", sha, {PurePosixPath("Stellen/README.md"): "kein Datensatz"})


if __name__ == "__main__":
    unittest.main()
