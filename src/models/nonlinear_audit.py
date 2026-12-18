"""Warm replay, grouped permutation, ICE and XGB checkpoints."""
from .nonlinear_eval import *


def timing(fn):
    for _ in range(5): fn()
    a=[]
    for _ in range(21):
        tick=clock()
        fn()
        a.append((clock()-tick)*1000)
    return np.percentile(a,[50,95,99]).tolist()


def audit(n,kind):
    job=('0',n,kind,'base')
    path=STORE/f'audit-{n}-{kind}.json'
    if path.exists(): return
    a=load5(job)
    names,pre,m=pickle.loads((STORE/(key(job)+'.pkl')).read_bytes())
    x,v,_=matrix('0',kind)
    ti,vi=D['blocks']['0']
    y,f,t=arrays(vi)
    j=primary(vi,DOC)
    z=transform(pre,v)
    np.testing.assert_allclose(prob(m,z),a['p'],atol=1e-12,rtol=1e-10)
    if kind=='D':
        tf,sv=[pickle.loads((directory()/f'0_pool_{k}.pkl').read_bytes())[1] for k in ('safe','svd25')]
    def full(b):
        r=v[:b].copy()
        if kind=='D':
            r[:,-36:-11]=sv.transform(tf.transform([DOC[i]['safe'] for i in vi[:b]]))
        return prob(m,transform(pre,r))
    out={}
    for b in [1,10,100,1000]:
        np.testing.assert_allclose(full(b),a['p'][:b],atol=1e-9)
        out[str(b)]=[timing(lambda:prob(m,z[:b])),timing(lambda:full(b))]
    if kind=='C':
        rng=np.random.default_rng(SEED)
        baseline=np.mean((np.array(a['p'])[j]-y[j])**2)
        blocks=dict(calendar=[0,1,2,31],history=[*range(3,26)],award=list(range(26,31)),
                    peers=list(range(32,41)),component=list(range(41,len(names))))
        blocks.update({k:[names.index(k)] for k in ['amount','p24','trend_month','ii_n','count24','area']})
        imp={}
        for k,cols in blocks.items():
            vals=[]
            for _ in range(5):
                q=v[j].copy()
                q[:,cols]=q[rng.permutation(len(q))][:,cols]
                vals.append(np.mean((prob(m,transform(pre,q))-y[j])**2)-baseline)
            imp[k]=np.mean(vals)
        out['importance']=imp
        out['native']=sorted(zip(names,getattr(m,'feature_importances_',[])),key=lambda p:-p[1])[:5]
        k=names.index('p24')
        grid=np.nanpercentile(x[:,k],np.linspace(5,95,13))
        ice=[]
        for value in grid:
            q=v[j].copy()
            q[:,k]=value
            ice.append(prob(m,transform(pre,q)))
        out['ice']=np.array(ice).T.tolist()
        out['grid']=grid.tolist()
        if n=='M25':
            idx=next(i for i,term in enumerate(m.terms) if term.feature==k)
            q=np.tile(np.nanmedian(x,axis=0),(len(grid),1))
            q[:,k]=grid
            effect,ci=m.partial_dependence(term=idx,X=transform(pre,q),width=.95)
            out['smooth']=[effect.tolist(),*ci.T.tolist()]
        if n=='M23':
            out['learning']=[]
            for b in [10,25,50,75,100]:
                def score(mat,ids):
                    pred=m.predict_proba(transform(pre,mat),iteration_range=(0,b))[:,1]
                    a,f,_=arrays(ids)
                    return np.average((pred-a)**2,weights=weights(f))
                out['learning'].append([b,score(x,ti),score(v,vi)])
    save(path,out)
    print(n,kind,flush=True)


@threadpool_limits.wrap(limits=1)
def run():
    for n in NAMES: audit(n,'C')
    for n in NAMES[2:5]: audit(n,'D')


if __name__=='__main__':
    run()
