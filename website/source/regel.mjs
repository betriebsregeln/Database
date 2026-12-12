import {renderReference,decodeAnchor} from './datenfelder.mjs';
import {ruleGithubUrl,ruleNumber,ruleNumberFromURL} from './regel-id.mjs';
import {scopeText,ruleEvidence,ruleDocuments} from './regel-scope.mjs';
import {htmlLink,stellenLink} from './stellen-core.mjs';
import {pretty} from './suche-core.mjs';
import {ladeKatalog} from './katalog.mjs';
const $=id=>document.getElementById(id);
const mk=(tag,text)=>{const a=document.createElement(tag);if(text)a.textContent=text;return a;};
const link=(text,href,kind)=>{const a=mk('a',text);a.href=href.startsWith('#')?location.pathname+location.search+href:href;if(kind)a.className=kind;return a;};
const ref=/^[0-9a-f]{40}$/;
const root='https://raw.githubusercontent.com/betriebsregeln/Database/';
export function ruleIdFromURL(url){
 const id=ruleNumberFromURL(url);
 return /^[1-9]\d{0,8}$/.test(id??'')?id:null;
}
export function transcribedBody(markdown){
 const match=/^---\r?\n[\s\S]*?\r?\n---[ \t]*(?:\r?\n|$)([\s\S]*)$/.exec(markdown);
 if(!match)return '';
 return match[1].replace(/<!--[\s\S]*?(?:-->|$)/g,'').trim();
}
export function rawRule(record,commit){
 return ref.test(commit??'')&&ruleGithubUrl(record,commit)&&ruleNumber(record?.dokument_id)?root+commit+'/'+record.pfad:'';
}
export function repoImage(value,record,commit){
 const image=value.match(/^(?:\.\/)?(bilder\/[a-z\d][a-z\d_.-]*\.(?:png|jpe?g|gif|webp|avif))$/i);
 const raw=rawRule(record,commit);
 return raw&&image?new URL(image[1],raw).href:null;
}
const isTranscription=r=>['transkribiert','teilweise_transkribiert'].includes(r.haupttext_status);
const readable={'vollstaendig':'Transkribiert','teilweise':'Teilweise transkribiert','nicht_transkribiert':'Nicht transkribiert'};
const readableTitle=value=>value.trim().replace(/\s+/g,' ').toLocaleLowerCase('de');
export const isContentsTitle=value=>/^inhaltsverzeichnis[:.]?$/.test(readableTitle(value));
export function readingContents(title,headings){
 const used=new Set();
 const unique=headings.filter(h=>h.id&&h.title&&!used.has(h.id)&&used.add(h.id));
 if(unique.some(h=>isContentsTitle(h.title)))return [];
 const start=unique[0]&&readableTitle(unique[0].title)===readableTitle(title)?unique.shift():null;
 if(!unique.length)return [];
 const baseLevel=Math.min(...unique.map(h=>h.level));
 return [{id:start?.id??'text-heading',title,depth:0},...unique.map(h=>({
  id:h.id,title:h.title,depth:Math.max(0,Math.min(3,h.level-baseLevel))
 }))];
}
function mountReadingContents(title,body){
 const headingElements=[...body.querySelectorAll('h2,h3,h4,h5,h6')];
 const sourceHeading=headingElements.find(node=>isContentsTitle(node.textContent));
 const sourceLabel=sourceHeading??[...body.children].find(node=>node.tagName==='P'&&isContentsTitle(node.textContent));
 if(sourceLabel){
  if(!sourceLabel.id)sourceLabel.id='rule-source-contents';
  $('rule-jump').append(link('Inhaltsverzeichnis','#'+encodeURIComponent(sourceLabel.id),'place-action'));
  return;
 }
 const list=readingContents(title,headingElements.map(h=>({
  id:h.id,title:h.textContent.trim(),level:Number(h.tagName.slice(1))
 })));
 for(const {id,title,depth} of list){
  const li=mk('li');li.dataset.depth=String(depth);li.append(link(title,'#'+encodeURIComponent(id)));
  $('rule-contents-list').append(li);
 }
 $('rule-contents').hidden=!list.length;
 if(list.length)$('rule-jump').append(link('Inhaltsverzeichnis','#rule-contents','place-action'));
}
async function render(){
 const ident=ruleIdFromURL(location.href);
 if(!ident)throw Error('Diese Regeladresse ist ungültig.');
 const {eintraege,commit}=await ladeKatalog('./regeln-daten.json.gz');
 const r=eintraege.find(x=>ruleNumber(x.dokument_id)===ident&&ruleGithubUrl(x,commit));
 if(!r)throw Error('Diese Regel ist nicht im aktuellen veröffentlichten Bestand.');
 document.title=r.anzeige+' · Betriebsregeln';
 $('rule-title').textContent=r.anzeige;
 $('rule-id').textContent=[r.dokument_id,r.regeltyp&&pretty('regeltyp',r.regeltyp)].filter(Boolean).join(' · ');
 const origin=new URL(location.href).searchParams.get('von');
 if(/^bs[1-9]\d{0,8}$/.test(origin??'')){$('rule-back').href=stellenLink(origin);$('rule-back').textContent='Zurück zur Stelle';}
 const original=ruleDocuments(r).filter(([label])=>['Original ansehen','PDF-Kopie auf GitHub ansehen'].includes(label));
 for(const [label,href] of original)$('rule-primary').append(link(label,href,'place-action'));
 $('rule-status').textContent=isTranscription(r)?'Transkription wird geladen …':original.length?'Original verlinkt, kein transkribierter Volltext.':'Nur der Titel ist bekannt.';
 $('rule-primary').append(link('Korrektur vorschlagen','./vorschlagen.html?'+new URLSearchParams({id:r.dokument_id,titel:r.anzeige,typ:'korrektur'}),'place-action'));
 $('rule-github').hidden=false;$('rule-github').href=ruleGithubUrl(r,commit);
 const historyHost=$('datensatz-historie');
 const openHistory=mk('button','Änderungshistorie');openHistory.type='button';openHistory.className='outline history-open';
 historyHost.append(openHistory);
 openHistory.addEventListener('click',async()=>{
  openHistory.disabled=true;
  try{
   const {mountHistory}=await import('./historie.mjs');
   const part=mountHistory(historyHost,r.pfad,'regel');
   if(!part)throw Error();
   openHistory.remove();part.open=true;part.querySelector('summary').focus();
  }catch{openHistory.disabled=false;openHistory.textContent='Änderungshistorie erneut laden';}
 });
 $('rule-scope').textContent=scopeText(r)||'Kein Geltungsbereich für eine Stelle belegt.';
 $('rule-validity').textContent='Heutige Geltung: '+(r.heutige_geltung?pretty('heutige_geltung',r.heutige_geltung):'Nicht geprüft');
 if(r.quellstelle)$('rule-provider').textContent='Bereitgestellt von: '+r.quellstelle;
 for(const [label,href] of ruleEvidence(r)){
  const li=mk('li');li.append(link(label,href));$('rule-proof').append(li);
 }
 $('rule-info').hidden=false;$('rule-jump').append(link('Geltung und Quellen','#rule-info','place-action'));
 if(Array.isArray(r.anlagen_v2)&&r.anlagen_v2.length){
  for(const a of r.anlagen_v2){
   if(typeof a?.bezeichnung!=='string')continue;
   const li=mk('li'), source=htmlLink(a.fundstelle),copy=htmlLink(a.kopie);
   li.append(mk('strong',a.bezeichnung));
   if(a.transkriptionsstatus&&Object.hasOwn(readable,a.transkriptionsstatus))li.append(' · '+readable[a.transkriptionsstatus]);
   if(source)li.append(' · ',link('Fundstelle ansehen',source));
   if(copy&&copy!==source)li.append(' · ',link('PDF-Kopie ansehen',copy));
   if(!source&&!copy)li.append(' · Kein Link hinterlegt');
   $('attachment-list').append(li);
  }
  $('rule-attachments').hidden=false;$('rule-jump').append(link('Anlagen','#rule-attachments','place-action'));
 }
 if(!isTranscription(r))return;
 try{
  const path=rawRule(r,commit);if(!path)throw Error();
  const response=await fetch(path,{credentials:'omit',signal:AbortSignal.timeout(10000)});
  if(!response.ok)throw Error();
  const markdown=transcribedBody(await response.text());
  if(!markdown||markdown.length>1500000)throw Error();
  const content=renderReference(document,markdown,{
   reading:true,
   resolve:value=>{try{return htmlLink(new URL(value,ruleGithubUrl(r,commit)).href);}catch{return null;}},
   imageURL:value=>repoImage(value,r,commit)
  });
  for(const anchor of content.querySelectorAll('a[href^="#"]'))anchor.href=new URL(anchor.getAttribute('href'),location.href).href;
  $('rule-markdown').append(content);
  $('rule-text').hidden=false;
  mountReadingContents(r.anzeige,$('rule-markdown'));
  // An incoming section link may have been opened before the Markdown was loaded.
  const hash=decodeAnchor(location.hash), target=$(hash);
  if(target&&(target===$('rule-contents')||$('rule-text').contains(target)))target.scrollIntoView();
  $('rule-jump').prepend(link('Lesefassung','#rule-text','place-action'));
  $('rule-status').textContent=r.haupttext_status==='teilweise_transkribiert'?'Teilweise transkribiert.':'Lesefassung verfügbar.';
 }catch{$('rule-status').textContent='Lesefassung konnte gerade nicht geladen werden. Die Quellenlinks bleiben verfügbar.';}
}
if(typeof document!=='undefined')render().catch(e=>{ $('rule-title').textContent='Regel nicht verfügbar';$('rule-status').textContent=e.message;});
