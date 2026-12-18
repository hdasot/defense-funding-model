"""5B.1 training-only policies. No assessment signal enters weights."""
from .nonlinear_eval import *
from .phase4c_stats import paired
from ..features.dynamic_peers import month

MODELS=['M3','M5','M20','M22']
YEARS=FOLDS[1:]
STRATS='expand roll24 roll36 roll48 roll60 half12 half24 half36 half60 firm24 component'.split()
ROOT5=Path('artifacts/5b1')/hashlib.sha256((HASH+digest(Path('configs/phase5b1.md'))+digest(Path(__file__))).encode()).hexdigest()[:16]
ROOT5.mkdir(parents=True,exist_ok=True)


def broad(k):
    return k if k in ('Army','Air Force','Navy') else 'Other'


def ess(w):
    return w.sum()**2/(w@w)


def strategy(age,f,br,k):
    mask=np.ones(len(f),bool)
    if k.startswith('roll'):
        window=int(k[4:])
        if age.max()+1<window: return None
        mask=age<window
    w=weights(f[mask])
    if k.startswith('half'): w=np.exp2(-age[mask]/int(k[4:]))
    if k=='firm24': w*=np.exp2(-age[mask]/24)
    if k=='component':
        sums={b:w[br==b].sum() for b in set(br)}
        w=w/np.array([sums[b] for b in br])
    return mask,w/w.mean()


def cached(fold):
    p=predictions(fold)
    if fold!='0':
        p['M3']=np.array(json.loads((OLD/f'{fold}_0_M3_1_0.1_0.json').read_text())['predictions'])
    return p


def train5(fold):
    ti,vi=D['blocks'][fold]
    check_split(ti,vi)
    y,f,t=arrays(ti)
    dates=np.array([month(date.fromisoformat(x)) for x in t])
    br=np.array([broad(R[i]['branch']) for i in ti])
    ref=cached(fold)
    for k in STRATS:
        result=strategy(dates.max()-dates,f,br,k)
        if result is None: continue
        h,w=result
        assert ess(w)>=200 and len(set(y[h]))==2
        for n,kind in zip(MODELS,['A','B','C','C']):
            dest=ROOT5/f'{fold}-{n}-{k}.json'
            if dest.exists(): continue
            x,v,names=matrix(fold,kind)
            x=x[h]
            tick,cpu=clock(),time.process_time()
            if k=='expand':
                p=ref[n]
            elif n in ('M3','M5'):
                clf,_,ok=train(x,y[h],w,.1,.5 if n=='M5' else 0)
                assert ok
                p=prob(clf,v)
            else:
                pre=prep(n,'base',x)
                z=transform(pre,x)
                clf=make(n,False,SEED,z,names).fit(z,y[h],sample_weight=w)
                p=prob(clf,transform(pre,v))
            save(dest,dict(n=h.sum(),firms=len(set(f[h])),ess=ess(w),seconds=clock()-tick,
                 cpu=time.process_time()-cpu,peak=peak(),p=p.tolist(),start=min(t[h]),end=max(t[h])))
        print(fold,k,flush=True)


def timed(name,fn):
    dest=ROOT5/(name+'.json')
    if dest.exists(): return
    start,cpu=clock(),time.process_time()
    result=fn()
    save(dest,dict(seconds=clock()-start,cpu=time.process_time()-cpu,peak=peak(),result=result))


@threadpool_limits.wrap(limits=1)
def run():
    for fold in YEARS: timed('fit'+fold,lambda:train5(fold))


if __name__=='__main__':
    run()
