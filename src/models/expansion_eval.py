"""Compare training history and lookback on the same evaluation companies."""
from .expansion import *
from .nonlinear_eval import calc
from .screening import select,evaluate_lists
from scipy.special import logit,expit
from scipy.optimize import brentq
from scipy.stats import spearmanr


def read(p):
    return json.loads(p.read_text())


def indicators(rows,width,first='first'):
    em=np.array([r[width]['cohort']=='emerging' for r in rows])
    return dict(all=np.ones(len(rows),bool),emerging=em,discovery=em&np.array([r[first] for r in rows]),
                established=np.array([r[width]['cohort']=='established' for r in rows]))


def calibration(y,p,w):
    if len(set(y))<2:return None
    z=logit(np.clip(p,1e-12,1-1e-12))
    return brentq(lambda b:w@(expit(z+b)-y),-60,60)


def scores(rows,p):
    y,f,t=[np.array([r[k] for r in rows]) for k in ['y','firm','origin']]
    g=calc(y,f,t,p)
    g['citl']=calibration(y,p,weights(f))
    return g


def policies(rows,p):
    months=defaultdict(list)
    for i,(r,q) in enumerate(zip(rows,p)):
        months[r['origin']].append((r['firm'],q,r['first'],i))
    months={month(date.fromisoformat(k)):v for k,v in months.items()}
    total=len({r['firm'] for r in rows})
    ties=any(len({q for f,q,a,i in v})!=len(v) for v in months.values())
    out={}
    for k in ['monthly','once','cooldown']:
        simulations=[]
        for seed in range(SEED,SEED+(100 if ties else 1)):
            lists=select(months,k,seed)
            simulations.append(evaluate_lists(lists,rows,total))
        out[k]=np.mean(simulations,axis=0).tolist()
    return out


def comparisons(rows,p,q):
    y,f,t=[np.array([r[k] for r in rows]) for k in ['y','firm','origin']]
    rng=np.random.default_rng(SEED)
    firms,idx=np.unique(f,return_inverse=True)
    dif=np.bincount(idx,weights=(p-y)**2-(q-y)**2)/np.bincount(idx)
    sampled=dif[rng.integers(len(firms),size=(2000,len(firms)))].mean(1)
    g,h=[scores(rows,z) for z in [p,q]]
    months=sorted(g['screens'])
    d=np.array([[(v['screens'][m]['0.1'][1] if v['screens'][m]['0.1'][1]!=None else np.nan) for m in months] for v in [g,h]])
    delta=d[0]-d[1]
    # Calendar draw retains entire populated months and gaps, including zero-event months.
    cal=np.full(12,np.nan)
    for m,z in zip(months,delta):cal[int(m[5:7])-1]=z
    blocks=((rng.integers(12,size=(2000,4,1))+np.arange(3))%12).reshape(2000,12)
    v=cal[blocks]
    samples=np.nanmean(v[np.isfinite(v).any(1)],axis=1)
    rho=spearmanr(p,q).statistic if min(np.ptp(p),np.ptp(q))>0 else None
    return [len(y),np.mean(abs(p-q)),rho if rho is None or np.isfinite(rho) else None,
            dif.mean(),*np.percentile(sampled,[2.5,97.5]),np.nanmean(delta),*np.percentile(samples,[2.5,97.5])]


def evaluate(year,rows):
    root=directory5()
    dest=root/f'evaluation{year}.json'
    if dest.exists():return
    start=clock()
    groups=[]
    picks=[]
    contrasts=[]
    sets={}
    windows=[]
    for mode in DRIVERS if year>=2016 else ['extended']:
        d=read(root/f'{year}-{mode}.json')
        ti,vi=partition(rows,year,mode)
        assert ti==d['ti'] and vi==d['vi']
        a=np.array([rows[i] for i in vi],object)
        sets[mode]={n:np.array(r['p']) for n,r in d['models'].items()}
        masks=indicators(a,'84' if mode=='seven' else '36')
        windows.append([year,mode,rows[ti[0]]['origin'],rows[ti[-1]]['origin'],len(ti),
                        len({rows[i]['firm'] for i in ti}),sum(rows[i]['y'] for i in ti),
                        a[0]['origin'],a[-1]['origin'],len(a)])
        for label,h in masks.items():
            for n,p in sets[mode].items():
                g=scores(a[h],p[h])
                groups.append([year,mode,n,label,*[g.get(k) for k in
                    'n firms hits rate mean brier loss roc ap citl slope precision10 pooled capture lift slots'.split()]])
                for k,v in policies(a[h],p[h]).items():
                    picks.append([year,mode,n,label,k,*v])
    if year>=2016:
        for name,left,right in [('older','extended','recent'),('lookback','recent','seven')]:
            for label,h in indicators(a,'36').items():
                for n,p in sets[left].items():
                    contrasts.append([year,name,n,label,*comparisons(a[h],p[h],sets[right][n][h])])
    save(dest,dict(groups=groups,picks=picks,contrasts=contrasts,windows=windows,seconds=clock()-start))


if __name__=='__main__':
    rows=load()
    for year in YEARS:
        evaluate(year,rows)
        print(year,flush=True)
