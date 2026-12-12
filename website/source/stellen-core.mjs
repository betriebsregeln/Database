const bs=/^bs[1-9]\d{0,8}$/;
const q=/^Q[1-9]\d{0,12}$/;
const gitRoot='https://github.com/betriebsregeln/Database/blob/main/';
const id=val=>/^[1-9]\d{0,11}$/.test(String(val??''))?String(val):'';
const arr=v=>Array.isArray(v)?v:v==null?[]:[v];
const placePath=/^Stellen\/\d{5,}-\d{5,}\/bs[1-9]\d*\.md$/;
export function stellenShard(i){return bs.test(i)?'./stellen-daten/'+String(Math.ceil(Number(i.slice(2))/400)).padStart(3,'0')+'.json.gz':'';}
export function stellenLink(i){return bs.test(i)?'./stelle.html?id='+encodeURIComponent(i):'./';}
export function htmlLink(v) {
 try{const u=new URL(v); return u.protocol==='https:'&&!u.username&&!u.password&&![...u.searchParams.keys()].some(k=>/token|secret|signature|auth|password/i.test(k))?u.href:'';}
 catch{return '';}
}
export function links(stelle){
 const pid=id(stelle.fragdenstaat_id);
 return [
   ...(htmlLink(stelle.name_beleg)?[['Namensbeleg ansehen',htmlLink(stelle.name_beleg)]]:[]),
   ...(q.test(stelle.wikidata_id)?[['Wikidata','https://www.wikidata.org/wiki/'+stelle.wikidata_id]]:[]),
   ...(pid?[['FragDenStaat','https://fragdenstaat.de/behoerde/'+pid+'/']]:[]),
   ...(placePath.test(stelle.pfad)&&stelle.pfad.endsWith('/'+stelle.stellen_id+'.md')?[['Datensatz auf GitHub',gitRoot+stelle.pfad]]:[])
 ];
}
export function tarifForm(employer,recipient,scope){
 const target=id(recipient?.fragdenstaat_id);
 if(!target||!employer)return '';
 const spec=(String(scope??'').trim()).slice(0,320);
 const url=new URL('https://fragdenstaat.de/anfrage-stellen/an/'+target+'/');
 url.searchParams.set('subject',('Tarifverträge bei '+employer).slice(0,220));
 url.searchParams.set('body','Guten Tag,\nwelche Tarifverträge gelten derzeit bei '+employer+(spec?' im Bereich „'+spec+'“':'')+'? Bitte nennen Sie die Titel und, soweit öffentlich verfügbar, die Fundstellen.\nVielen Dank!');
 return url.href;
}
export function tarifKontakte(stelle,records){
 const result=[], seen=new Set();
 if(!stelle.stellen_id?.startsWith('bs'))return result;
 for(const x of arr(stelle.tarifkontakte)){
  if(!x||!bs.test(x.stellen_id)||x.stellen_id===stelle.stellen_id||typeof x.bereich!=='string'||!x.bereich.trim()||!htmlLink(x.quelle))continue;
  const target=records.find(r=>r.stellen_id===x.stellen_id);
  if(!target||!arr(target.ist_eine).includes('Q178790'))continue;
  const key=x.stellen_id+'|'+x.bereich.trim();
  if(seen.has(key))continue;seen.add(key);
  result.push({name:target.anzeige,stelle:stellenLink(target.stellen_id),bereich:x.bereich,quelle:htmlLink(x.quelle),
    kontakt:htmlLink(target.kontakt_url),fragdenstaat:tarifForm(stelle.anzeige,target,x.bereich)});
 }
 return result;
}
export function findeStelle(records,key){
 if(!bs.test(key??''))return null;
 const stelle=records.find(r=>r.stellen_id===key);
 if(!stelle)return null;
 const pid=id(stelle.fragdenstaat_id),regeln=records.filter(r=>r.dokument_id&&(arr(r['gilt_fuer.stellen_id']).includes(key)||pid&&arr(r['gilt_fuer.fragdenstaat_id']).some(a=>id(a)===pid)));
 return {stelle,pid,regeln,tarif:tarifKontakte(stelle,records),links:links(stelle)};
}
