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
        # Deckt zusätzlich den Stand vor Entfernung der zwei Regel-Felder ab,
        # auch wenn die echte Referenz bereits beide nicht mehr führt.
        schema = app.feldschema(self.schema)["Betriebsregel"]
        for field in ("regeltyp_sicherheit", "gruppen_id"):
            if (field,) not in schema:
                title = "### Feldpfade: Betriebsregel\n"
                self.schema = self.schema.replace(title, f"{title}| `{field}` | Alt-Testfeld |\n", 1)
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
        data = {"gruppen_id": gid, "name": gid, "art": "geltungsgruppe", **relations}
        if ("quellen",) in app.feldschema(self.schema)["Gruppe"]:
            data["quellen"] = [URL]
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

    def neues_regelschema(self):
        title = "### Feldpfade: Betriebsregel\n"
        start = self.schema.index(title) + len(title)
        end = self.schema.index("\n### ", start)
        rows = self.schema[start:end].splitlines(keepends=True)
        for field in ("regeltyp_sicherheit", "gruppen_id"):
            assert sum(row.startswith(f"| `{field}` |") for row in rows) == 1
            rows = [row for row in rows if not row.startswith(f"| `{field}` |")]
        self.schema = self.schema[:start] + "".join(rows) + self.schema[end:]
        self.put("DATENFELDER.md", self.schema)
        self.base = self.commit()

    def ohne_altfelder(self, **extra):
        data = {"dokument_id": "r1", "titel": "Rahmendienstvereinbarung",
                "regeltyp": "rahmendienstvereinbarung", "gilt_fuer": ["g1"], **extra}
        data["feldbelege"] = belege(*app.aussagen(data, "Betriebsregel"))
        self.record("Vereinbarungen/r1/dokument.md", data)
        self.git("add", ".")
        return data

    def test_rahmendienstvereinbarung_ohne_legacy_felder(self):
        self.neues_regelschema()
        self.group("g1", name="Alle Beschäftigten der ersten Behörde", stellen_ids=["bs1"])
        self.group("g2", name="Alle Beschäftigten der zweiten Behörde", stellen_ids=["bs2"])
        self.ohne_altfelder(gilt_fuer=["g1", "g2"])
        out = app.pruefen(self.root, self.base)
        meta = json.loads(out[PurePosixPath("Vereinbarungen/r1/dokument.json")])["metadaten"]
        self.assertEqual(meta["gilt_fuer"], ["g1", "g2"])
        self.assertIn(PurePosixPath("Stellen/00001-00400/bs2.md"), out)
        for field in ("regeltyp_sicherheit", "gruppen_id", "bereitgestellt_von"):
            self.assertNotIn(field, meta)
        place = app.lesen_md(out[PurePosixPath("Stellen/00001-00400/bs1.md")])[0]
        self.assertEqual(place["hat_regeltypen"][0]["regeltyp_sicherheit"], "sicher")
        self.assertEqual(place["hat_regeltypen"][0]["regeltyp"], "rahmendienstvereinbarung")

        self.group("g1", name="Alle Beschäftigten im gemeinsamen Geltungsbereich",
                   stellen_ids=["bs1", "bs2"])
        self.ohne_altfelder()
        shared = app.pruefen(self.root, self.base)
        self.assertIn(PurePosixPath("Stellen/00001-00400/bs1.md"), shared)
        self.assertIn(PurePosixPath("Stellen/00001-00400/bs2.md"), shared)
        self.assertNotIn(PurePosixPath("Stellen/00001-00400/bs3.md"), shared)

    def test_neue_regel_braucht_typ_beleg_aber_keine_herausgabe(self):
        self.neues_regelschema()
        self.group("g1")
        self.ohne_altfelder(bereitgestellt_von="bs2")
        out = app.pruefen(self.root, self.base)
        self.assertFalse(any(str(p).startswith("Stellen/") for p in out))
        for extra in ({"gruppen_id": "g1"}, {"regeltyp_sicherheit": "sicher"}):
            self.ohne_altfelder(**extra)
            with self.assertRaisesRegex(app.Formatfehler, "Nicht in DATENFELDER.md"):
                app.pruefen(self.root, self.base)
        self.ohne_altfelder(bereitgestellt_von="bs404")
        with self.assertRaisesRegex(app.Formatfehler, "bereitgestellt_von.*nicht eindeutig"):
            app.pruefen(self.root, self.base)
        data = self.ohne_altfelder()
        data["feldbelege"][0]["felder"].remove("regeltyp")
        self.record("Vereinbarungen/r1/dokument.md", data)
        with self.assertRaisesRegex(app.Formatfehler, "regeltyp braucht .*feldbelege"):
            app.pruefen(self.root, self.base)

    def test_altbestand_unsicher_bleibt_ohne_automatische_ableitung(self):
        self.neues_regelschema()
        self.group("g1", stellen_ids=["bs1"])
        self.group("g2", stellen_ids=["bs2"])
        data = self.rule(no=[])
        base = self.commit()
        data["gilt_fuer"] = ["g2"]
        self.record("Vereinbarungen/r1/dokument.md", data)
        out = app.pruefen(self.root, base)
        self.assertFalse(any(str(p).startswith("Stellen/") for p in out))
        meta = json.loads(out[PurePosixPath("Vereinbarungen/r1/dokument.json")])["metadaten"]
        self.assertEqual(meta["regeltyp_sicherheit"], "unsicher")
        data["regeltyp"] = "dienstanweisung"
        self.record("Vereinbarungen/r1/dokument.md", data)
        with self.assertRaisesRegex(app.Formatfehler, "gehört nach Weisungen"):
            app.pruefen(self.root, base)

    def test_bmw_geltung_und_json(self):
        self.group("g1", stellen_ids=["bs1"])
        self.group("g2", teilgruppe_von="g1")
        self.rule(regeltyp_sicherheit="sicher")
        out = app.pruefen(self.root, self.base)
        meta = json.loads(out[PurePosixPath("Vereinbarungen/r1/dokument.json")])["metadaten"]
        self.assertEqual((meta["art"], meta["gilt_fuer"], meta["gilt_nicht_fuer"]),
                         ("vereinbarung", ["g1"], ["g2"]))
        generated = out[PurePosixPath("Stellen/00001-00400/bs1.md")]
        self.assertIn("hat_regeltypen", generated)
        self.assertIn("namenslisten", generated)
        if ("hat_regeltypen", "quelle") not in app.feldschema(self.schema)["Stelle"]:
            md = app.lesen_md(generated)[0]
            self.assertNotIn("quelle", md["hat_regeltypen"][0])
            self.assertEqual(md["feldbelege"][0]["abrufdatum"], DAY)
            self.assertIn("hat_regeltypen[1].regeltyp", md["feldbelege"][0]["felder"])
            self.assertIn("hat_regeltypen[1].regeltyp_sicherheit", md["feldbelege"][0]["felder"])

    def test_canonical_rejects_new_duplicate_proofs_but_keeps_legacy_values(self):
        schema = app.feldschema(self.schema)
        if ("quellen",) in schema["Gruppe"]:
            self.skipTest("Feldbeleg-Bereinigung noch nicht im Test-Schema aktiviert.")
        self.group("g1", stellen_ids=["bs1"])
        self.rule(no=[])
        app.pruefen(self.root, self.base)
        for extra in ({"titelquelle": {"listenposition": 2}},
                      {"regeltyp_beleg": {"quelle": URL}},
                      {"evaluationen": [{"fundstelle": URL}]}):
            with self.subTest(extra=extra):
                self.rule(no=[], **extra)
                with self.assertRaisesRegex(app.Formatfehler, "Nicht in DATENFELDER.md"):
                    app.pruefen(self.root, self.base)
        old = {"gruppen_id": "g1", "name": "Bestand", "art": "geltungsgruppe",
               "quellen": [URL], "stellen_ids": ["bs1"]}
        old["feldbelege"] = belege(*app.aussagen(old, "Gruppe"))
        self.rule(no=[])
        self.record("Gruppen/g1.md", old)
        base = self.commit()
        self.record("Gruppen/g1.md", {**old, "name": "Bestand bestätigt"})
        self.git("add", ".")
        app.pruefen(self.root, base)
        self.record("Gruppen/g1.md", {**old, "quellen": [URL + "-neue-url"]})
        self.git("add", ".")
        with self.assertRaisesRegex(app.Formatfehler, "quellen"):
            app.pruefen(self.root, base)

    def test_canonical_manual_secure_place_tag(self):
        schema = app.feldschema(self.schema)
        if ("hat_regeltypen", "quelle") in schema["Stelle"]:
            self.skipTest("Feldbeleg-Bereinigung noch nicht im Test-Schema aktiviert.")
        meta = {"stellen_id": "bs1", "hat_regeltypen": [
            {"regeltyp": "dienstvereinbarung", "regeltyp_sicherheit": "sicher"}]}
        meta["feldbelege"] = belege(*app.aussagen(meta, "Stelle"))
        path = "Stellen/00001-00400/bs1.md"
        self.record(path, meta)
        self.git("add", ".")
        generated = app.lesen_md(app.pruefen(self.root, self.base)[PurePosixPath(path)])[0]
        self.assertIn("dienstvereinbarung", generated["namenslisten"]["dienstvereinbarungen"]["regeltypen"])
        self.assertNotIn("quelle", generated["hat_regeltypen"][0])
        self.assertEqual(generated["feldbelege"][0]["abrufdatum"], DAY)
        self.record(path, {**meta, "feldbelege": []})
        self.git("add", ".")
        with self.assertRaisesRegex(app.Formatfehler, "Fundstelle und Abrufdatum"):
            app.pruefen(self.root, self.base)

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
        for extras, why in [({"heutige_geltung": "ungeprüft"}, "heutige_geltung"), ({"titelquelle": URL}, "titelquelle")]:
            self.rule(no=[], **extras)
            with self.assertRaisesRegex(app.Formatfehler, why):
                app.pruefen(self.root, self.base)
