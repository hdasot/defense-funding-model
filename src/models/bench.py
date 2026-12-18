"""Reconstitute sklearn inference from local coefficients, without opening pickles."""
from .evaluate import *
from scipy.stats import rankdata


def cluster(y,p,f,seed=SEED):
    _,i=np.unique(f,return_inverse=True)
    loss=np.array([np.bincount(i,weights=(y-v)**2)/np.bincount(i) for v in p])
    rng=np.random.default_rng(seed)
    return np.vstack([loss[:,rng.integers(loss.shape[1],size=(100,loss.shape[1]))].mean(2).T for _ in range(10)])


def load(m,tr,va):
    cols=m['cols']
    y=np.array([r['y'] for r in tr])
    w=weights([r['firm'] for r in tr]) if m['balanced'] else np.ones(len(tr))
    lag=m['lag']
    if not cols:
        model=baseline([r[lag] for r in tr],y,w,m['name'])
        return lambda rows,l=lag:predict(model,[r[l] for r in rows])
    x=design([r[lag] for r in tr],cols,cols)
    pipe=make_pipeline(SimpleImputer(strategy='median',add_indicator=True,keep_empty_features=True),StandardScaler())
    z=pipe.fit_transform(x)
    est=LogisticRegression()
    est.coef_=np.array([list(m['coef'].values())])
    est.intercept_=np.array([m['intercept']])
    est.classes_=np.array([0,1])
    est.n_features_in_=z.shape[1]
    def score(rows,l=lag):
        return est.predict_proba(pipe.transform(design([r[l] for r in rows],cols,cols)))[:,1]
    return score


def run():
    d,out=setup()
    summary=json.loads((out/'evaluation/summary.json').read_text())
    fixed=[m for m in summary.values() if m['fold']==m['lag']=='0' and m['ok']]
    best={n:min((m for m in fixed if m['name']==n),key=lambda m:m['all']['brier']) for n in sorted(set(m['name'] for m in fixed))}
    tr,va=[[d['rows'][i] for i in g] for g in d['blocks']['0']]
    f=np.array([r['firm'] for r in va])
    y=np.array([r['y'] for r in va])
    c=np.array([r['0']['cohort'] for r in va])
    t=np.array([r['origin'] for r in va])
    info={}
    preds={}
    for name,m in best.items():
        score=load(m,tr,va)
        tick=clock()
        p=preds[name]=score(va)
        cold=clock()-tick
        np.testing.assert_allclose(p,json.loads((out/(m['tag']+'.json')).read_text())['predictions'],atol=1e-10)
        latency={}
        for n in [1,10,100,1000]:
            batch=va[:n]
            for _ in range(4): score(batch)
            times=[]
            for _ in range(101):
                tick=clock()
                score(batch)
                times.append((clock()-tick)*1000)
            latency[n]=np.percentile(times,[50,95,99]).tolist()
        info[name]=dict(tag=m['tag'],first_batch=cold,ms=latency,throughput=1e6/latency[1000][0])
        if name in ('M3','M4','M5','M6','M1freq'):
            delays={}
            for l in ('1','3','6','slow'):
                q=score(va,l)
                e=evaluate(va,tr,q,l)['all']
                delays[l]=dict(brier=e['brier'],ece=e['ece'],lift=e['lift'],mad=np.abs(q-p).mean(),
                   rho=np.mean([spearmanr(q[t==month],p[t==month]).statistic for month in set(t)]))
            info[name]['shift']=delays
    tick=clock()
    names=['M1freq','M3','M4','M5','M6']
    ci={}
    for group,j in [('all',np.ones(len(y),bool)),('emerging',c=='emerging'),
                    ('unseen',~np.isin(f,[r['firm'] for r in tr]))]:
        draws=cluster(y[j],[preds[n][j] for n in names],f[j])
        intervals={n:np.percentile(draws[:,k],[2.5,97.5]).tolist() for k,n in enumerate(names)}
        for a,b in [(3,0),(3,1),(2,1),(4,3)]:
            intervals[names[a]+'-'+names[b]]=np.percentile(draws[:,a]-draws[:,b],[2.5,97.5]).tolist()
        ci[group]=intervals
    report=dict(models=info,ci=ci,bootstrap_s=clock()-tick,search_s=sum(m['seconds'] for m in summary.values()))
    (out/'bench.json').write_text(json.dumps(report,allow_nan=False))
    print(report['bootstrap_s'],report['search_s'],ci['all'],ci['emerging']['M5-M1freq'])


if __name__=='__main__':
    run()
