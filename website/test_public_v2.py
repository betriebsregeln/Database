from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from public_v2 import place, rule, v2_scope

def safe(x):
    return x if isinstance(x,str) and '/account/' not in x else None

URL='https://example.test/beleg'

class ProjectionTest(unittest.TestCase):
    def test_place_only_safe_visible_namelist_and_p31(self):
        src={'name.fundstelle':URL,'wikidata':{'id':'Q123','P31':['Q12']},
             'regeltypen':[{'regeltyp':'dv','fundstelle':URL,'namensliste':{
                'status':'teilweise','fundstelle':URL,'anfragen':[{'reaktion':'privat','url':URL+'/intern'}]},
                'gilt_auch_fuer':[{'stellen_id':'bs2','fundstelle':URL}]},
                {'regeltyp':'dv2','fundstelle':URL+'/account/secret'}]}
        visible,linked=place(src,safe)
        self.assertEqual(visible['namenslisten_v2'],[{'regeltyp':'dv','status':'teilweise','fundstelle':URL}])
        self.assertEqual(visible['ist_eine'],['Q12'])
        self.assertEqual(linked,{'dv':{'bs2'}})

    def test_canonical_positive_wins_and_negative_does_not_inherit(self):
        src={'hat_regeltypen':[{'regeltyp':'dv','fundstelle':URL,'gilt_auch_fuer':[
                {'stellen_id':'bs2','fundstelle':URL}]}],
             'regeltypen':[{'regeltyp':'historisch','fundstelle':URL}],
             'hat_regeltypen_nicht':[
                {'regeltyp':'ov','fundstelle':URL,'abrufdatum':'2026-12-11','bemerkung':'Belegt',
                 'gilt_auch_fuer':[{'stellen_id':'bs2','fundstelle':URL}]},
                {'regeltyp':'ohne_datum','fundstelle':URL,'bemerkung':'Kein Datum'},
                {'regeltyp':'geheim','fundstelle':URL+'/account/secret','abrufdatum':'2026-12-11',
                 'bemerkung':'Kein öffentlicher Beleg'}]}
        visible,linked=place(src,safe)
        self.assertEqual(visible['hat_regeltypen.regeltyp'], ['dv'])
        self.assertEqual(visible['hat_regeltypen_nicht.regeltyp'], ['ov'])
        self.assertEqual(visible['regeltyp_negativbelege'], {'ov':URL})
        self.assertEqual(linked,{'dv':{'bs2'}})

    def test_negative_stops_indirect_but_not_explicit_assignment(self):
        names={'bs1':{},'bs2':{'hat_regeltypen_nicht.regeltyp':['dv']},'bs3':{}}
        links={'bs1':{'dv':{'bs2','bs3'}}}
        m={'gilt_fuer':[{'stellen_id':'bs1','fundstelle':URL}],'regeltyp':'dv'}
        self.assertEqual(v2_scope(m,names,links,safe),{'bs1','bs3'})
        m['gilt_fuer'].append({'stellen_id':'bs2','fundstelle':URL})
        self.assertEqual(v2_scope(m,names,links,safe),{'bs1','bs2','bs3'})

    def test_one_step_and_exceptions_not_provider_or_unknown(self):
        agreed=[{'stellen_id':'bs1','fundstelle':URL},{'stellen_id':'bs6'}]
        scopes={'bs1':{'dv':{'bs2','bs3','bs999'}},'bs3':{'dv':{'bs4'}}}
        m={'gilt_fuer':agreed,'gilt_nicht_fuer':[{'stellen_id':'bs2','fundstelle':URL}],'regeltyp':'dv','bereitgestellt_von':'bs5'}
        self.assertEqual(v2_scope(m,{f'bs{i}':{} for i in range(1,7)},scopes,safe),{'bs1','bs3'})

    def test_attachments_title_only_and_validity(self):
        m={'titel.fundstelle':URL,'heutige_geltung':'gilt','anlagen':[{'bezeichnung':'Anlage 1','fundstelle':URL}]}
        with TemporaryDirectory() as work:
            folder=Path(work)/'Vereinbarungen/r1'; documents=folder/'dokumente';documents.mkdir(parents=True)
            doc=documents/'gültiger Name.pdf';doc.write_text('')
            current={'heutige_geltung':'gilt'}
            x=rule(m,folder,Path(work),'1'*40,safe,current)
            self.assertEqual(x['haupttext_status'],'nur_titel');self.assertNotIn('heutige_geltung',current)
            self.assertEqual(x['anlagen_v2'],[{'bezeichnung':'Anlage 1','fundstelle':URL}])
            m.update({'volltext.link_zum_dokument_im_repo':doc.name,'heutige_geltung.fundstelle':URL})
            x=rule(m,folder,Path(work),'1'*40,safe,{})
            self.assertIn('g%C3%BCltiger%20Name.pdf',x['original_repo'])
            self.assertEqual(x['geltungsbeleg'],URL)

    def test_type_selection_and_exceptions(self):
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skripte'))
        from schema_v2 import trifft_geltungsauswahl_zu
        from public_v2 import resolve_types
        proof = {'belege': [{'fundstelle': URL, 'abrufdatum': '2025-01-01', 'bemerkung': 'Quelle'}]}
        typ = {'regeltyp': 'fachliche_weisung', **proof}
        ref = {'auswahl': {'fragdenstaat.classification.id': 330}, **proof}
        target = {'fragdenstaat': {'classification': {'id': 330, 'name': 'Agentur für Arbeit'}}}
        places = {'bs1': {'hat_regeltypen': [{**typ, 'gilt_auch_fuer': [ref]}]},
                  'bs2': target, 'bs3': {**target, 'hat_regeltypen_nicht': [typ]}, 'bs4': target, 'bs5': {}}
        names, linked = {}, {}
        for key, meta in places.items():
            names[key], linked[key] = place(meta, safe)
        resolve_types(places, linked, safe, trifft_geltungsauswahl_zu)
        rule = {**typ, 'gilt_fuer': [{'stellen_id': 'bs1', **proof}],
                'gilt_nicht_fuer': [{'stellen_id': 'bs4', **proof}]}
        self.assertEqual(v2_scope(rule, names, linked, safe), {'bs1', 'bs2'})
        rule['regeltyp'] = 'dienstvereinbarung'
        self.assertEqual(v2_scope(rule, names, linked, safe), {'bs1'})
