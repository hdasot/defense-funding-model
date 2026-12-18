"""Isolated 2007-18 experiment. Never read canonical outcome tables."""
import csv
from decimal import Decimal
from .dynamic_peers import AWARDS,save,month,summarize
from .research import *
from .history import screened,Event
from .math_features import compute
from .pipeline import CONFIG
from ..company import reliable,HISTORY,REVISION,outcome,POS,NEG
from ..identity import name
from ..ingest import parse

START=date(2007,1,31)
LAST=date(2018,12,31)
CAP=date(2021,6,30)
PLANFILE=Path('configs/phase5b2.md')
VERSION=hashlib.sha256((CFG['snapshot']+digest(PLANFILE)+digest(Path(__file__))).encode()).hexdigest()[:16]
HOME=Path('artifacts/5b2')/VERSION
HOME.mkdir(exist_ok=True,parents=True)
COLS=D['base']+D['extra']


def window(t,width):
    if width not in (36,84) or t!=eom(t) or not START<=t<=LAST:
        raise ValueError('outside development design')
    high=eom(t,-1)
    low=eom(high,-width)
    if low<eom(HISTORY,-1):
        raise ValueError('incomplete lookback')
    return low,high


def historical(t,width,events,questions,branches,n):
    low,high=window(t,width)
    past=sorted(e for e in events if low<e.day<=high)
    state='established' if any(e.phase=='ii' for e in past) else (
        'unknown' if any(low<d<=high for d in questions) else 'emerging')
    groups,_,_=compute(t,past,branches,n,0,CONFIG)
    values={k:v for g in groups.values() for k,v in g.items() if k in COLS}
    values['prior_ii']=None if state=='unknown' else int(state=='established')
    return dict(**values,cohort=state)


def raw():
    path=Path(SOURCE['raw'])/(CFG['snapshot']+'.csv')
    assert digest(path)==CFG['snapshot']
    assert digest(AWARDS)==json.loads((PROC/'summary.json').read_text())['parquet_sha']
    seen=set()
    duplicates=Counter()
    rows=[]
    with path.open(encoding='utf-8-sig',newline='') as stream:
        for r in csv.DictReader(stream,strict=True):
            fy=r['Award Year'].strip()
            if not '2004'<=fy<='2021' or r['Program'].strip()!='SBIR' or r['Agency'].strip().lower() not in SOURCE['agencies']:
                continue
            day=parse(r['Proposal Award Date'].strip())
            if (day and day>CAP) or (not day and fy=='2021'): continue
            phase=r['Phase'].strip()
            if phase not in ('Phase I','Phase II') and 'Direct to Phase II' not in phase: continue
            a={k:v.strip() or None for k,v in r.items()}
            token=hashlib.sha256(repr(tuple(a.values())).encode()).digest()
            if token in seen:
                duplicates[fy,phase]+=1
                continue
            seen.add(token)
            a.update(start=day,end=parse(a['Contract End Date']))
            rows.append(a)
    return rows,duplicates


def conflict_dates(rows):
    links=defaultdict(dict)
    for r in rows:
        u,d=screened(r)
        if not (u and d and reliable(r)):continue
        for x,y in [(u,d),(d,u)]:
            links[x][y]=min(links[x].get(y,date.max),r['start'])
    conflicts={}
    for k,v in links.items():
        if len(v)<2: continue
        when=sorted(v.values())[1]
        for u in ([k] if len(k)==12 else v):
            conflicts[u]=min(conflicts.get(u,date.max),max(when,v.get(u,date.min)))
    return conflicts


def indexes(rows):
    bad=conflict_dates(rows)
    groups=defaultdict(list)
    histories=defaultdict(list)
    ii=defaultdict(list)
    unknown=defaultdict(list)
    missing=defaultdict(list)
    names=defaultdict(dict)
    contracts=defaultdict(list)
    seen=set()
    counts=Counter()
    for i,r in sorted(enumerate(rows),key=lambda p:p[1]['start'] or date.max):
        u,d=screened(r)
        day=r['start']
        fy=int(r['Award Year'])
        ph={'Phase I':'i','Phase II':'ii'}.get(r['Phase'],'direct')
        key=(r['Contract'] or '').upper()
        nm=name(r['Company'] or '')
        if ph=='ii' and key:
            contracts[key].append(day if reliable(r) else date(fy,9,30))
        good=reliable(r)
        if not good or not u or day<HISTORY or bad.get(u,date.max)<=day:
            if ph=='ii':
                lo,hi=(day,day) if good else (date(fy-1,10,1),date(fy,9,30))
                if u:unknown[u].append((lo,hi,'identity/date'))
                if nm:missing[nm].append((lo,hi,'possible unlinked'))
            continue
        names[u].setdefault(nm,day)
        if ph=='ii' and (not key or REVISION.search(r['Award Title'] or '')):
            unknown[u].append((day,day,'revision/contract'))
            continue
        if key and (u,ph,key) in seen:
            counts[fy,ph]+=1
            if ph=='ii':unknown[u].append((day,day,'reuse'))
            continue
        seen.add((u,ph,key))
        amount=float(r['Award Amount'].replace(',','').replace('$',''))
        if ph=='i' and day<=LAST:
            groups[eom(day),u].append(i)
        if ph=='ii': ii[u].append((day,key,amount,i))
        if day<=LAST:
            histories[u].append(Event(day,ph,amount,r['Branch'] or 'Unreported',key))
    reused={k:sorted(v)[1] for k,v in contracts.items() if len(v)>1}
    return bad,groups,histories,ii,unknown,missing,names,reused,counts


def quality(rows,dups,bad,ii,reused,counts):
    clean={i for u,vs in ii.items() for day,k,v,i in vs if reused.get(k,date.max)>date(int(rows[i]['Award Year']),12,31)}
    out=[]
    for y in range(2004,2011):
        for ph,code in [('Phase I','i'),('Phase II','ii')]:
            idx=[i for i,r in enumerate(rows) if r['Phase']==ph and int(r['Award Year'])==y]
            a=[rows[i] for i in idx]
            ids=[screened(r) for r in a]
            valid=[(u,eom(r['start'])) for (u,d),r in zip(ids,a) if u and reliable(r) and bad.get(u,date.max)>eom(r['start'])]
            amt=[float(r['Award Amount'].replace(',','').replace('$','')) for r in a]
            out.append(dict(year=y,phase=code,n=len(a),standard=sum(i in clean for i in idx) if code=='ii' else None,
                firms=len({u for u,t in valid}),months=len(set(valid)),noUEI=sum(not u for u,d in ids),
                noDuns=sum(not d for u,d in ids),conflicts=sum(bad.get(u,date.max)<=date(y,12,31) for u,d in ids if u),
                missing=sum(not r['start'] for r in a),invalid=sum(bool(r['start']) and not reliable(r) for r in a),
                duplicate=dups[str(y),ph],repeat=counts[y,code],amount=np.percentile(amt,[10,50,90]).tolist(),
                blank=sum(not r['Abstract'] for r in a),noTopic=sum(not r['Topic Code'] for r in a),
                branches=Counter(r['Branch'] or 'NA' for r in a),sol=Counter(r['Solicitation Number'] or 'NA' for r in a)))
    return out


def label(t,u,ii,unknown,missing,names,reused,bad):
    ready=deadline(t,30)
    if ready>CAP:raise ValueError('immature')
    issues=[q for q in unknown[u] if q[0]<=ready]
    for nm,d in names[u].items():
        if nm and d<=ready:issues.extend(missing[nm])
    hits=[]
    for day,k,v,i in ii[u]:
        if not t<day<=deadline(t,24):continue
        if reused.get(k,date.max)<=ready or bad.get(u,date.max)<=ready:
            issues.append((day,day,'uncertain link'))
        else:hits.append((day,k,Decimal(str(v)),i))
    if bad.get(u,date.max)<=ready:return None
    status=outcome(t,hits,issues,cap=ready)
    return int(status['state']==POS) if status['mature'] and status['state'] in (POS,NEG) else None


def build():
    if (HOME/'bank.json').exists():return
    tic,cpu=clock(),time.process_time()
    rows,dups=raw()
    bad,groups,hist,ii,unknown,missing,names,reused,counts=indexes(rows)
    audit=quality(rows,dups,bad,ii,reused,counts)
    save(HOME/'quality.json',audit)
    assert all(q['firms'] and q['months'] and (q['phase']=='i' or q['standard']) for q in audit)
    records=[]
    exclusions=Counter()
    for (t,u),ids in sorted(groups.items()):
        if bad.get(u,date.max)<=t:
            exclusions['conflict']+=1
            continue
        group=[rows[i] for i in ids]
        doc=aggregate(group,t)
        branches={r['Branch'] or 'Unreported' for r in group}
        r=dict(firm=u,origin=str(t),branch=next(iter(branches)) if len(branches)==1 else 'Multiple',
               amount=doc['amount'],structure=doc['structure'],safe=doc['safe'],abstract=doc['abstract'])
        if t>=START:
            uncertainty=[hi for lo,hi,k in unknown[u] if hi<t]+[d for d,k,v,i in ii[u] if reused.get(k,date.max)<t]
            ev=[e for e in hist[u] if e.phase!='ii' or reused.get(e.contract,date.max)>=t]
            for width in ([36,84] if t.year>=2011 else [36]):
                r[str(width)]=historical(t,width,ev,uncertainty,branches,len(ids))
            r['y']=label(t,u,ii,unknown,missing,names,reused,bad)
            if r['y'] is None:exclusions[str(t.year)]+=1
        records.append(r)
    save(HOME/'bank.json',dict(rows=records,excluded=exclusions,seconds=clock()-tic,cpu=time.process_time()-cpu,peak=peak()))
    print(len(records),exclusions,flush=True)


if __name__=='__main__':
    build()
