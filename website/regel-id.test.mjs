import test from 'node:test';
import assert from 'node:assert/strict';
import {ruleNumber,ruleNumberFromURL,ruleGithubUrl} from './dist/regel-id.mjs';
import {index,run,filterMatch} from './dist/suche-core.mjs';
import {getProposal} from './dist/vorschlag-editor.mjs';
import {fetchProposals} from './dist/github-vorschlaege.mjs';

const record=(id,ordner='Vereinbarungen')=>({
 dokument_id:id,anzeige:'Regel '+id,pfad:ordner+'/'+id+'/dokument.md',ergebnisart:'Vereinbarung'
});

test('genaue Suche und ID-Filter: alte Eingabe findet eine neue kanonische Regel',()=>{
 const rows=[record('r360'),record('r3600'),{stellen_id:'bs360',anzeige:'Stelle r360',ergebnisart:'Stelle'}];
 for(const q of ['r360','br360','R360']){
  assert.deepEqual(run(index(rows),{q}).items,[rows[0]]);
  assert.ok(filterMatch(rows[0],{k:'dokument_id',op:'eq',v:q}));
 }
 assert.equal(ruleNumber('gr360'),null);assert.equal(ruleNumber('r0360'),null);
 assert.deepEqual(run(index([record('br360')]),{q:'r360'}).items.map(x=>x.dokument_id),['br360']);
});

test('Regel-URLs funktionieren mit GitHub-Pages-Unterpfad und abschließendem Slash',()=>{
 assert.equal(ruleNumberFromURL('https://example.test/r42'),'42');
 assert.equal(ruleNumberFromURL('https://example.test/Database/r42/'),'42');
 assert.equal(ruleNumberFromURL('https://example.test/Database/br42'),'42');
 assert.equal(ruleNumberFromURL('https://example.test/Database/regel.html?id=r42'),'42');
 assert.equal(ruleNumberFromURL('https://example.test/Database/bs42'),null);
});

test('Links zur tatsächlich indizierten Revision öffnen alte und neue Pfade; relative Bilder behalten ihren Ordner',()=>{
 const sha='a'.repeat(40);
 for(const id of ['r360','br360']){
  const rule=record(id,'Weisungen');
  const url=ruleGithubUrl(rule,sha);
  assert.equal(url,'https://github.com/betriebsregeln/Database/blob/'+sha+'/Weisungen/'+id+'/dokument.md');
  assert.equal(new URL('bilder/folie.png',url).pathname,'/betriebsregeln/Database/blob/'+sha+'/Weisungen/'+id+'/bilder/folie.png');
 }
 assert.equal(ruleGithubUrl({...record('r360'),pfad:'Vereinbarungen/br360/dokument.md'},sha),null);
 assert.equal(ruleGithubUrl({...record('r360'),pfad:'Vereinbarungen/r360/../../Stellen/bs360.md'},sha),null);
});

test('Community-Vorschläge akzeptieren die neue r-ID; keine Umdeutung alter Vorschläge',async()=>{
 const p=getProposal({id:'R360',title:'Vorschlag',proposal:'Änderung',source:'https://example.com/beleg'});
 assert.match(p.subject,/^\[Datenvorschlag\] r360:/);
 const response=await fetchProposals(async()=>({ok:true,json:async()=>({total_count:2,items:[
  {title:'[Datenvorschlag] r360: Neu',number:1,user:{login:'test'}},
  {title:'[Datenvorschlag] br360: Alt',number:2,user:{login:'test'}}
 ]})}));
 assert.deepEqual(response.items.map(x=>x.id),['r360','br360']);
});

test('eine allein eingegebene Stellen-ID liefert nur den exakten Datensatz',()=>{
 const rows=[{stellen_id:'bs158',anzeige:'Bundesagentur für Arbeit',ergebnisart:'Stelle'},
  {stellen_id:'bs15851',anzeige:'Andere Stelle',ergebnisart:'Stelle'},
  {...record('r360'),anzeige:'Bundesagentur für Arbeit: Hinweis bs158','gilt_fuer.stellen_id':['bs158']}];
 const ix=index(rows);
 for(const q of ['bs158',' BS158 ','bs15851','bs99999']){
  const hit=rows.find(r=>r.stellen_id===q.trim().toLowerCase());
  assert.deepEqual(run(ix,{q}).items,hit?[hit]:[]);
 }
 assert.equal(run(ix,{q:'Bundesagentur'}).total,2);
 assert.deepEqual(run(ix,{q:'Bundesagentur bs158'}).items,[rows[2]]);
 assert.equal(run(ix,{q:'bs158',filters:[{k:'ergebnisart',op:'eq',v:'Weisung'}]}).total,0);
});
