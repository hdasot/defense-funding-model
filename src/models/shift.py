"""Development-only drift statistics and grouped domain estimation."""
from .temporal_eval import *
from ..features.dynamic_peers import AWARDS,IDS
from ..company import prepare,reliable
from scipy.stats import wasserstein_distance,ks_2samp
from scipy.special import rel_entr
from sklearn.metrics import balanced_accuracy_score
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.preprocessing import normalize

PAIRS=[('t'+k,k) for k in FOLDS]+[('2016','2017'),('2017','2018'),('2016','2018')]
SETS={s:np.array(D['blocks'][k][int(s==k)]) for k in FOLDS for s in [k,'t'+k]}
NUM='amount realAmount priorUSD priorMean priorI priorII recency tenure frequency hhi words similarity p24 reference duration'.split()
CAT='branch experience topic solicitation missing frequencyBand semantic'.split()


def kl(p,q):
    return rel_entr(p,q).sum()


def js(p,q):
    mid=(p+q)/2
    return (kl(p,mid)+kl(q,mid))/2


def edges(a,bins):
    x=a[np.isfinite(a)]
    if not len(x): return np.array([])
    if len(np.unique(x))<=bins:
        return np.unique(np.r_[x,np.nextafter(x,np.inf)])
    return np.unique(np.quantile(x,np.arange(1,bins)/bins))


def hist(a,b,bins=10,cat=False):
    if cat:
        levels=Counter(a)
        def encode(v):
            return ['new' if k not in levels else 'rare' if levels[k]<5 and k!='NA' else 'v'+k for k in v]
        u,v=encode(a),encode(b)
        labels=sorted(set(u+v))
        return [np.array([labels.index(k) for k in x]) for x in [u,v]]
    e=edges(a,bins)
    return [np.where(np.isfinite(x),np.searchsorted(e,x,side='right'),len(e)+1) for x in [a,b]]


def psi(a,b,w,z):
    n=int(max(max(a),max(b)))+1
    p,q=[np.bincount(x,weights=y,minlength=n)+.5 for x,y in [(a,w),(b,z)]]
    p/=p.sum()
    q/=q.sum()
    return ((p-q)*np.log(p/q)).sum()


def distances(a,b,w,z,cat):
    u,v=hist(a,b,cat=cat)
    results=[len(a),len(b),psi(u,v,None,None),psi(u,v,w,z),psi(*hist(a,b,5,cat),None,None)]
    if cat:
        _,idx=np.unique(np.r_[a,b],return_inverse=True)
        p,q=[np.bincount(i,minlength=max(idx)+1)/len(i) for i in [idx[:len(a)],idx[len(a):]]]
        return results+[js(p,q)]
    x,y=[v[np.isfinite(v)] for v in [a,b]]
    results+=[1-len(x)/len(a),1-len(y)/len(b)]
    if min(len(x),len(y))==0: return results+[None]*9
    d=wasserstein_distance(x,y)
    return results+[ks_2samp(x,y,method='asymp').statistic,d,d/x.std() if x.std()>0 else None,
                    *np.percentile(x,[10,50,90]),*np.percentile(y,[10,50,90])]


def early():
    fields=['Company','Branch','Phase','UEI','Duns','Award Year','start','end','Award Amount','Abstract','Topic Code','Contract','Award Title','Agency','Program']
    rows=pq.read_table(AWARDS,columns=fields,filters=[('Award Year','in',[str(i) for i in range(2004,2011)])]).to_pylist()
    rows=[r for r in rows if r['Program']=='SBIR' and 'Defense' in r['Agency']]
    origins,_,_,audit=prepare(rows)
    result=[]
    for year in range(2004,2011):
        group=[r for r in rows if r['Phase']=='Phase I' and int(r['Award Year'])==year]
        pairs={(f,eom(t)) for f,t,i,k in origins if t.year==year}
        result.append([year,len(group),sum(reliable(r) for r in group),
                       *[sum(bool(r[k]) for r in group) for k in ['UEI','Duns','Abstract','Topic Code','Branch']],
                       len(pairs),len({k for k,t in pairs}),np.median([float(r['Award Amount']) for r in group])])
    return dict(rows=result,reasons=Counter(r['reason'] for r in audit),
                firms=len({f for f,t,i,k in origins if t.year<=2010}),late=len({f for f,t,i,k in origins if 2007<=t.year<=2010}))


def build():
    offsets=pq.read_table(IDS,columns=['offsets']).take([r['id'] for r in R])['offsets'].to_pylist()
    keys=sorted(set(chain.from_iterable(offsets)))
    raw=dict(zip(keys,pq.read_table(AWARDS,columns=['UEI','Duns','Solicitation Number','start','end']).take(keys).to_pylist()))
    index=gov.deflator()
    tf=pickle.loads((directory()/'0_pool_safe.pkl').read_bytes())[1]
    sv=pickle.loads((directory()/'0_pool_svd25.pkl').read_bytes())[1]
    text=[d['safe'] for d in DOC]
    latent=sv.transform(tf.transform(text))
    terms=set(tf.vocabulary_)
    records=[]
    for i,(r,d) in enumerate(zip(R,DOC)):
        a=[raw[k] for k in offsets[i]]
        t=date.fromisoformat(r['origin'])
        h=r['0']
        peer=DATA[i]['peers']['0']
        duration=[(q['end']-q['start']).days for q in a if q['end']]
        words=d['safe'].split()
        records.append(dict(amount=d['amount'],realAmount=d['amount']*index[2018]/index[gov.fiscal(t)],
            priorUSD=h['usd'],priorMean=h['mean_usd'],priorI=h['i_n'],priorII=h['ii_n'],recency=h['last_i_days'],
            tenure=h['active_fy'],frequency=h['n_12'],hhi=h['count_hhi'],words=d['style'][1],
            similarity=peer['sim'][0],p24=peer['prices'][1],reference=peer['counts'][1],
            duration=np.median(duration) if duration else None,branch=r['branch'],experience=h['cohort'],
            topic='|'.join(d['topics']) or 'NA',solicitation='|'.join(sorted({q['Solicitation Number'] for q in a if q['Solicitation Number']})) or 'NA',
            missing='text' if not words else 'peer' if peer['prices'][1]==None else 'available',
            frequencyBand=str(min(3,h['n_12'])),semantic=str(np.argmax(abs(latent[i,1:]))) if words else 'NA',
            uei=any(not q['UEI'] for q in a),duns=any(not q['Duns'] for q in a),
            generic=not words or len(words)<30 or d['flags']['admin'],
            vocab=sum(w in terms for w in words)/len(words) if words else None))
    return records


def groups(ix,train):
    y,f,t=arrays(ix)
    masks=dict(all=np.ones(len(ix),bool),first=primary(ix,DOC),emerging=np.array([cohort(i) for i in ix]),
        established=np.array([R[i]['0']['cohort']=='established' for i in ix]),unseen=~np.isin(f,arrays(train)[1]))
    return {k:ix[v] for k,v in masks.items() if v.any()}


def profile(ix,rec):
    y,f,t=arrays(ix)
    firms,idx=np.unique(f,return_inverse=True)
    samples=np.random.default_rng(SEED).integers(len(firms),size=(500,len(firms)))
    rates=np.bincount(idx,weights=y)[samples].sum(1)/np.bincount(idx)[samples].sum(1)
    x=np.array([[rec[i][k] for k in NUM] for i in ix],float)
    values=[]
    for k in NUM+['uei','duns','generic','vocab']:
        v=np.array([rec[i][k] for i in ix],float)
        values.append(np.nanmean(v) if np.isfinite(v).any() else None)
    return [len(ix),len(firms),len(ix)/len(firms),y.sum(),y.mean(),*np.percentile(rates,[2.5,97.5]),
            np.median(x[:,0]),np.isnan(x).mean(),*values]


def profiles(rec):
    stats=[]
    shifts=[]
    for k,ix in SETS.items():
        for g,h in groups(ix,SETS['t'+k.lstrip('t')]).items():
            stats.append([k,g,*profile(h,rec)])
    for first,last in PAIRS:
        for group in ['all','first','positive','negative']:
            def sub(k):
                ix=SETS[k]
                if group=='all':return ix
                h=ix[primary(ix,DOC)]
                return h if group=='first' else h[arrays(h)[0]==int(group=='positive')]
            a,b=sub(first),sub(last)
            w,z=[weights(arrays(v)[1]) for v in [a,b]]
            for k in NUM+CAT:
                x,y=[np.asarray([rec[i][k] for i in v],str if k in CAT else float) for v in [a,b]]
                shifts.append([first,last,group,k,*distances(x,y,w,z,k in CAT)])
    return dict(profiles=stats,shifts=shifts)


if __name__=='__main__':
    timed('raw',build)
    timed('early',early)
    timed('profiles',lambda:profiles(json.loads((ROOT5/'raw.json').read_text())['result']))
