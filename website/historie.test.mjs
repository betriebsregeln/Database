import test from 'node:test';
import assert from 'node:assert/strict';
import {fieldsFromMarkdown,changesBetween,createHistory} from './dist/historie.mjs';
import {readFileSync} from 'node:fs';
const md=(s,body='')=>'---\n'+s+'\n---\n'+body;
test('YAML: dotted keys, nested rule lists, no body or sensitive links',()=>{
 const fields=['name','name.fundstelle','regeltypen.regeltyp','regeltypen.namensliste.status','fragdenstaat.email','anfragen.url','hinweis'];
 const a=fieldsFromMarkdown(md('name: Amt\nname.fundstelle: https://fragdenstaat.de/dokumente/23-test/\nfragdenstaat:\n  email: secret@example.org\nanfragen:\n  url: https://example.org\nhinweis: https://example.org?token=abc\nregeltypen:\n- regeltyp: dienstvereinbarung\n  namensliste: {status: teilweise}','name: Nicht übernehmen'),fields);
 assert.deepEqual(Object.fromEntries(a),{name:['Amt'],'name.fundstelle':['https://fragdenstaat.de/dokumente/23-test/'],'regeltypen.regeltyp':['dienstvereinbarung · dienstvereinbarung'],'regeltypen.namensliste.status':['dienstvereinbarung · teilweise']});
});
test('diff distinguishes no change, addition and removal, ignoring reordered lists',()=>{
 const a=fieldsFromMarkdown(md('name: Alt\nlinks: [b, a]\nweg: true'),['name','links','weg','neu']);
 const b=fieldsFromMarkdown(md('name: Neu\nlinks: [a, b]\nneu: 42'),['name','links','weg','neu']);
 assert.deepEqual(changesBetween(a,b),[{field:'name',before:['Alt'],after:['Neu']},{field:'neu',before:[],after:['42']},{field:'weg',before:['true'],after:[]}]);
});
test('link and YAML safety',()=>{
 for(const value of ['https://media.frag-den-staat.de/files/test','https://fragdenstaat.de/files/test','https://example.org/?sigNature=q','https://a:b@host.test/q'])
  assert.equal(fieldsFromMarkdown(md('name: '+value),['name']).size,0);
 assert.throws(()=>fieldsFromMarkdown(md('name: &a [x]\nlink: *a'),['name','link']));
 assert.throws(()=>createHistory('Stellen/../x','stelle'));
});
const path='Weisungen/r42/dokument.md',older='Weisungen/br42/dokument.md';
const ids=['a','b','c','d'].map(c=>c.repeat(40));
const at=(n,parents=[])=>({sha:ids[n],commit:{committer:{date:'2026-12-11T08:00:00Z'}},parents:parents.map(k=>({sha:ids[k]}))});
const stringify=(x,headers)=>new Response(JSON.stringify(x),{headers});
test('paged snapshots compare boundary once, follow confirmed rename and show first insertion',async()=>{
 const fetcher=async url=>{
  if(url.startsWith('.'))return stringify({regel:['titel']});
  const u=new URL(url),q=u.searchParams,s=u.pathname;
  if(u.host.startsWith('raw.')){
   const id=s.split('/')[3],n=ids.indexOf(id);
   return new Response(md('titel: '+['Heute','Gestern','Vor Umzug','Erster Titel'][n],'# unrelated body'));
  }
  if(s.endsWith('/commits')){
   if(q.get('path')===older){assert.equal(q.get('sha'),ids[2]);return stringify([at(2,[3]),at(3)]);}
   if(q.get('page')==='1')return stringify([at(0,[1])],{Link:'<https://api.github.com/next>; rel="next"'});
   assert.equal(q.get('sha'),ids[0]);return stringify([at(1,[2])]);
  }
  return stringify(s.endsWith(ids[1])?{files:[{filename:path,previous_filename:older,status:'renamed'}]}:{files:[{filename:older,status:'added'}]});
 };
 const h=createHistory(path,'regel',fetcher);
 const first=await h.next();assert.equal(first.more,true);assert.equal(first.rows.length,0);
 const second=await h.next();assert.equal(second.more,true);assert.deepEqual(second.rows.map(r=>r.before[0]),['Gestern','Vor Umzug']);
 const third=await h.next();assert.equal(third.more,false);assert.deepEqual(third.rows.map(r=>r.before),[['Erster Titel'],[]]);
});
test('browser entries keep history on both detail pages, not homepage',()=>{
 for(const kind of ['stelle','regel']){
  assert.match(readFileSync('dist/'+kind+'.html','utf8'),/id="datensatz-historie"/);
  assert.match(readFileSync('dist/'+kind+'.mjs','utf8'),/await import\('\.\/historie\.mjs'\)/);
 }
 assert.doesNotMatch(readFileSync('dist/index.html','utf8'),/datensatz-historie/);
});
