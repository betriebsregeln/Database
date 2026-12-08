import json
import subprocess
import tempfile
import unittest
from pathlib import Path

import neue_regeln as app


class NeueRegelnTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.git("init", "-q")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "user.name", "Test")
        schema = Path(__file__).resolve().parents[1] / "DATENFELDER.md"
        self.put("DATENFELDER.md", schema.read_text())
        self.put("Stellen/00001-00400/bs62.md", "---\nstellen_id: bs62\nfragdenstaat_id: 85\n---\n")
        self.put("Vereinbarungen/br1/dokument.md", "---\ndokument_id: br1\nart: vereinbarung\n---\n")
        self.git("add", ".")
        self.git("commit", "-qm", "Ausgangsbestand")
        self.base = self.git("rev-parse", "HEAD").strip()

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.root), *args], text=True)

    def put(self, path, text):
        output = self.root / path
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(text)

    def rule(self, folder="Weisungen/br2", typ="dienstanweisung", extra="",
             identifier="br2", title="Neue Anweisung", certainty="sicher", provider="bs62"):
        self.put(f"{folder}/dokument.md",
                 f"---\ndokument_id: {identifier}\ntitel: {title}\nregeltyp: {typ}\nregeltyp_sicherheit: {certainty}\n"
                 f"bereitgestellt_von: {provider}\n{extra}---\n\n## Text\n")
        self.git("add", ".")

    def test_art_and_json_only_generated_by_the_normalizer(self):
        self.rule()
        generated = app.pruefen(self.root, self.base)
        md, js = (Path(f"Weisungen/br2/dokument.{e}") for e in ("md", "json"))
        self.assertNotIn("art:", (self.root / md).read_text())
        j = json.loads(generated[js])
        self.assertEqual(j["metadaten"]["art"], "weisung")
        self.assertEqual(j["text_markdown"], "## Text\n")
        self.assertEqual(app.lesen_md(generated[md])[0], j["metadaten"])
        for path, body in generated.items():
            self.put(path, body)
        self.git("add", ".")
        self.assertEqual(app.pruefen(self.root, self.base, generated_ok=True), {})
        with self.assertRaisesRegex(app.Formatfehler, "art nicht"):
            app.pruefen(self.root, self.base)

    def test_old_rule_does_not_need_new_fields(self):
        self.put("Vereinbarungen/br1/dokument.md", "---\ndokument_id: br1\nart: vereinbarung\n---\n\nAlte Regel.\n")
        self.git("add", ".")
        self.assertEqual(app.pruefen(self.root, self.base), {})

    def test_invalid_missing_fields_and_wrong_folder(self):
        path = "Weisungen/br2/dokument.md"
        self.rule()
        raw = (self.root / path).read_text()
        for field in ("dokument_id", "titel", "regeltyp", "regeltyp_sicherheit", "bereitgestellt_von"):
            with self.subTest(field=field):
                self.put(path, "".join(line for line in raw.splitlines(keepends=True)
                                      if not line.startswith(f"{field}:")))
                with self.assertRaisesRegex(app.Formatfehler, field):
                    app.pruefen(self.root, self.base)
        for args in ({"typ": "dienstvereinbarung"}, {"certainty": "offen"}, {"title": '""'},
                     {"extra": "art: null\n"}, {"typ": "unbekannt"},
                     {"extra": "titel: Zweiter Titel\n"}):
            with self.subTest(args=args):
                self.rule(**args)
                with self.assertRaises(app.Formatfehler):
                    app.pruefen(self.root, self.base)

    def test_duplicate_between_directories(self):
        self.rule("Weisungen/br1", identifier="br1")
        with self.assertRaisesRegex(app.Formatfehler, "doppelt"):
            app.pruefen(self.root, self.base)

    def test_existing_id_cannot_be_changed_into_duplicate(self):
        self.rule()
        self.put("Vereinbarungen/br1/dokument.md", "---\ndokument_id: br2\n---\n")
        self.git("add", ".")
        with self.assertRaisesRegex(app.Formatfehler, "dokument_id darf nicht geändert"):
            app.pruefen(self.root, self.base)

    def test_art_in_supplied_json_is_rejected(self):
        self.rule(typ="richtlinie")
        self.put("Weisungen/br2/dokument.json", '{"metadaten":{"art":"weisung"}}')
        self.git("add", ".")
        with self.assertRaisesRegex(app.Formatfehler, "art auch in dokument.json"):
            app.pruefen(self.root, self.base)

    def test_provider_must_be_an_existing_bs_id(self):
        for provider in ("85", "bs0", "BS62", "bs00062", "bs999", "null", "[bs62]"):
            with self.subTest(provider=provider):
                self.rule(provider=provider)
                with self.assertRaisesRegex(app.Formatfehler, "bereitgestellt_von"):
                    app.pruefen(self.root, self.base)

    def test_provider_metadata_must_match_file(self):
        self.put("Stellen/00001-00400/bs62.md", "---\nstellen_id: bs63\n---\n")
        self.rule()
        with self.assertRaisesRegex(app.Formatfehler, "passt nicht"):
            app.pruefen(self.root, self.base)

    def test_typed_hamburg_agreement(self):
        self.rule("Vereinbarungen/br2", typ="hamburger_regelung_paragraf_93", certainty="unsicher")
        files = app.pruefen(self.root, self.base)
        json_text = files[Path("Vereinbarungen/br2/dokument.json")]
        self.assertEqual(json.loads(json_text)["metadaten"]["art"], "vereinbarung")


if __name__ == "__main__":
    unittest.main()
