"""Secondary no-decay row control to disentangle frequency from age."""
from .temporal_focus import *


def control(fold):
    ti,vi=D['blocks'][fold]
    check_split(ti,vi)
    y,f,t=arrays(ti)
    ix=np.array(vi)[primary(vi,DOC)]
    j=primary(vi,DOC)
    reference=cached(fold)
    results={}
    for n,kind in zip(MODELS,['A','B','C','C']):
        x,v,names=matrix(fold,kind)
        start=clock()
        if fold=='2017':
            assert ti==D['blocks']['0'][0]
            lookup={i:k for k,i in enumerate(D['blocks']['0'][1])}
            if n in ('M3','M5'):
                ratio='0' if n=='M3' else '0.5'
                scores=json.loads((OLD/f'0_0_{n}_0_0.1_{ratio}.json').read_text())['predictions']
            else:
                scores=load5(('0',n,'C','row'))['p']
            p=np.array([scores[lookup[i]] for i in vi])
        elif n in ('M3','M5'):
            clf,_,ok=train(x,y,np.ones(len(y)),.1,.5 if n=='M5' else 0)
            assert ok
            p=prob(clf,v)
        else:
            pre=prep(n,'base',x)
            z=transform(pre,x)
            clf=make(n,False,SEED,z,names).fit(z,y,sample_weight=np.ones(len(y)))
            p=prob(clf,transform(pre,v))
        seconds=clock()-start
        g=score(ix,p[j])
        a,b,c=arrays(vi)
        unseen=~np.isin(b,f)
        results[n+'-row']=dict(n=len(y),firms=len(set(f)),ess=len(y),seconds=seconds,
            primary=compact(g),all=compact(score(vi,p)),obs=compact(metrics(a,p,np.ones(len(a)))),
            unseen=compact(score(np.array(vi)[unseen],p[unseen])),once=once(vi,p),p=p.tolist(),
            delta=paired(a[j],c[j],p[j],reference[n][j],g,score(ix,reference[n][j])))
    return results


if __name__=='__main__':
    with threadpool_limits(limits=1):
        for year in ['2017','2016','2018']:
            timed('control'+year,lambda:control(year))
