"""Fixed paired development contrasts. No refitting or label-derived predictors."""
from .phase4c import *


def interval(a):
    return [float(np.nanmean(a)),*np.nanpercentile(a,[2.5,97.5]).tolist()]


def paired(y,t,p,q,g,h):
    rng=np.random.default_rng(SEED)
    m,ix=np.unique(t,return_inverse=True)
    n=len(m)
    firm=rng.integers(len(y),size=(2000,len(y)))
    draws=(rng.integers(n,size=(2000,n//3,1))+np.arange(3))%n
    block=draws.reshape(2000,n)
    out={}
    def loss(x):
        return -np.log(np.clip(np.where(y,x,1-x),1e-12,1))
    for k,d in [('brier',(p-y)**2-(q-y)**2),('loss',loss(p)-loss(q))]:
        out[k]=[d.mean(),*interval(d[firm].mean(axis=1))[1:]]
        sums=np.bincount(ix,weights=d)
        out[k+'Time']=[d.mean(),*interval(sums[block].sum(axis=1)/np.bincount(ix)[block].sum(axis=1))[1:]]
    for j,k in enumerate(['precision','lift']):
        def values(a):
            return np.asarray([a['screens'][s]['0.1'][j] for s in m],float)
        d=values(g)-values(h)
        out[k]=[np.nanmean(d),*interval(np.nanmean(d[block],axis=1))[1:]]
    return out


def run():
    start=clock()
    docs=source()
    data=json.loads((BANK/'features.json').read_text())
    result={}
    for fold in ('0','2016','2017','2018'):
        ti,vi=D['blocks'][fold]
        check_split(ti,vi)
        f,t,y=[np.array([R[i][k] for i in vi]) for k in ('firm','origin','y')]
        j=primary(vi,docs)
        assert len(set(f[j]))==sum(j)
        fy=np.array([data[i]['cal']['fy'] for i in vi])
        freq=Counter(R[i]['firm'] for i in ti)
        masks=dict(primary=j,all=np.ones(len(j),bool),emerging=np.array([cohort(i) for i in vi]),
                   unseen=~np.isin(f,list(freq)),nonprolific=~np.isin(f,[a for a,b in freq.most_common(int(np.ceil(len(freq)*.01)))]),
                   inactive=j & np.array([all(R[i]['0'][k]==0 for k in ('i_n','ii_n','direct_n')) for i in vi]),
                   mapped=j & np.array([data[i]['ex']['origin'][1]==1 for i in vi]),
                   unavailable=j & np.array([not docs[i]['safe'] for i in vi]),
                   unsupported=j & np.array([data[i]['ex']['origin'][1]!=1 for i in vi]),
                   sparse=j & np.array([data[i]['peers']['0']['prices'][1] is None for i in vi]))
        masks.update({f'omit{v}':j&(fy!=v) for v in np.unique(fy)})
        pr={n:np.asarray(p) for n,p in reference(fold)}
        for n in (CORE | (CHECK if fold=='0' else {})):
            pr[n]=np.array(json.loads((RUN/f'{fold}-{n}.json').read_text())['p'])
        metrics_by_name={}
        for n,p in pr.items():
            metrics_by_name[n]={k:measured(y[h],p[h],f[h],t[h]) for k,h in masks.items()
                                if (fold=='0' or k=='primary') and h.any()}
        comparisons={}
        pairs=[(n,r) for n in pr for r in ['M5','M10'] if n!=r]
        pairs.extend([('M16','M11'),('M17','M10'),('M18','M17')])
        if fold=='0':
            pairs.extend([('Position','M17'),('NoTiming','Position'),('M18','NoTiming'),('WithBudget','M18'),
                          ('M15','National'),('DeptBudget','Dept'),('Latent','M9'),('M14','Fiscal')])
        for n,r in dict.fromkeys(pairs):
            comparisons[n+'-'+r]=paired(y[j],t[j],pr[n][j],pr[r][j],metrics_by_name[n]['primary'],metrics_by_name[r]['primary'])
        coverage=[]
        frozen=peer_features(docs,fold)['rows']
        for year in sorted(set(s[:4] for s in t)):
            subset=[i for i in vi if R[i]['origin'].startswith(year)]
            for lag in ['frozen','0','1','3','6']:
                records=[frozen[i] if lag=='frozen' else data[i]['peers'][lag] for i in subset]
                counts=[sum(r['prices'][k]!=None for r in records) for k in range(3)]
                counts.extend([sum(r['sim'][0]!=None for r in records),sum(r['density'][0]!=None for r in records)])
                if lag!='frozen':
                    counts.extend(np.median([r['counts'] for r in records],axis=0).tolist())
                    counts.extend([sum(r[k][1]!=None for r in records) for k in ('area','activity','technology')])
                    counts.append(sum(r['near']>0 for r in records))
                coverage.append([year,lag,len(records),*counts])
        result[fold]=dict(metrics=metrics_by_name,comparisons=comparisons,coverage=coverage,
                          years=[sorted(set(data[i]['cal']['fy'] for i in ids)) for ids in (ti,vi)])
        if fold=='0':
            result[fold]['mapping']={}
            for k in ['origin','count','recent','value']:
                v=np.array([data[i]['ex'][k][1] for i in vi],float)
                result[fold]['mapping'][k]=[np.isfinite(v).sum(),np.nanmean(v),sum(v==1),sum(v[j]==1)]
            result[fold]['stability']={}
            for n,r in [('M17','M10'),('M16','M11'),('M14','M5'),('M15','M5')]:
                a=[]
                for month in np.unique(t[j]):
                    h=j&(t==month)
                    if min(np.ptp(pr[n][h]),np.ptp(pr[r][h]))>0:
                        a.append(spearmanr(pr[n][h],pr[r][h]).statistic)
                result[fold]['stability'][n]=np.mean(a)
        print(fold,flush=True)
    save(RUN/'analysis.json',dict(folds=result,seconds=clock()-start,source=digest(Path(__file__))))


if __name__=='__main__':
    run()
