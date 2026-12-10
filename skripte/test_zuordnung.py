import json
import tempfile
import unittest
from pathlib import Path
import yaml
import zuordnung_paragraf93 as app

class TestZuordnung(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.top = Path(self.temp.name)
        self.root = self.top / "repo"
        for x in ("Stellen/00001-00400", "Vereinbarungen/br9", "Weisungen"):
            (self.root / x).mkdir(parents=True)
        for i, land, yes in [(31,"Hamburg",True),(32,"Hamburg",True),(33,"Hamburg",False),(34,"Bund",True)]:
            s={"stellen_id":f"bs{i}","name":f"Stelle {i}","fragdenstaat_id":i,"zustaendigkeit":land}
            if yes:s["hat_regeltypen"]=[{"regeltyp":app.TYP,"regeltyp_sicherheit":"unsicher","quelle":"https://example.org/namensliste"}]
            (self.root / "Stellen/00001-00400" / f"bs{i}.md").write_text("---\n"+yaml.safe_dump(s)+"---\n")
        self.rule={"dokument_id":"br9","titel":"Fiktive Vereinbarung","regeltyp":app.TYP,"heutige_geltung":"ungeprüft",
                   "gilt_fuer":[{"fragdenstaat_id":31,"fundstelle":"https://example.org/regel#alt","begruendung":"Alt"}]}
        self.rel=Path("Vereinbarungen/br9/dokument.md")
        (self.root/self.rel).write_text("---\n"+yaml.safe_dump(self.rule)+"---\n\n## Text\n")
        self.json_rel=self.rel.with_suffix(".json")
        (self.root/self.json_rel).write_text(app.json_text({"metadaten":self.rule,"schema_version":1,"text_markdown":"## Text\n","bilder":[]}))
        self.stellen,self.regeln=app.inventory(self.root)

    def test_only_hamburg_and_no_duplicate(self):
        d=app.draft(self.stellen,self.regeln)
        self.assertEqual(d["modus"],"nur_entwurf")
        self.assertEqual(d["stellenzahl"],2)
        self.assertEqual([x["fragdenstaat_id"] for x in d["regeln"][0]["gilt_fuer"]],[32])

    def test_export_preserves_original(self):
        def snapshot():
            return {p.relative_to(self.root):p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        before=snapshot()
        proof=self.top/"belege.json"
        proof.write_text(json.dumps([{"dokument_id":"br9","fragdenstaat_id":32,"fundstelle":"https://example.org/regel#umfang","begruendung":"Diese Stelle wird ausdrücklich erfasst.","geltung_geprueft":True}]))
        out=app.local_output(self.root,self.top/"export")
        self.assertEqual(app.export(self.root,out,proof,self.stellen,self.regeln),1)
        m, body=app.frontmatter(out/self.rel)
        j=json.loads((out/self.json_rel).read_text())
        self.assertEqual(m,j["metadaten"])
        self.assertEqual(body,"\n## Text\n")
        self.assertEqual(m["gilt_fuer"][0],{**{k:v for k,v in self.rule["gilt_fuer"][0].items() if k!="fragdenstaat_id"},"stellen_id":"bs31"})
        self.assertEqual(m["gilt_fuer"][1]["stellen_id"],"bs32")
        self.assertEqual(before,snapshot())

    def test_approval_and_scope_guards(self):
        proof=self.top/"belege.json"
        e={"dokument_id":"br9","fragdenstaat_id":32,"fundstelle":"https://example.org/namensliste","begruendung":"Behauptet","geltung_geprueft":True}
        out=self.top/"export"
        for changes in ({},{"geltung_geprueft":False},{"fragdenstaat_id":34}):
            proof.write_text(json.dumps([{**e,**changes}]))
            with self.assertRaises(ValueError):
                app.export(self.root,out,proof,self.stellen,self.regeln)
            self.assertFalse(out.exists())
        with self.assertRaises(ValueError):
            app.local_output(self.root,self.root/"entwurf.json")

    def test_multiple_sources(self):
        proof=self.top/"belege.json"
        out=self.top/"export"
        first="https://example.org/regel#umfang"
        more=["https://example.org/anlage#page=1", "https://example.org/stelle"]
        e={"dokument_id":"br9","fragdenstaat_id":32,"fundstelle":first,
           "begruendung":"Zusammen belegt", "geltung_geprueft":True}
        for invalid in ("https://example.org/stelle", [first], ["http://example.org/stelle"],
                        [None], ["https://example.org/namensliste"]):
            proof.write_text(json.dumps([{**e, "weitere_fundstellen":invalid}]))
            with self.assertRaises(ValueError):
                app.export(self.root,out,proof,self.stellen,self.regeln)
            self.assertFalse(out.exists())
        proof.write_text(json.dumps([{**e, "weitere_fundstellen":more}]))
        self.assertEqual(app.export(self.root,out,proof,self.stellen,self.regeln),1)
        m,_=app.frontmatter(out/self.rel)
        self.assertEqual(m["gilt_fuer"][1]["weitere_fundstellen"],more)
        self.assertEqual(m,json.loads((out/self.json_rel).read_text())["metadaten"])

    def test_retired_rule_not_exported(self):
        self.regeln["br9"][1]["metadaten"]["heutige_geltung"]="außer Kraft"
        proof=self.top/"belege.json"
        proof.write_text(json.dumps([{"dokument_id":"br9","fragdenstaat_id":32,"fundstelle":"https://example.org/detail","begruendung":"Belegt","geltung_geprueft":True}]))
        with self.assertRaises(ValueError):
            app.export(self.root,self.top/"export",proof,self.stellen,self.regeln)

if __name__=="__main__":
    unittest.main()
