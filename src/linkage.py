"""Indexed discovery and retrospective evidence. No outcome assignments."""
from collections import Counter, defaultdict
from math import log, sqrt
from difflib import SequenceMatcher
import re
from .audit import norm, limit

FIELDS = dict(track='Agency Tracking Number', topic='Topic Code', solicitation='Solicitation Number',
              branch='Branch', title='Award Title', pi='PI Name', contract='Contract')
SPECIAL = re.compile(r'\b(tacfi|stratfi|sequential|extension|supplemental|modification|phase ii[- ]?b|direct to phase ii)\b', re.I)


def compare(a, b):
    return a == b if a and b else None


def tokens(s):
    return set(re.findall('[a-z0-9]+', (s or '').lower()))


def jac(a, b):
    return len(a & b) / len(a | b) if a and b else None


def blocks(x):
    for field in ('track', 'contract', 'title'):
        if x[field]:
            yield field, x[field]
    for key in ('entity', 'normalized', 'u', 'd', 'pi', 'location'):
        for feature in ('topic', 'pi', 'solicitation'):
            if key != feature and x[key] and x[feature]:
                yield key+'_'+feature, (x[key], x[feature])


def discover(rows, cross, cap):
    index = defaultdict(list)
    result = defaultdict(set)
    for i, (r, x) in enumerate(zip(rows, cross)):
        x.update({k: norm(r[v]) for k, v in FIELDS.items()})
        if r['Phase'] == 'Phase I':
            for block in blocks(x):
                index[block].append(i)
    skipped = Counter()
    for j, (r, x) in enumerate(zip(rows, cross)):
        if r['Phase'] != 'Phase II':
            continue
        for block in blocks(x):
            method = block[0]
            group = index.get(block, ())
            if len(group) > cap and method != 'track':
                skipped[method] += 1
                continue
            for i in group:
                a = cross[i]
                if method not in ('track','contract','title'):
                    if abs(int(a['fy'])-int(x['fy'])) > 6:
                        continue
                result[i,j].add(method)
        for ref in re.findall(r'\b[A-Za-z0-9]{5,8}-\d{2}-[A-Za-z]-\d{4}\b', r['Abstract'] or ''):
            for i in index.get(('contract',norm(ref)), ()):
                result[i,j].add('abstract_reference')
    return result, skipped


def evidence(rows, cross, pairs, version):
    df = Counter(t for r in rows for t in tokens(r['Award Title']))
    idf = {t: (1+log((1+len(rows))/(1+n)))**2 for t,n in df.items()}
    def cosine(a,b):
        total = lambda s: sum(idf[t] for t in sorted(s))
        return total(a & b)/sqrt(total(a)*total(b)) if a and b else None
    for (i,j), methods in sorted(pairs.items()):
        a,b = cross[i],cross[j]
        d,e = a['start'],b['start']
        flags = {k:compare(a[k],b[k]) for k in (*FIELDS,'u','d','entity','normalized','location')}
        left,right = [tokens(rows[k]['Award Title']) for k in (i,j)]
        tri = lambda s: set(zip(s,s[1:],s[2:]))
        special = SPECIAL.search(rows[j]['Award Title'] or '')
        bad = any(rows[k]['end'] and rows[k]['start'] and rows[k]['end'] < rows[k]['start'] for k in (i,j))
        conflict = 'conflict' in (a['status'],b['status']) or any(flags[k] is False for k in ('u','d','entity'))
        yield dict(i=i,j=j,entity_i=a['entity'],entity_ii=b['entity'],**flags,
                   days=(e-d).days if d and e else None,
                   horizon=next((h for h in (12,18,24,30,36) if e<=limit(d,h)), 37)
                   if d and e and d<e else None,
                   special=special.group().lower() if special else None,
                   invalid=bad, conflict=conflict, methods=','.join(sorted(methods)),
                   missing=','.join(k for k,v in flags.items() if v is None),
                   disagreements=','.join(k for k,v in flags.items() if v is False),
                   tfidf=cosine(left,right), title_tokens=jac(left,right),
                   trigrams=jac(tri(a['title']),tri(b['title'])),
                   fuzzy=SequenceMatcher(None,a['title'],b['title']).ratio() if left and right else None,
                   abstract=jac(*(tokens(rows[k]['Abstract']) for k in (i,j))), version=version)


def gates(p):
    return dict(identity=bool(p['entity']), branch=bool(p['branch']), topic=bool(p['topic']),
                anchor=bool(p['track'] or 'abstract_reference' in p['methods']),
                continuity=bool(p['title'] or p['pi']))


def classify(p):
    if p['days'] is not None and p['days'] <= 0:
        return 'contradicted', 'Nonpositive performance gap'
    if p['conflict']:
        return 'conflict', 'Inconsistent identifiers, investigate succession'
    if p['invalid'] or p['days'] is None:
        return 'insufficient', 'Missing or inconsistent performance dates'
    if p['special'] or p['contract']:
        return 'review', 'Check extension, reuse or special funding'
    if p['out'] > 1 or p['in'] > 1:
        return 'ambiguous', 'Competing chronological candidates'
    failed = [k for k,v in gates(p).items() if not v]
    if not failed:
        return 'strong', 'Consistent entity, branch, topic, anchor and continuity'
    if p['track'] or p['title'] or p['entity'] or 'abstract_reference' in p['methods']:
        return 'review', 'Check '+','.join(failed)
    return 'insufficient', 'Weak blocking evidence only'


def decide(pairs):
    out, incoming = Counter(), Counter()
    for p in pairs:
        if (p['days'] or 0)>0 and not p['conflict']:
            out[p['i']] += 1
            incoming[p['j']] += 1
    for p in pairs:
        p.update(out=out[p['i']], **{'in':incoming[p['j']]})
        p['status'],p['reason'] = classify(p)
    return pairs
