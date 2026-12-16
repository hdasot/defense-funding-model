"""Independent exact tracking-number diagnostic, including missing-topic eras."""
from collections import defaultdict, Counter
import re
import sys

import pyarrow.parquet as pq
from .audit import ident, norm, limit, CFG, date


def audit(rows, pairs=None):
    ids = {id(r): i for i, r in enumerate(rows)}
    groups = defaultdict(list)
    for r in rows:
        if r['Agency Tracking Number']:
            groups[r['Agency Tracking Number']].append(r)
    print('group sizes', Counter(map(len, groups.values())))
    counts = Counter()
    overlap = defaultdict(list)
    for group in groups.values():
        if len(group) != 2 or group[0]['Phase'] == group[1]['Phase']:
            continue
        a, b = sorted(group, key=lambda r: r['Phase'])
        counts['pairs'] += 1
        for k in ['Company', 'Topic Code', 'Award Title', 'Branch']:
            counts[k] += int(bool(norm(a[k])) and norm(a[k]) == norm(b[k]))
        shared = bool(set(ident(a)) & set(ident(b)))
        counts['shared'] += shared
        d = a['start']
        if not d or d > date.fromisoformat(CFG['audit_end']) or not b['start']:
            continue
        counts['dated'] += 1
        if not d < b['start'] <= limit(d, 36):
            counts['outside'] += 1
            continue
        if shared and a['Branch'] and a['Branch'] == b['Branch'] and norm(a['Topic Code']) and norm(a['Topic Code']) == norm(b['Topic Code']):
            counts['supported'] += 1
            if pairs is not None:
                pairs.add((ids[id(a)], ids[id(b)]))
            words = [set(re.findall('[a-z0-9]+', (r['Abstract'] or '').lower())) for r in (a,b)]
            if any(words):
                overlap[norm(a['Award Title']) == norm(b['Award Title'])].append(len(set.intersection(*words))/len(set.union(*words)))
            for h in CFG['horizons']:
                counts[h] += b['start'] <= limit(d,h)
    print(counts)
    for same, values in overlap.items():
        print('same title', same, len(values), sorted(values)[len(values)//2])


if __name__ == '__main__':
    audit(pq.read_table(sys.argv[1]).to_pylist())
