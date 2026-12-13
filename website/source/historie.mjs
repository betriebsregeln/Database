import {parseDocument} from './historie-yaml.mjs';

const repo='https://github.com/betriebsregeln/Database';
const api='https://api.github.com/repos/betriebsregeln/Database';
const raw='https://raw.githubusercontent.com/betriebsregeln/Database';
const sha=/^[a-f0-9]{40}$/;
const placePath=/^Stellen\/(?:\d{5}-\d{5}\/)?(bs[1-9]\d{0,8})\.md$/;
const rulePath=/^(?:Vereinbarungen|Weisungen)\/(?:br|r)([1-9]\d{0,8})\/dokument\.md$/;
const secure=/\b[\w.%+-]+@[\w.-]+\.[a-z]{2,}\b|https?:\/\/\S*(?:\/account\/|[?&][^\s&#=]*(?:token|secret|signature|auth|password|key|credential)[^\s&#=]*=)|(?:https?:)?\/\/(?:media\.(?:frag-den-staat\.de|fragdenstaat\.de|fds)(?=[\/:?#\s]|$)|(?:www\.)?fragdenstaat\.de\/files\/)/i;
const blocked=/(?:^|\.)(?:address|adresse|postanschrift|anfragen?|email|telefon|signature|token|secret|passwort|feldbelege|anfrage_reaktionen|redaktionelle_hinweise)(?:\.|$)/i;
const identity=(path,kind)=>typeof path==='string'&&(kind==='stelle'?placePath:rulePath).exec(path)?.[1];
const mk=(doc,tag,text)=>{const el=doc.createElement(tag);if(text!==undefined)el.textContent=text;return el;};
const title=(path)=>path.split('.').map(x=>x[0]?.toUpperCase()+x.slice(1).replaceAll('_',' ')).join(' › ');
const limit=12;

function clean(value){
 if(typeof value==='boolean'||typeof value==='number'&&Number.isFinite(value))return String(value);
 if(typeof value!=='string')return null;
 const v=value.trim();
 if(!v||secure.test(v))return null;
 // Embedded credentials must never be shown in the public history.
 if(/(?:https?:)?\/\/[^/\s]+:[^/\s]+@/i.test(v))return null;
 return v;
}
export function fieldsFromMarkdown(markdown,allowed){
 const head=/^\uFEFF?---[ \t]*\r?\n([\s\S]*?)^---[ \t]*\r?$/m.exec(markdown);
 if(!head||head.index!==0||head[1].length>131072)throw Error('Metadaten nicht lesbar');
 const doc=parseDocument(head[1],{uniqueKeys:true,logLevel:'silent'});
 if(doc.errors.length)throw Error('Metadaten nicht lesbar');
 const parsed=doc.toJS({maxAliasCount:0,mapAsMap:true});
 if(!(parsed instanceof Map))throw Error('Metadaten nicht lesbar');
 const patterns=allowed.map(key=>[key,new RegExp('^'+key.split('.').map(x=>x==='*'?'[^.]+':x.replace(/[.*+?^\${}()|[\]\\]/g,'\\$&')).join('\\.')+'$')]);
 const out=new Map();
 function walk(node,path,context=[],depth=0){
  if(depth>14||blocked.test(path))return;
  if(node instanceof Map){
   for(const [key,value] of node)if(typeof key==='string'&&/^[\p{L}\d_.]+$/u.test(key)){
    walk(value,path?path+'.'+key:key,context,depth+1);
   }
  }else if(Array.isArray(node)){
   for(const [i,value] of node.entries()){
    if(value instanceof Map){
     const label=['regeltyp','stellen_id','dokument_id','bezeichnung','nummer','gebiet','name','titel'].map(k=>clean(value.get(k))).find(Boolean);
     walk(value,path,[...context,label?label.slice(0,120):String(i+1)],depth+1);
    }else walk(value,path,context,depth+1);
   }
  }else{
   if(!patterns.some(([,rx])=>rx.test(path)))return;
   const val=clean(node);
   if(val===null)return;
   if(!out.has(path))out.set(path,[]);
   out.get(path).push(context.length?context.join(' / ')+' · '+val:val);
  }
 }
 walk(parsed,'');
 for(const [key,val] of out)out.set(key,val.sort((a,b)=>a.localeCompare(b,'de')));
 return out;
}
export function changesBetween(before,after){
 const keys=new Set([...before.keys(),...after.keys()]);
 return [...keys].sort((a,b)=>a.localeCompare(b,'de')).flatMap(field=>{
  const a=before.get(field)??[],b=after.get(field)??[];
  return JSON.stringify(a)===JSON.stringify(b)?[]:[{field,before:a,after:b}];
 });
}
async function response(fetcher,url){
 const res=await fetcher(url,{credentials:'omit',referrerPolicy:'no-referrer',signal:AbortSignal.timeout(14000)});
 if(!res.ok){
  if(res.status===429||res.status===403)throw Error('GitHub begrenzt gerade die Abrufe. Versuche es später erneut.');
  throw Error('Die Änderungshistorie konnte nicht vollständig geladen werden.');
 }
 return res;
}
function encoded(path){return path.split('/').map(encodeURIComponent).join('/');}
async function metadataText(res){
 if(!res.body?.getReader)return (await res.text()).slice(0,131080);
 const reader=res.body.getReader(),decoder=new TextDecoder();
 let text='';
 try{
  for(;;){
   const {value,done}=await reader.read();
   if(done){text+=decoder.decode();return text;}
   text+=decoder.decode(value,{stream:true});
   const end=/^\uFEFF?---[ \t]*\r?\n[\s\S]*?^---[ \t]*\r?(?=\n)/m.exec(text);
   if(end?.index===0&&end[0].length<=131080)return end[0];
   if(text.length>131080)throw Error('Metadaten nicht lesbar');
  }
 }finally{reader.cancel().catch(()=>{});}
}
function parseCommit(x){
 const date=x?.commit?.committer?.date;
 if(!sha.test(x?.sha??'')||typeof date!=='string'||!Number.isFinite(Date.parse(date)))throw Error('GitHub hat keine gültige Historie geliefert.');
 return {id:x.sha,date,parents:(x.parents??[]).map(p=>p.sha).filter(x=>sha.test(x))};
}
export function createHistory(path,kind,fetcher=fetch){
 const original=identity(path,kind);
 if(!original||!['stelle','regel'].includes(kind))throw Error('Kein gültiger Datensatzpfad.');
 let position={path,anchor:'main',page:1,tail:null,done:false}, fieldRules=null;
 const cached=new Map();
 async function snapshot(id,p){
  const k=id+' '+p;
  if(!cached.has(k)){
   const pending=response(fetcher,raw+'/'+id+'/'+encoded(p)).then(metadataText).then(s=>{
    try{return fieldsFromMarkdown(s,fieldRules);}catch{return null;}
   }).catch(e=>{cached.delete(k);throw e;});
   cached.set(k,pending);
   if(cached.size>30)cached.delete(cached.keys().next().value);
  }
  return cached.get(k);
 }
 function record(row,before,after,rows){
  if(before===null||after===null)return false;
  for(const delta of changesBetween(before,after))rows.push({...delta,date:row.date,id:row.id});
  return true;
 }
 return {async next(){
  const at={...position},rows=[];
  if(at.done)return {rows,more:false,skipped:0};
  if(!fieldRules){
   const rules=await (await response(fetcher,'./historie-felder.json')).json();
   fieldRules=rules?.[kind];
   if(!Array.isArray(fieldRules)||!fieldRules.length)throw Error('Die Datenfeldliste fehlt.');
  }
  const query=new URLSearchParams({sha:at.anchor,path:at.path,per_page:String(limit),page:String(at.page)});
  const res=await response(fetcher,api+'/commits?'+query);
  const items=(await res.json()).map(parseCommit);
  if(at.anchor==='main'&&items.length)at.anchor=items[0].id;
  const more=/(?:^|,)\s*<[^>]+>;\s*rel="next"/.test(res.headers.get('link')??'');
  const batch=[...(at.tail?[at.tail]:[]),...items];
  const versions=[];
  for(let i=0;i<batch.length;i+=4){
   versions.push(...await Promise.all(batch.slice(i,i+4).map(row=>snapshot(row.id,at.path))));
  }
  let skipped=0;
  for(let i=0;i<batch.length-1;i++)if(!record(batch[i],versions[i+1],versions[i],rows))skipped++;
  const last=batch.at(-1);
  if(more){
   at.tail=last;at.page++;
  }else if(last){
   // Verify the boundary before showing additions; follow confirmed safe renames.
   const lastChange=await response(fetcher,api+'/commits/'+last.id+'?per_page=100');
   const file=(await lastChange.json())?.files?.find(f=>f.filename===at.path);
   const previous=file?.previous_filename,parent=last.parents[0];
   at.done=true;at.tail=null;
   if(file?.status==='renamed'&&parent&&identity(previous,kind)===original&&previous!==at.path){
    if(!record(last,await snapshot(parent,previous),versions.at(-1),rows))skipped++;
    Object.assign(at,{path:previous,anchor:parent,page:1,done:false});
   }else if(file?.status==='added'){
    if(!record(last,new Map(),versions.at(-1),rows))skipped++;
   }else skipped++;
  }else at.done=true;
  position=at;
  return {rows,more:!at.done,skipped};
 }};
}
const when=new Intl.DateTimeFormat('de-DE',{dateStyle:'medium',timeStyle:'short',timeZone:'Europe/Berlin'});
function showValue(doc,text,values){
 const p=mk(doc,'div');p.append(mk(doc,'strong',text));
 if(!values.length)p.append('Nicht eingetragen');
 else if(values.length===1)p.append(mk(doc,'span',values[0]));
 else{
  const ul=mk(doc,'ul');for(const v of values)ul.append(mk(doc,'li',v));p.append(ul);
 }
 return p;
}
export function mountHistory(host,path,kind,doc=document,fetcher=fetch){
 if(!host||!identity(path,kind))return;
 const history=createHistory(path,kind,fetcher), data=new Map(), rendered=new Map();
 const details=mk(doc,'details'),summary=mk(doc,'summary','Änderungshistorie');
 details.className='history place-block';summary.className='place-action';
 const intro=mk(doc,'p','Öffentliche Datenfelder im Hauptzweig auf GitHub. Das Datum zeigt, wann der Commit gespeichert wurde, nicht ab wann eine Regel gilt.');
 const status=mk(doc,'p');status.setAttribute('role','status');
 const container=mk(doc,'div'),actions=mk(doc,'div');actions.className='history-actions';
 const button=mk(doc,'button','Ältere Änderungen laden');button.type='button';button.className='outline';button.hidden=true;
 const anchor=mk(doc,'a','Dateiverlauf auf GitHub');anchor.href=repo+'/commits/main/'+encoded(path);anchor.rel='noreferrer';
 actions.append(button,anchor);details.append(summary,intro,status,container,actions);host.append(details);
 let started=false,busy=false,skipped=0;
 async function load(){
  if(busy)return;
  started=true;busy=true;button.disabled=true;status.textContent='Änderungen werden geladen …';
  try{
   const next=await history.next();skipped+=next.skipped;
   for(const row of next.rows){
    if(!data.has(row.field))data.set(row.field,[]);
    data.get(row.field).push(row);
   }
   for(const field of [...data.keys()].sort((a,b)=>a.localeCompare(b,'de'))){
    const changes=data.get(field);
    let entry=rendered.get(field);
    if(!entry){
     const group=mk(doc,'details'),head=mk(doc,'summary'),list=mk(doc,'ol');
     group.className='history-field';group.append(head,list);
     entry={group,head,list,count:0};rendered.set(field,entry);
     const following=[...container.children].find(el=>el.dataset.field.localeCompare(field,'de')>0);
     group.dataset.field=field;container.insertBefore(group,following??null);
    }
    entry.head.textContent=title(field)+' ('+changes.length+')';
    for(const row of changes.slice(entry.count)){
     const li=mk(doc,'li'),date=mk(doc,'a',when.format(new Date(row.date))+' · '+row.id.slice(0,7));
     date.href=repo+'/commit/'+row.id;date.rel='noreferrer';
     const pair=mk(doc,'div');pair.className='history-values';
     pair.append(showValue(doc,'Vorher',row.before),showValue(doc,'Nachher',row.after));li.append(date,pair);entry.list.append(li);
    }
    entry.count=changes.length;
   }
   status.textContent=(data.size?data.size+' Datenfelder mit Änderungen.':next.more?'Noch keine Feldänderung in diesem Abschnitt.':'Keine öffentlichen Feldänderungen gefunden.')+
    (skipped?' Einzelne ältere Fassungen konnten nicht ausgewertet werden.':'');
   button.textContent='Ältere Änderungen laden';button.hidden=!next.more;
  }catch(e){status.textContent=e.message||'Die Historie konnte nicht geladen werden.';button.textContent='Erneut versuchen';button.hidden=false;}
  finally{busy=false;button.disabled=false;}
 }
 details.addEventListener('toggle',()=>{if(details.open&&!started)load();});
 button.addEventListener('click',load);
 return details;
}
