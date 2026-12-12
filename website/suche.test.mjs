import {test,before} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import {ruleDocuments,ruleEvidence} from './dist/regel-scope.mjs';
import {catalog,index,run,filterMatch,topicMatches,pretty,ruleTypeLabels} from './dist/suche-core.mjs';
let ds, ix;
before(()=>{ds=JSON.parse(gunzipSync(readFileSync('dist/daten.json.gz')));ix=index(ds.eintraege)});
test('freigegebener vollständiger Snapshot; absichtlich keine Reaktions- oder Redaktionstags',()=>{
 assert.ok(ds.stellen>=42247);assert.ok(ds.regeln>1000); assert.ok(ds.eintraege.every(r=>!r.pfad.startsWith('regeln.alt/')));
 assert.ok(ds.eintraege.every(r=>Object.keys(r).every(k=>!/^anfrage_reaktionen|^transkription\./.test(k))));
});
test('Stellen und Regeln in derselben Suche',()=>{
 assert.equal(run(ix,{q:'Auswärtiges Amt'}).items[0].anzeige,'Auswärtiges Amt');
 const found=run(ix,{q:'r101'}).items[0];
 assert.match(found.dokument_id,/^(br|r)101$/);
 assert.equal(run(ix,{q:'br101'}).items[0].dokument_id,found.dokument_id);
 assert.ok(run(ix,{q:'Matthias-Claudius-Gymnasium'}).items.slice(0,2).every(r=>r.anzeige.startsWith('Matthias-Claudius-Gymnasium')));
});
test('Themensynonyme und passende Filter',()=>{
 assert.ok(topicMatches('Homeoffice').includes('mobiles-arbeiten'));
 assert.ok(run(ix,{q:'Reha',filters:[{k:'ergebnisart',op:'eq',v:'Weisung'}]}).total>0);
 const r=run(ix,{q:'Homeoffice',filters:[{k:'zustaendigkeit',op:'eq',v:'Bund'}]});
 assert.ok(r.total>0);assert.ok(r.items.every(a=>filterMatch(a,{k:'zustaendigkeit',op:'eq',v:'Bund'})));
});
test('beliebiges tatsächliches Datenfeld, leere Werte unten, Datumssortierung',()=>{
 const fields=catalog(ds.eintraege);
 for(const key of ['regeltyp','heutige_geltung','haupttext_status','hat_regeltypen.regeltyp','themen'])assert.ok(fields.some(x=>x.key===key),key);
 for (const dir of ['asc','desc']){
   const list=run(index([{anzeige:'x',inkrafttreten:'2024-01-03'},{anzeige:'y',inkrafttreten:'2018-06-05'},{anzeige:'z'}]),{sort:'inkrafttreten',dir}).items;
   assert.deepEqual(list.map(r=>r.anzeige),dir==='asc'?['y','x','z']:['x','y','z']);
 }
 assert.ok(filterMatch({['anlagen.status']:['fehlt','nur_verlinkt']},{k:'anlagen.status',op:'eq',v:'fehlt'}));
 assert.ok(filterMatch({['anlagen.status']:[]},{k:'anlagen.status',op:'missing'}));
});
test('Sortierschlüssel und Grenzwerte funktionieren auf numerischen Daten',()=>{
 const p={k:'zugeordnete_regeln',op:'gte',v:'10'};
 const r=run(ix,{filters:[p],sort:p.k,dir:'desc'});
 assert.ok(r.total>0);assert.ok(r.items.every(i=>i.zugeordnete_regeln>=10));
 assert.deepEqual(r.items.map(i=>i.zugeordnete_regeln),r.items.map(i=>i.zugeordnete_regeln).sort((a,b)=>b-a));
});

test('Startseite: drei Stellen im Index und drei öffentliche Anfrage-Links',async()=>{
 const {entdecken,zeigeEntdecken}=await import('./dist/entdecken.mjs');
 assert.equal(entdecken.length,6);
 const stellen=entdecken.filter(c=>c.art==='Stelle');
 const fragen=entdecken.filter(c=>c.art==='Anfrage');
 assert.equal(stellen.length,3); assert.equal(fragen.length,3);
 assert.ok(stellen.every(c=>ds.eintraege.some(r=>r.anzeige===c.titel&&c.url.endsWith('#/fds-'+r.fragdenstaat_id))));
 assert.ok(fragen.every(c=>/^https:\/\/fragdenstaat\.de\/anfrage\/[a-z\d-]+\/(?:#nachricht-\d+)?$/.test(c.url)));
 assert.equal(new Set(entdecken.map(c=>c.url)).size,6);
 const init={q:'',filters:[],sort:'',page:1};
 assert.ok(zeigeEntdecken(init));
 assert.equal(zeigeEntdecken({...init,q:'Reha'}),false);
 assert.equal(zeigeEntdecken({...init,filters:[{k:'art',op:'eq',v:'weisung'}]}),false);
 assert.equal(zeigeEntdecken({...init,sort:'anzeige'}),false);
 assert.equal(zeigeEntdecken({...init,page:2}),false);
});

test('Auswahl steht in der Ergebnisliste, kein eigener Entdecken-Block',()=>{
 const html=readFileSync('dist/index.html','utf-8');
 assert.ok(!html.includes('id="discover"'));
 const app=readFileSync('dist/app.mjs','utf-8');
 assert.ok(app.includes('const featured=zeigeEntdecken(state)'));
});

test('BMW wird unter Kurzname und amtlichem Namen vor der BKK gefunden',()=>{
 for(const q of ['BMW','BMW AG','Bayerische Motoren Werke AG']){
  const r=run(ix,{q,filters:[{k:'ergebnisart',op:'eq',v:'Stelle'}]});
  assert.equal(r.items[0]?.wikidata_id,'Q26678');
 }
});

test('Stellen ohne FragDenStaat-ID öffnen als eigene Seite; Kontaktwege bleiben beleggebunden',async()=>{
 const {findeStelle,stellenLink,tarifKontakte}=await import('./dist/stellen-core.mjs');
 const bmw=findeStelle(ds.eintraege,'bs42260');
 assert.equal(stellenLink('bs42260'),'./stelle.html?id=bs42260');
 assert.ok(bmw);assert.equal(bmw.pid,'');assert.equal(bmw.regeln.length,0);
 assert.ok(bmw.links.some(([l])=>l==='Wikidata'));
 assert.ok(bmw.links.some(([l])=>l==='Datensatz auf GitHub'));
 assert.deepEqual(bmw.tarif,[]);
 assert.equal(findeStelle(ds.eintraege,'../bs42260'),null);
 const ba=findeStelle(ds.eintraege,'bs158');assert.equal(ba.pid,'250');assert.ok(ba.regeln.length>0);
 const employer={stellen_id:'bs1',anzeige:'Musterbetrieb',tarifkontakte:[{stellen_id:'bs2',bereich:'Werk A',quelle:'https://example.test/beleg'}]};
 const union={stellen_id:'bs2',anzeige:'Mustergewerkschaft',fragdenstaat_id:500,ist_eine:['Q178790']};
 assert.equal(tarifKontakte(employer,[{...union,ist_eine:[]}]).length,0);
 assert.equal(tarifKontakte(employer,[{...union,fragdenstaat_id:null}])[0].fragdenstaat,'');
 const form=new URL(tarifKontakte(employer,[union])[0].fragdenstaat);
 assert.equal(form.pathname,'/anfrage-stellen/an/500/');
 assert.match(form.searchParams.get('body'),/Musterbetrieb.*Werk A/);
 assert.equal(form.searchParams.has('law_type'),false);
});

test('Stellenfilter BA: Regeltyp direkt, zusätzliche Felder, sortierte Seiten',async()=>{
 const {regelFilterAusURL}=await import('./dist/stellen-regeln.mjs');
 const {findeStelle,stellenShard}=await import('./dist/stellen-core.mjs');
 const ba=findeStelle(ds.eintraege,'bs158');
 assert.ok(ba.regeln.length>0);
 const stored=JSON.parse(gunzipSync(readFileSync('dist/'+stellenShard('bs158').slice(2))));
 assert.equal(stored.commit,ds.commit);
 const location=findeStelle(stored.eintraege,'bs158');
 assert.deepEqual(location.regeln.map(r=>r.dokument_id),ba.regeln.map(r=>r.dokument_id));
 const f=catalog(location.regeln);
 const p=new URLSearchParams({typ:'dienstvereinbarung',sort:'anzeige'});
 const result=run(index(location.regeln),regelFilterAusURL(p,f));
 assert.ok(result.total>0&&result.total<=location.regeln.length);
 assert.ok(result.items.every(x=>x.regeltyp==='dienstvereinbarung'));
 const g=new URLSearchParams({feld:'original',op:'missing',sort:'inkrafttreten',richtung:'desc'});
 const present=run(index(location.regeln),regelFilterAusURL(g,f));
 assert.ok(present.items.every(x=>!x.original));
 const empty=run(index(location.regeln),regelFilterAusURL(new URLSearchParams(),f));
 assert.equal(empty.items.length,Math.min(location.regeln.length,20));
 assert.ok(readFileSync('dist/'+stellenShard('bs42260').slice(2)).length<readFileSync('dist/daten.json.gz').length/10);
});
test('Stellen ohne FragDenStaat-ID erhalten über ihre BS-ID zugeordnete Regeln',async()=>{
 const {findeStelle}=await import('./dist/stellen-core.mjs');
 const records=[{stellen_id:'bs404',anzeige:'Teststelle'},{dokument_id:'br2','gilt_fuer.stellen_id':['bs404']}];
 assert.equal(findeStelle(records,'bs404').regeln[0].dokument_id,'br2');
});

test('neue Regeln und Stellen aus realem Index: lesbare Originale, Anlagen und Namenslisten',()=>{
 const fw=ds.eintraege.find(r=>r.regeltyp==='fachliche_weisung' && r.original && r.titel_beleg);
 assert.ok(fw); assert.ok(ruleDocuments(fw).some(([label])=>label==='Original ansehen'));
 assert.ok(ruleEvidence(fw).some(([label])=>label==='Titelbeleg ansehen'));
 const ul=ds.eintraege.find(r=>r.anlagen_v2?.some(a=>a.fundstelle));
 assert.ok(ruleDocuments(ul).some(([label])=>label.endsWith(' · Fundstelle')));
 const s=ds.eintraege.find(r=>r.stellen_id==='bs158');
 assert.ok(s.namenslisten_v2?.length);
 assert.ok(s.namenslisten_v2.every(x=>Object.keys(x).every(k=>['regeltyp','status','fundstelle'].includes(k))));
 const actual=readFileSync('dist/datenfelder-stand.md','utf-8');
 assert.match(actual,/^# Datenfelder/m);
 assert.match(actual,/`gilt_auch_fuer`/);
});

test('alle dokumentierten Regeltypen haben sprechende Anzeigenamen',()=>{
 const doc=readFileSync('dist/datenfelder-stand.md','utf-8');
 const lines=doc.split('\n').filter(l=>/^\| `(?:vereinbarung|weisung)` \|/.test(l));
 const types=lines.flatMap(l=>Array.from(l.split('|')[2].matchAll(/`([a-z0-9_]+)`/g),m=>m[1]));
 assert.ok(types.length>=24);
 assert.ok(types.every(t=>Object.hasOwn(ruleTypeLabels,t)),types.filter(t=>!Object.hasOwn(ruleTypeLabels,t)).join(', '));
 assert.equal(pretty('regeltyp','inklusionsvereinbarung'),'Inklusionsvereinbarung');
 assert.equal(pretty('hat_regeltypen.regeltyp','fachliche_weisung'),'Fachliche Weisung');
});
