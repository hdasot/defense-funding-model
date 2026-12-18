"""Event time and separately gated retrospective research proxies."""
import csv
import hashlib
import math
import statistics as st
from datetime import date
from pathlib import Path
from time import perf_counter

RAW = Path('data/external/4c.1')
CPI = Path('data/external/phase_3b/CPIAUCNS.csv')
FILES = [RAW / 'defense_appropriations_calendar.csv', RAW / 'defense_rdte_budget_history.csv']
DEPT = {'Army': 'army', 'Navy': 'navy', 'Air Force': 'air_force_department'}
SERIES = ['dod', *DEPT.values()]


def fiscal(t):
    return t.year + int(t.month >= 10)


def millions(row, branch, account='rdte'):
    return int(row[f'gb_{branch}_{account}_ba_million_usd']) * 1_000_000


def read():
    start = perf_counter()
    tables, stats = [], {}
    for path, width in zip(FILES, [13, 26]):
        with path.open(encoding='utf-8-sig') as f:
            rows = list(csv.DictReader(f, strict=True))
        assert len(rows) == 24 and len(rows[0]) == width
        assert [int(r['fiscal_year']) for r in rows] == list(range(2003, 2027))
        tables.append({int(r['fiscal_year']): r for r in rows})
        stats[path.name] = dict(sha=hashlib.sha256(path.read_bytes()).hexdigest(),
                               missing={k: sum(not r[k] for r in rows) for k in rows[0]})
    a, b = tables
    tick = perf_counter()
    stats['read'] = tick-start
    assert len({r['public_law'] for r in a.values()}) == 24
    for y, r in a.items():
        s = date(y-1, 10, 1)
        e = date.fromisoformat(r['defense_full_year_enacted'])
        assert str(s) == r['fy_start'] and str(date(y, 9, 30)) == r['fy_end']
        assert e <= date(y, 9, 30) and max(0, (e-s).days) == int(r['days_after_fy_start'])
        assert r['defense_source'] and r['public_law'].startswith('PL ')
        assert r['defense_funding_type'] == ('full_year_CR' if y == 2025 else 'regular_defense_appropriation')
        assert bool(r['govwide_interim_cr_days']) == (y < 2026)
        q = b[y]
        assert q['green_book_vintage'] == '2024-04'
        assert q['green_book_basis'] == {2024:'CR_estimate',2025:'budget_request',2026:'projection'}.get(y,'historical')
        for k in SERIES:
            assert q[f'gb_{k}_source'] and 0 < millions(q,k) < millions(q,k,'total')
        assert sum(millions(q,k) for k in SERIES[1:]) <= millions(q,'dod')
        assert bool(q['law_enacted']) == (y >= 2022)
        if y >= 2022:
            assert q['law_enacted'] == str(e) and r['public_law'] in q['law_source']
            x = [int(q[k]) for k in q if k.startswith('law_') and k.endswith('_usd')]
            assert sum(x[:5]) == x[6] and sum(x[:6]) == x[7]
    stats['extremes'] = {k: max(((millions(b[y],k)/millions(b[y-1],k)-1,y)
                               for y in range(2004,2024)),key=lambda z:abs(z[0])) for k in SERIES}
    stats['validation'] = perf_counter()-tick
    return a,b,stats


def timing(a,t):
    y = fiscal(t)
    s = date(y-1,10,1)
    e = date.fromisoformat(a[y]['defense_full_year_enacted'])
    known = e <= t
    pending = max(0, ((e if known else t)-s).days)
    hist = [int(a[j]['days_after_fy_start']) for j in range(y-3,y)]
    return dict(fy=y,start=str(s),elapsed=(t-s).days,enacted=int(known),pending=pending,
                since=(t-e).days if known else None, fraction=pending/(date(y,10,1)-s).days,
                typical=st.mean(hist),sd=st.stdev(hist),gap=pending-st.mean(hist),
                status=a[y]['defense_funding_type'] if known else 'unknown')


def deflator():
    by = {}
    with CPI.open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            y = fiscal(date.fromisoformat(r['observation_date']))
            if 2003 <= y <= 2023:
                by.setdefault(y,[]).append(float(r['CPIAUCNS']))
    return {y:st.mean(v) for y,v in by.items() if len(v)==12}


def proxy(b,t,lag=1,index=None,track='B'):
    if track != 'B' or lag not in (1,2):
        raise ValueError('retrospective research only')
    y = fiscal(t)-lag
    years = range(y-3,y+1)
    if any(b.get(j,{}).get('green_book_basis') != 'historical' for j in years):
        return {}
    result = {}
    for k in SERIES:
        x = [millions(b[j],k)/(index[j] if index else 1) for j in years]
        g = [v/u-1 for u,v in zip(x,x[1:])]
        shares = [millions(b[j],k)/millions(b[j],k,'total') for j in years]
        result[k] = dict(reference=y,growth=g[-1],log=math.log1p(g[-1]),acceleration=g[-1]-g[-2],
                         intensity=shares[-1],change=shares[-1]-shares[-2],cagr=(x[-1]/x[0])**(1/3)-1,
                         volatility=st.stdev(g),relative=g[-1]-result.get('dod',{}).get('growth',g[-1]),
                         share=millions(b[y],k)/millions(b[y],'dod'))
    return result


def exposure(p,activity):
    total = sum(w for k,w in activity)
    valid = [(DEPT[k],w) for k,w in activity if k in DEPT and DEPT[k] in p]
    mapped = sum(w for k,w in valid)
    return (sum(w*p[k]['relative'] for k,w in valid)/total if total and mapped==total else None,
            mapped/total if total else None)

