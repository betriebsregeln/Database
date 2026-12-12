"""Generate the public history allowlist from the repository's two data schemas."""
import json,re,sys
from pathlib import Path
from scope_model import schema_fields
root=Path(sys.argv[1])
v2=json.loads((root/'PRUEFSCHEMA-V2.json').read_text(encoding='utf-8'))
legacy_path=root/'PRUEFSCHEMA.md'
legacy=legacy_path.read_text(encoding='utf-8') if legacy_path.is_file() else ''
def fields(node,path):
    if isinstance(node,str):
        if node!='email':yield path
    elif node.get('typ')=='liste':
        yield from fields(node['eintrag'],path)
    elif node.get('typ')=='objekt':
        for name,value in node['felder'].items():
            yield from fields(value,f'{path}.{name}' if path else name)
    else:
        for value in node.get('varianten',[]):
            yield from fields(value,path)
def allowed(path):
    return not re.search(r'(?:^|\.)(?:anfragen?|anfrage_reaktionen|feldbelege|website_dokument_id|email|address|adresse|postanschrift|telefon|signature|token|secret|passwort|redaktionelle_hinweise)(?:\.|$)',path,re.I)
# Continue to show data fields from old public commits without the removed Markdown.
previous_file=Path('source/historie-felder.json')
previous=json.loads(previous_file.read_text(encoding='utf-8')) if previous_file.is_file() else {}
result={k:sorted({p for p in [*previous.get(k,[]),*(schema_fields(legacy,title) if legacy else []),
            *fields(dict(typ='objekt',felder=v2[k]['felder']),'')] if allowed(p)})
        for k,title in [('regel','Betriebsregel'),('stelle','Stelle')]}
Path('dist/historie-felder.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
