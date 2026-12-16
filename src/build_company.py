"""Build versioned, local retrospective research tables and aggregate diagnostics."""
from collections import Counter,defaultdict
import hashlib
import json
from pathlib import Path
import statistics as st
import time
import pyarrow as pa
import pyarrow.parquet as pq
from .company import C, CAP, START, POS, NEG, UNK, CENS, EX, units, prepare, outcome, experience, split, deadline
from .run_linkage import CFG, load
from .vintage import digest
from .ingest import CFG as SOURCE

ROOT=Path('data/processed')/C['version']/CFG['snapshot']


def distribution(xs):
    if not xs:
        return []
    a=sorted(xs)
    return [round(float(a[int((len(a)-1)*p)]),2) for p in [0,.25,.5,.75,.9,.99,1]]


def summarize(items):
    firms=Counter(x['firm'] for x in items)
    states=Counter(x['state'] for x in items)
    binary=[x for x in items if x['state'] in (POS,NEG)]
    positives=[x for x in binary if x['state']==POS]
    events=Counter(i for x in positives for i in x['event_offsets'])
    return dict(n=len(items),companies=len(firms),positive=states[POS],negative=states[NEG],
                unknown=states[UNK],censored=states[CENS],excluded=states[EX],
                prevalence=round(100*len(positives)/len(binary),2) if binary else None,
                binary=len(binary),binary_firms=len({x['firm'] for x in binary}),
                elapsed=distribution([x['days'] for x in positives]),
                first_usd=distribution([x['first_usd'] for x in positives]),
                total_usd=distribution([x['total_usd'] for x in positives]),
                per_firm=distribution(list(firms.values())),distinct_events=len(events),
                repeated_events=sum(n>1 for n in events.values()),attributions=sum(events.values()),
                top1_share=round(100*sum(n for _,n in firms.most_common(max(1,(len(firms)+99)//100)))/len(items),2) if items else None,
                effective_firms=round(len(items)**2/sum(n*n for n in firms.values()),1) if firms else None)


def groups(data,key):
    buckets=defaultdict(list)
    for x in data:
        buckets[str(key(x))].append(x)
    return {k:summarize(v) for k,v in sorted(buckets.items())}


def write(name,items):
    table=pa.Table.from_pylist(items)
    file=ROOT/(name+'.parquet')
    tmp=file.with_suffix('.part')
    pq.write_table(table,tmp,compression='zstd')
    check=pq.read_table(tmp)
    if not table.equals(check):
        raise ValueError(name)
    tmp.replace(file)
    return dict(rows=len(items),schema=str(table.schema),sha=digest(file))


def evaluate(data,events,doubts,h=24,b=6,delay=0):
    return [dict(x,**outcome(x['origin'],events[x['firm']],doubts[x['firm']],h,b),
                 cohort=experience(x['origin'],events[x['firm']],doubts[x['firm']],delay=delay))
            for x in data]


def mature(seq):
    return [x for x in seq if x['origin']>=START and x['mature']]


def check(seq):
    assert len({(x['firm'],x['origin']) for x in seq})==len(seq)
    for x in seq:
        assert x['state'] in (POS,NEG,UNK,CENS,EX)
        assert bool(x['count'])==(x['state']==POS)
        assert x['state']!=NEG or (x['mature'] and not x['issues'])
        assert not x['first_date'] or x['origin']<x['first_date']<=x['end']


def run():
    started=time.monotonic()
    ROOT.mkdir(parents=True,exist_ok=True)
    raw=Path(SOURCE['raw'])/(CFG['snapshot']+'.csv')
    parent=Path(SOURCE['output'])/CFG['snapshot']
    manifest=json.loads((parent/'manifest.json').read_text())
    if digest(raw)!=CFG['snapshot'] or manifest['sha256']!=CFG['snapshot']:
        raise ValueError('source mismatch')
    rows=load()
    assert len(rows)==manifest['retained']==91639
    origins,events,doubts,audit=prepare(rows)
    obs=list(units(origins))
    for i,x in enumerate(obs):
        x['id']=i
    assert len(audit)==61871 and sum(len(x['offsets']) for x in obs)==len(origins)
    h,b=C['horizon'],C['buffer']
    seq=evaluate(obs,events,doubts,h,b)
    check(seq)
    main=mature(seq)
    valid=[x for x in main if x['state'] in (POS,NEG)]
    byfirm=defaultdict(list)
    for x in valid:
        byfirm[x['firm']].append(x['state']==POS)
    stats=dict(flow=Counter(x['reason'] for x in audit),all=summarize(seq),
               early=sum(x['origin']<START for x in seq),
               incomplete=sum(x['origin']>=START and not x['mature'] and x['origin']<=CAP for x in seq),
               recent=summarize([x for x in seq if x['origin']>=START]),
               mature=summarize(main),valid=summarize(valid),
               split=groups(valid,lambda x:split(x['origin'],h,b)),
               cohorts=groups(main,lambda x:x['cohort']),
               year=groups(main,lambda x:x['origin'].year),
               year_cohort=groups(main,lambda x:(x['origin'].year,x['cohort'])),
               branch=groups(main,lambda x:x['branch']),
               firm_weighted=round(100*st.mean(st.mean(v) for v in byfirm.values()),2),
               event_count=sum(map(len,events.values())),
               quality=Counter(x['identity'] for x in audit),
               ambiguous_names=sum(x['ambiguous_name'] for x in audit))
    summary={}
    outcomes=[]
    for months in C['horizons']:
        data=evaluate(obs,events,doubts,months,b)
        common=[x for x in data if x['origin']>=START and deadline(x['origin'],max(C['horizons'])+b)<=CAP]
        summary[months]=dict(full=summarize([x for x in data if x['origin']>=START]),
                            mature=summarize(mature(data)),common=summarize(common),
                            branch=groups(common,lambda x:x['branch']),
                            cohort=groups(common,lambda x:x['cohort']),
                            year=groups(common,lambda x:x['origin'].year))
        outcomes.extend({k:v for k,v in x.items() if k not in ('firm','origin','branch','offsets','cohort')} for x in data)
    stats['horizons']=summary
    hits=[x for x in valid if x['count']]
    ids={i for x in hits for i in x['event_offsets']}
    stats['finance']=dict(flagged=sum(bool(x['issues']) for x in hits),
        multi=sum(x['count']>1 for x in hits),
        tie=sum(x['count']>1 and rows[x['event_offsets'][1]]['start']==x['first_date'] for x in hits),
        first_events=len({x['event_offsets'][0] for x in hits}),
        zeros=sum(float(rows[i]['Award Amount'])==0 for i in ids),
        cross_branch=sum(rows[x['event_offsets'][0]]['Branch']!=x['branch'] for x in hits
                         if x['branch'] not in ('Multiple','Unreported') and rows[x['event_offsets'][0]]['Branch']))
    stats['source_reasons']=Counter(why for firm in doubts.values() for _,_,why in firm)
    stats['strict_no_coverage']=summarize([dict(x,state=UNK) if x['state']==NEG else x for x in main])
    stats['valid_cohorts']=groups(valid,lambda x:x['cohort'])
    stats['valid_cohorts_by_year']=groups(valid,lambda x:(x['origin'].year,x['cohort']))
    stats['windows']=dict()
    from datetime import date
    for year in range(2016,2021):
        cutoff=date(year,1,1)
        train=[x for x in valid if deadline(x['origin'],h+b)<cutoff]
        assess=[x for x in valid if x['origin'].year==year and deadline(x['origin'],h+b)<date.fromisoformat(C['test'][0])]
        if assess:
            known={x['firm'] for x in train}
            stats['windows'][year]=[len(train),len(assess),sum(x['firm'] not in known for x in assess)]
    tables={'company_observations':[dict(id=x['id'],origin=x['origin'],branch=x['branch'],awards=len(x['offsets'])) for x in obs],
            'company_identifiers':[dict(id=x['id'],firm=x['firm'],offsets=x['offsets']) for x in obs],
            'company_cohorts':[dict(id=x['id'],cohort=x['cohort']) for x in seq],
            'company_outcomes':outcomes,'origin_audit':audit,
            'modeling_eligibility':[dict(id=x['id'],research=x['origin']>=START and x['mature'] and x['state'] in (POS,NEG),
                                         production=False) for x in seq],
            'temporal_splits':[dict(id=x['id'],partition=split(x['origin'],h,b),ready=deadline(x['origin'],h+b)) for x in seq]}
    assert len(outcomes)==len(obs)*len(C['horizons'])
    schemas={k:write(k,v) for k,v in tables.items()}
    del tables,outcomes
    stats['design']={k:summarize(mature(evaluate(list(units(origins,k)),events,doubts,h,b)))
                     for k in ('award','month','quarter','disjoint','first')}
    stats['buffers']={m:summarize(mature(evaluate(obs,events,doubts,h,m))) for m in C['buffers']}
    stats['delay']={m:summarize(mature(evaluate(list(units(origins,delay=m)),events,doubts,h,b,m))) for m in C['delays']}
    stats['period']={y:summarize([x for x in seq if x['origin'].year>=y and x['mature']]) for y in (2004,2011,2016,2020)}
    stats['lookback']={y:Counter(experience(x['origin'],events[x['firm']],doubts[x['firm']],y) for x in main) for y in (3,7,10,12)}
    stats['identity']={}
    for policy in ('dual','broad'):
        sources,ev,db,_=prepare(rows,policy)
        alt=mature(evaluate(list(units(sources)),ev,db,h,b))
        labels={(x['firm'],x['origin']):x['state'] for x in alt}
        stats['identity'][policy]=dict(summarize(alt),origins=len(sources),
            lost=sum((x['firm'],x['origin']) not in labels for x in main),
            changed=sum(labels.get((x['firm'],x['origin']),x['state'])!=x['state'] for x in main))
    stats.update(elapsed=time.monotonic()-started,config=C,source=CFG['snapshot'],tables=schemas,
                 parquet_sha=digest(parent/'awards.parquet'))
    (ROOT/'summary.json').write_text(json.dumps(stats,indent=2,sort_keys=True))
    print(ROOT,stats['elapsed'])
    import sys
    if sys.platform=='win32':
        from .benchmark import Memory, ctypes
        mem=Memory()
        mem.cb=ctypes.sizeof(mem)
        if ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1),ctypes.byref(mem),mem.cb):
            print('Peak working set MiB',round(mem.peak/2**20,1))


if __name__=='__main__':
    run()
