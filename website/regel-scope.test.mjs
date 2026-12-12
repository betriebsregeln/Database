import test from 'node:test';
import assert from 'node:assert/strict';
import {scopeText, ruleEvidence} from './dist/regel-scope.mjs';
import {ruleGithubUrl} from './dist/regel-id.mjs';
test('Gruppen sind Geltungsbereich; Stellen nur Orte der Anzeige',()=>{
 const r={geltende_stellen:['BMW AG'],geltende_gruppen:['Beschäftigte'],ausgenommene_gruppen:['Auszubildende'],geltung_gruppen_je_stelle:{bs1:['Beschäftigte']},ausnahmen_je_stelle:{bs1:['Auszubildende']}};
 assert.equal(scopeText(r),'Gilt für: Beschäftigte · Ausgenommen: Auszubildende');
 assert.equal(scopeText(r,'bs1'),scopeText(r));
 assert.equal(scopeText(r,'bs2'),'');
 assert.equal(scopeText({geltende_stellen:['Alte Stelle']}),'Gilt für: Alte Stelle');
});
test('Bestätigung mit Datum; gefährliche Links bleiben verborgen',()=>{
 assert.deepEqual(ruleEvidence({titel_beleg:'javascript:alert(1)',geltungsbeleg:'https://example.org/doc',geltung_bestaetigt_am:'2026-07-12'}),[['Geltungsbestätigung vom 12.07.2026','https://example.org/doc']]);
});
test('Historische Gruppenregel bleibt getrennt von r-IDs erreichbar',()=>{
 assert.match(ruleGithubUrl({dokument_id:'gr1',pfad:'Gruppenregeln/gr1/dokument.md'}),/Gruppenregeln\/gr1\/dokument\.md$/);
 assert.equal(ruleGithubUrl({dokument_id:'r1',pfad:'Gruppenregeln/gr1/dokument.md'}),null);
});

test('Identische Belege zu Titel und Typ erscheinen nur einmal',()=>{
 const src='https://example.org/a';
 assert.deepEqual(ruleEvidence({titel_beleg:src,regeltyp_quellenlink:src}),[['Titelbeleg ansehen',src]]);
 assert.deepEqual(ruleEvidence({regeltyp_quellenlink:'https://example.org/a?token=secret'}),[]);
});

test('Anlagen ohne Fundstelle bleiben sichtbar; eine fehlende Datei wird nicht verlinkt',async()=>{
 const {ruleDocuments,annexWithoutLink}=await import('./dist/regel-scope.mjs');
 const row={anlagen_v2:[{bezeichnung:'Anlage 1'},{bezeichnung:'Anlage 2',fundstelle:'https://example.test/titelliste'},{bezeichnung:'Anlage 3',kopie:'https://example.test/anlage.pdf'}]};
 assert.deepEqual(annexWithoutLink(row),['Anlage 1']);
 assert.deepEqual(ruleDocuments(row).map(([label])=>label),['Anlage 2 · Fundstelle','Anlage 3 · PDF-Kopie']);
});
