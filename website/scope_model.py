"""Public search-index projection of the group scope model."""
import re
from collections import defaultdict

GID = re.compile(r'g[1-9][0-9]*')
BSID = re.compile(r'bs[1-9][0-9]*')
def matching(value, pattern):
    return isinstance(value, str) and pattern.fullmatch(value) is not None

def places_for(group_id, groups, names, seen=frozenset()):
    if group_id in seen or group_id not in groups:
        return set()
    group = groups[group_id]
    direct = group.get('stellen_ids')
    if direct is not None:
        return {key for key in direct if matching(key, BSID) and key in names} if isinstance(direct, list) else set()
    # Read old group records as well; this never creates a new rule link by itself.
    legacy = group.get('uebergeordnet_stellen_id')
    if matching(legacy, BSID):
        return {legacy} if legacy in names else set()
    parent = group.get('teilgruppe_von')
    if not matching(parent, GID):
        return set()
    inherited = places_for(parent, groups, names, seen | {group_id})
    return inherited if len(inherited) == 1 else set()

def ancestors(group_id, groups):
    seen = {group_id}
    chain = set()
    while True:
        parent = groups[group_id].get('teilgruppe_von')
        if parent is None:
            return chain
        if not matching(parent, GID) or parent in seen or parent not in groups:
            raise ValueError(f'Ungültige Obergruppen-Kette bei {group_id}')
        seen.add(parent); chain.add(parent); group_id = parent

def project_scope(meta, groups, names, fds):
    """Return display scopes and index rows; reject malformed new scopes without inferred links."""
    included = meta.get('gilt_fuer')
    excluded = meta.get('gilt_nicht_fuer', [])
    scopes = set()
    if not isinstance(included, list) or not included:
        return scopes, {}
    if all(isinstance(point, dict) for point in included) and not excluded:
        for point in included:
            key = point.get('stellen_id')
            if key is None:
                key = fds.get(str(point.get('fragdenstaat_id')), {}).get('stellen_id')
            if matching(key, BSID) and key in names:
                scopes.add(key)
        return scopes, {}
    if (not isinstance(excluded, list)
        or any(not matching(i, GID) or i not in groups for i in included + excluded)
        or len(set(included)) != len(included) or len(set(excluded)) != len(excluded)
        or set(included) & set(excluded)):
        raise ValueError('Geltungsgruppen oder Ausnahmen ungültig')
    anc = {i: ancestors(i, groups) for i in included + excluded}
    if any(not (anc[i] & set(included)) for i in excluded) or any(anc[i] & set(excluded) for i in included):
        raise ValueError('Ausnahme ist nicht Teil einer eingeschlossenen Gruppe oder wird wieder eingeschlossen')
    scoped = {i: places_for(i, groups, names) for i in included + excluded}
    def label(i):
        title = groups[i].get('name')
        return title.strip() if isinstance(title, str) and title.strip() else i
    for i in included:
        scopes.update(scoped[i])
    by_place = defaultdict(list)
    for i in included:
        for key in sorted(scoped[i]):
            by_place[key].append(label(i))
    projected = {
        'geltende_gruppen': list(dict.fromkeys(label(i) for i in included)),
        'geltung_gruppen_je_stelle': dict(by_place),
    }
    if excluded:
        projected['ausgenommene_gruppen'] = list(dict.fromkeys(label(i) for i in excluded))
        projected['ausnahmen_je_stelle'] = {key: list(dict.fromkeys(
            label(i) for i in excluded if not scoped[i] or key in scoped[i])) for key in by_place}
    return scopes, projected

def schema_fields(text, kind):
    """Use only the first column of registered field rows, never prose or other sections."""
    title = f'### Feldpfade: {kind}'
    match = re.search(rf'^{re.escape(title)}[ \t]*\n(.*?)(?=^#{{1,3}} |\Z)', text, re.M | re.S)
    if not match:
        raise ValueError(f'Feldtabelle für {kind} fehlt')
    fields = []
    for first in re.findall(r'^\|\s*(`[^|]+)\|', match[1], re.M):
        fields.extend(re.findall(r'`([\w.*]+)`', first))
    if not fields or len(fields) != len(set(fields)):
        raise ValueError(f'Feldtabelle für {kind} ist leer oder nicht eindeutig')
    return fields

def evidence_for(meta, field, safe, legacy=None):
    rows = meta.get('feldbelege')
    fields = (field,) if isinstance(field, str) else tuple(field)
    if isinstance(rows, list):
        # Prefer the most specific caller-selected field, then first valid proof for it.
        for key in fields:
            for row in rows:
                if not isinstance(row, dict) or not isinstance(row.get('felder'), list) or key not in row['felder']:
                    continue
                url = safe(row.get('fundstelle'))
                if isinstance(url, str) and url.lower().startswith(('http://','https://')):
                    return url
    url = safe(legacy)
    return url if isinstance(url, str) and url.lower().startswith(('http://','https://')) else None

def public_rule_evidence(meta, safe):
    result = {}
    title = meta.get('titelquelle')
    if isinstance(title, dict):
        title = title.get('url')
    old_type = meta.get('regeltyp_beleg')
    old_type = old_type if isinstance(old_type, dict) else {}
    type_url = meta.get('original') if old_type.get('art') == 'dokument' else old_type.get('quelle')
    for key, field, fallback in (
        ('titel_beleg', 'titel', title),
        ('regeltyp_quellenlink', 'regeltyp', type_url),
        ('geltungsbeleg', 'geltung_bestaetigt_am', meta.get('geltung_bestaetigt_quelle')),
    ):
        if field in ('regeltyp','geltung_bestaetigt_am') and not meta.get(field):
            continue
        if url := evidence_for(meta, field, safe, fallback):
            result[key] = url
    if basis := safe(meta.get('rechtsgrundlage') or old_type.get('rechtsgrundlage')):
        result['rechtsgrundlage'] = basis
    return result

def public_tarifkontakte(meta, safe):
    """The public contact card requires source evidence for this exact list row."""
    result = []
    rows = meta.get('tarif_gewerkschaften')
    if not isinstance(rows, list):
        return result
    for i, row in enumerate(rows,1):
        if not isinstance(row,dict):
            continue
        if (url := evidence_for(meta, (f'tarif_gewerkschaften[{i}].bereich',
                                         f'tarif_gewerkschaften[{i}].stellen_id'), safe, row.get('quelle'))):
            contact = {k: v for k in ('stellen_id', 'bereich', 'stand') if (v := safe(row.get(k))) is not None}
            contact['quelle'] = url
            result.append(contact)
    return result
