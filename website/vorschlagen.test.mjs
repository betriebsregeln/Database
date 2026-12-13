import {test} from 'node:test';
import assert from 'node:assert/strict';
import {getProposal} from './dist/vorschlag-editor.mjs';
import {fetchProposals} from './dist/github-vorschlaege.mjs';

const data={title:'Name korrigieren',id:'bs158',proposal:'Neuer Name',source:'https://example.org/quelle'};
test('Vorausgefülltes GitHub-Issue mit richtiger ID, Quelle und ohne erzwungenes Label',()=>{
 const p=getProposal(data), link=new URL(p.link);
 assert.equal(link.pathname,'/betriebsregeln/Database/issues/new');
 assert.equal(link.searchParams.get('title'),'[Datenvorschlag] bs158: Name korrigieren');
 assert.equal(link.searchParams.get('body'),p.body);
 assert.match(p.body,/https:\/\/example.org\/quelle/); assert.equal(link.searchParams.has('labels'),false);
});
test('Unzulässige Quellen und IDs; sehr langer Inhalt fällt auf Kopierweg zurück',()=>{
 for(const source of ['javascript:x','https://user:pass@example.org'])assert.throws(()=>getProposal({...data,source}));
 assert.throws(()=>getProposal({...data,id:'fremd'}));
 const long=getProposal({...data,proposal:'漢'.repeat(750),reason:'漢'.repeat(500)});
 assert.equal(long.isShort,false);assert.equal(new URL(long.link).searchParams.has('body'),false);
});
test('Liste enthält nur vorgeschlagene Issues; Repository-URLs werden intern erzeugt',async()=>{
 const get=async url=>{
   assert.match(url,/api.github.com\/search\/issues/);
   return {ok:true,json:async()=>({total_count:31,items:[
    {title:'[Datenvorschlag] bs158: Test',number:31,user:{login:'test'},html_url:'https://unrelated.example'},
    {title:'Kein Datenvorschlag',number:2},
    {title:'[Datenvorschlag] kein gültiges Issue',number:-1}
   ]})};
 };
 const r=await fetchProposals(get);
 assert.equal(r.more,true);assert.equal(r.items.length,1);assert.equal(r.items[0].id,'bs158');
 assert.equal(r.items[0].url,'https://github.com/betriebsregeln/Database/issues/31');
});
test('Korrekturen und neue Einträge verlangen öffentliche Belege, Fehlermeldungen nicht zwingend',()=>{
 const correction=getProposal(data);
 assert.match(correction.body,/### Beitragsart\n\nKorrektur/);
 const addition=getProposal({...data,id:'',type:'neu'});
 assert.match(addition.body,/### Beitragsart\n\nNeuer Eintrag/);
 assert.throws(()=>getProposal({...data,type:'neu',source:''}));
 const bug=getProposal({...data,type:'fehler',source:''});
 assert.match(bug.body,/### Beitragsart\n\nFehlermeldung/);
 assert.doesNotMatch(bug.body,/Öffentliche Fundstelle/);
 assert.throws(()=>getProposal({...data,type:'constructor'}));
});
test('Issue übernimmt keine Zugangsdaten oder Trackingschlüssel, funktionale Parameter bleiben',()=>{
 for(const source of ['http://localhost:5000','https://docs.example.org/?token=privat','https://example.org/?X-Amz-Signature=x'])assert.throws(()=>getProposal({...data,source}));
 const p=getProposal({...data, source:'https://example.org/dok?page=2&utm_source=chatgpt.com'});
 assert.match(p.body,/https:\/\/example\.org\/dok\?page=2/);assert.doesNotMatch(p.body,/utm_source/);
});
