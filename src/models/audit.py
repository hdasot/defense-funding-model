"""Cross-check dependence, calendar blocks and calibration bin sampling uncertainty."""
from .bench import *


def run():
    d,out=setup()
    a=json.loads((out/'evaluation/summary.json').read_text())
    b=json.loads((out/'bench.json').read_text())
    va=[d['rows'][i] for i in d['blocks']['0'][1]]
    f=np.array([r['firm'] for r in va])
    t=np.array([r['origin'] for r in va])
    y=np.array([r['y'] for r in va])
    first={}
    for r in d['rows']:
        first[r['firm']]=min(r['origin'],first.get(r['firm'],r['origin']))
    # Check earliest eligible date across gaps using only keys and research eligibility.
    from ..features.pipeline import DEST, ROOT as raw, pq
    flags=pq.read_table(raw/'modeling_eligibility.parquet')['research']
    firms=pq.read_table(raw/'company_identifiers.parquet')['firm']
    dates=pq.read_table(DEST/'keys.parquet')['origin']
    for i,date in enumerate(dates.to_pylist()):
        if date.year<=2018 and flags[i].as_py():
            k=firms[i].as_py()
            first[k]=min(str(date),first.get(k,str(date)))
    groups={'first_eligible':np.array([first[k]==date for k,date in zip(f,t)])}
    groups['disjoint']=np.zeros(len(f),bool)
    groups['disjoint'][np.unique(f[np.argsort(t)],return_index=True)[1]]=True
    order=np.argsort(t)
    groups['disjoint']=groups['disjoint'][np.argsort(order)]
    groups['emerging_no_activity']=np.array([r['0']['cohort']=='emerging' and r['0']['branch_n'] is None for r in va])
    for year in ['2017','2018']:
        for half in [0,1]:
            groups[year+'H'+str(half+1)]=np.array([s[:4]==year and (int(s[5:7])>6)==half for s in t])
    result={}
    for n in ('M1freq','M3','M5','M6'):
        m=a[b['models'][n]['tag']]
        p=np.array(json.loads((out/(m['tag']+'.json')).read_text())['predictions'])
        record={k:metrics(y[i],p[i],weights(f[i])) for k,i in groups.items() if i.any()}
        bins=[]
        w=weights(f)
        for j in range(10):
            ix=np.minimum((p*10).astype(int),9)==j
            if not ix.any(): continue
            _,idx=np.unique(f[ix],return_inverse=True)
            hits=np.bincount(idx,weights=w[ix]*y[ix])
            total=np.bincount(idx,weights=w[ix])
            draws=np.random.default_rng(SEED).integers(len(hits),size=(1000,len(hits)))
            bounds=np.percentile(hits[draws].sum(1)/total[draws].sum(1),[2.5,97.5])
            bins.append([j,int(ix.sum()),len(total),*bounds])
        record['bin_intervals']=bins
        result[n]=record
        print(n,[(k,v['n'],round(v['brier'],4)) for k,v in record.items() if k!='bin_intervals'])
    (out/'dependence.json').write_text(json.dumps(result,allow_nan=False))


if __name__=='__main__':
    run()
