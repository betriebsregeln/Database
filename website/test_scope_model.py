import unittest
from scope_model import project_scope, evidence_for, public_tarifkontakte, public_rule_evidence, schema_fields

class ScopeProjection(unittest.TestCase):
    def setUp(self):
        self.groups = {
            'g1': {'name':'Beschäftigte','stellen_ids':['bs1']},
            'g2': {'name':'Auszubildende','teilgruppe_von':'g1'},
            'g3': {'name':'Auszubildende in Teilzeit','teilgruppe_von':'g2'},
            'g4': {'name':'Mehrere Stellen','stellen_ids':['bs1','bs2']},
            'g5': {'name':'Nur eine Stelle unbekannt','teilgruppe_von':'g4'},
            'g6': {'name':'Explizite Stelle','teilgruppe_von':'g4','stellen_ids':['bs2']},
            'g7': {'name':'Fehler','teilgruppe_von':'g8'},
            'g8': {'name':'Fehler','teilgruppe_von':'g7'},
        }
        self.names = dict.fromkeys(['bs1','bs2'])
    def test_inclusions_and_exclusions(self):
        ids, proj = project_scope({'gilt_fuer':['g1'],'gilt_nicht_fuer':['g2']},self.groups,self.names,{})
        self.assertEqual(ids,{'bs1'})
        self.assertEqual(proj['geltung_gruppen_je_stelle'], {'bs1':['Beschäftigte']})
        self.assertEqual(proj['ausnahmen_je_stelle'], {'bs1':['Auszubildende']})
    def test_legacy_and_parent_fallback(self):
        self.assertEqual(project_scope({'gilt_fuer':[{'stellen_id':'bs2'}]},self.groups,self.names,{}),({'bs2'},{}))
        for group, expected in [('g2',{'bs1'}),('g5',set()),('g6',{'bs2'})]:
            ids, proj = project_scope({'gilt_fuer':[group]},self.groups,self.names,{})
            self.assertEqual(ids,expected)
    def test_unrelated_exclusions_and_cycles_fail(self):
        for yes,no in [(['g1'],['g6']),(['g1','g3'],['g2']),(['g1'],['g1']),(['g7'],[]),(['g99'],[]),(['g1','g1'],[])]:
            with self.assertRaises(ValueError):
                project_scope({'gilt_fuer':yes,'gilt_nicht_fuer':no},self.groups,self.names,{})
    def test_preferred_field_evidence(self):
        row={'feldbelege':[{'felder':['titel'],'fundstelle':'https://example.test/titel'},
                            {'felder':['geltung_bestaetigt_am'],'fundstelle':'https://example.test/bestaetigung'}]}
        self.assertEqual(evidence_for(row,'titel',lambda x:x,'https://example.test/alt'),'https://example.test/titel')
        self.assertEqual(evidence_for(row,'geltung_bestaetigt_am',lambda x:x),'https://example.test/bestaetigung')
        self.assertEqual(evidence_for(row,'original',lambda x:x,'https://example.test/alt'),'https://example.test/alt')

class ProofProjection(unittest.TestCase):
    def safe(self,value):
        return value if isinstance(value,str) and 'token=' not in value else None

    def test_only_allowed_schema_columns(self):
        md = """## Regeln
### Feldpfade: Betriebsregel
Text enthält `fake`.
#### Geltungsbereich
| Feld | Inhalt |
| --- | --- |
| `geltung` | `fake` ist kein Feld. |
### Feldpfade: Gruppenregel
| `legacy` | alt |
"""
        self.assertEqual(schema_fields(md,'Betriebsregel'),['geltung'])

    def test_preferred_type_and_legacy_basis(self):
        row={'regeltyp':'dienstvereinbarung','regeltyp_beleg':{'quelle':'https://example.test/alt','rechtsgrundlage':'§ 93'},
             'feldbelege':[{'felder':['regeltyp'],'fundstelle':'https://example.test/typ'}],
             'original':'https://example.test/original','anlagen':[{'quelle':'https://example.test/anlage'}]}
        out=public_rule_evidence(row,self.safe)
        self.assertEqual(out['regeltyp_quellenlink'],'https://example.test/typ')
        self.assertEqual(out['rechtsgrundlage'],'§ 93')
        self.assertEqual(public_rule_evidence({**row,'rechtsgrundlage':'§ 94'},self.safe)['rechtsgrundlage'],'§ 94')
        self.assertEqual(public_rule_evidence({**row,'feldbelege':[]},self.safe)['regeltyp_quellenlink'],'https://example.test/alt')
        self.assertEqual(row['anlagen'][0]['quelle'],'https://example.test/anlage')

    def test_tariff_sources_are_specific_and_fallback_works(self):
        row={'tarif_gewerkschaften':[{'stellen_id':'bs2','bereich':'Werk A','quelle':'https://example.test/alt'},
                                   {'stellen_id':'bs3','bereich':'Werk B'},
                                   {'stellen_id':'bs4','bereich':'Werk C','quelle':'https://example.test/anderer'}],
             'feldbelege':[{'felder':['tarif_gewerkschaften[1].bereich'],'fundstelle':'https://example.test/neu'},
                           {'felder':['tarif_gewerkschaften[2].stellen_id'],'fundstelle':'https://example.test/secret?token=hidden'}]}
        self.assertEqual([x['quelle'] for x in public_tarifkontakte(row,self.safe)], ['https://example.test/neu','https://example.test/anderer'])

if __name__ == '__main__':
    unittest.main()
