import {ruleNumber} from './regel-id.mjs';

export const namen = {
 'fragdenstaat.classification.name':'Behördentyp (FragDenStaat)', 'fragdenstaat.classification.id':'Behördentyp-ID (FragDenStaat)',
 suchnamen:'Weitere Namen', ergebnisart:'Art des Treffers', anzeige:'Name oder Titel', dokument_id:'Regel-ID', stellen_id:'Stellen-ID', fragdenstaat_id:'FragDenStaat-ID', wikidata_id:'Wikidata-ID', ist_eine:'Stellenart (Wikidata)', zustaendigkeit:'Bund / Land', haupttext_status:'Text verfügbar', heutige_geltung:'Heutige Geltung', original:'Originalquelle', themen:'Thema', regeltyp:'Regeltyp', 'hat_regeltypen.regeltyp':'Belegte Regeltypen der Stelle', 'hat_regeltypen_nicht.regeltyp':'Nicht geltende Regeltypen der Stelle', 'hat_regeltypen.regeltyp_sicherheit':'Sicherheit der Regeltypen der Stelle', regeltyp_sicherheit:'Sicherheit des Regeltyps', bereitgestellt_von:'ID der Quellstelle', quellstelle:'Bereitgestellt von', geltende_stellen:'Gilt für', zugeordnete_regeln:'Anzahl zugeordneter Regeln', inkrafttreten:'In Kraft seit', zuletzt_abgeglichen:'Zuletzt abgeglichen', 'transparenzvorschriften.vorschriften.tag':'Transparenzvorschrift', geltende_gruppen:'Geltende Gruppen',ausgenommene_gruppen:'Ausgenommene Gruppen',art:'Ablagekategorie'
};
export const ruleTypeLabels=Object.freeze({
 dienstvereinbarung:'Dienstvereinbarung', rahmendienstvereinbarung:'Rahmendienstvereinbarung', einzelrahmendienstvereinbarung:'Einzelrahmendienstvereinbarung',
 betriebsvereinbarung:'Betriebsvereinbarung', gesamtbetriebsvereinbarung:'Gesamtbetriebsvereinbarung', konzernbetriebsvereinbarung:'Konzernbetriebsvereinbarung',
 integrationsvereinbarung:'Integrationsvereinbarung', inklusionsvereinbarung:'Inklusionsvereinbarung', hamburger_regelung_paragraf_93:'§ 93 Hamburger Regelung',
 satzung:'Satzung', verhaltenskodex:'Verhaltenskodex', leitbild:'Leitbild', tarifvertrag:'Tarifvertrag',
 dienstanweisung:'Dienstanweisung', dienstvorschrift:'Dienstvorschrift', organisationsverfuegung:'Organisationsverfügung',
 geschaeftsanweisung:'Geschäftsanweisung', fachliche_weisung:'Fachliche Weisung', richtlinie:'Richtlinie', erlass:'Erlass', leitlinie:'Leitlinie',
 verwaltungsvorschrift:'Verwaltungsvorschrift', hausordnung:'Hausordnung', schulordnung:'Schulordnung',
 ergaenzung:'Ergänzung', schleswig_holstein_regelung_paragraf_59:'§ 59 Schleswig-Holsteinische Regelung',
 hausanordnung:'Hausanordnung', belehrungsinhalte:'Belehrungsinhalte',
});
export const labels={...ruleTypeLabels,
 nur_titel:'Nur Titel bekannt', nur_original:'Original verfügbar', nur_verlinkt:'Nur verlinkt', transkribiert:'Transkribiert', teilweise_transkribiert:'Teilweise transkribiert', nur_vorgang:'Nur Vorgang verlinkt', kein_p6744_treffer:'Keine Zuordnung über FragDenStaat',
};
export const thema={
 'aktenfuehrung':'Aktenführung','arbeitsbelastung':'Arbeitsbelastung','arbeitsfoerderung':'Arbeitsförderung','arbeitsmodelle':'Arbeitsmodelle','arbeitsweg':'Arbeitsweg','arbeitszeit':'Arbeitszeit','asylverfahren':'Asylverfahren','aus-weiterbildung':'Aus- und Weiterbildung','befoerderung':'Beförderung','compliance':'Compliance','dienstfahrzeuge':'Dienstfahrzeuge','dienstkleidung':'Dienstkleidung','digitales-ki':'Digitales und KI','eingliederung-teilhabe':'Eingliederung und Teilhabe','einstellung':'Einstellung','entgelt':'Entgelt','genderregeln':'Genderregeln','geschaeftsordnung':'Geschäftsordnung','gesundheit':'Gesundheit','grundsicherung':'Grundsicherung','inklusion':'Inklusion','informationsfreiheit':'Informationsfreiheit','klimaschutz':'Klimaschutz','lebensarbeitszeitkonten':'Lebensarbeitszeitkonten','leistungsbeurteilung':'Leistungsbeurteilung','leistungsentgelt':'Leistungsentgelt','mobiles-arbeiten':'Mobiles Arbeiten','personalrat':'Personalrat','rehabilitation-teilhabe':'Rehabilitation und Teilhabe','respekt-arbeitsplatz':'Respekt am Arbeitsplatz','sozialversicherung-verwaltung':'Sozialversicherung und Verwaltung','stellenbewertung':'Stellenbewertung','suchtpraevention':'Suchtprävention','ungleichbehandlung':'Schutz vor Ungleichbehandlung','verkehrsueberwachung':'Verkehrsüberwachung'
};
const aliases={'mobiles-arbeiten':['homeoffice','tele arbeit','telearbeit','mobilarbeit','mobile arbeit','ortsflexibles arbeiten','mobilarbet'],'arbeitszeit':['gleitzeit','arbeitszeiten','arbeitszeitkonto'],'rehabilitation-teilhabe':['reha','rehabilitation'],'digitales-ki':['ki','kuenstliche intelligenz','copilot'],'eingliederung-teilhabe':['bem','eingliederungsmanagement'],'informationsfreiheit':['ifg','transparenzgesetz'],'leistungsentgelt':['lob','leistungsorientierte bezahlung']};
const parts={zustaendigkeit:'Zuständigkeit', pruefdatum:'Prüfdatum', geprueft_am:'Geprüft am', begruendung:'Begründung', durchführung:'Durchführung', quellenmetadaten:'Amtliche Fundstelle', evaluationen:'Evaluationen', stelle:'Stelle', '*':'je Typ', hat_regeltypen:'Regeltypen der Stelle', wikidata_kandidaten:'Wikidata-Kandidaten'};
const upper=s=>s[0]?.toLocaleUpperCase('de')+s.slice(1);
export const prettyKey=k=>namen[k]??k.split('.').map(p=>parts[p]??upper(p.replaceAll('_',' '))).join(' › ');
export const pretty=(k,v)=> (typeof v==='boolean'?(v?'Ja':'Nein'): String((k==='themen'&&thema[v])||labels[v]||v));
export const norm=v=>String(v??'').toLocaleLowerCase('de').replaceAll('ß','ss').replace(/ae/g,'a').replace(/oe/g,'o').replace(/ue/g,'u').normalize('NFD').replace(/\p{M}+/gu,'').replace(/[^\p{L}\p{N}]+/gu,' ').trim();
const vals = v=>Array.isArray(v)?v:v===undefined||v===null||v===''?[]:[v];
const coll=new Intl.Collator('de',{numeric:true,sensitivity:'base'});
const dates=/^\d{4}-\d{2}-\d{2}$/;
const fs=['ergebnisart','zustaendigkeit','regeltyp','hat_regeltypen.regeltyp','hat_regeltypen_nicht.regeltyp','haupttext_status','heutige_geltung','themen'];
const intern=new Set(['pfad','anzeige','tarifkontakte','geltung_gruppen_je_stelle','ausnahmen_je_stelle','titel_beleg','regeltyp_quellenlink','geltungsbeleg','name_beleg','regeltyp_belege','regeltyp_negativbelege','namenslisten_v2','anlagen_v2','original_repo']);
export const visibleFields=fs;
export const modes=['eq','contains','missing','exists','gte','lte'];
export function topicMatches(q) {
 const n=norm(q); if(n.length<2)return [];
 return Object.entries(thema).filter(([k,label])=>[norm(label),...(aliases[k]||[]).map(norm)].some(s=>s===n||s.startsWith(n)||(' '+n+' ').includes(' '+s+' '))).map(([k])=>k);
}
export function catalog(rows){
 const map={};
 for(const r of rows)for(const [k,v] of Object.entries(r)){
  if(intern.has(k)&&k!=='anzeige')continue;
  const descriptor=map[k]??={key:k,label:prettyKey(k),total:0,types:new Set(),values:new Map()};
  if(!vals(v).length)continue;descriptor.total++;
  for(const a of vals(v)){
    descriptor.types.add(typeof a==='number'?'number':typeof a==='boolean'?'bool':dates.test(a)?'date':'text');
    if(descriptor.values.size<61||descriptor.values.has(a))descriptor.values.set(a,(descriptor.values.get(a)||0)+1);
  }
 }
 return Object.values(map).map(({types,values,...r})=>({...r, type:types.size===1?[...types][0]:'text', samples:values.size<=60?[...values].sort((a,b)=>b[1]-a[1]||coll.compare(pretty(r.key,a[0]),pretty(r.key,b[0]))):[] }))
 .sort((a,b)=>coll.compare(a.label,b.label));
}
export function index(rows) {
 return rows.map(r=>{
   const name=norm(r.anzeige), where=norm([...vals(r.geltende_stellen),r.quellstelle,...vals(r.zustaendigkeit)].join(' '));
   const tag=vals(r.themen).map(t=>[thema[t],...(aliases[t]||[])].join(' ')).join(' ');
   const id=norm([r.dokument_id,r.stellen_id,r.wikidata_id,r.fragdenstaat_id].filter(Boolean).join(' '));
   return {r,name,ruleNumber:ruleNumber(r.dokument_id),aliases:vals(r.suchnamen).map(norm),where,id,tag:norm(tag),all:norm(Object.entries(r).flatMap(([k,v])=>intern.has(k)?[]:vals(v).filter(a=>!/^https?:/.test(String(a))).map(a=>pretty(k,a))).join(' '))};
 });
}
export function valueCompare(a,b){
 if(typeof a==='number'&&typeof b==='number')return a-b;
 if(typeof a==='boolean'&&typeof b==='boolean')return +a-+b;
 if(dates.test(a)&&dates.test(b))return String(a).localeCompare(String(b));
 return coll.compare(String(a),String(b));
}
const sortable=v=>vals(v).slice().sort(valueCompare)[0];
export function filterMatch(r,{k,op,v}) {
 const values=vals(r[k]);
 if(op==='missing')return !values.length;
 if(op==='exists')return !!values.length;
 if(op==='gte'||op==='lte')return values.some(x=>{
   if(typeof x==='number'&&!Number.isFinite(Number(v)))return false;
   const c=valueCompare(x,typeof x==='number'?Number(v):v);
   return op==='gte'?c>=0:c<=0;
 });
 if(k==='dokument_id'&&op==='eq'&&ruleNumber(v))return values.some(x=>ruleNumber(x)===ruleNumber(v));
 const needle=norm(v); if(!needle)return false;
 return values.some(x=>[norm(x),norm(pretty(k,x))].some(s=>op==='eq'?s===needle:s.includes(needle)));
}
export function run(prepared,{q='',filters=[],sort='',dir='asc',page=1}={}){
 const n=norm(q),words=n.split(' ').filter(Boolean), seek=topicMatches(q);
 const exact=String(q??'').trim().toLowerCase(), ruleQuery=ruleNumber(exact), placeQuery=/^bs[1-9]\d*$/.test(exact);
 const usable=filters.filter(f=>modes.includes(f.op)&&f.k!=='pfad');
 let hits=[];
 for(const a of prepared){
  const r=a.r; if(!usable.every(f=>filterMatch(r,f)))continue;
  const topics=vals(r.themen), topic=seek.some(t=>topics.includes(t));
  let score=0;
  if(n){
   if(ruleQuery||placeQuery){
    if(ruleQuery ? a.ruleNumber!==ruleQuery : r.stellen_id!==exact)continue;
    score=100;
   } else if(a.name===n||a.id.split(' ').includes(n))score=100;
   else if(a.aliases.includes(n))score=95;
   else if(a.name.includes(n))score=65;
   else if(words.every(w=>a.name.includes(w)))score=50;
   else if(topic)score=38;
   else if(a.where.includes(n))score=27;
   else if(a.tag.includes(n))score=23;
   else if(words.every(w=>a.all.includes(w)))score=12;
   else continue;
  } else score=r.ergebnisart==='Stelle' ? Math.min(Number(r.zugeordnete_regeln)||0,10):r.haupttext_status==='transkribiert' ? 8: r.haupttext_status==='nur_original' ? 4:0;
  hits.push({r,score});
 }
 const topical=new Map(), buckets=Object.fromEntries(fs.map(k=>[k,new Map()]));
 for(const {r} of hits){
  for(const k of fs)for(const v of vals(r[k]))buckets[k].set(v,(buckets[k].get(v)||0)+1);
  for(const t of vals(r.themen))if(!seek.includes(t)&&!usable.some(f=>f.k==='themen'&&f.op==='eq'&&String(f.v)===String(t)))topical.set(t,(topical.get(t)||0)+1);
 }
 hits.sort((a,b)=>{
  if(sort&&sort!=='pfad'){
   const av=sortable(a.r[sort]),bv=sortable(b.r[sort]);
   if(av===undefined&&bv!==undefined)return 1;
   if(av!==undefined&&bv===undefined)return -1;
   if(av!==undefined&&bv!==undefined){const c=valueCompare(av,bv); if(c)return dir==='desc'?-c:c;}
  }
  return b.score-a.score||coll.compare(a.r.anzeige,b.r.anzeige)||coll.compare(a.r.stellen_id||a.r.dokument_id,b.r.stellen_id||b.r.dokument_id);
 });
 const high=(map,count)=>[...map].sort((a,b)=>b[1]-a[1]||coll.compare(a[0],b[0])).slice(0,count);
 const pages=Math.max(1,Math.ceil(hits.length/20)), p=Math.min(pages,Math.max(1,Number(page)||1));
 return {total:hits.length,p,pages,items:hits.slice((p-1)*20,p*20).map(x=>x.r),related:high(topical,7),facets:Object.fromEntries(fs.map(k=>[k,high(buckets[k],8)]))};
}
