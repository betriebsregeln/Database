const arr=v=>Array.isArray(v)?v:v==null?[]:[v];
const compact=xs=>xs.slice(0,3).join(', ')+(xs.length>3?' und '+(xs.length-3)+' weitere':'');
export function scopeText(row, place){
 const groups=arr(place?row.geltung_gruppen_je_stelle?.[place]:row.geltende_gruppen);
 const excluded=arr(place?row.ausnahmen_je_stelle?.[place]:row.ausgenommene_gruppen);
 if(groups.length)return 'Gilt für: '+groups.join(', ')+(excluded.length?' · Ausgenommen: '+excluded.join(', '):'');
 const places=arr(row.geltende_stellen);
 if(!place&&places.length)return 'Gilt für: '+compact(places);
 return '';
}
export function ruleEvidence(row){
 const proofs=[], seen=new Set();
 const exactDate=typeof row.geltung_bestaetigt_am==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(row.geltung_bestaetigt_am);
 const confirmation=exactDate?'Geltungsbestätigung vom '+row.geltung_bestaetigt_am.split('-').reverse().join('.'):'Geltungsbestätigung ansehen';
 for(const [label,raw] of [['Titelbeleg ansehen',row.titel_beleg],['Regeltypbeleg ansehen',row.regeltyp_quellenlink],[confirmation,row.geltungsbeleg]]){
  if(typeof raw!=='string')continue;
  try{const u=new URL(raw);if(['http:','https:'].includes(u.protocol)&&!u.username&&!u.password&&
       ![...u.searchParams.keys()].some(k=>/token|secret|signature|auth|password/i.test(k))&&
       (!seen.has(u.href)||label===confirmation)){
    proofs.push([label,u.href]);seen.add(u.href);
  }}catch{}
 }
 return proofs;
}

export function annexWithoutLink(row){
 return arr(row.anlagen_v2).filter(a=>typeof a?.bezeichnung==='string'&&!a.fundstelle&&!a.kopie).map(a=>a.bezeichnung);
}
export function ruleDocuments(row){
 const links=[];
 const add=(label,raw)=>{
  if(typeof raw!=='string')return;
  try{
   const u=new URL(raw);
   if(!['http:','https:'].includes(u.protocol)||u.username||u.password||u.pathname.includes('/account/')||
      [...u.searchParams.keys()].some(k=>/token|secret|signature|auth|password/i.test(k)))return;
   links.push([label,u.href]);
  }catch{}
 };
 add('Original ansehen',row.original);
 add('PDF-Kopie auf GitHub ansehen',row.original_repo);
 for(const a of arr(row.anlagen_v2)){
  if(typeof a?.bezeichnung!=='string')continue;
  add(a.bezeichnung+' · Fundstelle',a.fundstelle);
  add(a.bezeichnung+' · PDF-Kopie',a.kopie);
 }
 return links;
}
