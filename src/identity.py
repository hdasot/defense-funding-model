"""Snapshot-only entity hypotheses. Never compute a transitive name closure."""
import re
from collections import defaultdict
from .audit import ident, norm


def name(value):
    words = re.findall('[a-z0-9]+', (value or '').lower().replace('&', ' and '))
    while words and words[-1] in 'inc incorporated llc ltd limited corporation corp co company'.split():
        words.pop()
    return ''.join(words)


def resolve(rows):
    ids, links = [], defaultdict(set)
    for r in rows:
        valid = dict(ident({'UEI': (r['UEI'] or '').upper(), 'Duns': r['Duns']}))
        for key, value in list(valid.items()):
            if value in {'123456789', '987654321', '123456789012', 'ABCDEFGHIJKL'}:
                del valid[key]
        u, d = valid.get('UEI'), valid.get('Duns')
        ids.append((u, d))
        if u and d:
            links[u].add(d)
            links[d].add(u)
    for i, (r, (u, d)) in enumerate(zip(rows, ids)):
        conflict = any(len(links[x]) > 1 for x in (u, d) if x)
        bridge = next(iter(links[d])) if d and len(links[d]) == 1 else None
        if bridge and len(links[bridge]) != 1:
            conflict = True
        method = 'quarantine' if conflict else 'UEI' if u else 'reciprocal bridge' if bridge else 'DUNS' if d else 'none'
        entity = None if conflict else u or bridge or d
        yield dict(id=i, company=r['Company'], normalized=name(r['Company']),
                   raw_u=r['UEI'], raw_d=r['Duns'], u=u, d=d, entity=entity,
                   address=r.get('Address1'), city=r.get('City'), state=r.get('State'),
                   location=norm(r.get('Address1')), start=r['start'], fy=r['Award Year'],
                   method=method, evidence=str(sorted(links[u] | links[d])),
                   status='conflict' if conflict else 'supported' if entity else 'unresolved',
                   review=not entity or bool((r['UEI'] and not u) or (r['Duns'] and not d)))
