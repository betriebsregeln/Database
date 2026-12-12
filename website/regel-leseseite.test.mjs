import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import {rulePageUrl} from './dist/regel-id.mjs';
import {ruleIdFromURL,transcribedBody,rawRule,repoImage,readingContents,isContentsTitle} from './dist/regel.mjs';
const catalog=JSON.parse(gunzipSync(readFileSync('dist/regeln-daten.json.gz')));
test('Regel-IDs werden aus Pages-Routen und Query-URLs gelesen',()=>{
 assert.equal(ruleIdFromURL('https://site.test/r42?von=bs158#regel-text'),'42');
 assert.equal(ruleIdFromURL('https://site.test/Database/r42/'),'42');
 assert.equal(ruleIdFromURL('https://site.test/Database/regel.html?id=r42'),'42');
 assert.equal(ruleIdFromURL('https://site.test/r0001'),null);
});
test('Regelbestand liefert ausschließlich prüfbare aktive Regelpfade',()=>{
 assert.equal(catalog.eintraege.length,catalog.regeln);
 assert.ok(catalog.eintraege.every(r=>rulePageUrl(r)&&rawRule(r,catalog.commit)));
 assert.equal(rulePageUrl({dokument_id:'r42',pfad:'regeln.alt/Weisungen/r42/dokument.md'}),null);
});
test('Lesefassung zeigt weder den YAML-Kopf noch redaktionelle HTML-Kommentare',()=>{
 assert.equal(transcribedBody('---\ntitel: Titel\n---\n## Text\n<!-- Notiz\nprivat -->\nWortlaut'), '## Text\n\nWortlaut');
 assert.equal(transcribedBody('Kein YAML-Kopf'),'');
 const r={dokument_id:'r42',pfad:'Vereinbarungen/r42/dokument.md'};
 assert.equal(repoImage('./bilder/abb-1.png',r,catalog.commit),'https://raw.githubusercontent.com/betriebsregeln/Database/'+catalog.commit+'/Vereinbarungen/r42/bilder/abb-1.png');
 assert.equal(repoImage('../privat.png',r,catalog.commit),null);
 assert.equal(repoImage('https://tracking.test/abb-1.png',r,catalog.commit),null);
});

test('dynamisches Inhaltsverzeichnis: Titel zuerst, echte Abschnitte und keine doppelten Titel',()=>{
 const h=[{id:'regelname',title:'Regelname',level:2},{id:'1-zweck',title:'§ 1 Zweck',level:2},
  {id:'details',title:'Details',level:3},{id:'schluss',title:'Schluss',level:2}];
 assert.deepEqual(readingContents('Regelname',h),[
  {id:'regelname',title:'Regelname',depth:0},{id:'1-zweck',title:'§ 1 Zweck',depth:0},
  {id:'details',title:'Details',depth:1},{id:'schluss',title:'Schluss',depth:0}
 ]);
 assert.equal(readingContents('Abweichender Titel',h.slice(1))[0].id,'text-heading');
 assert.deepEqual(readingContents('Regelname',h.slice(0,1)),[]);
 assert.deepEqual(readingContents('Regelname',[{id:'iv',title:'Inhaltsverzeichnis:',level:2},...h]),[]);
 assert.equal(isContentsTitle('  Inhaltsverzeichnis  '),true);
 assert.equal(isContentsTitle('Das Inhaltsverzeichnis ist hier nicht enthalten'),false);
});
