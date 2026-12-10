import json
import subprocess
import tempfile
import unittest
from pathlib import Path, PurePosixPath

import yaml

import neue_regeln as app
from datenfelder import feldbelege_pruefen
from gruppengeltung import Gruppennetz
from schema_testhilfe import klassischer_stand


URL = "https://example.org/quelle.pdf#page=1"
DAY = "2024-05-01"


def belege(*fields, bemerkung=True):
    return [{"felder": list(fields), "fundstelle": URL, "abrufdatum": DAY,
             **({"bemerkung": "Die verlinkte Fassung nennt den Wert."} if bemerkung else {})}]


class Gruppentest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.schema = (Path(__file__).resolve().parents[1] / "DATENFELDER.md").read_text()
        self.git("init", "-q")
        self.git("config", "user.email", "test@example.org")
        self.git("config", "user.name", "Test")
        self.put("DATENFELDER.md", self.schema)
        for sid in ("bs1", "bs2", "bs3"):
            self.record(f"Stellen/00001-00400/{sid}.md", {"stellen_id": sid})
        self.base = self.commit()

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.root), *args], text=True)

    def commit(self):
        self.git("add", ".")
        self.git("commit", "-qm", "Teststand")
        return self.git("rev-parse", "HEAD").strip()

    def put(self, path, text):
        output = self.root / path
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(text)

    def record(self, path, data):
        self.put(path, "---\n" + yaml.safe_dump(data, sort_keys=False) + "---\n\n# Text\n")

    def group(self, gid, **relations):
        data = {"gruppen_id": gid, "name": gid, "art": "geltungsgruppe", "quellen": [URL], **relations}
        data["feldbelege"] = belege(*app.aussagen(data, "Gruppe"))
        self.record(f"Gruppen/{gid}.md", data)

    def rule(self, yes=("g1",), no=("g2",), **kwargs):
        data = {"dokument_id": "r1", "titel": "Test", "regeltyp": "dienstvereinbarung",
                "regeltyp_sicherheit": "unsicher", "bereitgestellt_von": "bs1",
                "gilt_fuer": list(yes), "gilt_nicht_fuer": list(no), **kwargs}
        data["feldbelege"] = belege(*app.aussagen(data, "Betriebsregel"))
        self.record("Vereinbarungen/r1/dokument.md", data)
        self.git("add", ".")
        return data

    def test_bmw_geltung_und_json(self):
        self.group("g1", stellen_ids=["bs1"])
        self.group("g2", teilgruppe_von="g1")
        self.rule(regeltyp_sicherheit="sicher", regeltyp_beleg={"quelle": URL})
        out = app.pruefen(self.root, self.base)
        meta = json.loads(out[PurePosixPath("Vereinbarungen/r1/dokument.json")])["metadaten"]
        self.assertEqual((meta["art"], meta["gilt_fuer"], meta["gilt_nicht_fuer"]),
                         ("vereinbarung", ["g1"], ["g2"]))
        generated = out[PurePosixPath("Stellen/00001-00400/bs1.md")]
        self.assertIn("hat_regeltypen", generated)
        self.assertIn("namenslisten", generated)

    def test_exclusion_and_overlap(self):
        self.group("g1", stellen_ids=["bs1"])
        self.group("g2", teilgruppe_von="g1")
        self.group("g3", teilgruppe_von="g2")
        self.group("g4", stellen_ids=["bs2"])
        self.rule(no=["g3"])
        app.pruefen(self.root, self.base)
        for yes, no, err in [(["g1"], ["g4"], "keine Teilgruppe"), (["g1"], ["g1"], "Dieselbe Gruppe"),
                             (["g1", "g3"], ["g2"], "ausgeschlossenen Gruppe"), (["g1"], ["g9"], "Gruppe g9 fehlt"),
                             (["g1", "g1"], [], "eindeutiger"), ([], [], "mindestens eine"),
                             (["g1"], ["g2", "g2"], "eindeutiger")]:
            with self.subTest(yes=yes, no=no):
                self.rule(yes, no)
                with self.assertRaisesRegex(app.Formatfehler, err):
                    app.pruefen(self.root, self.base)

    def test_changes_recheck_unchanged_rules(self):
        self.group("g1", stellen_ids=["bs1"])
        self.group("g2", teilgruppe_von="g1")
        self.group("g3")
        self.rule()
        base = self.commit()
        self.group("g2", teilgruppe_von="g3")
        self.commit()
        with self.assertRaisesRegex(app.Formatfehler, "keine Teilgruppe"):
            app.pruefen(self.root, base)

    def test_deletion_of_referenced_groups_and_places(self):
        self.group("g1", stellen_ids=["bs1"])
        self.group("g2", teilgruppe_von="g1")
        self.rule()
        base = self.commit()
        self.git("rm", "Gruppen/g2.md")
        with self.assertRaisesRegex(app.Formatfehler, "Gruppe g2 fehlt"):
            app.pruefen(self.root, base)
        self.git("restore", "--source", base, "--staged", "--worktree", "Gruppen/g2.md")
        self.git("rm", "Stellen/00001-00400/bs1.md")
        with self.assertRaisesRegex(app.Formatfehler, "Stelle bs1 ist nicht eindeutig vorhanden"):
            app.pruefen(self.root, base)

    def test_cycle_is_rejected_without_rule(self):
        self.group("g1", teilgruppe_von="g2")
        self.group("g2", teilgruppe_von="g1")
        self.git("add", ".")
        with self.assertRaisesRegex(app.Formatfehler, "Kreis"):
            app.pruefen(self.root, self.base)

    def test_inheritance_is_precise(self):
        data = {gid: {"gruppen_id": gid, **value} for gid, value in {
            "g1": {"stellen_ids": ["bs1", "bs2"]}, "g2": {"teilgruppe_von": "g1"},
            "g3": {"teilgruppe_von": "g2", "stellen_ids": ["bs1"]}, "g4": {"teilgruppe_von": "g3"},
            "g5": {"teilgruppe_von": "g2", "stellen_ids": ["bs3"]}}.items()}
        graph = Gruppennetz(data.get, lambda sid: True)
        self.assertEqual(graph.stellen("g2"), [])
        self.assertEqual(graph.stellen("g4"), ["bs1"])
        with self.assertRaisesRegex(ValueError, "außerhalb"):
            graph.stellen("g5")

    def test_legacy_scope_is_preserved_but_not_addable(self):
        self.put("DATENFELDER.md", klassischer_stand(self.schema))
        self.commit()
        old = self.rule(yes=[{"stellen_id": "bs1", "begruendung": "Geltung", "fundstelle": URL}])
        old.pop("gilt_nicht_fuer")
        old["feldbelege"] = belege(*app.aussagen(old, "Betriebsregel"), bemerkung=False)
        self.record("Vereinbarungen/r1/dokument.md", old)
        self.commit()
        self.put("DATENFELDER.md", self.schema)
        base = self.commit()
        self.record("Vereinbarungen/r1/dokument.md", {**old, "titel": "Überarbeitet",
                    "feldbelege": belege(*app.aussagen(old, "Betriebsregel"))})
        self.git("add", ".")
        app.pruefen(self.root, base)
        wrong = {**old, "gilt_fuer": [{"stellen_id": "bs2", "begruendung": "Geltung", "fundstelle": URL}]}
        wrong["feldbelege"] = belege(*app.aussagen(wrong, "Betriebsregel"))
        self.record("Vereinbarungen/r1/dokument.md", wrong)
        with self.assertRaisesRegex(app.Formatfehler, "stellen_id"):
            app.pruefen(self.root, base)

    def test_legacy_beleg_only_if_unchanged(self):
        old = {"titel": "Alt", "feldbelege": belege("titel", bemerkung=False)}
        feldbelege_pruefen(old, old, "Betriebsregel", app.ist_beleg_url, bemerkungspflicht=True)
        for new in ({**old, "titel": "Neu"}, {**old, "feldbelege": [{**old["feldbelege"][0], "abrufdatum": "2024-06-02"}]}):
            with self.assertRaisesRegex(ValueError, "bemerkung"):
                feldbelege_pruefen(new, old, "Betriebsregel", app.ist_beleg_url, bemerkungspflicht=True)

    def test_altwert_nicht_neu_setzen(self):
        self.group("g1", stellen_ids=["bs1"])
        for extras, why in [({"heutige_geltung": "ungeprüft"}, "heutige_geltung"), ({"titelquelle": URL}, "Namenslistenkontext")]:
            self.rule(no=[], **extras)
            with self.assertRaisesRegex(app.Formatfehler, why):
                app.pruefen(self.root, self.base)
