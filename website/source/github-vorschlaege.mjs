export const repo = 'https://github.com/betriebsregeln/Database';
export const marker = '[Datenvorschlag] ';
const query = 'repo:betriebsregeln/Database is:issue is:open in:title Datenvorschlag';
export const listURL = repo + '/issues?' + new URLSearchParams({q:'is:issue is:open in:title Datenvorschlag'});
export async function fetchProposals(request = fetch, page = 1) {
  const match = await request('https://api.github.com/search/issues?' + new URLSearchParams({
    q:query, sort:'created', order:'desc', per_page:'30', page:String(page)
  }),{credentials:'omit',signal:AbortSignal.timeout(9000)});
  if(!match.ok)throw Error('GitHub ist gerade nicht erreichbar.');
  const data = await match.json();
  if(!Array.isArray(data.items))throw Error('Unerwartete Antwort von GitHub.');
  const items = data.items.flatMap(issue => {
    if(typeof issue.title!=='string'||!issue.title.startsWith(marker)||!Number.isSafeInteger(issue.number)||issue.number<1)return [];
    const title = issue.title.slice(marker.length);
    const id = title.match(/^((?:bs|r|br|gr|g)[1-9]\d*)\s*[:·]/i)?.[1]?.toLowerCase() || '';
    return [{title,id,number:issue.number,author:typeof issue.user?.login==='string'?issue.user.login:'',url:repo+'/issues/'+issue.number}];
  });
  return {items,more:page*30<Math.min(Number(data.total_count)||0,1000),partial:Boolean(data.incomplete_results)};
}

export function mountGithubProposals(box, options = {}) {
  const button=box.querySelector('[data-proposal-load]'), status=box.querySelector('[data-proposal-status]');
  const list=box.querySelector('[data-proposal-list]');
  let page=1, have=0;
  async function load(){
    button.disabled=true; status.textContent='GitHub-Vorschläge werden geladen …';
    try{
      const data=await fetchProposals(options.request||fetch,page++);
      for(const row of data.items){
        const li=document.createElement('li'), a=document.createElement('a');
        a.href=row.url;a.textContent=row.title;
        li.append(a,document.createTextNode(' · #'+row.number+(row.author?' · '+row.author:'')));
        const target=row.id&&options.entryLink?.(row.id);
        if(target){const edit=document.createElement('a');edit.href=target;edit.textContent='Eintrag bearbeiten';li.append(document.createTextNode(' · '),edit);}
        list.append(li);have++;
      }
      button.hidden=!data.more;
      button.textContent='Weitere Vorschläge laden';
      status.textContent=data.partial?'GitHub liefert gerade nur Teilergebnisse. Die vollständige Liste kannst du auf GitHub prüfen.':
        have?(have===1?'1 offener Vorschlag geladen.':have+' offene Vorschläge geladen.'):
        data.more?'Auf dieser Seite sind keine Datenvorschläge.':'Keine offenen Vorschläge gefunden.';
    }catch{page=Math.max(1,page-1);status.textContent='Die Vorschläge konnten gerade nicht geladen werden. Die Liste ist auf GitHub verfügbar.';button.textContent='Erneut versuchen';}
    finally{button.disabled=false;}
  }
  button.addEventListener('click',load);
  if(options.autoload)void load();
}
