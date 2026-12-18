"""Development evaluation. All assessment weights are local to the evaluated group."""
from .fit import *
from sklearn.metrics import roc_auc_score, average_precision_score, precision_recall_curve, auc
from scipy.special import expit,logit
from scipy.stats import spearmanr
from itertools import groupby


def metrics(y,p,w):
    w=w/w.sum()
    q=np.clip(p,1e-12,1-1e-12)
    z=logit(q)
    r=dict(n=len(y),hits=int(y.sum()),mean=w@p,rate=w@y,brier=w@(y-p)**2,
           loss=-w@(y*np.log(q)+(1-y)*np.log1p(-q)))
    if len(set(y))==2:
        a,b,_=precision_recall_curve(y,p,sample_weight=w)
        r.update(roc=roc_auc_score(y,p,sample_weight=w),ap=average_precision_score(y,p,sample_weight=w),pr=auc(b,a))
        if np.ptp(p)>1e-10:
            x=np.c_[np.ones(len(p)),z]
            beta=np.zeros(2)
            for _ in range(40):
                mu=expit(x@beta)
                try:
                    step=np.linalg.solve(x.T@(x*(w*mu*(1-mu))[:,None]),x.T@(w*(y-mu)))
                except np.linalg.LinAlgError:
                    break
                beta+=step
                if max(abs(step))<1e-8:
                    r.update(offset=beta[0],slope=beta[1])
                    break
    bins=[]
    for j in range(10):
        i=np.minimum((p*10).astype(int),9)==j
        if i.any():
            a=w[i]/w[i].sum()
            bins.append([int(i.sum()),a@p[i],a@y[i],w[i].sum()])
    r.update(curve=bins,ece=sum(abs(a-b)*mass for n,a,b,mass in bins))
    h=p>=.5
    tn,fp,fn,tp=np.bincount(2*y+h,weights=w,minlength=4)
    r.update(matrix=[tn,fp,fn,tp],accuracy=tp+tn)
    if tp+fp: r['precision']=tp/(tp+fp)
    if tp+fn: r['recall']=tp/(tp+fn)
    if tn+fp: r['specificity']=tn/(tn+fp)
    if tp+fn and tn+fp: r['balanced_accuracy']=(r['recall']+r['specificity'])/2
    if 2*tp+fp+fn: r['f1']=2*tp/(2*tp+fp+fn)
    return r


def screen(y,p,firms,dates):
    # One company per month. Earliest ordinal breaks duplicate company rows.
    periods={}
    for i,(f,t) in enumerate(zip(firms,dates)):
        periods.setdefault(t,{ }).setdefault(f,i)
    result={}
    for month,ids in periods.items():
        idx=list(ids.values())
        z=y[idx]
        scores=p[idx]
        n=len(z)
        row=dict(n=n,rate=z.mean())
        for k in [10,25,50,100,.05,.1]:
            count=int(np.ceil(n*k)) if k<1 else k
            if n<count: continue
            edge=np.sort(scores)[-count]
            above=scores>edge
            hits=z[above].sum()+(count-above.sum())*z[scores==edge].mean()
            row[str(k)]=[hits/count,hits/count/z.mean() if z.sum() else None,
                         hits/z.sum() if z.sum() else None]
        result[month]=row
    return result


def evaluate(rows,train,p,lag='0',detail=False):
    y=np.array([r['y'] for r in rows])
    f=np.array([r['firm'] for r in rows])
    t=np.array([r['origin'] for r in rows])
    c=np.array([r[lag]['cohort'] for r in rows])
    seen=np.isin(f,[r['firm'] for r in train])
    groups=dict(all=np.ones(len(y),bool),unseen=~seen,seen=seen)
    for k in set(c): groups[k]=c==k
    if detail:
        low=np.array([(r[lag]['ii_n'] or 0)<5 for r in rows])
        groups.update(low=low,high=~low)
        for label,values in [('year',[s[:4] for s in t]),('branch',[str(r['branch']) for r in rows])]:
            for key,n in Counter(values).items():
                if n>=50: groups[label+key]=np.array(values)==key
        previously={r['firm'] for r in train}
        first=np.zeros(len(f),bool)
        for i in np.argsort(t):
            if f[i] not in previously:
                first[i]=True
                previously.add(f[i])
        groups['first_in_fold']=first
        counts=Counter(r['firm'] for r in train)
        groups['exclude_top']=~np.isin(f,[a for a,n in counts.most_common(int(np.ceil(.01*len(counts))))])
    res={}
    for k,j in groups.items():
        if not j.any(): continue
        a=metrics(y[j],p[j],weights(f[j]))
        a['row']=metrics(y[j],p[j],np.ones(j.sum()))
        if k in ('all','emerging','established'):
            s=screen(y[j],p[j],f[j],t[j])
            a['screens']=s
            lifts=[v['0.1'][1] for v in s.values() if v['0.1'][1]!=None]
            a['lift']=np.mean(lifts) if lifts else None
        res[k]=a
    return res


def run():
    d,out=setup()
    dest=out/'evaluation'
    dest.mkdir(exist_ok=True)
    data={}
    for path in sorted(out.glob('*_*.json')):
        m=json.loads(path.read_text())
        tr,va=[[d['rows'][i] for i in ids] for ids in d['blocks'][m['fold']]]
        p=np.array(m.pop('predictions'))
        r=evaluate(va,tr,p,m['lag'],m['fold']=='0')
        (dest/path.name).write_text(json.dumps(r,allow_nan=False))
        data[path.stem]=dict(**m,**{k:{a:v for a,v in b.items() if a not in ('curve','screens','row')}
                                   for k,b in r.items()},row=r['all']['row'])
    (dest/'summary.json').write_text(json.dumps(data,allow_nan=False))
    for n in sorted(set(m['name'] for m in data.values())):
        pool=[m for m in data.values() if m['name']==n and m['ok'] and m['fold']==m['lag']=='0']
        if pool:
            m=min(pool,key=lambda m:m['all']['brier'])
            print(m['tag'],*(round(m[k]['brier'],5) for k in ['all','emerging','unseen']),round(m['all']['lift'],3))
    print('total',len(data),'failed',sum(not m['ok'] for m in data.values()))


if __name__=='__main__':
    run()
