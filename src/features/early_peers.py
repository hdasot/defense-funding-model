"""Build strictly previous 36-month references including the 2004-06 warmup."""
from .early_history import *


def span(dates,m):
    return slice(dates.searchsorted(m-36),dates.searchsorted(m))


def run():
    target=HOME/'experiment.json'
    if target.exists():return
    start,cpu=clock(),time.process_time()
    data=json.loads((HOME/'bank.json').read_text())['rows']
    dates=np.array([month(date.fromisoformat(r['origin'])) for r in data])
    assert np.all(np.diff(dates)>=0) and dates.max()<=month(LAST)
    def encode(k):
        d={}
        return np.array([d.setdefault(r[k],len(d)) for r in data])
    f,b,s,a=map(encode,['firm','branch','safe','abstract'])
    v=np.array([r['amount'] for r in data])
    mat=HashingVectorizer(n_features=2**18,alternate_sign=False,stop_words='english').transform([r['safe'] for r in data])
    present=np.diff(mat.indptr)>0
    result=[]
    seen=set()
    modern=set()
    for m in np.unique(dates):
        if m<month(START):continue
        h=span(dates,m)
        ix=np.flatnonzero(dates==m)
        sims=(mat[ix]@mat[h].T).toarray()
        for i,sim in zip(ix,sims):
            r=data[i]
            first=f[i] not in seen
            first_modern=f[i] not in modern
            seen.add(f[i])
            if m>=month(date(2011,1,31)):modern.add(f[i])
            if r['y'] is None:continue
            mask=(f[h]!=f[i]) & present[h] & (s[h]!=s[i])
            if r['abstract']:mask&=a[h]!=a[i]
            p=summarize(m-dates[h],f[h],b[h]==b[i],v[h],sim,mask,v[i],present[i],0)
            r['extra']=[np.log1p(v[i]),*r['structure'],*p['prices'],p['counts'][1],
                        *p['activity'],p['area'][1],*p['technology']]
            r.update(first=first,modern=first_modern)
            for key in ['safe','abstract','structure']:del r[key]
            result.append(r)
    save(target,dict(rows=result,seconds=clock()-start,cpu=time.process_time()-cpu,peak=peak(),
                     input=digest(HOME/'bank.json'),code=digest(Path(__file__))))
    print(len(result),flush=True)


if __name__=='__main__':
    run()
