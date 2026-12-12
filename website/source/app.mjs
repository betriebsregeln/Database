import {scopeText, ruleEvidence, ruleDocuments, annexWithoutLink} from './regel-scope.mjs';
import {rulePageUrl} from './regel-id.mjs';
import {stellenLink} from './stellen-core.mjs';
import {entdecken,zeigeEntdecken} from './entdecken.mjs';
import {pretty,prettyKey,modes,thema} from './suche-core.mjs';
const $=id=>document.getElementById(id);
const de=new Intl.NumberFormat('de-DE');
const make=(tag,txt,cls)=>{const x=document.createElement(tag);if(txt!==undefined)x.textContent=txt;if(cls)x.className=cls;return x};
const selectOption=(label,value)=>{const x=make('option',label);x.value=value;return x};
const button=(txt,fn,cls='chip')=>{const x=make('button',txt,cls);x.type='button';x.addEventListener('click',fn);return x};
const arr=v=>Array.isArray(v)?v:v==null?[]:[v];
const list=(key,x)=>arr(x).map(y=>pretty(key,y)).join(', ');
const github='https://github.com/betriebsregeln/Database';
const url=(label,href,cls)=>{const a=make('a',label,cls);a.href=href;return a};
const ops={eq:'Ist genau',contains:'Enthält',missing:'Fehlt',exists:'Ist vorhanden',gte:'Ab / mindestens',lte:'Bis / höchstens'};
const noInput=op=>op==='missing'||op==='exists';
const permitted=k=>/^[\p{L}\p{N}_.\-*]{1,140}$/u.test(k)&&k!=='pfad';
function getState(){
 const p=new URL(location.href).searchParams;
 const filters=p.getAll('f').slice(0,12).flatMap(raw=>{
   try{const [k,op,v]=JSON.parse(raw);
    if(typeof k==='string'&&permitted(k)&&modes.includes(op)&&(noInput(op)||(['string','boolean','number'].includes(typeof v)&&String(v).length<=1200)))return [{k,op,v:noInput(op)?'':v}];}catch{}
   return [];
 });
 const sort=p.get('s')||'';
 return {q:(p.get('q')||'').slice(0,160),filters,sort:permitted(sort)?sort:'',dir:p.get('d')==='desc'?'desc':'asc',page:Math.max(1,Number(p.get('p'))||1)};
}
let revision='',state=getState(), fields=[],timer,seq=0, focusResult=false;
const worker=new Worker(new URL('./suche-worker.mjs',import.meta.url),{type:'module'});
function run(method='replaceState'){
 clearTimeout(timer);
 if(method){
  const u=new URL(location.href);u.search='';
  if(state.q)u.searchParams.set('q',state.q);
  for(const f of state.filters)u.searchParams.append('f',JSON.stringify([f.k,f.op,f.v]));
  if(state.sort){u.searchParams.set('s',state.sort);if(state.dir==='desc')u.searchParams.set('d','desc')}
  if(state.page>1)u.searchParams.set('p',state.page);
  if(u.href!==location.href)history[method](null,'',u);
 }
 $('results').setAttribute('aria-busy','true');
 worker.postMessage({id:++seq,params:state}); renderState();
}
function renderState(){
 $('suche').value=state.q;
 if(fields.some(f=>f.key===state.sort)||!state.sort)$('sort').value=state.sort;
 $('direction').value=state.dir;$('direction').disabled=!state.sort;
 const a=$('applied');
 a.replaceChildren(...state.filters.map((f,i)=>{
  const t=prettyKey(f.k)+' · '+(noInput(f.op)?ops[f.op]:(f.op==='eq'?'':ops[f.op]+' ')+pretty(f.k,f.v));
  const b=button(t+' ×',()=>{state.filters.splice(i,1);state.page=1;run('pushState');$('suche').focus()});
  b.setAttribute('aria-label','Filter entfernen: '+t);return b;
 }));
 if(state.filters.length)a.append(button('Alle entfernen',()=>{state.filters=[];state.page=1;run('pushState');$('suche').focus()},'linklike'));
 a.hidden=!state.filters.length;
}
function add(k,op,v){
 const i=state.filters.findIndex(f=>f.k===k&&f.op===op&&String(f.v)===String(v));
 if(i>=0)state.filters.splice(i,1);
 else{if(state.filters.length>=12){$('status').textContent='Höchstens zwölf Filter gleichzeitig.';return}state.filters.push({k,op,v});}
 state.page=1;run('pushState');
}
const fast=[['Stellen','ergebnisart','Stelle'],['Vereinbarungen','ergebnisart','Vereinbarung'],['Weisungen','ergebnisart','Weisung'],['Nur Titel bekannt','haupttext_status','nur_titel'],['Transkribiert','haupttext_status','transkribiert']];
function updateHits(data){
 $('status').textContent=de.format(data.total)+' Treffer';
 const r=$('results');r.setAttribute('aria-busy','false');r.replaceChildren();
 const f=$('suggested');f.replaceChildren();
 const top=make('div',undefined,'chips facet');
 for(const [caption,k,v] of fast){
  const el=button(caption,()=>add(k,'eq',v));
  el.setAttribute('aria-pressed',String(state.filters.some(x=>x.k===k&&x.op==='eq'&&x.v===v)));
  top.append(el);
 }
 f.append(top);
 for(const key of ['zustaendigkeit','regeltyp']){
  const values=(data.facets[key]||[]).slice(0,4);if(!values.length)continue;
  const section=make('div',undefined,'facet');
  section.append(make('h3',prettyKey(key)));const cs=make('div',undefined,'chips');
  for(const [v,n] of values){const b=button(pretty(key,v)+' · '+de.format(n),()=>add(key,'eq',v));b.setAttribute('aria-pressed',String(state.filters.some(x=>x.k===key&&x.op==='eq'&&x.v===v)));cs.append(b)}
  section.append(cs);f.append(section);
 }
 const chips=data.related.filter(x=>x[0] in thema);
 $('related-panel').hidden=!chips.length;
 $('related').replaceChildren(...chips.map(([k,n])=>button(thema[k]+' · '+de.format(n),()=>add('themen','eq',k))));
 if(!data.total){
  const empty=make('div',undefined,'empty');
  empty.append(make('p','Keine Treffer. Versuch einen kürzeren Suchbegriff oder entferne einen Filter.'));
  if(state.filters.length)empty.append(button('Filter entfernen',()=>{state.filters=[];state.page=1;run('pushState')},'outline'));
  r.append(empty);
 }
 const featured=zeigeEntdecken(state);
 if(featured)for(const item of entdecken){
  if(item.art==='Stelle'){
   const fds=item.url.split('#/fds-').at(-1);
   const existing=data.items.find(row=>String(row.fragdenstaat_id)===fds);
   if(existing){r.append(card(existing));continue;}
  }
  const c=make('article',undefined,'result'+(item.art==='Anfrage'?' request':''));
  const title=make('h3'), link=url(item.titel,item.stellen_id?stellenLink(item.stellen_id):item.url);
  link.setAttribute('aria-label',item.titel+' · '+item.aktion);title.append(link);
  c.append(make('header',item.art+' · '+item.info),title,make('p',item.text));
  r.append(c);
 }
 for(const item of data.items){
  if(featured&&item.ergebnisart==='Stelle'&&entdecken.some(c=>c.art==='Stelle'&&c.url.endsWith('#/fds-'+item.fragdenstaat_id)))continue;
  r.append(card(item));
 }
 const pag=$('pagination');pag.hidden=data.pages<=1;pag.replaceChildren();
 if(!pag.hidden){
  const step=p=>{focusResult=true;state.page=p;run('pushState')};
  const prev=button('Zurück',()=>step(data.p-1),'outline'), next=button('Weiter',()=>step(data.p+1),'outline');
  prev.disabled=data.p<=1; next.disabled=data.p>=data.pages;
  pag.append(prev,make('span','Seite '+de.format(data.p)+' von '+de.format(data.pages)),next);
 }
 if(focusResult){focusResult=false;$('results-title').focus()}
}
function card(item){
 const a=make('article',undefined,'result'), id=item.stellen_id||item.dokument_id;
 const isPlace=item.ergebnisart==='Stelle';
 const primary=isPlace?stellenLink(id):rulePageUrl(item);
 const title=make('h3');title.append(primary?url(item.anzeige,primary):make('span',item.anzeige));a.append(make('header',item.ergebnisart+' · '+id),title);
 const area=list('zustaendigkeit',item.zustaendigkeit);
 const attrs=[item.regeltyp?pretty('regeltyp',item.regeltyp):'',area,item.haupttext_status?pretty('haupttext_status',item.haupttext_status):''].filter(Boolean);
 if(isPlace&&item.zugeordnete_regeln)attrs.push(de.format(item.zugeordnete_regeln)+' zugeordnete Regeln');
 if(attrs.length)a.append(make('p',attrs.join(' · ')));
 const scope=scopeText(item);
 if(scope)a.append(make('p',scope));
 else if(item.quellstelle)a.append(make('p','Bereitgestellt von: '+item.quellstelle));
 if(!isPlace&&item.dokument_id){
  a.append(make('p','Heutige Geltung: '+(item.heutige_geltung?pretty('heutige_geltung',item.heutige_geltung):'Nicht geprüft')));
  for(const [label,href] of ruleEvidence(item))a.append(url(label,href,'secondary'));
 }
 const tags=arr(item.themen).slice(0,4);
 if(tags.length){const cs=make('div',undefined,'tagline');for(const t of tags)cs.append(button(pretty('themen',t),()=>add('themen','eq',t)));a.append(cs);}
 for(const [label,href] of ruleDocuments(item))a.append(url(label,href,'secondary'));
 for(const label of annexWithoutLink(item))a.append(make('p',label+' · Kein Link hinterlegt'));
 return a;
}
function fieldChange(){
 const f=fields.find(x=>x.key===$('field').value);if(!f)return;
 const use=f.type==='date'||f.type==='number'?['eq','gte','lte','exists','missing']:['eq','contains','exists','missing'];
 $('operator').replaceChildren(...use.map(o=>selectOption(ops[o],o)));
 $('operator').disabled=false;
 valueChange();
}
function valueChange(){
 const f=fields.find(x=>x.key===$('field').value);if(!f)return;
 const op=$('operator').value;const hide=noInput(op);
 $('value-row').hidden=hide;if(hide)return;
 let v;
 if(op==='eq'&&f.samples.length&&f.samples.length<=40&&f.type!=='date'){
  v=make('select');v.append(selectOption('Wert auswählen',''),...f.samples.map(([value])=>selectOption(pretty(f.key,value),String(value))));
 }else{v=make('input');v.type=f.type==='date'?'date':f.type==='number'?'number':'text';v.maxLength=1200;}
 v.id='value';v.required=true;$('value-control').replaceChildren(v);
}
function init({meta,fields:xs}){
 fields=xs;
 $('field-count').textContent='('+xs.length+')';
 const field=$('field'), sort=$('sort');
 field.replaceChildren();
 sort.replaceChildren(selectOption('Relevanz',''));
 const priority=['ergebnisart','zustaendigkeit','regeltyp','themen','heutige_geltung','haupttext_status','inkrafttreten','zuletzt_abgeglichen','anzeige','zugeordnete_regeln'];
 for(const [caption,rows] of [['Häufig genutzt',priority.flatMap(k=>xs.filter(f=>f.key===k))],['Weitere Datenfelder',xs.filter(f=>!priority.includes(f.key))]]){
  for(const target of [field,sort]){
   const g=make('optgroup');g.label=caption;g.append(...rows.map(f=>selectOption(f.label,f.key)));target.append(g);
  }
 }
 field.disabled=false;$('add-filter').disabled=false;
 const s=$('source');s.replaceChildren(document.createTextNode(de.format(meta.stellen)+' Stellen · '+de.format(meta.regeln)+' Regeln · '),url('GitHub-Stand '+meta.commit.slice(0,7),github+'/commit/'+meta.commit));
 fieldChange();renderState();
}
for(const [text,q] of [['Mobiles Arbeiten','Homeoffice'],['Reha','Reha'],['Auswärtiges Amt','Auswärtiges Amt']])$('examples').append(button(text,()=>{state.q=q;state.page=1;run('pushState')}));
for(const [text,key,dir] of [['A–Z','anzeige','asc'],['Neu in Kraft','inkrafttreten','desc'],['Meiste Regeln','zugeordnete_regeln','desc']])$('sort-presets').append(button(text,()=>{state.sort=key;state.dir=dir;state.page=1;run('pushState')}));
$('searchform').addEventListener('submit',e=>{e.preventDefault();state.q=$('suche').value.trim();state.page=1;run('pushState')});
$('suche').addEventListener('input',e=>{clearTimeout(timer);const q=e.target.value;if(e.isComposing)return;timer=setTimeout(()=>{state.q=q;state.page=1;run()},210)});
$('filter-form').addEventListener('submit',e=>{e.preventDefault();const k=$('field').value,op=$('operator').value,v=noInput(op)?'':$('value')?.value.trim();if(k&&(v||noInput(op)))add(k,op,v)});
$('field').addEventListener('change',fieldChange);
$('operator').addEventListener('change',valueChange);
$('sort').addEventListener('change',e=>{state.sort=e.target.value;state.page=1;run('pushState')});
$('direction').addEventListener('change',e=>{state.dir=e.target.value;state.page=1;run('pushState')});
window.addEventListener('popstate',()=>{state=getState();run(null)});
worker.addEventListener('message',({data})=>{
 if(data.type==='ready'){revision=data.meta.commit;init(data);return;}
 if(data.id!==seq)return;
 if(data.type==='result'){updateHits(data);return;}
 $('results').setAttribute('aria-busy','false');
 $('status').textContent='Der Suchindex konnte nicht geladen werden.';
 $('results').replaceChildren(button('Erneut versuchen',()=>location.reload(),'outline'));
});
worker.addEventListener('error',()=>{$('results').setAttribute('aria-busy','false');$('status').textContent='Der Suchindex konnte nicht geladen werden.'});
run(null);
