import {repo,marker,mountGithubProposals} from './github-vorschlaege.mjs';

const one = (text, max) => String(text??'').trim().replace(/\s+/g,' ').slice(0,max);
const clean = (text, max) => String(text??'').trim().slice(0,max);
const ids=/^(?:bs|r|br|gr|g)[1-9][0-9]{0,8}$/i;
const types={korrektur:'Korrektur',neu:'Neuer Eintrag',fehler:'Fehlermeldung'};
const wasBug=type=>type==='fehler';
const quoted = v => v.split('\n').map(l=>'> '+l.replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/@/g,'＠')).join('\n');
export function getProposal(data) {
  const id=one(data.id,14).toLowerCase(), title=one(data.title,100), field=one(data.field,100);
  const old=clean(data.old,450), proposal=clean(data.proposal,750), reason=clean(data.reason,500);
  const type=data.type??'korrektur';
  if(!Object.hasOwn(types,type))throw Error('Wähle die Art des Beitrags aus.');
  const rawSource=String(data.source??'').trim();
  let source='';
  if(rawSource||!wasBug(type)){
    try{
      const u=new URL(rawSource);
      if(!['http:','https:'].includes(u.protocol)||u.username||u.password||u.href.length>500||
         /^(?:localhost|127\.|10\.|172\.(?:1[6-9]|2[0-9]|3[01])\.|192\.168\.|\[)/i.test(u.hostname)||
         /(?:^|\.)(?:local|test|internal)$/.test(u.hostname)||
         [...u.searchParams.keys()].some(k=>/^(?:token|access_token|auth|secret|signature|sig|key|password|x-amz-.*)$/i.test(k)))throw Error();
      for(const k of [...u.searchParams.keys()])if(/^(?:utm_.*|fbclid|gclid|msclkid)$/i.test(k))u.searchParams.delete(k);
      source=u.href;
    }catch{throw Error('Gib einen öffentlichen HTTP- oder HTTPS-Link ohne Zugangsdaten an.');}
  }
  if(id&&!ids.test(id))throw Error('Die ID muss zum Beispiel bs158, r4, gr1 oder g8 sein.');
  if(!title||!proposal)throw Error('Gib eine kurze Überschrift und die gewünschte Änderung an.');
  const subject=marker+(id?id+': ':'')+title.replace(/@/g,'＠');
  const body=['### Beitragsart','',types[type],'','### Eintrag','',id||'Neuer Eintrag oder ID unbekannt.',...(field?['','**Datenfeld**','',quoted(field)]:[]),
    ...(old?['','### Bisher','',quoted(old)]:[]),'','### Vorgeschlagen','',quoted(proposal),
    ...(reason?['','### Begründung','',quoted(reason)]:[]),...(source?['','### Öffentliche Fundstelle','',source]:[])].join('\n');
  const link=new URL(repo+'/issues/new');
  link.searchParams.set('title',subject);link.searchParams.set('body',body);
  const isShort=link.href.length<=7500;
  if(!isShort)link.searchParams.delete('body');
  return {subject,body,link:link.href,isShort};
}

if (typeof document !== 'undefined') {
  const form=document.querySelector('#proposal-form'),out=document.querySelector('#proposal-preview');
  const notice=document.querySelector('#proposal-notice'), error=document.querySelector('#proposal-error');
  const back=document.querySelector('#proposal-return'), params=new URLSearchParams(location.search);
  const target=params.get('id'); if(target&&ids.test(target))form.elements.id.value=target;
  if(Object.hasOwn(types,params.get('typ')??''))form.elements.type.value=params.get('typ');
  function adaptFields(){
    const bug=wasBug(form.elements.type.value);
    form.elements.source.required=!bug;
    document.querySelector('#source-label').textContent=bug?'Betroffene öffentliche Seite (optional)':'Öffentlicher Quellenlink';
    document.querySelector('#description-label').textContent=bug?'Was ist passiert? Wie lässt es sich nachvollziehen?':'Was soll ergänzt oder geändert werden?';
  }
  adaptFields();form.elements.type.addEventListener('change',adaptFields);
  if(params.get('titel'))form.elements.title.value=one(params.get('titel'),100);
  if(target?.match(/^(?:bs|r|br)[1-9][0-9]{0,8}$/i)){const id=target.toLowerCase().replace(/^br/,'r');back.href=/^bs/.test(id)?'./stelle.html?id='+encodeURIComponent(id):'./'+encodeURIComponent(id);back.textContent=/^bs/i.test(target)?'Zur Stelle':'Zur Regel';back.hidden=false;}
  let current=null;
  form.addEventListener('submit',e=>{
    e.preventDefault();error.textContent='';
    try{
      current=getProposal(Object.fromEntries(new FormData(form)));
      document.querySelector('#proposal-subject').textContent=current.subject;
      document.querySelector('#proposal-copytext').value=current.body;
      document.querySelector('#proposal-github').href=current.link;
      notice.textContent=current.isShort?'GitHub öffnet einen vorausgefüllten Entwurf. Erst dort veröffentlichst du ihn mit deinem Konto.':'Der Text ist zu lang für einen vorausgefüllten Link. Kopiere ihn, öffne GitHub und füge ihn dort ein.';
      out.hidden=false;out.querySelector('h2').focus();
    }catch(e){out.hidden=true;error.textContent=e.message;}
  });
  form.addEventListener('input',()=>{out.hidden=true;error.textContent='';});
  document.querySelector('#proposal-copy').addEventListener('click',async()=>{
    if(!current)return;
    const field=document.querySelector('#proposal-copytext');
    try{await navigator.clipboard.writeText(current.body);document.querySelector('#proposal-copy-status').textContent='Text kopiert.';}
    catch{field.focus();field.select();document.querySelector('#proposal-copy-status').textContent='Text markiert. Du kannst ihn jetzt kopieren.';}
  });
  document.querySelector('#proposal-submit').disabled=false;
  mountGithubProposals(document.querySelector('#github-proposals'),{autoload:true});
}
