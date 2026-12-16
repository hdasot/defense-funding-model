"""Raw, dated events. No global crosswalk or future contract deduplication."""
from collections import defaultdict, Counter
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from bisect import bisect_right
from operator import attrgetter
import csv
from ..audit import ident
from ..company import HISTORY, REVISION
from ..ingest import parse, CFG


@dataclass(frozen=True, order=True)
class Event:
    day: date
    phase: str
    usd: float
    branch: str
    contract: str
    topic: str = ''


def screened(r):
    ids = dict(ident({'UEI':(r['UEI'] or '').upper(),'Duns':r['Duns']}))
    return tuple(v if v not in ('123456789','987654321','123456789012','ABCDEFGHIJKL')
                 else None for v in (ids.get('UEI'),ids.get('Duns')))


def index(records):
    data = defaultdict(list)
    doubt = defaultdict(list)
    links = defaultdict(dict)
    quality = Counter()
    for r in records:
        if r['Program']!='SBIR' or r['Agency'].lower() not in CFG['agencies']:
            continue
        phase = {'Phase I':'i','Phase II':'ii'}.get(r['Phase'])
        if not phase and 'Direct to Phase II' in r['Phase']:
            phase='direct'
        if not phase:
            continue
        u,d = screened(r)
        if not u:
            quality['no_key']+=1
            continue
        day=parse(r['Proposal Award Date'])
        fy=int(r['Award Year'])
        if not day or abs(day.year-fy)>1:
            quality['bad_date']+=1
            if phase=='ii':
                doubt[u].append(max(day or date.min,date(fy,9,30)))
            continue
        if u and d:
            for a,b in ((u,d),(d,u)):
                links[a][b]=min(day,links[a].get(b,date.max))
        contract=r['Contract'].upper()
        if phase=='ii' and (not contract or REVISION.search(r['Award Title'])):
            doubt[u].append(day)
            quality['uncertain_ii']+=1
            continue
        if day<HISTORY:
            if phase=='ii':
                doubt[u].append(day)
            continue
        data[u].append(Event(day,phase,float(r['Award Amount'].replace(',','').replace('$','')),
                             r['Branch'],contract,r['Topic Code']))
    # A second distinct, dated association is evidence only from that date.
    conflicts={}
    for key,edges in links.items():
        if len(edges)>1:
            when=sorted(edges.values())[1]
            for u in ([key] if len(key)==12 else edges):
                conflicts[u]=min(conflicts.get(u,date.max),max(when,edges.get(u,date.min)))
    for u,events in data.items():
        seen=set()
        kept=[]
        for e in sorted(events):
            signature=(e.phase,e.contract) if e.contract else e
            if signature in seen:
                quality['repeat']+=1
                continue
            seen.add(signature)
            kept.append(e)
        data[u]=kept
    return data,{k:min(v) for k,v in doubt.items()},conflicts,quality


def read_source(file):
    with Path(file).open(encoding='utf-8-sig',newline='') as f:
        return index({k:v.strip() for k,v in r.items()} for r in csv.DictReader(f,strict=True))


def through(events,day):
    return events[:bisect_right(events,day,key=attrgetter('day'))]
