"""Paired development assessment with fixed references and calendar resampling."""
from .content import *
from .evaluate import metrics,screen,spearmanr
from .screening import select,evaluate_lists,POLICIES
from .bench import cluster
from scipy.stats import rankdata


def directory():
    return OUT/(OUT/'run').read_text()


def primary(ids,docs):
    return np.array([cohort(i) and docs[i]['first'] for i in ids])


def measured(y,p,f,t):
    a=metrics(y,p,weights(f))
    monthly=screen(y,p,f,t)
    a['firms']=len(set(f))
    a['months']=len(monthly)
    a['screens']=monthly
    a['lift']=float(np.mean([v['0.1'][1] for v in monthly.values() if v['0.1'][1]!=None]))
    a['precision10']=float(np.mean([v['0.1'][0] for v in monthly.values()]))
    return a


def policy(rows,docs,ids,p,events):
    results={}
    for group in ['all','emerging','established']:
        months=defaultdict(list)
        for j,i in enumerate(ids):
            r=rows[j]
            if group!='all' and r['0']['cohort']!=group: continue
            m=date.fromisoformat(r['origin'])
            months[m.year*12+m.month].append((r['firm'],p[j],docs[i]['first'],j))
        total=len({q[0] for v in months.values() for q in v})
        for k in POLICIES:
            values=[]
            for seed in range(SEED,SEED+100):
                lists=select(months,k,seed)
                picks=[j for a,_ in lists for j in a]
                values.append(evaluate_lists(lists,rows,total)+[
                    len({e for j in picks for e in events[j]}),
                    sum(rows[j]['y'] for _,b in lists for j in b),
                    len({events[j][0] for j in picks if events[j]})])
            results[group+'_'+k]=np.mean(values,axis=0).tolist()
    return results


def run():
    docs=source()
    dest=directory()
    old=ROOT/(ROOT/'current').read_text().strip()
    bench=json.loads((old/'bench.json').read_text())
    for fold in ['0','2016','2017','2018']:
        ti,ids=D['blocks'][fold]
        rows=[R[i] for i in ids]
        f=np.array([r['firm'] for r in rows])
        t=np.array([r['origin'] for r in rows])
        y=np.array([r['y'] for r in rows])
        j=primary(ids,docs)
        assert len(set(f[j]))==sum(j)
        if fold=='0': assert sum(j)==465
        groups=dict(primary=j,all=np.ones(len(y),bool),unseen=~np.isin(f,[R[i]['firm'] for i in ti]),
                    first=np.array([docs[i]['first'] for i in ids]))
        for c in ['emerging','established','unknown']:
            groups[c]=np.array([r['0']['cohort']==c for r in rows])
        first=set()
        groups['first_validation']=np.zeros(len(y),bool)
        for h in np.argsort(t):
            if f[h] not in first:
                groups['first_validation'][h]=True
                first.add(f[h])
        for k,pred in [('inactive',lambda r:r['i_n']==r['ii_n']==r['direct_n']==0),
                       ('prior_i',lambda r:r['i_n'] and not r['ii_n'])]:
            groups[k]=groups['emerging']&np.array([bool(pred(r['0'])) for r in rows])
        peers=json.loads((OUT/f'peers_{fold}_0.json').read_text())['rows']
        sim=np.array([peers[i]['sim'][0] or 0 for i in ids])
        topics={k for i in ti for k in docs[i]['topics']}
        groups['new_topics']=j&np.array([topics.isdisjoint(docs[i]['topics']) for i in ids])
        groups['low_sim']=j&(sim<.25)
        groups['clean']=j&(sim<.9)&np.array([bool(docs[i]['safe']) for i in ids])
        groups['nonprolific']=~np.isin(f,[k for k,v in Counter(R[i]['firm'] for i in ti).most_common(int(np.ceil(.01*len(set(R[i]['firm'] for i in ti)))))])
        for branch in ['Army','Navy','Air Force']:
            groups[branch]=j&np.array([r['branch']==branch for r in rows])
        report={}; predictions={}
        def add(name,p,c):
            predictions[name]=p
            report[name]=dict(c=c,groups={k:measured(y[h],p[h],f[h],t[h]) for k,h in groups.items() if h.any() and (fold=='0' or k=='primary')})
        if fold=='0':
            for n in ['M0','M1freq','M3','M5','M6']:
                a=json.loads((old/(bench['models'][n]['tag']+'.json')).read_text())
                add(n,np.array(a['predictions']),a['C'])
        else:
            a=json.loads((old/f'{fold}_0_M5_1_0.1_0.5.json').read_text())
            add('M5',np.array(a['predictions']),a['C'])
        for path in sorted(dest.glob(f'model-{fold}-*.json')):
            a=json.loads(path.read_text())
            vals=[np.mean((np.array(m['pred'])[j]-y[j])**2) for m in a['models']]
            m=a['models'][np.argmin(vals)]
            add(a['name'],np.array(m['pred']),m['c'])
            report[a['name']]['grid']=vals
        if fold=='0':
            months=np.unique(t[j])
            ref=predictions['M5']
            rng=np.random.default_rng(SEED)
            draws=rng.integers(0,24,(2000,8))
            draws=((draws[:,:,None]+np.arange(3))%24).reshape(2000,24)
            for n,p in predictions.items():
                delta=cluster(y[j],[p[j],ref[j]],f[j])
                g=report[n]['groups']['primary']
                l=np.array([g['screens'][m]['0.1'][1] or 0 for m in months])
                rho=[]; overlap=[]
                for month in months:
                    mask=j&(t==month)
                    x=p[mask]; z=ref[mask]
                    if np.ptp(x)>0 and np.ptp(z)>0: rho.append(spearmanr(x,z).statistic)
                    count=int(np.ceil(len(x)/10))
                    def membership(scores):
                        edge=np.sort(scores)[-count]
                        return (scores>edge)+((scores==edge)*(count-sum(scores>edge))/sum(scores==edge))
                    overlap.append(np.minimum(membership(x),membership(z)).sum()/count)
                report[n].update(brier_ci=np.percentile(delta[:,0]-delta[:,1],[2.5,97.5]).tolist(),
                                 lift_ci=np.percentile(l[draws].mean(1),[2.5,97.5]).tolist(),
                                 rho=float(np.mean(rho)) if rho else None,overlap=float(np.mean(overlap)))
            ev={r['id']:r['event_offsets'] for r in pq.read_table(PROC/'company_outcomes.parquet',columns=['id','event_offsets'],
                filters=[('id','in',[r['id'] for r in rows]),('horizon','=',24)]).to_pylist()}
            events=[ev[r['id']] for r in rows]
            for n in ['M5','M3','M6']+MAIN:
                target=dest/(n+'-policy.json')
                if not target.exists():
                    target.write_text(json.dumps(policy(rows,docs,ids,predictions[n],events)))
        (dest/f'eval{fold}.json').write_text(json.dumps(report,allow_nan=False))
        print(fold,[(n,round(a['groups']['primary']['brier'],5)) for n,a in report.items()],flush=True)


if __name__=='__main__':
    run()
