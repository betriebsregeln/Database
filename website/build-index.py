"""Build the searchable public-metadata snapshot from a clean Database checkout/archive."""
import datetime as dt
import gzip
import json,re,sys
from pathlib import Path
from urllib.parse import urlsplit, parse_qsl
import yaml
import public_v2
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skripte'))
from schema_v2 import trifft_geltungsauswahl_zu
from scope_model import GID, project_scope, public_rule_evidence, public_tarifkontakte
root=Path(sys.argv[1])
commit=sys.argv[2]
assert re.fullmatch(r'[0-9a-f]{40}',commit)
from subprocess import run
run([sys.executable,'build-history-fields.py',str(root)],check=True)
# A fixed public projection, not a bulk export of every current schema field.
groups=json.loads(Path('public-search-fields.json').read_text(encoding='utf-8'))
patterns={k:[(p,re.compile('^'+re.escape(p).replace(r'\*','[^.]+')+'$')) for p in v] for k,v in groups.items()}
def text_value(v):
    if isinstance(v,bool):return v
    if isinstance(v,(int,float)):return v
    if isinstance(v,(dt.date,dt.datetime)):return v.isoformat()
    if not isinstance(v,str) or not v.strip():return None
    v=v.strip()
    if re.search(r'(?i)https?://\S+(?:token=|signature=|/account/|[?&](?:access_token|key|auth|secret)=)',v):
        return None
    if v.startswith(('http://','https://')):
        try:
            u=urlsplit(v)
            if not u.hostname or u.username or u.password or any(re.search(r'token|secret|signature|auth|password',k,re.I) for k,_ in parse_qsl(u.query)):return None
        except ValueError:return None
    return v[:1200]
def flatten(data,kind):
    out={}
    def rec(obj,path=''):
        if isinstance(obj,dict):
            for k,v in obj.items():
                if isinstance(k,str):rec(v,f'{path}.{k}' if path else k)
        elif isinstance(obj,list):
            for v in obj:rec(v,path)
        else:
            p=next((key for key,rx in patterns[kind] if rx.fullmatch(path)),None)
            if not p:return
            v=text_value(obj)
            if v is not None and v not in out.setdefault(p,[]):out[p].append(v)
    rec(data)
    return {k:v[0] if len(v)==1 else v for k,v in out.items()}
def load(p):
    with p.open(encoding='utf-8') as f:
        if f.readline().strip()!='---':raise ValueError(p)
        head=[]
        for line in f:
            if line.rstrip()=='---':break
            head.append(line)
        return yaml.load(''.join(head),Loader=getattr(yaml,'CSafeLoader',yaml.SafeLoader))
out=[]; names={}; fds={}; linked={}; type_places={}
indexed_groups={}
for p in sorted((root/'Gruppen').glob('g*.md')):
    if not GID.fullmatch(p.stem):continue
    group=load(p)
    if group.get('gruppen_id')!=p.stem:raise ValueError(f'Gruppen-ID passt nicht zum Dateinamen: {p}')
    if isinstance(group.get('name'),str):group['name']=text_value(group['name'])
    indexed_groups[p.stem]=group
for p in sorted((root/'Stellen').rglob('bs*.md')):
    if not re.fullmatch(r'bs[1-9][0-9]*',p.stem):continue
    m=load(p); i=m['stellen_id']
    assert i==p.stem and i not in names,p
    o=flatten(m,'Stelle');o.update(ergebnisart='Stelle',pfad=p.relative_to(root).as_posix(),anzeige=o.get('name',i))
    if (m.get('fragdenstaat') or {}).get('classification') or m.get('hat_regeltypen'):
        type_places[i]=m
    projected, links = public_v2.place(m,text_value)
    o.update(projected); linked[i]=links
    if o.get('wikidata_id')=='Q26678':o['suchnamen']=['BMW AG','Bayerische Motoren Werke AG','Bayerische Motoren Werke Aktiengesellschaft']
    if contacts:=public_tarifkontakte(m,text_value):
        o['tarifkontakte']=contacts
    names[i]=o; key=o.get('fragdenstaat_id')
    if key is not None:fds[str(key)]=o
    out.append(o)
public_v2.resolve_types(type_places, linked, text_value, trifft_geltungsauswahl_zu)
del type_places
from collections import Counter
ct=Counter()
rule_numbers={}
for folder in ('Vereinbarungen','Weisungen','Gruppenregeln'):
    for p in sorted((root/folder).glob('*/dokument.md')):
        match=re.fullmatch(r'(gr)([1-9][0-9]*)' if folder=='Gruppenregeln' else r'(br|r)([1-9][0-9]*)',p.parent.name)
        if not match:raise ValueError(f'Ungültiger Regelordner: {p.parent}')
        number=match[2] if folder!='Gruppenregeln' else p.parent.name
        previous=rule_numbers.get(number)
        if previous is not None:raise ValueError(f'Regelnummer {number} ist doppelt: {previous} und {p.parent}')
        rule_numbers[number]=p.parent
        m=load(p);i=m['dokument_id']
        if i!=p.parent.name:raise ValueError(f'Regel-ID passt nicht zum Ordner: {p}')
        o=flatten(m,'Betriebsregel')
        o.update(ergebnisart='Weisung' if folder=='Weisungen' else 'Vereinbarung',pfad=p.relative_to(root).as_posix(),anzeige=o.get('titel',i))
        o.update(public_v2.rule(m,p.parent,root,commit,text_value,o))
        provision=m.get('bereitgestellt_von'); provide=names.get(str(provision)) or fds.get(str(provision))
        if provide:o['quellstelle']=provide['anzeige']
        elif isinstance(m.get('gruppen_id'),str) and (name:=indexed_groups.get(m['gruppen_id'],{}).get('name')):
            o['quellstelle']=name
        if o.get('heutige_geltung') in ('ungeprüft','ungeprueft'):o.pop('heutige_geltung',None)
        o.update(public_rule_evidence(m,text_value))
        for key in ('gilt_fuer.stellen_id','gilt_fuer.fragdenstaat_id'):
            o.pop(key,None)
        try:
            if 'titel.fundstelle' in m or 'titel.belege' in m:
                scopes, fields=public_v2.v2_scope(m,names,linked,text_value),{}
            else:
                scopes, fields=project_scope(m,indexed_groups,names,fds)
        except ValueError as exc:
            # Search may still find the rule itself; do not infer scope from invalid metadata.
            print(f'{p}: {exc}',file=sys.stderr)
            scopes, fields=set(),{}
        o.update(fields)
        if scopes:
            o['gilt_fuer.stellen_id']=sorted(scopes)
            terms=sorted({names[key]['anzeige'] for key in scopes}); areas=sorted({str(names[key]['zustaendigkeit']) for key in scopes if names[key].get('zustaendigkeit')})
            o['geltende_stellen']=terms
            if areas:o['zustaendigkeit']=areas
            for key in scopes:ct[key]+=1
        out.append(o)
for k,o in names.items():o['zugeordnete_regeln']=ct[k]
assert len(out)>len(names)>40000
assert len({r.get('stellen_id') or r.get('dokument_id') for r in out})==len(out)
meta={'commit':commit,'build':dt.date.today().isoformat(),'anzahl':len(out),'stellen':len(names),'regeln':len(out)-len(names)}
dest=Path('dist'); dest.mkdir(exist_ok=True)
(dest/'datenfelder-stand.md').write_bytes((root/'DATENFELDER.md').read_bytes())
def save(file, rows):
    file.write_bytes(gzip.compress(json.dumps({**meta,'eintraege':rows},ensure_ascii=False,separators=(',',':'),allow_nan=False).encode(),mtime=0))
save(dest/'daten.json.gz',out)
save(dest/'regeln-daten.json.gz',out[len(names):])
# Detail pages fetch a small shard rather than the entire search index.
from collections import defaultdict
def shard_for(ident): return (int(ident[2:])-1)//400+1
shards=defaultdict(list)
for key,entry in names.items():shards[shard_for(key)].append(entry)
support=defaultdict(set)
for key,entry in names.items():
    for ref in entry.get('tarifkontakte',[]):
        union=ref.get('stellen_id')
        if isinstance(union,str) and union in names and shard_for(union)!=shard_for(key):
            support[shard_for(key)].add(union)
for gid,keys in support.items():
    shards[gid].extend(names[k] for k in sorted(keys))
for entry in out[len(names):]:
    refs=entry.get('gilt_fuer.stellen_id',[])
    if not isinstance(refs,list):refs=[refs]
    for gid in {shard_for(k) for k in refs if k in names}:
        shards[gid].append(entry)
directory=dest/'stellen-daten'; directory.mkdir(exist_ok=True)
for gid,rows in shards.items():save(directory/f'{gid:03}.json.gz',rows)
for file in directory.glob('*.json.gz'):
    if re.fullmatch(r'\d+\.json\.gz',file.name) and int(file.name.split('.')[0]) not in shards:file.unlink()
print(json.dumps(meta))
