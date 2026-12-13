const base='https://github.com/betriebsregeln/Database/blob/main/';
const original=base+'DATENFELDER.md';
export const source='https://raw.githubusercontent.com/betriebsregeln/Database/main/DATENFELDER.md';
export function sourceURL(value){
  try{const u=new URL(value,value.startsWith('#')?original:base);return u.protocol==='https:'&&!u.username&&!u.password?u.href:null;}
  catch{return null;}
}
function inline(doc,parent,value,local,resolve=sourceURL,imageURL){
  let end=0;
  for(const match of value.matchAll(/(`[^`\n]+`|\*\*[^*\n]+\*\*|!?\[[^\]\n]+\]\([^\s)]+\))/g)){
    const [token]=match;
    parent.append(value.slice(end,match.index));
    let n;
    if(token.startsWith('`')){n=doc.createElement('code');n.textContent=token.slice(1,-1);}
    else if(token.startsWith('**')){n=doc.createElement('strong');inline(doc,n,token.slice(2,-2),local,resolve,imageURL);}
    else{
      const [,label,target]=/^!?\[([^\]]+)\]\((.+)\)$/.exec(token);
      if(token.startsWith('!')){
        const src=imageURL?.(target);
        if(src){n=doc.createElement('img');n.src=src;n.alt=label;n.loading='lazy';parent.append(n);}else parent.append(label);
        end=match.index+token.length;continue;
      }
      const url=target.startsWith('#')&&local?.has(decodeAnchor(target))?target:resolve(target);
      if(!url){parent.append(label);end=match.index+token.length;continue;}
      n=doc.createElement('a');n.href=url;n.textContent=label;
    }
    parent.append(n);end=match.index+token.length;
  }
  parent.append(value.slice(end));
}
const cells=line=>line.trim().replace(/^\||\|$/g,'').split(/(?<!\\)\|/).map(x=>x.trim().replaceAll('\\|','|'));
const divider=line=>line?.trim().startsWith('|')&&cells(line).every(x=>/^:?-{3,}:?$/.test(x));
const bullet=line=>/^[-*]\s+/.test(line);
const heading=/^(#{1,6})\s+(.+)$/;
const anchorAlias=line=>/^<a id=(?:"([\p{L}\p{N}][\p{L}\p{N}_-]{0,127})"|'([\p{L}\p{N}][\p{L}\p{N}_-]{0,127})')><\/a>$/u.exec(line)?.slice(1).find(Boolean);
const slug=title=>title.toLowerCase().replace(/[^\p{L}\p{N}\s_-]/gu,'').trim().replace(/\s+/g,'-');
export function decodeAnchor(hash){
  try{return decodeURIComponent(hash.replace(/^#/,''));}catch{return '';}
}
export function normalizedText(value){
  return value.normalize('NFC').toLocaleLowerCase('de').replaceAll('ß','ss')
    .replaceAll('ä','ae').replaceAll('ö','oe').replaceAll('ü','ue').normalize('NFD')
    .replace(/\p{M}/gu,'').replace(/[^\p{L}\p{N}]+/gu,' ').trim();
}

export function fieldQuery(value){
  const tokens=normalizedText(value).split(' ').filter(Boolean);
  return {active:tokens.length>0,matches:normalized=>tokens.every(token=>normalized.includes(token))};
}

export function headings(markdown){
  const found=[];const used=new Set();let fence=false;
  for(const raw of markdown.split(/\r?\n/)){
    const line=raw.trim();
    if(line.startsWith('```')){fence=!fence;continue;}
    const match=!fence&&heading.exec(line);
    if(!match||/^#\s+Datenfelder\s*$/.test(line))continue;
    const base=slug(match[2])||'abschnitt';
    let id=base,n=1;
    while(used.has(id))id=base+'-'+n++;
    used.add(id);found.push({id,title:match[2],level:Math.max(2,match[1].length)});
  }
  return found;
}

const hintLabels={muss:'Muss',darf_nicht:'Darf nicht',ableitung:'Ableitung'};
const fieldName=value=>/^\*?\*?`([\p{L}\p{N}_.]+)`\*?\*?$/u.exec(value)?.[1];
const nested=value=>/^[↳│]/.test(value);
export function fieldGroups(rows){
  const groups=[];
  for(const row of rows){
    if(nested(row[0])&&groups.length)groups.at(-1).push(row);
    else groups.push([row]);
  }
  return groups;
}
const toggles=new WeakMap();
export function renderReference(doc,markdown,{reading=false,resolve=sourceURL,imageURL,hints={}}={}){
  const out=doc.createDocumentFragment(),lines=markdown.replace(/\r\n?/g,'\n').split('\n');
  const sections=headings(markdown),local=new Set(sections.map(x=>x.id));
  const aliases=new Set();let fence=false;
  for(const raw of lines){
    const line=raw.trim();
    if(line.startsWith('```')){fence=!fence;continue;}
    const alias=!fence&&anchorAlias(line);
    if(alias&&!local.has(alias)){local.add(alias);aliases.add(alias);}
  }
  const append=(parent,tag,value)=>{const n=doc.createElement(tag);if(value)inline(doc,n,value,local,resolve,imageURL);parent.append(n);return n;};
  let chapter=out,position=0,nChapters=0,pendingAliases=[],kind;
  const attachAliases=target=>{
    for(const alias of pendingAliases){
      const marker=append(target,'span');marker.id=alias;marker.className='fields-anchor-alias';
    }
    pendingAliases=[];
  };
  for(let i=0;i<lines.length;){
    const line=lines[i].trim();
    if(!line){i++;continue;}
    if(/^#\s+Datenfelder\s*$/.test(line)){i++;continue;}
    const alias=anchorAlias(line);
    if(alias){
      if(aliases.delete(alias))pendingAliases.push(alias);
      i++;continue;
    }
    if(heading.test(line)){
      const item=sections[position++];
      if(item.level===2)kind={regeln:'regel',stellen:'stelle'}[item.id];
      if(item.level===2&&!reading){
        const details=append(out,'details');details.className='fields-chapter';details.id=item.id;
        details.open=nChapters++===0;
        attachAliases(append(append(details,'summary'),'h2',item.title));
        chapter=append(details,'div');chapter.className='fields-chapter-content';
      }else{
        const h=append(chapter,'h'+Math.min(item.level,6),item.title);h.id=item.id;attachAliases(h);
      }
      i++;continue;
    }
    if(pendingAliases.length)attachAliases(chapter);
    if(line.startsWith('```')){
      const lang=line.slice(3).trim().toLowerCase(),body=[];i++;
      while(i<lines.length&&!lines[i].trim().startsWith('```'))body.push(lines[i++]);
      const details=append(chapter,'details');details.className='fields-example';
      append(details,'summary',lang==='yaml'?'YAML-Beispiel anzeigen':'Codebeispiel anzeigen');
      const pre=append(details,'pre');pre.tabIndex=0;
      append(pre,'code').textContent=body.join('\n');i++;continue;
    }
    if(line.startsWith('|')&&divider(lines[i+1])){
      const wrap=append(chapter,'div');wrap.className='fields-table';
      const table=append(wrap,'table');table.setAttribute('role','table');
      const thead=append(table,'thead');thead.setAttribute('role','rowgroup');
      const head=append(thead,'tr');head.setAttribute('role','row');
      const labels=cells(line);
      labels.forEach(x=>{const cell=append(head,'th',x);cell.scope='col';cell.setAttribute('role','columnheader');});i+=2;
      const rows=[];
      while(i<lines.length&&lines[i].trim().startsWith('|'))rows.push(cells(lines[i++]));
      const addRow=(body,values)=>{
        const row=append(body,'tr');row.setAttribute('role','row');
        values.forEach((value,k)=>{
          const cell=append(row,k===0?'th':'td',value);
          if(k===0)cell.scope='row';
          cell.setAttribute('role',k===0?'rowheader':'cell');
          if(labels[k])cell.dataset.label=labels[k];
        });
        return row;
      };
      const tbody=()=>{const body=append(table,'tbody');body.setAttribute('role','rowgroup');return body;};
      if(reading||!kind||labels[0]!=='Datenfeld'||labels.length!==2){
        const body=tbody();rows.forEach(row=>addRow(body,row));continue;
      }
      wrap.className+=' fields-fold-table';
      for(const [main,...children] of fieldGroups(rows)){
        const body=tbody();body.className='fields-field-group';
        const row=addRow(body,main);
        const info=hints[kind]?.[fieldName(main[0])];
        const notes=Object.entries(hintLabels).flatMap(([key,label])=>
          Array.isArray(info?.[key])?info[key].filter(x=>typeof x?.text==='string').map(x=>[label,x]):[]);
        const detailRows=notes.map(([label,note])=>{
          const t=addRow(body,[label,note.text+(typeof note.ausnahme==='string'?' **Ausnahme:** '+note.ausnahme:'')]);
          t.className='fields-field-note';return t;
        }).concat(children.map(child=>addRow(body,child)));
        if(!detailRows.length)continue;
        const cell=row.children[0],button=doc.createElement('button');
        button.type='button';button.className='fields-field-toggle';
        inline(doc,button,main[0],local,resolve,imageURL);
        cell.replaceChildren(button);
        if(notes.some(([label])=>label==='Muss')){
          const badge=append(cell,'span','Pflicht');badge.className='fields-field-badge';
        }
        let open=false;
        const set=value=>{
          open=value;button.setAttribute('aria-expanded',String(open));
          for(const detail of detailRows)detail.hidden=!open;
        };
        toggles.set(body,{get open(){return open;},set});
        button.addEventListener('click',()=>set(!open));set(false);
      }
      continue;
    }
    if(bullet(line)){
      const bullets=[];
      while(i<lines.length&&bullet(lines[i].trim()))bullets.push(lines[i++].trim().replace(/^[-*]\s+/,''));
      // The README-style index before the first chapter is replaced by the live navigation.
      if(chapter===out&&bullets.every(value=>/\]\(#[^)]+\)/.test(value)&&!/\]\((?!#)/.test(value)))continue;
      const list=append(chapter,'ul');bullets.forEach(value=>append(list,'li',value));continue;
    }
    const paragraph=[line];i++;
    while(i<lines.length&&lines[i].trim()&&!anchorAlias(lines[i].trim())&&!/^(?:#|```|\||[-*]\s)/.test(lines[i].trim()))paragraph.push(lines[i++].trim());
    append(chapter,'p',paragraph.join(' '));
  }
  if(pendingAliases.length)attachAliases(chapter);
  return out;
}

function renderTools(doc,body){
  const nav=doc.getElementById('fields-nav'),input=doc.getElementById('fields-search');
  const reset=doc.getElementById('fields-reset'),results=doc.getElementById('fields-results');
  const entries=Array.from(body.querySelectorAll('.fields-chapter')).map(chapter=>{
    const title=chapter.querySelector('h2').textContent,li=doc.createElement('li'),link=doc.createElement('a');
    link.href='#'+encodeURIComponent(chapter.id);link.textContent=title;li.append(link);nav.append(li);
    let context='';
    const blocks=Array.from(chapter.querySelector('.fields-chapter-content').children).flatMap(node=>{
      if(/^H[3-6]$/.test(node.tagName))context=node.textContent;
      const leaves=node.matches('.fields-fold-table')?Array.from(node.querySelectorAll('.fields-field-group')):
        node.matches('.fields-table')?Array.from(node.querySelectorAll('tbody tr')):
        node.matches('ul')?Array.from(node.children):[node];
      return [{node,context,leaves:leaves.map(leaf=>({leaf,text:normalizedText(leaf.textContent+' '+context)}))}];
    });
    return {chapter,li,title:normalizedText(title),blocks};
  });
  let before=null,savedFields;
  function filter(){
    const {active,matches}=fieldQuery(input.value);
    if(active&&!before){
      before=entries.map(({chapter})=>chapter.open);
      savedFields=new Map(Array.from(body.querySelectorAll('.fields-field-group')).filter(x=>toggles.has(x)).map(x=>[x,toggles.get(x).open]));
    }
    let count=0;
    entries.forEach(({chapter,li,title,blocks},index)=>{
      let hasMatch=matches(title);
      for(const {node,leaves} of blocks){
        for(const entry of leaves){
          entry.leaf.hidden=active&&!matches(title+' '+entry.text);
          const toggle=toggles.get(entry.leaf);
          if(toggle&&active)toggle.set(!entry.leaf.hidden);
          else if(toggle&&savedFields?.has(entry.leaf))toggle.set(savedFields.get(entry.leaf));
        }
        node.hidden=active&&leaves.every(x=>x.leaf.hidden);
        if(!node.hidden)hasMatch=true;
      }
      chapter.hidden=li.hidden=active&&!hasMatch;
      if(!chapter.hidden)count++;
      if(active)chapter.open=hasMatch;
      else if(before)chapter.open=before[index];
    });
    if(!active){before=null;savedFields=null;}
    reset.hidden=input.value.length===0;results.hidden=!active;
    results.textContent=count===0?'Nichts gefunden. Such zum Beispiel nach einem kürzeren Wort.':
      count===1?'1 passender Abschnitt.':count+' passende Abschnitte.';
    doc.getElementById('fields-layout').classList.toggle('fields-filter-empty',count===0);
  }
  input.addEventListener('input',filter);
  reset.addEventListener('click',()=>{input.value='';filter();input.focus();});
  const jump=(hash,focus=false)=>{
    const target=doc.getElementById(decodeAnchor(hash));
    if(!target||!body.contains(target))return;
    if(input.value&&target.closest('[hidden]')){input.value='';filter();}
    const chapter=target.closest('.fields-chapter');
    if(chapter)chapter.open=true;
    if(focus){
      const label=target.matches('details')?target.querySelector('summary'):
        target.matches('.fields-anchor-alias')?(target.closest('summary,h3,h4,h5,h6')||target):target;
      if(!label.matches('summary'))label.tabIndex=-1;
      label.focus({preventScroll:true});
    }
    target.scrollIntoView();
  };
  const host=doc.defaultView;
  doc.getElementById('fields-layout').addEventListener('click',event=>{
    const link=event.target.closest('a[href^="#"]');
    if(!link||event.defaultPrevented||event.metaKey||event.ctrlKey||event.shiftKey||event.altKey||!host)return;
    const hash=link.getAttribute('href');
    if(!body.contains(doc.getElementById(decodeAnchor(hash))))return;
    event.preventDefault();
    if(host.location.hash!==hash)host.history.pushState(null,'',hash);
    jump(hash,true);
  });
  host?.addEventListener('hashchange',()=>jump(host.location.hash));
  return ()=>{if(host?.location.hash)jump(host.location.hash);};
}

export async function showReference(doc,request=fetch){
  const status=doc.getElementById('fields-status'),body=doc.getElementById('fields-body');
  const read=async url=>{
    const response=await request(url,{cache:'no-cache',credentials:'omit',signal:AbortSignal.timeout(10000)});
    if(!response.ok)throw Error('Markdown-Abruf');
    const markdown=await response.text();
    if(markdown.length>500000||!/^#\s+Datenfelder\s*$/m.test(markdown))throw Error('Dateiformat');
    return markdown;
  };
  try{
    let markdown, live=true;
    try{markdown=await read(source);}catch{
      live=false;
      markdown=await read('./datenfelder-stand.md');
    }
    let hints={};
    try{
      const response=await request('./datenfelder-hinweise.json',{credentials:'omit',signal:AbortSignal.timeout(4000)});
      if(response.ok)hints=(await response.json())||{};
    }catch{/* Older deployments still show the field rows. */}
    body.replaceChildren(renderReference(doc,markdown,{hints}));
    const jump=renderTools(doc,body);
    doc.getElementById('fields-layout').hidden=false;
    doc.getElementById('fields-tools').hidden=false;
    status.textContent=live?'Aktuelle Fassung aus DATENFELDER.md auf GitHub.':'GitHub ist gerade nicht erreichbar. Gezeigt wird der Stand des letzten Website-Updates.';
    jump();
  }catch{status.textContent='Die Datenfelder konnten gerade nicht geladen werden. Öffne das Original auf GitHub oder lade diese Seite neu.';}
}
if(typeof document!=='undefined'&&document.getElementById('fields-status'))void showReference(document);
