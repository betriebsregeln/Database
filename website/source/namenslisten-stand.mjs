import {htmlLink} from './stellen-core.mjs';

const names={
 dienstvereinbarung:'Dienstvereinbarungen',
 rahmendienstvereinbarung:'Rahmendienstvereinbarungen',
 einzelrahmendienstvereinbarung:'Einzelrahmendienstvereinbarungen',
 dienstanweisung:'Dienstanweisungen',
 organisationsverfuegung:'Organisationsverfügungen',
 betriebsvereinbarung:'Betriebsvereinbarungen',
 gesamtbetriebsvereinbarung:'Gesamtbetriebsvereinbarungen',
 konzernbetriebsvereinbarung:'Konzernbetriebsvereinbarungen',
 inklusionsvereinbarung:'Inklusionsvereinbarungen',
 integrationsvereinbarung:'Integrationsvereinbarungen',
 fachliche_weisung:'fachlichen Weisungen',
 geschaeftsanweisung:'Geschäftsanweisungen',
 dienstvorschrift:'Dienstvorschriften',
 richtlinie:'Richtlinien', erlass:'Erlasse', leitlinie:'Leitlinien',
 verwaltungsvorschrift:'Verwaltungsvorschriften', hausordnung:'Hausordnungen',
 schulordnung:'Schulordnungen'
};
const defaults=['dienstvereinbarung','rahmendienstvereinbarung','einzelrahmendienstvereinbarung','dienstanweisung','organisationsverfuegung'];
const statusText={vollstaendig:'Titelliste vollständig',teilweise:'Titelliste teilweise vorhanden',unbekannt:'Vollständigkeit unbekannt'};
const id=x=>/^[1-9]\d{0,11}$/.test(String(x??''))?String(x):'';
const knownType=x=>typeof x==='string'&&/^[a-z][a-z0-9_]{0,80}$/.test(x);
export function namelistDraft(pid,type,partial=false){
 const target=id(pid),plural=Object.hasOwn(names,type)?names[type]:'';
 if(!target||!plural)return '';
 const form=new URL('https://fragdenstaat.de/anfrage-stellen/an/'+target+'/');
 const subject=plural[0].toLocaleUpperCase('de')+plural.slice(1);
 form.searchParams.set('subject',subject);
 form.searchParams.set('body',(partial?'Die Namen der bei Ihnen geltenden '+plural+', die in Ihrer bisher veröffentlichten oder bereitgestellten Liste fehlen.':'Die Namen aller bei Ihnen geltenden '+plural+'.')+'\n\nUnterschriften dürfen geschwärzt werden.\n\nVielen Dank!');
 return form.href;
}
export function namelistRows(stelle,rules=[]){
 const pid=id(stelle.fragdenstaat_id);
 const lists=Array.isArray(stelle.namenslisten_v2)?stelle.namenslisten_v2:[];
 const typed=Array.isArray(stelle['hat_regeltypen.regeltyp'])?stelle['hat_regeltypen.regeltyp']:[];
 const defined=new Set([...typed,...lists.map(r=>r?.regeltyp),...rules.map(r=>r?.regeltyp)].filter(knownType));
 const negative=Array.isArray(stelle['hat_regeltypen_nicht.regeltyp'])?stelle['hat_regeltypen_nicht.regeltyp']:[];
 const types=new Set([...defined,...negative.filter(knownType),...(pid?defaults:[])]);
 return [...types].map(type=>{
  const evidence=htmlLink(stelle.regeltyp_belege?.[type]);
  const negativeEvidence=negative.includes(type)?htmlLink(stelle.regeltyp_negativbelege?.[type]):'';
  if(negativeEvidence)return {type,documented:defined.has(type),negative:true,negativeEvidence,evidence,
     statusText:defined.has(type)?'Widersprüchliche Belege':'Gilt nachweislich nicht',source:'',draft:'',partial:false};
  const row=lists.find(r=>r?.regeltyp===type);
  const source=htmlLink(row?.fundstelle);
  const declared=Object.hasOwn(statusText,row?.status)?row.status:'';
  const status=['vollstaendig','teilweise'].includes(declared)&&!source?'unbekannt':declared;
  return {type,documented:defined.has(type),evidence,statusText:status?statusText[status]:source?'Fundstelle erfasst, Vollständigkeit unbekannt':'Kein Listenstand erfasst',source,
    draft:status==='vollstaendig'?'':namelistDraft(pid,type,status==='teilweise'),partial:status==='teilweise'};
 });
}
