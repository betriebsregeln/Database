import {test} from 'node:test';
import assert from 'node:assert/strict';
import {source,sourceURL,headings,decodeAnchor,normalizedText,fieldQuery,renderReference} from './dist/datenfelder.mjs';

test('Navigation wird aus der aktuellen Datei erzeugt und ignoriert YAML-Inhalt',()=>{
 const old='# Datenfelder\n\n## Regeln\n\n### Geltung\n';
 const next=old+'\n```yaml\n## nicht in der Navigation\n```\n## Neue Gruppen\n### Geltung\n';
 assert.deepEqual(headings(old).map(x=>x.id),['regeln','geltung']);
 assert.deepEqual(headings(next).map(x=>x.id),['regeln','geltung','neue-gruppen','geltung-1']);
 assert.equal(decodeAnchor('#%C3%BCbersicht'),'übersicht');
});

test('Suche versteht Feldnamen mit Leerzeichen, Unterstriche und Umlaute',()=>{
 const {active,matches}=fieldQuery('Gilt für');
 assert.equal(active,true);
 assert.equal(matches(normalizedText('gilt_fuer — Eine Gilt-für-Zuordnung')),true);
 assert.equal(matches(normalizedText('gilt_fuer')),true);
 assert.equal(matches(normalizedText('Ablage')),false);
 assert.equal(fieldQuery('---').active,false);
});

test('Original bleibt live; unsichere URLs werden nicht übernommen',()=>{
 assert.match(source,/raw\.githubusercontent\.com\/betriebsregeln\/Database\/main\/DATENFELDER\.md$/);
 assert.equal(sourceURL('IMPORT.md'),'https://github.com/betriebsregeln/Database/blob/main/IMPORT.md');
 assert.equal(sourceURL('javascript:alert(1)'),null);
 assert.equal(sourceURL('https://user:pass@example.org/'),null);
});

// Tiny element model exercises the Markdown rendering without a web browser.
function element(tagName){
 const children=[];
 return {tagName,children,dataset:{},attributes:{},
  append(...items){children.push(...items);},
  setAttribute(name,value){this.attributes[name]=value;},
 };
}
const walk=(node,tag)=>[...(node.tagName===tag?[node]:[]),...(node.children||[]).flatMap(n=>walk(n,tag))];

test('Kapitel klappen ein, Zeilen behalten Tabellenüberschriften, YAML bleibt zu',()=>{
 const doc={createDocumentFragment:()=>element('fragment'),createElement:element};
 const md='# Datenfelder\n\n- [Quellen](#quellen)\n\n## Regeln\n\n| Feld | Bedeutung | Beispiel |\n| --- | --- | --- |\n| `gilt_fuer` | Geltung | bs1 |\n\n## Quellen\n\n```yaml\ngilt_fuer: []\n```\n';
 const out=renderReference(doc,md),details=walk(out,'details');
 assert.deepEqual(details.map(x=>[x.id,!!x.open]),[['regeln',true],['quellen',false],[undefined,false]]);
 assert.equal(walk(out,'table').length,1);
 assert.equal(walk(out,'th').at(-1).scope,'row');
 assert.equal(walk(out,'td').at(-1).dataset.label,'Beispiel');
 assert.equal(walk(out,'ul').length,0);
});

test('Nur exakte Alias-Tags werden unsichtbare und sichere Sprungziele',()=>{
 const doc={createDocumentFragment:()=>element('fragment'),createElement:element};
 const md=[
  '# Datenfelder', '## Regeln', '[Früherer Abschnitt](#alt)', '<a id="alt"></a>', '', '## Stellen',
  '<a id="stellen"></a>', '<a id="darf-nicht" onclick="alert(1)"></a>',
  '```yaml', '<a id="beispiel"></a>', '```',
 ].join('\n');
 const out=renderReference(doc,md), markers=walk(out,'span'), links=walk(out,'a');
 assert.deepEqual(markers.map(n=>n.id),['alt']);
 assert.deepEqual(walk(walk(out,'h2').at(-1),'span').map(n=>n.id),['alt']);
 assert.equal(links[0].href,'#alt');
 assert.match(walk(out,'p').at(-1).children.join(''),/onclick/);
 assert.equal(walk(out,'code')[0].textContent,'<a id="beispiel"></a>');
});
