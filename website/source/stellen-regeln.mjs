import {catalog,index,run,modes,pretty,prettyKey} from './suche-core.mjs';
const mainFields={typ:'regeltyp',thema:'themen',volltext:'haupttext_status'};
const fmt=new Intl.NumberFormat('de-DE'),$=id=>document.getElementById(id);
const mk=(tag,t)=>{const a=document.createElement(tag);if(t)a.textContent=t;return a;};
const opt=(label,value)=>{const a=mk('option',label);a.value=value;return a;};
export const conditions={eq:'Ist genau',contains:'Enthält',missing:'Fehlt',exists:'Ist vorhanden',gte:'Ab / mindestens',lte:'Bis / höchstens'};
const empty=op=>op==='missing'||op==='exists';
export function regelFilterAusURL(params,fields){
 const allowed=k=>fields.some(f=>f.key===k);
 const filters=[];
 for(const [param,k] of Object.entries(mainFields)){
  const v=(params.get(param)??'').slice(0,200);
  if(v&&allowed(k))filters.push(v==='__fehlt__'?{k,op:'missing',v:''}:{k,op:'eq',v});
 }
 const k=params.get('feld'),op=params.get('op'),v=(params.get('wert')||'').trim().slice(0,1200);
 if(allowed(k)&&modes.includes(op)&&(v||empty(op)))filters.push({k,op,v});
 const sort=params.get('sort');
 return {filters,sort:allowed(sort)?sort:'',dir:params.get('richtung')==='desc'?'desc':'asc',page:Math.max(1,Number(params.get('seite'))||1)};
}
function mountValue(select,condition,fieldBox,fields,initial=''){
 const spec=fields.find(f=>f.key===select.value),op=condition.value;
 if(!spec||empty(op)){fieldBox.hidden=true;return;}
 fieldBox.hidden=false;
 const old=$('detail-value');let v;
 if(op==='eq'&&spec.samples.length&&spec.samples.length<=40&&spec.type!=='date'){
  v=mk('select');v.append(opt('Auswählen',''),...spec.samples.map(([x])=>opt(pretty(spec.key,x),String(x))));
 }else{v=mk('input');v.type=spec.type==='date'?'date':spec.type==='number'?'number':'text';v.maxLength=1200;}
 v.name='wert';v.id='detail-value';v.value=initial;old.replaceWith(v);
}
export function mountStellenRegeln(records,displayRow){
 if(!records.length){$('place-rules-status').textContent='Noch keine Regeln zugeordnet.';return;}
 const fields=catalog(records).filter(f=>!['pfad','ergebnisart'].includes(f.key)), ix=index(records);
 const form=$('detail-filter'),field=$('detail-field'),op=$('detail-op'),fieldBox=$('detail-value-label'),sort=$('detail-sort'),dir=$('detail-dir');
 const counts=new Map(fields.map(f=>[f.key,f]));
 const p=new URL(location.href).searchParams;
 form.hidden=false;
 for(const [param,key] of Object.entries(mainFields)){
  const target=form.elements.namedItem(param), f=counts.get(key);
  const values=f?.samples.length?f.samples.map(s=>s[0]):[...new Set(records.flatMap(r=>Array.isArray(r[key])?r[key]:r[key]==null?[]:[r[key]]))];
  target.append(...values.sort((a,b)=>pretty(key,a).localeCompare(pretty(key,b),'de')).map(v=>opt(pretty(key,v),String(v))));
  if((f?.total??0)<records.length)target.append(opt('Nicht erfasst','__fehlt__'));
  if(p.has(param))target.value=p.get(param);
 }
 const priority=['anzeige','regeltyp','themen','haupttext_status','inkrafttreten','heutige_geltung','original_abrufdatum'];
 for(const t of [field,sort]){
  for(const [label,rows] of [['Häufig genutzt',priority.flatMap(k=>fields.filter(f=>f.key===k))],['Weitere Felder',fields.filter(f=>!priority.includes(f.key))]]){
   const g=mk('optgroup');g.label=label;g.append(...rows.map(f=>opt(f.label,f.key)));t.append(g);
  }
 }
 sort.value=p.get('sort')||'';if(sort.selectedIndex<0)sort.value='';
 dir.value=p.get('richtung')==='desc'?'desc':'asc';dir.disabled=!sort.value;
 field.value=p.get('feld')||'';if(field.selectedIndex<0)field.value='';
 const advanced=$('detail-advanced'); advanced.open=!!field.value;
 const ops=(initial='',value='')=>{
  const spec=counts.get(field.value);
  const m=spec&&(spec.type==='date'||spec.type==='number')?['eq','gte','lte','exists','missing']:['eq','contains','exists','missing'];
  op.replaceChildren(...m.map(k=>opt(conditions[k],k)));
  if(m.includes(initial))op.value=initial;
  op.disabled=!spec;
  mountValue(field,op,fieldBox,fields,value);
 };
 ops(p.get('op'),p.get('wert')||'');
 const pager=$('detail-pager'), results=$('place-rules'), resultTitle=$('place-rules-status');
 const show=(next,mode=null)=>{
  if(mode){const u=new URL(location.href);u.search=next.toString();if(u.href!==location.href)history[mode](null,'',u);}
  const state=regelFilterAusURL(next,fields);
  const result=run(ix,state);
  resultTitle.textContent=fmt.format(result.total)+' von '+fmt.format(records.length)+' Regeln';
  results.replaceChildren(...result.items.map(displayRow));
  if(!result.total)results.append(mk('li','Keine Regel passt zu diesen Filtern.'));
  pager.hidden=result.pages<=1;pager.replaceChildren();
  if(!pager.hidden){
   for(const [label,n] of [['Zurück',result.p-1],['Weiter',result.p+1]]){
    const button=mk('button',label);button.type='button';button.className='outline';button.disabled=n<1||n>result.pages;
    button.onclick=()=>{const q=new URL(location.href).searchParams;if(n>1)q.set('seite',n);else q.delete('seite');show(q,'pushState');resultTitle.focus()};
    pager.append(button);if(label==='Zurück')pager.append(mk('span','Seite '+result.p+' von '+result.pages));
   }
  }
 };
 const update=()=>{
  const params=new URL(location.href).searchParams;
  for(const k of [...Object.keys(mainFields),'feld','op','wert','sort','richtung','seite'])params.delete(k);
  const current=new FormData(form);
  for(const k of [...Object.keys(mainFields),'sort','richtung'])if(current.get(k))params.set(k,current.get(k));
  if(field.value&&(empty(op.value)||String(current.get('wert')??'').trim())){
   params.set('feld',field.value);params.set('op',op.value);if(!empty(op.value))params.set('wert',String(current.get('wert')).trim());
  }
  show(params,'pushState');
 };
 for(const name of Object.keys(mainFields))form.elements.namedItem(name).onchange=update;
 sort.onchange=()=>{dir.disabled=!sort.value;update()};
 dir.onchange=update;
 field.onchange=()=>{ops();update()};
 op.onchange=()=>{mountValue(field,op,fieldBox,fields);if(empty(op.value))update()};
 form.onsubmit=e=>{e.preventDefault();update()};
 $('detail-reset').onclick=()=>{form.reset();dir.disabled=true;ops();update();$('detail-typ').focus();};
 window.addEventListener('popstate',()=>{
   const q=new URL(location.href).searchParams;
   for(const name of Object.keys(mainFields))form.elements.namedItem(name).value=q.get(name)||'';
   sort.value=q.get('sort')||'';dir.value=q.get('richtung')==='desc'?'desc':'asc';dir.disabled=!sort.value;
   field.value=q.get('feld')||'';if(field.value)advanced.open=true;
   ops(q.get('op')||'',q.get('wert')||'');show(q);
 });
 show(p);
}
