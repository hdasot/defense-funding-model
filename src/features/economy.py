"""Retrospective macro calendar. No label inputs."""
import csv
from datetime import date, timedelta
from math import isfinite
from statistics import mean, stdev, median
from collections import defaultdict
from bisect import bisect_right
from ..company import eom, HISTORY
from .math_features import weight
from .history import through

DAY = timedelta(days=1)
CPI = 'CPIAUCNS'
BASE = date(2004, 1, 31)
SPEC = {CPI: (date(1913,1,1), date(2026,11,1), 1367),
        'DFF': (date(1954,7,1), date(2026,12,15), 26466)}
RELEASE = {date(2017,12,31):date(2018,1,12), date(2018,11,30):date(2018,12,12)}


def ingest(path, series, previous=None):
    start, end, count = SPEC[series]
    values = {}
    expected = start
    with path.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.reader(f, strict=True)
        if next(reader, []) != ['observation_date', series]:
            raise ValueError('schema')
        for iso, raw in reader:
            day = date.fromisoformat(iso)
            if day != expected:
                raise ValueError('duplicate, missing or unordered date')
            v = float(raw) if raw else None
            if v is None:
                if series != CPI or day != date(2025,10,1):
                    raise ValueError('unexpected missing value')
            elif not isfinite(v) or (series == CPI and v <= 0):
                raise ValueError('invalid value')
            values[day] = v
            expected = (eom(day) if series == CPI else day) + DAY
    if len(values)<count or end not in values:
        raise ValueError('short export')
    if previous and not previous.keys() <= values.keys():
        raise ValueError('truncated refresh')
    return values


def available(series, d, slow=False):
    if series == CPI:
        return eom(d,2) if slow else RELEASE.get(eom(d),eom(d,1))
    # Buffer beyond normal next-business-day publication, no holiday inference.
    return d + (14 if slow else 7)*DAY


def full(seq, fn):
    return None if None in seq else fn(seq)


def change(x,y):
    return None if None in (x,y) else x-y


class Calendar:
    def __init__(self, prices, rates, slow=False):
        self.slow = slow
        self.p = {eom(d):v for d,v in prices.items()}
        self.r = rates
        self.axes = []
        for name, data in [(CPI,self.p),('DFF',rates)]:
            days = sorted(data)
            self.axes.append(([available(name,d,slow) for d in days],days))
        self.month = {}
        groups = defaultdict(list)
        for d,v in rates.items():
            groups[eom(d)].append(v)
        for d,vs in groups.items():
            if len(vs)==d.day:
                self.month[d]=full(vs,mean)

    def cutoff(self,t):
        return tuple(days[j-1] if (j:=bisect_right(axis,t)) else None
                     for axis,days in self.axes)

    def features(self,t):
        c,d = self.cutoff(t)
        if not c or not d:
            raise ValueError('outside coverage')
        m = eom(d,0 if d==eom(d) else -1)
        p = [self.p.get(eom(c,-i)) for i in range(61)]
        def growth(i,j):
            return full([p[i],p[j]],lambda a:100*(a[0]/a[1]-1))
        y = [growth(i,i+12) for i in range(24)]
        a = dict(inflation_yoy=y[0],inflation_mom=growth(0,1))
        for n in (3,6,12):
            a[f'inflation_delta_{n}']=change(y[0],y[n])
        for n in (6,12,24):
            a[f'inflation_sd_{n}']=full(y[:n],stdev)
        for n in (24,36,60):
            a[f'growth_{n}']=growth(0,n)
        a['inflation_accel_3']=change(a['inflation_delta_3'],change(y[3],y[6]))
        r = [self.month.get(eom(m,-i)) for i in range(13)]
        b = dict(rate_latest=self.r[d],rate_month=r[0])
        for n in (30,90):
            b[f'rate_days_{n}']=full([self.r.get(d-i*DAY) for i in range(n)],mean)
        for n in (3,6,12):
            b[f'rate_mean_{n}']=full(r[:n],mean)
        for n in (1,3,6,12):
            b[f'rate_delta_{n}']=change(r[0],r[n])
        diffs=[change(x,z) for x,z in zip(r,r[1:])]
        b.update(rate_spread=change(b['rate_mean_3'],b['rate_mean_12']),
                 rate_sd=full(r[:12],stdev), rate_change_sd=full(diffs,stdev),
                 rate_range=full(r[:12],lambda x:max(x)-min(x)),
                 rate_up=full(diffs,lambda x:sum(v>0 for v in x)/12),
                 rate_down=full(diffs,lambda x:sum(v<0 for v in x)/12))
        nominal=self.month.get(c) if c<=m else None
        real=change(nominal,y[0])
        return {**a,**b,'real_rate':real,
                'real_fisher':None if real is None else real/(1+y[0]/100)}, dict(
                cutoff=t,cpi_period=c,dff_day=d,complete_month=m,
                missing_index=p[0] is None,release_assumed=self.slow or c not in RELEASE,
                incomplete_month=d!=eom(d),unreleased_index=c<eom(t),
                short_history=eom(c,-60)<self.axes[0][1][0])


def adjusted(seq,t,cut,calendar,c,conflict=False):
    events=[e for e in through(seq,cut) if e.phase!='direct']
    def amount(e):
        period=eom(e.day)
        if c<max(BASE,period) or not calendar.p.get(period) or not calendar.p.get(BASE):
            return None
        return e.usd*calendar.p[BASE]/calendar.p[period]
    vals=[amount(e) for e in events]
    out=dict(real_usd=full(vals,sum),real_mean=full(vals,mean) if vals else None,
             real_median=full(vals,median) if vals else None,
             real_decay_12=full(vals,lambda x:sum(v*weight((t-e.day).days,12)
                                                 for v,e in zip(x,events))))
    for phase in ('i','ii'):
        out['real_'+phase]=full([v for e,v in zip(events,vals) if e.phase==phase],sum)
    for n in (12,24,60):
        boundary=eom(cut,-n)
        out[f'real_usd_{n}']=full([v for e,v in zip(events,vals) if e.day>boundary],sum) if boundary>=HISTORY-DAY else None
    out['real_delta']=change(None if out['real_usd_12'] is None else 2*out['real_usd_12'],out['real_usd_24'])
    return dict.fromkeys(out) if conflict or cut<HISTORY else out
