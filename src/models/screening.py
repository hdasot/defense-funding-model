"""Forward-only policy comparisons from fixed validation scores."""
from .fit import *
from collections import defaultdict
from random import Random
from ..features.pipeline import DEST, ROOT as processed, pq
from ..company import POS
from datetime import date

POLICIES=['monthly','once','first','first-ever','cooldown']


def select(months,policy,seed):
    rng=Random(seed)
    previous={}
    seen=set()
    lists=[]
    for m,records in sorted(months.items()):
        pool={}
        for firm,p,first,i in records:
            if policy=='first' and firm in seen: continue
            if policy=='first-ever' and not first: continue
            if policy=='once' and firm in previous: continue
            if policy=='cooldown' and m-previous.get(firm,-10000)<12: continue
            if firm in pool: raise ValueError('duplicate firm')
            pool[firm]=(p,i)
        seen.update(pool)
        if not pool: continue
        ranked=sorted(pool,key=lambda f:(-pool[f][0],rng.random()))
        pick=ranked[:(len(pool)+9)//10]
        previous.update(dict.fromkeys(pick,m))
        lists.append(([pool[f][1] for f in pick],[pool[f][1] for f in ranked]))
    return lists


def evaluate_lists(lists,rows,total):
    vals=[]
    picks=[]
    for selected,pool in lists:
        hits=sum(rows[i]['y'] for i in selected)
        positives=sum(rows[i]['y'] for i in pool)
        prec=hits/len(selected)
        vals.append([prec,prec*len(pool)/positives if positives else np.nan,
                     hits/positives if positives else np.nan])
        picks.extend(selected)
    counts=Counter(rows[i]['firm'] for i in picks)
    n=len(picks)
    hits=sum(rows[i]['y'] for i in picks)
    return [len(lists),sum(len(b) for a,b in lists),n,hits,len(counts),len(counts)/total,
            *np.nanmean(vals,axis=0),hits/n,1-len(counts)/n,
            sum(v for k,v in counts.most_common(5))/n,max(counts.values()),
            sum((v/n)**2 for v in counts.values())]


def audit(samples,rows,events):
    rng=np.random.default_rng(SEED)
    intervals=[]
    for lists in samples:
        ids=[i for a,b in lists for i in a]
        f=np.unique([rows[i]['firm'] for i in ids],return_inverse=True)[1]
        h=np.bincount(f,weights=[rows[i]['y'] for i in ids])
        n=np.bincount(f)
        r=rng.integers(len(n),size=(20,len(n)))
        intervals.extend(h[r].sum(1)/n[r].sum(1))
    ci=np.percentile(intervals,[2.5,97.5])
    ids=[i for a,b in samples[0] for i in a]
    first=Counter(events[i][0] for i in ids if events[i])
    return dict(ci=ci.tolist(),first_events=len(first),
                repeated_first=sum(v-1 for v in first.values()),max_first=max(first.values(),default=0))


def run():
    out=ROOT/(ROOT/'current').read_text().strip()
    d=json.loads((ROOT/'dev.json').read_text())
    rows=[d['rows'][i] for i in d['blocks']['0'][1]]
    assert len(rows)==2235 and all('2017'<=r['origin']<'2019' for r in rows)
    bench=json.loads((out/'bench.json').read_text())
    keys=pq.read_table(DEST/'keys.parquet',filters=[('origin','<',date(2019,1,1))]).to_pylist()
    ids=[k['id'] for k in keys]
    firms=pq.read_table(processed/'company_identifiers.parquet',columns=['firm']).take(ids)['firm'].to_pylist()
    eligible=pq.read_table(processed/'modeling_eligibility.parquet',columns=['research']).take(ids)['research'].to_pylist()
    first={}
    for f,k,e in zip(firms,keys,eligible):
        if e: first[f]=min(first.get(f,'9999'),str(k['origin']))
    records=pq.read_table(processed/'company_outcomes.parquet',columns=['id','first_date','end','state','event_offsets'],
             filters=[('id','in',[r['id'] for r in rows]),('horizon','=',24)]).to_pylist()
    byid={r['id']:r for r in records}
    events=[]
    for r in rows:
        v=byid[r['id']]
        assert bool(v['event_offsets'])==(v['state']==POS)==bool(r['y'])
        if r['y']: assert r['origin']<str(v['first_date'])<=str(v['end'])
        events.append(v['event_offsets'])
    lines=['# Company screening | 2017–18 validation','',
           'Monthly ranks one observation per firm each month. Once removes all prior picks and refills from remaining firms. First ranks each firm only on its first appearance in the validation group. First-ever requires the first eligible origin since January 2011 across cohorts including gap months. Cooldown allows return exactly 12 months after selection. Lists start empty. Each population is screened separately. No future maximum score is used.','',
           'Rank the ceiling of 10% of each remaining pool. Months without candidates are omitted. Precision, lift against remaining monthly prevalence and recall are equal-month averages. Pooled precision divides hits by seats. Coverage is unique picks over distinct firms in the original group. Repeat is the excess share of seats after one per firm. Top five is the seat share held by the five most frequent picks. HHI sums squared seat shares. Monthly expected hits, precision, recall and lift use exact fractional boundary ties. Other results average 100 random tie allocations with seeds 416–515.','',
           'Intervals are 2,000 firm bootstrap percentiles for pooled precision conditional on the fixed model across 100 tie allocations (20 resamples each). They omit selection, retraining and regime uncertainty. Perfect screens have degenerate bootstrap bounds, so interpret these as observed consistency only. Lift and recall are descriptive. The historical eligibility filter uses resolved retrospective labels. A live candidate universe could differ.']
    results={}
    for group in ['emerging','all','established']:
        for model in ['M5','M3','M6','M1freq']:
            tag=bench['models'][model]['tag']
            scores=json.loads((out/(tag+'.json')).read_text())['predictions']
            months=defaultdict(list)
            for i,r in enumerate(rows):
                if group!='all' and r['0']['cohort']!=group: continue
                f,t=r['firm'],r['origin']
                months[12*int(t[:4])+int(t[5:7])].append((f,scores[i],t==first[f],i))
            total=len({r[0] for seq in months.values() for r in seq})
            if model=='M5':
                lines+=['',f'## {group.title()} | {total} distinct firms','',
                    '|Model|Rule|Months|Pool rows|Seats|Hits|Firms|Coverage %|Precision %|Lift|Recall %|Pooled %|95% pooled|Repeat %|Top five %|Max|HHI|',
                    '|'+'---|'*17]
            for policy in POLICIES:
                samples=[select(months,policy,SEED+j) for j in range(100)]
                checks=audit(samples,rows,events)
                draws=[evaluate_lists(lists,rows,total) for lists in samples]
                avg=np.mean(draws,axis=0)
                if policy=='monthly':
                    # Independent fractional boundary tie reconstruction.
                    original=json.loads((out/'evaluation'/(tag+'.json')).read_text())[group]['screens']
                    ties=0
                    exact=[]
                    for month,seq in months.items():
                        k=(len(seq)+9)//10
                        edge=sorted([-a[1] for a in seq])[k-1]
                        ahead=[i for _,p,_,i in seq if -p<edge]
                        tied=[i for _,p,_,i in seq if -p==edge]
                        ties+=len(tied)>k-len(ahead)
                        hits=sum(bool(events[i]) for i in ahead)+(k-len(ahead))*sum(bool(events[i]) for i in tied)/len(tied)
                        positives=sum(bool(events[i]) for *_,i in seq)
                        exact.append([hits,hits/k,hits*len(seq)/(k*positives) if positives else np.nan,
                                      hits/positives if positives else np.nan])
                        old=original[rows[seq[0][-1]]['origin']]
                        assert old['n']==len(seq) and abs(hits/k-old['0.1'][0])<1e-10
                    avg[3]=sum(r[0] for r in exact)
                    avg[6:9]=np.nanmean(exact,axis=0)[1:]
                    avg[9]=avg[3]/avg[2]
                    checks['split_tie_months']=ties
                results[group+'_'+model+'_'+policy]=dict(values=avg.tolist(),**checks)
                a,b,c,h,e,g,p,l,r,u,v,w,x,z=avg
                lo,hi=checks['ci']
                lines.append(f'|{model}|{policy}|{a:.0f}|{b:.1f}|{c:.1f}|{h:.1f}|{e:.1f}|{100*g:.1f}|{100*p:.1f}|{l:.3f}|{100*r:.1f}|{100*u:.1f}|{100*lo:.1f}–{100*hi:.1f}|{100*v:.1f}|{100*w:.1f}|{x:.1f}|{z:.4f}|')
    (out/'screening.json').write_text(json.dumps(results,allow_nan=False))
    Path('reports/company_screening.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
    for k,v in results.items():
        if k.endswith('M5_monthly'): print(k,v)


if __name__=='__main__':
    run()
