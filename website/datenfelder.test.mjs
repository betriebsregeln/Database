import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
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
  replaceChildren(...items){children.splice(0,children.length,...items);},
  addEventListener(name,fn){this[name]=fn;},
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

test('Felder bündeln ihre Belege, und nur vorhandene Hinweise werden eingeblendet',()=>{
 const doc={createDocumentFragment:()=>element('fragment'),createElement:element};
 const md=[
 '# Datenfelder', '## Regeln', '| Datenfeld | Was kommt rein? |', '| --- | --- |',
 '| **`titel`** | Wortlaut |','| ↳ `fundstelle` | Original |',
 '| **`gilt_fuer`** | Stellen |','| ↳ `stellen_id` | Interne ID |',
 '## Stellen','| Datenfeld | Was kommt rein? |','| --- | --- |',
 '| **`ist_eine`** | Typ |','| ↳ `bezeichnung` | Anzeigename |',
 ].join('\n');
 const hints={regel:{gilt_fuer:{muss:[{text:'Belegt.',ausnahme:'Tarifvertrag.'}]}},
  stelle:{ist_eine:{darf_nicht:[{text:'Amt und Unternehmen.'}],ableitung:[{text:'GmbH ist Unternehmen.'}]}}};
 const out=renderReference(doc,md,{hints});
 const groups=walk(out,'tbody'),buttons=walk(out,'button');
 assert.equal(groups.length,3);
 assert.deepEqual(groups.map(g=>g.children.length),[2,3,4]);
 assert.ok(buttons.every(x=>x.attributes['aria-expanded']==='false'));
 assert.ok(groups.every(x=>x.children.slice(1).every(row=>row.hidden)));
 buttons[1].click();
 assert.equal(buttons[1].attributes['aria-expanded'],'true');
 assert.ok(groups[1].children.slice(1).every(row=>!row.hidden));
 assert.ok(groups[0].children[1].hidden);
 assert.equal(groups[1].children[1].children[0].children[0],'Muss');
 assert.equal(walk(groups[1],'strong').at(-1).children.join(''),'Ausnahme:');
 assert.equal(groups[2].children[1].children[0].children[0],'Darf nicht');
 assert.equal(groups[2].children[2].children[0].children[0],'Ableitung');
 buttons[1].click();
 assert.equal(buttons[1].attributes['aria-expanded'],'false');
 assert.ok(groups[1].children.slice(1).every(row=>row.hidden));
});

test('Die Datenfelder-Dokumentation verwendet alle strukturierten Hinweise aus der Build-Ausgabe',()=>{
 const doc={createDocumentFragment:()=>element('fragment'),createElement:element};
 const md=readFileSync(new URL('./dist/datenfelder-stand.md',import.meta.url),'utf8');
 const hints=JSON.parse(readFileSync(new URL('./dist/datenfelder-hinweise.json',import.meta.url),'utf8'));
 const out=renderReference(doc,md,{hints});
 const checked=walk(out,'tr').filter(n=>n.className==='fields-field-note');
 assert.deepEqual(checked.map(n=>n.children[0].children[0]),['Muss','Muss','Darf nicht','Ableitung']);
 assert.ok(checked.every(n=>n.hidden));
 assert.deepEqual(hints.regel.gilt_fuer.muss[0].ausgenommen_regeltypen,['tarifvertrag']);
});
