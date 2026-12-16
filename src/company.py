"""Retrospective company events only. No predictive inputs or project links."""
import calendar
import json
import re
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from pathlib import Path
from .audit import limit
from .identity import resolve

C=json.loads(Path('configs/company.json').read_text())
CAP=date.fromisoformat(C['coverage_cap'])
START=date.fromisoformat(C['origin_start'])
HISTORY=date.fromisoformat(C['history_start'])
POS,NEG,UNK,CENS,EX='OBSERVED_POSITIVE','OBSERVED_NEGATIVE','UNKNOWN','RIGHT_CENSORED','EXCLUDED'
REVISION=re.compile(r'\b(amendment|contract modification|supplemental funding|extension|tacfi|stratfi|direct to phase ii)\b',re.I)


def eom(d,months=0):
    x=limit(d,months)
    return x.replace(day=calendar.monthrange(x.year,x.month)[1])


def deadline(d,h):
    return eom(d,h) if d==eom(d) else limit(d,h)


def reliable(r):
    d=r['start']
    return bool(d and (not r['end'] or r['end']>=d) and abs(d.year-int(r['Award Year']))<=1)


def identity(x,mode):
    if not x['entity'] or x['status']=='conflict':
        return None
    if mode=='broad' or (x['u'] and (mode!='dual' or x['d'])):
        return x['entity']
    return None


def prepare(rows,mode='primary'):
    cross=list(resolve(rows))
    names=defaultdict(set)
    contracts=Counter()
    for x,r in zip(cross,rows):
        if x['entity'] and x['normalized']:
            names[x['normalized']].add(x['entity'])
        if r['Phase']=='Phase II' and r['Contract']:
            contracts[r['Contract'].strip().upper()]+=1
    events=defaultdict(list)
    doubts=defaultdict(list)
    origins=[]
    audit=[]
    for i,(x,r) in enumerate(zip(cross,rows)):
        firm=identity(x,mode)
        d=r['start']
        if r['Phase']=='Phase I':
            reason=('no_start' if not d else 'invalid_date' if not reliable(r) else
                    'before_history' if d<HISTORY else x['status'] if not x['entity'] else
                    'id_policy' if not firm else '')
            audit.append(dict(offset=i,reason=reason or 'retained',identity=x['status'],
                              method=x['method'],ambiguous_name=len(names[x['normalized']])>1))
            if not reason:
                origins.append((firm,d,i,r['Branch'] or 'Unreported'))
        elif r['Phase']=='Phase II':
            contract=(r['Contract'] or '').strip().upper()
            reason=('identity' if not firm else 'date' if not reliable(r) else
                    'no_contract' if not contract else 'reused_contract' if contracts[contract]>1 else
                    'possible_revision' if REVISION.search(r['Award Title'] or '') else '')
            if reason:
                # Do not join on a name. Flag possible missed events for review only.
                targets={firm} if firm else names[x['normalized']] | {x['u'],x['entity']}
                for key in targets-{None}:
                    fy=int(r['Award Year'])
                    lo,hi=(d,d) if reliable(r) else (date(fy-1,10,1),date(fy,9,30))
                    if d and not reliable(r):
                        lo,hi=min(lo,d),max(hi,d)
                    doubts[key].append((lo,hi,reason))
            else:
                events[firm].append((d,contract,Decimal(r['Award Amount'].replace(',','').replace('$','')),i))
    for seq in events.values():
        seq.sort()
    return sorted(origins),events,doubts,audit


def units(origins,design='month',delay=0):
    groups=defaultdict(list)
    for firm,d,i,branch in origins:
        t=eom(d,delay)
        if design=='award':
            t=d
        if design=='quarter':
            t=eom(t,(-t.month)%3)
        groups[firm,t,i if design=='award' else -1].append((i,branch))
    previous={}
    for (firm,t,_),members in sorted(groups.items()):
        if firm in previous and (design=='first' or
                (design=='disjoint' and t<deadline(previous[firm],C['horizon']))):
            continue
        previous[firm]=t
        branches={b for _,b in members}
        yield dict(firm=firm,origin=t,offsets=sorted(i for i,b in members),
                   branch=next(iter(branches)) if len(branches)==1 else 'Multiple')


def experience(t,events,doubts,years=C['lookback_years'],delay=0):
    cutoff=eom(t,-delay) if delay else t
    if any(d<=cutoff for d,*_ in events):
        return 'established'
    if cutoff<limit(HISTORY,years*12) or any(lo<=cutoff for lo,_,_ in doubts):
        return 'unknown'
    return 'emerging'


def outcome(t,events,doubts,h=24,buffer=6,cap=CAP,coverage=True):
    end=deadline(t,h)
    hits=[e for e in events if t<e[0]<=min(end,cap)]
    issues=sorted({why for lo,hi,why in doubts if hi>t and lo<=min(end,cap)})
    first=hits[0] if hits else None
    mature=deadline(end,buffer)<=cap if buffer else end<=cap
    if t>cap:
        state,reason=EX,'after_cap'
    elif hits:
        state,reason=POS,'recorded'
    elif not mature:
        state,reason=CENS,'window_or_buffer'
    elif issues or not coverage:
        state,reason=UNK,','.join(issues) or 'unverified_coverage'
    else:
        state,reason=NEG,'assumed_snapshot_coverage'
    return dict(horizon=h,end=end,mature=mature,state=state,reason=reason,
                issues=','.join(issues),first_date=first[0] if first else None,
                days=(first[0]-t).days if first else None,
                months=(first[0]-t).days/30.436875 if first else None,
                first_usd=first[2] if first else None,
                count=len(hits),total_usd=sum((e[2] for e in hits),Decimal(0)),
                max_usd=max((e[2] for e in hits),default=None),
                event_offsets=[e[3] for e in hits])


def split(t,h=24,buffer=6):
    v,w=map(date.fromisoformat,C['validation'])
    a,b=map(date.fromisoformat,C['test'])
    if t<START or t>b:
        return 'outside'
    if deadline(t,h+buffer)<v:
        return 'train'
    if v<=t<=w and deadline(t,h+buffer)<a:
        return 'validation'
    if a<=t<=b and deadline(t,h+buffer)<=CAP:
        return 'test'
    return 'purged'
