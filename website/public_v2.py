"""Public projection of V2 front matter; deliberately not a generic schema export."""
from pathlib import Path
import re
from urllib.parse import quote

REPO = 'https://github.com/betriebsregeln/Database/blob/'
STATUSES = {'vollstaendig', 'teilweise', 'unbekannt'}

def rows(value):
    return [x for x in value if isinstance(x, dict)] if isinstance(value, list) else []

def public_url(value, safe):
    value = safe(value)
    return value if isinstance(value, str) and value.startswith(('https://', 'http://')) else None

def proof(row, safe, prefix=''):
    if prefix+'belege' in row:
        return next((b for b in rows(row[prefix+'belege']) if public_url(b.get('fundstelle'), safe)), {})
    return row if not prefix else {'fundstelle': row.get(prefix+'fundstelle')}

def source(row, safe, prefix=''):
    return public_url(proof(row, safe, prefix).get('fundstelle'), safe)

def resolve_types(places, linked, safe, matches):
    candidates = {}
    selections = []
    field = 'fragdenstaat.classification.id'
    for key, meta in places.items():
        typ = (meta.get('fragdenstaat') or {}).get('classification') or {}
        if typ.get('id'):
            candidates.setdefault(typ['id'], []).append((key, meta))
        for item in rows(meta.get('hat_regeltypen')):
            if not source(item, safe):
                continue
            for ref in rows(item.get('gilt_auch_fuer')):
                criteria = ref.get('auswahl') or {}
                if field in criteria and source(ref, safe) and not ref.get('stellen_id'):
                    selections.append((key, item['regeltyp'], criteria))
    for owner, typ, criteria in selections:
        targets = linked[owner].setdefault(typ, set())
        for key, meta in candidates.get(criteria[field], ()):
            if key != owner and matches(criteria, meta, lambda u: bool(public_url(u, safe))):
                targets.add(key)

def place(meta, safe):
    fd, wd = (meta.get(k) for k in ('fragdenstaat', 'wikidata'))
    result = {}
    if isinstance(fd, dict):
        jurisdiction = fd.get('jurisdiction')
        if isinstance(jurisdiction, dict):
            jurisdiction = jurisdiction.get('name')
        for k, v in [('fragdenstaat_id', fd.get('id')), ('zustaendigkeit', jurisdiction)]:
            if (v := safe(v)) is not None:
                result[k] = v
    if isinstance(wd, dict):
        if isinstance(qid := wd.get('id'), str) and re.fullmatch(r'Q[1-9]\d*', qid):
            result['wikidata_id'] = qid
        if isinstance(wd.get('P31'), list):
            classes = [x for x in wd['P31'] if isinstance(x, str) and re.fullmatch(r'Q[1-9]\d*', x)]
            if classes:
                result['ist_eine'] = classes
    if url := source(meta, safe, 'name.'):
        result['name_beleg'] = url
    types, lists, linked, proofs = [], [], {}, {}
    # Only use the former key for historical snapshots without the current key.
    positive = meta.get('hat_regeltypen', meta.get('regeltypen'))
    for item in rows(positive):
        typ = safe(item.get('regeltyp'))
        url_proof = source(item, safe)
        if not isinstance(typ, str) or not re.fullmatch(r'[a-z][a-z0-9_]{0,80}', typ) or not url_proof:
            continue
        types.append(typ)
        proofs.setdefault(typ, url_proof)
        if isinstance(n := item.get('namensliste'), dict):
            summary = {'regeltyp': typ}
            status = n.get('status')
            if isinstance(status, str) and status in STATUSES:
                summary['status'] = status
            if url := source(n, safe):
                summary['fundstelle'] = url
            if len(summary) > 1:
                lists.append(summary)
        for ref in rows(item.get('gilt_auch_fuer')):
            key = ref.get('stellen_id')
            if isinstance(key, str) and re.fullmatch(r'bs[1-9]\d*', key) and source(ref, safe):
                linked.setdefault(typ, set()).add(key)
    if types:
        result['hat_regeltypen.regeltyp'] = list(dict.fromkeys(types))
    if proofs:
        result['regeltyp_belege'] = proofs
    if lists:
        result['namenslisten_v2'] = lists
    excluded = {}
    for item in rows(meta.get('hat_regeltypen_nicht')):
        typ = safe(item.get('regeltyp'))
        url_proof = source(item, safe)
        item = proof(item, safe)
        date = safe(item.get('abrufdatum'))
        if (isinstance(typ, str) and re.fullmatch(r'[a-z][a-z0-9_]{0,80}', typ) and url_proof
                and isinstance(date, str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}', date)
                and isinstance(item.get('bemerkung'), str) and item['bemerkung'].strip()):
            excluded.setdefault(typ, url_proof)
    if excluded:
        result['hat_regeltypen_nicht.regeltyp'] = list(excluded)
        result['regeltyp_negativbelege'] = excluded
    return result, linked

def pdf_link(name, folder, root, commit):
    # A bare filename only, within the rule's own documents folder.
    if not isinstance(name, str) or not re.fullmatch(r'[^/\\\x00-\x1f]+\.pdf', name, re.I):
        return None
    target = folder / 'dokumente' / name
    if target.is_file() and not target.is_symlink():
        return REPO + commit + '/' + quote(target.relative_to(root).as_posix())
    return None

def rule(meta, folder, root, commit, safe, current):
    if 'titel.fundstelle' not in meta and 'titel.belege' not in meta:
        return {}
    result = {}
    for field, projected in [('titel', 'titel_beleg'),('regeltyp','regeltyp_quellenlink'),
                              ('heutige_geltung','geltungsbeleg'),('volltext','original')]:
        if (field == 'volltext' or meta.get(field)) and (u := source(meta, safe, field+'.')):
            result[projected] = u
    if u := pdf_link(meta.get('volltext.link_zum_dokument_im_repo'), folder, root, commit):
        result['original_repo'] = u
    status = meta.get('volltext.transkriptionsstatus')
    result['haupttext_status'] = ('transkribiert' if status == 'vollstaendig' else
                                'teilweise_transkribiert' if status == 'teilweise' else
                                'nur_original' if result.get('original') or result.get('original_repo') else 'nur_titel')
    # A value alone is not public proof of current validity.
    if not result.get('geltungsbeleg'):
        current.pop('heutige_geltung', None)
    if isinstance(meta.get('verwandte_themen'), list):
        result['themen'] = list(dict.fromkeys(v for x in meta['verwandte_themen'] if isinstance(v := safe(x), str)))
    annexes = []
    for row in rows(meta.get('anlagen')):
        label = safe(row.get('bezeichnung'))
        if not isinstance(label, str):
            continue
        out = {'bezeichnung': label}
        # A fundstelle may only establish that an annex was listed, not that it was supplied.
        if u := source(row, safe):
            out['fundstelle'] = u
        if u := pdf_link(row.get('link_zum_dokument_im_repo'), folder, root, commit):
            out['kopie'] = u
        annexes.append(out)
    if annexes:
        result['anlagen_v2'] = annexes
    return result

def v2_scope(meta, names, linked, safe):
    def proven(value):
        return {x['stellen_id'] for x in rows(value) if isinstance(x.get('stellen_id'), str)
                and x['stellen_id'] in names and source(x, safe)}
    direct = proven(meta.get('gilt_fuer'))
    typ = meta.get('regeltyp')
    inherited = {other for key in direct for other in linked.get(key, {}).get(typ, ())
                 if other in names and typ not in names[other].get('hat_regeltypen_nicht.regeltyp', ())}
    relevant = direct | inherited
    return relevant - proven(meta.get('gilt_nicht_fuer'))
