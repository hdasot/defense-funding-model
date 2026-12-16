"""Descriptive QA on eligible train and validation features only."""
import json
from itertools import combinations
from math import isfinite
from collections import Counter,defaultdict
from statistics import median
from time import perf_counter
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
from .pipeline import CONFIG, DEST, ROOT, CFG, SOURCE, ALLOW, save, digest, input_tables
from .history import read_source
from .math_features import compute


def profile(name,values,group,lag):
    real=sorted(x for x in values if x is not None)
    if not all(map(isfinite,real)):
        raise ValueError(name)
    counts=Counter(real)
    n=len(values)
    result=dict(name=name,group=group,delay=lag,dtype='float64',rows=n,
                missing=n-len(real),zeros=counts[0],distinct=len(counts),
                dominant=max(counts.values(),default=0)/len(real) if real else None)
    for p in (0,1,25,50,75,99,100):
        result['p'+str(p)]=real[(len(real)-1)*p//100] if real else None
    return result


def correlations(data):
    pairs=[]
    for a,b in combinations(data.column_names,2):
        x,y=data[a],data[b]
        mask=pc.and_(pc.is_valid(x),pc.is_valid(y))
        x,y=pc.filter(x,mask),pc.filter(y,mask)
        if len(x)<3:
            continue
        denom=pc.stddev(x).as_py()*pc.stddev(y).as_py()
        if denom<=0:
            continue
        cov=pc.mean(pc.multiply(pc.subtract(x,pc.mean(x)),pc.subtract(y,pc.mean(y)))).as_py()
        r=max(-1.,min(1.,cov/denom))
        if abs(r)>=CONFIG['correlation']:
            pairs.append((a,b,round(r,6),len(x),data[a].equals(data[b])))
    return sorted(pairs,key=lambda x:-abs(x[2]))


def validate():
    begin=perf_counter()
    manifest=json.loads((DEST/'feature_manifest.json').read_text())
    if manifest['config']!=CONFIG or manifest['allowlist']!=ALLOW:
        raise ValueError('Stale feature version')
    for k,m in manifest['files'].items():
        if digest(DEST/(k+'.parquet'))!=m['sha256']:
            raise ValueError(k)
    keys=pq.read_table(DEST/'keys.parquet').to_pylist()
    eligibility=pq.read_table(ROOT/'modeling_eligibility.parquet').to_pylist()
    parts=pq.read_table(ROOT/'temporal_splits.parquet').to_pylist()
    if not len(keys)==len(parts)==len(eligibility):
        raise ValueError('Row mismatch')
    dev=[]
    for n,(k,e,p) in enumerate(zip(keys,eligibility,parts)):
        if not n==k['id']==e['id']==p['id']:
            raise ValueError('Key mismatch')
        if e['research'] and p['partition'] in ('train','validation'):
            dev.append(n)
    groups=defaultdict(list)
    for j,n in enumerate(dev):
        groups['all'].append(j)
        groups[parts[n]['partition']].append(j)
        groups[str(keys[n]['origin'].year)].append(j)
    qa=[]
    metrics={}
    for lag in CONFIG['delays']:
        data=pq.read_table(DEST/f'retrospective_features_{lag}m.parquet').take(dev)
        meta=pq.read_table(DEST/f'metadata_{lag}m.parquet').take(dev).to_pylist()
        if data.column_names!=[k for g in CONFIG['active'] for k in ALLOW[g]]:
            raise ValueError('Unexpected predictors')
        if not all(v['id']==i and v['history_through']<keys[i]['origin'] for v,i in zip(meta,dev)):
            raise ValueError('Temporal key mismatch')
        cohorts=[v['visible_cohort'] for v in meta]
        if lag==0:
            ref=cohorts
            base=data
            pairs=correlations(data)
        local=defaultdict(list)
        for j,c in enumerate(cohorts):
            local[c].append(j)
        report=[]
        for group,indices in {**groups,**local}.items():
            subset=data.take(indices)
            for k in subset.column_names:
                row=profile(k,subset[k].to_pylist(),group,lag)
                qa.append(row)
                if group=='all':
                    report.append(row)
        print(lag,Counter(cohorts))
        metrics[lag]=dict(cohorts=Counter(cohorts),changed=sum(a!=b for a,b in zip(cohorts,ref)),
                         mean_n=pc.mean(data['n']).as_py(),mean_ii=pc.mean(data['ii_n']).as_py(),
                         changed_n=sum(a!=b for a,b in zip(base['n'].to_pylist(),data['n'].to_pylist())),
                         constants=[x['name'] for x in report if x['distinct']<=1],
                         dominant=[x['name'] for x in report if (x['dominant'] or 0)>=CONFIG['dominance']])
    # Award-level topic metadata only on histories within the development cutoffs.
    events,doubt,conflicts,_=read_source(ROOT.parents[2]/'raw'/(CFG['snapshot']+'.csv'))
    limits={}
    checks=0
    selected=set(dev[::100])
    for i,u,t,b,n in input_tables():
        if i in selected:
            seq=events.get(u,[])
            for lag in CONFIG['delays']:
                kwargs={k:v[u] for k,v in [('conflict',conflicts),('doubt',doubt)] if u in v}
                original=compute(t,seq,b,n,lag,CONFIG,**kwargs)
                cut=original[2]
                limits[u]=max(limits.get(u,cut),cut)
                truncated=[e for e in seq if e.day<=cut]
                altered=truncated
                if original!=compute(t,altered,b,n,lag,CONFIG,**kwargs):
                    raise ValueError('Future perturbation')
                checks+=1
    # Use all development keys rather than the perturbation subsample for topic counts.
    eligible=set(dev)
    from ..company import eom
    for i,u,t,b,n in input_tables():
        if i in eligible:
            limits[u]=max(limits.get(u,eom(t,-1)),eom(t,-1))
    topic=defaultdict(set)
    missing=total=0
    for u,d in limits.items():
        for e in events.get(u,[]):
            if e.day<=d and e.phase!='direct':
                total+=1
                if e.topic:
                    topic[e.topic].add(e.day.year)
                else:
                    missing+=1
    exact=[(a,b) for a,b in combinations(base.column_names,2) if base[a].equals(base[b])]
    summary=dict(duplicates=exact,development=len(dev),partitions={k:len(v) for k,v in groups.items()},
                 scenarios=metrics,high_pairs=pairs,perturbations=checks,
                 topics=dict(events=total,blank=missing,codes=len(topic),single_year=sum(len(v)==1 for v in topic.values())),
                 quality=save('feature_quality_summary',pa.Table.from_pylist(qa)),
                 elapsed_s=perf_counter()-begin)
    (DEST/'diagnostics.json').write_text(json.dumps(summary,indent=2))
    print(len(pairs),summary['topics'],summary['elapsed_s'])


if __name__=='__main__':
    validate()
