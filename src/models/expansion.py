"""Maturity-safe 5B.2 backtests. Cached 5A data only used in later comparisons."""
from .nonlinear import make,prob,prep,transform,threadpool_limits
from .fit import baseline,predict,train,weights,design
from ..features.early_history import *

FILE=HOME/'experiment.json'
CANDIDATES=['M1freq','M3','M5','M20','M22']
DRIVERS=['extended','recent','seven']
YEARS=list(range(2012,2019))


def directory5():
    path=HOME/hashlib.sha256((digest(FILE)+digest(Path(__file__))+digest(Path('src/models/nonlinear.py'))).encode()).hexdigest()[:12]
    path.mkdir(exist_ok=True)
    return path


def load():
    d=json.loads(FILE.read_text())
    assert digest(HOME/'bank.json')==d['input']
    assert digest(Path('src/features/early_peers.py'))==d['code']
    rows=d['rows']
    assert all('2007'<=r['origin']<'2019' for r in rows)
    return rows


def partition(rows,year,mode):
    if year not in YEARS or mode not in DRIVERS:raise ValueError('development only')
    start='2007' if mode=='extended' else '2011'
    cut=date(year,1,31)
    ti=[i for i,r in enumerate(rows) if r['origin']>=start and deadline(date.fromisoformat(r['origin']),30)<cut]
    vi=[i for i,r in enumerate(rows) if r['origin'][:4]==str(year)]
    if len({rows[i]['origin'] for i in ti})<24 or len({rows[i]['firm'] for i in ti})<200 or len({rows[i]['y'] for i in ti})<2:
        raise ValueError('insufficient mature support')
    return ti,vi


def blocks(rows,ti,vi,width):
    ix=ti+vi
    a=[rows[i][width] for i in ix]
    x=design(a,COLS,COLS)
    levels=sorted({rows[i]['branch'] for i in ti})
    extra=np.array([rows[i]['extra']+[int(rows[i]['branch']==b) for b in levels] for i in ix],float)
    z=np.hstack([x,extra])
    return a,x,z


def latency(fn):
    for _ in range(3):fn()
    vals=[]
    for _ in range(21):
        t=clock()
        fn()
        vals.append(1000*(clock()-t))
    return np.percentile(vals,[50,95,99]).tolist()


def fit(rows,year,mode):
    dest=directory5()/f'{year}-{mode}.json'
    if dest.exists():return
    tic,cpu=clock(),time.process_time()
    ti,vi=partition(rows,year,mode)
    a,x,z=blocks(rows,ti,vi,'84' if mode=='seven' else '36')
    count=len(ti)
    y=np.array([rows[i]['y'] for i in ti])
    w=weights([rows[i]['firm'] for i in ti])
    result={}
    for n in CANDIDATES:
        start=clock()
        if n=='M1freq':
            model=baseline(a[:count],y,w,n)
            fn=lambda v:predict(model,v)
            v=a[count:]
        elif n in ('M3','M5'):
            mat=x[:,:16] if n=='M3' else x
            model,_,ok=train(mat[:count],y,w,.1,.5 if n=='M5' else 0)
            if not ok:raise RuntimeError('convergence')
            fn=lambda v:prob(model,v)
            v=mat[count:]
        else:
            pre=prep(n,'base',z[:count])
            q=transform(pre,z[:count])
            model=make(n,False,SEED,q,[]).fit(q,y,sample_weight=w)
            fn=lambda v:prob(model,transform(pre,v))
            v=z[count:]
        elapsed=clock()-start
        p=fn(v)
        assert np.all((0<=p)&(p<=1)) and len(p)==len(vi)
        tick=clock()
        np.testing.assert_allclose(fn(v),p,rtol=1e-10,atol=1e-12)
        result[n]=dict(p=p.tolist(),fit=elapsed,batch=clock()-tick,ms=latency(lambda:fn(v[:1])))
    save(dest,dict(models=result,ti=ti,vi=vi,seconds=clock()-tic,cpu=time.process_time()-cpu,peak=peak()))
    print(year,mode,flush=True)


@threadpool_limits.wrap(limits=1)
def run():
    rows=load()
    for year in YEARS:
        for mode in DRIVERS if year>=2016 else ['extended']:
            fit(rows,year,mode)


if __name__=='__main__':
    run()
