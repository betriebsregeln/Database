import {scopeText, ruleEvidence, ruleDocuments, annexWithoutLink} from './regel-scope.mjs';
import {ruleNumber,rulePageUrl} from './regel-id.mjs';
import {mountStellenRegeln} from './stellen-regeln.mjs';
import {pretty} from './suche-core.mjs';
import {ladeKatalog} from './katalog.mjs';
import {findeStelle,stellenShard} from './stellen-core.mjs';
import {namelistRows} from './namenslisten-stand.mjs';
const $=id=>document.getElementById(id);
const mk=(tag,t)=>{const a=document.createElement(tag);if(t)a.textContent=t;return a;};
const link=(text,href,kind)=>{const a=mk('a',text);a.href=href;if(kind)a.className=kind;return a;};
function doclink(r,stelle){
 const href=rulePageUrl(r);
 return href?link(r.anzeige,href+'?'+new URLSearchParams({von:stelle})):mk('span',r.anzeige);
}
const p=new URL(location.href).searchParams;
const rawback=p.get('zurueck');
if(rawback?.startsWith('?')&&rawback.length<2000)$('back').href='./'+rawback;
async function render(){
 const id=location.pathname.match(/^\/(bs[1-9]\d{0,8})$/)?.[1]??p.get('id'), shard=stellenShard(id);
 if(!shard){$('place-status').textContent='Diese Stellenadresse ist ungültig.';return;}
 const {eintraege,commit}=await ladeKatalog(shard);
 const detail=findeStelle(eintraege,id);
 if(!detail){$('place-status').textContent='Diese Stelle ist im aktuellen Datenstand nicht vorhanden.';return;}
 const {stelle,regeln,pid,links:profile,tarif}=detail;
 document.title=stelle.anzeige+' · Betriebsregeln';
 $('stelle-name').textContent=stelle.anzeige;
 $('stelle-meta').textContent=['STELLE',stelle.stellen_id,stelle.zustaendigkeit].filter(Boolean).join(' · ');
 $('place-status').hidden=true;$('place-sections').hidden=false;
 const historyHost=$('datensatz-historie');
 const openHistory=mk('button','Änderungshistorie');openHistory.type='button';openHistory.className='outline history-open';
 historyHost.append(openHistory);
 openHistory.addEventListener('click',async()=>{
  openHistory.disabled=true;
  try{
   const {mountHistory}=await import('./historie.mjs');
   const part=mountHistory(historyHost,stelle.pfad,'stelle');
   if(!part)throw Error();
   openHistory.remove();part.open=true;part.querySelector('summary').focus();
  }catch{openHistory.disabled=false;openHistory.textContent='Änderungshistorie erneut laden';}
 });
 $('place-source').append('GitHub-Stand: ',link(commit.slice(0,7),'https://github.com/betriebsregeln/Database/commit/'+commit));
 mountStellenRegeln(regeln,r=>{
   const li=mk('li');li.append(doclink(r,stelle.stellen_id));
   const parts=[r.regeltyp?pretty('regeltyp',r.regeltyp):null,r.haupttext_status?pretty('haupttext_status',r.haupttext_status):null].filter(Boolean);
   const meta=mk('small',parts.join(' · '));
   if(ruleNumber(r.dokument_id)){if(parts.length)meta.append(' · ');meta.append(link('Änderung zur Regel vorschlagen','./vorschlagen.html?'+new URLSearchParams({id:r.dokument_id,titel:r.anzeige,typ:'korrektur'})));}
   if(meta.textContent)li.append(meta);
   const scope=scopeText(r,stelle.stellen_id);
   if(scope)li.append(mk('small',scope));
   li.append(mk('small','Heutige Geltung: '+(r.heutige_geltung?pretty('heutige_geltung',r.heutige_geltung):'Nicht geprüft')));
   for(const [label,href] of [...ruleEvidence(r),...ruleDocuments(r)])li.append(link(label,href));
   for(const label of annexWithoutLink(r))li.append(mk('small',label+' · Kein Link hinterlegt'));
   return li;
 });
 const lists=namelistRows(stelle,regeln);
 const body=$('place-namelist-items');
 for(const row of lists){
  const tr=mk('tr');
  const label=mk('th',pretty('regeltyp',row.type));label.scope='row';
  const status=mk('td',row.statusText);
  if(!row.documented&&!row.negative)status.append(mk('small','Regeltyp bei dieser Stelle nicht bestätigt'));
  if(row.source)status.append(mk('br'),link('Fundstelle der Titelliste',row.source));
  if(row.evidence&&row.evidence!==row.source)status.append(mk('br'),link('Beleg zum Regeltyp',row.evidence));
  if(row.negativeEvidence)status.append(mk('br'),link('Beleg zur Nichtgeltung',row.negativeEvidence));
  const actions=mk('td');
  if(row.draft){
   const text=row.partial?'Fehlende Titel anfragen':'Titelliste anfragen';
   const draft=link(text,row.draft,'place-action');
   draft.setAttribute('aria-label',text+': '+label.textContent);actions.append(draft);
  }else if(!pid)actions.textContent='Kein FragDenStaat-Profil';
  else actions.textContent='—';
  tr.append(label,status,actions);body.append(tr);
 }
 $('place-namelist-table').hidden=!lists.length;
 $('place-namelist-hint').textContent=pid
   ?'Die Übersicht zeigt erfasste Titellisten, keine Volltexte. Prüfe vor dem Absenden, ob es schon eine passende Anfrage gibt. Der Link öffnet nur einen Entwurf bei FragDenStaat.'
   :lists.length?'Für diese Stelle ist kein FragDenStaat-Profil hinterlegt.':'Kein Namenslistenstand und kein FragDenStaat-Profil hinterlegt.';
 $('place-union-note').textContent=tarif.length?'Welche Tarifverträge gelten, kann je nach Standort und Beschäftigung unterschiedlich sein.':'Für diese Stelle ist noch keine Gewerkschaft als Anlaufstelle für Tarifauskünfte belegt.';
 for(const t of tarif){
  const box=mk('article');box.className='result';
  const head=mk('h3');if(t.stelle)head.append(link(t.name,t.stelle));else head.textContent=t.name;
  box.append(head,mk('p',(t.muster?'Recherchierter Kontakt-Hinweis · ':'')+t.bereich));
  const actions=mk('div');actions.className='place-links';
  if(t.fragdenstaat)actions.append(link('Tarifverträge über FragDenStaat anfragen',t.fragdenstaat,'place-action'));
  if(t.kontakt)actions.append(link('Tarifauskunft der Gewerkschaft',t.kontakt,'place-action'));
  actions.append(link('Fundstelle anzeigen',t.quelle));
  box.append(actions);
  if(!t.fragdenstaat)box.append(mk('p','Kein FragDenStaat-Profil für diese Gewerkschaft hinterlegt.'));
  $('place-unions').append(box);
 }
 $('place-links').append(link('Änderung zu dieser Stelle vorschlagen','./vorschlagen.html?'+new URLSearchParams({id:stelle.stellen_id,titel:stelle.anzeige,typ:'korrektur'}),'place-action'));
 for(const [text,href] of profile)$('place-links').append(link(text,href));
}
render().catch(()=>{$('place-status').textContent='Die Stellendaten konnten nicht geladen werden.'});
