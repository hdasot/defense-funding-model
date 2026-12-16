"""Describe an ingested snapshot. Candidate counts are never outcomes."""
import calendar
import json
import re
import statistics
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

import pyarrow.parquet as pq
from .ingest import CFG


def norm(s):
    return re.sub(r'[^a-z0-9]', '', (s or '').lower())


def ident(r):
    for k, pattern in [('UEI', '[A-Z0-9]{12}'), ('Duns', '[0-9]{9}')]:
        v = r[k] or ''
        if re.fullmatch(pattern, v) and len(set(v)) > 1:
            yield k, v


def limit(d, months):
    y, m = divmod(d.year * 12 + d.month - 1 + months, 12)
    return date(y, m+1, min(d.day, calendar.monthrange(y, m+1)[1]))


def candidates(rows, pairs=None):
    index = defaultdict(list)
    for i, r in enumerate(rows):
        if r['Phase'] == 'Phase II' and r['start'] and norm(r['Topic Code']):
            for key in ident(r):
                index[key, norm(r['Topic Code'])].append(i)
    edges = {}
    reverse = Counter()
    for i, r in enumerate(rows):
        d = r['start']
        if not d or r['Phase'] != 'Phase I':
            continue
        pool = {j for key in ident(r) for j in index[key, norm(r['Topic Code'])]}
        edges[i] = sorted(j for j in pool if d < rows[j]['start'] <= limit(d, 36)
                          and not any(r[k] and rows[j][k] and r[k] != rows[j][k]
                                      for k in ('UEI', 'Duns')))
        reverse.update(edges[i])
    counts, lags, examples = Counter(), [], defaultdict(list)
    for i, js in edges.items():
        a = rows[i]
        if a['start'] > date.fromisoformat(CFG['audit_end']):
            continue
        counts['eligible'] += 1
        if not js:
            continue
        counts['any'] += 1
        b = rows[js[0]]
        kind = 'competing'
        if len(js) == reverse[js[0]] == 1:
            counts['unique'] += 1
            kind = 'weak'
            if a['Branch'] and a['Branch'] == b['Branch'] and norm(a['Award Title']) and norm(a['Award Title']) == norm(b['Award Title']):
                kind = 'strict'
                if pairs is not None:
                    pairs.add((i, js[0]))
                lags.append((b['start']-a['start']).days)
                for h in CFG['horizons']:
                    counts[h] += int(b['start'] <= limit(a['start'], h))
                for k in ['PI Name', 'Solicitation Number', 'Contract', 'Agency Tracking Number']:
                    counts[k] += int(bool(norm(a[k])) and norm(a[k]) == norm(b[k]))
        counts[kind] += 1
        group = kind + str(a['start'].year // 10)
        if len(examples[group]) < 3:
            examples[group].append([(rows[j]['Contract'], rows[j]['Topic Code'], str(rows[j]['start']), rows[j]['Branch']) for j in [i]+js[:4]])
    print(counts, statistics.median(lags) if lags else None)
    print({k:v[0] for k,v in examples.items() if k.endswith(('201','202'))})


def profile(rows):
    print(len(rows), min(r['start'] for r in rows if r['start']), max(r['start'] for r in rows if r['start']))
    for k in ['Phase','Branch']:
        print(Counter(r[k] for r in rows))
    print('invalid start/end, reversed', *[sum(bool(r[k]) and not r[t] for r in rows)
          for k,t in [('Proposal Award Date','start'),('Contract End Date','end')]],
          sum(r['end'] < r['start'] for r in rows if r['start'] and r['end']))
    for k in ['UEI','Duns','Contract','Agency Tracking Number']:
        c = Counter(r[k] for r in rows if r[k])
        print(k,len(c),c.total()-len(c))
    links = defaultdict(set)
    for r in rows:
        ids = list(ident(r))
        for key in ids:
            links[key].update(set(ids)-{key})
    for k in ['UEI','Duns']:
        print(k, sum(i[0]==k for i in links),sum(i[0]==k and len(v)>1 for i,v in links.items()))
    for phase in ['Phase I','Phase II']:
        amounts = [float(r['Award Amount'].replace(',','').replace('$','')) for r in rows if r['Phase']==phase and r['Award Amount']]
        print(phase,min(amounts),statistics.quantiles(amounts),max(amounts))
    years = defaultdict(list)
    for r in rows:
        years[r['Award Year']].append(r)
    for y, group in [('All', rows), *sorted(years.items())]:
        missing = {k:round(100*sum(not r[k] for r in group)/len(group),2) for k in group[0]}
        print(y,len(group),json.dumps(missing))
    candidates(rows)


if __name__ == '__main__':
    profile(pq.read_table(Path(sys.argv[1])).to_pylist())
