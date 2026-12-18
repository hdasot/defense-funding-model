"""Experimental frozen-vintage calibration only."""
from .expansion_eval import *
from sklearn.metrics import roc_auc_score,average_precision_score
from collections import Counter
OUT=Path('artifacts/5b3')
EPS=1e-9


def stages(rows):
    if any(not '2007'<=r['origin']<'2019' or '36' not in r for r in rows):
        raise ValueError('experimental development only')
    parts=[[i for i,r in enumerate(rows) if lo<=r['origin'][:7]<=hi]
           for lo,hi in [('2007-01','2009-06'),('2012-01','2014-12'),('2017-07','2018-12')]]
    for a,b in zip(parts,parts[1:]):
        if deadline(max(date.fromisoformat(rows[i]['origin']) for i in a),30)>=min(date.fromisoformat(rows[i]['origin']) for i in b):
            raise ValueError('immature')
    return parts


def clip(p):
    return np.clip(p,EPS,1-EPS)


def adjust(p,ab):
    return expit(ab[0]+ab[1]*logit(clip(p)))


def estimate(z,y,w,slope):
    if min(w@y,w@(1-y))<=0:return
    if slope and np.ptp(z)<1e-10:return
    a,b=0.,1.
    for _ in range(50):
        p=expit(a+b*z)
        v=w*p*(1-p)
        e=w*(y-p)
        h=v.sum()
        if h<1e-10:return
        m=v@z/h
        info=v@((z-m)**2)
        if slope and info<1e-9:return
        db=e@(z-m)/info if slope else 0.
        da=e.sum()/h-m*db
        scale=max(1,abs(da)/4,abs(db)/2)
        a+=da/scale
        b+=db/scale
        if max(abs(da),abs(db))<1e-8 and np.isfinite(a+b):return float(a),float(b)


def calibrate(p,y,f,w,slope):
    if min(len(set(f[y==k])) for k in [0,1])<30:return
    ab=estimate(logit(clip(p)),y,w,slope)
    if ab and ab[1]>0:return ab


@threadpool_limits.wrap(limits=1)
def frozen():
    rows=load()
    ti,ci,ei=stages(rows)
    assert [(len(ix),len({rows[i]['firm'] for i in ix})) for ix in (ti,ci,ei)]==[(3551,1320),(3148,1372),(1814,1032)]
    ref=read(directory5()/'2012-extended.json')
    assert ti==ref['ti']
    vi=ci+ei
    a,x,z=blocks(rows,ti,vi,'36')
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
        p=fn(v)
        np.testing.assert_allclose(p[[vi.index(i) for i in ref['vi']]],ref['models'][n]['p'],atol=1e-10)
        result[n]=dict(p=p.tolist(),ms=latency(lambda:fn(v[:1])))
    OUT.mkdir(exist_ok=True)
    save(OUT/'raw.json',dict(models=result,source=digest(FILE),peak=peak()))

def bins(p,w,equal):
    if not equal:return np.minimum(9,(p*10).astype(int))
    u,i=np.unique(p,return_inverse=True)
    mass=np.bincount(i,w)
    return ((np.cumsum(mass)-mass/2)*10/mass.sum()).astype(int)[i]


def draws(ids,block=False):
    rng=np.random.default_rng(SEED)
    _,idx=np.unique(ids,return_inverse=True)
    n=idx.max()+1
    a=rng.integers(n,size=(500,(n+2)//3 if block else n))
    if block:a=((a[:,:,None]+np.arange(3))%n).reshape(500,-1)[:,:n]
    return np.array([np.bincount(r,minlength=n)[idx] for r in a],float)


def ci(x):
    return np.nanpercentile(x,[2.5,97.5]).tolist()


def interval(d,y,w):
    den=d@w
    return ci(np.divide(d@(w*y),den,out=np.full(len(d),np.nan),where=den>0))


def losses(y,p,w):
    return [np.average(v,weights=w) for v in [(p-y)**2,-y*np.log(clip(p))-(1-y)*np.log1p(-clip(p))]]


def tab(name,header,key,values):
    def fmt(x):
        if x is None or isinstance(x,float) and not np.isfinite(x):return '-'
        return f'{x:.6g}' if isinstance(x,float) else str(x)
    if name not in tables:
        tables[name]=['|'+header.replace(' ','|')+'|','|'+ '---|'*len(header.split())]
    assert len(header.split())==len(key+values),name
    tables[name].append('|'+'|'.join(map(fmt,key+values))+'|')


tables={}
H='Group Model Map'
plots=[]


def group(rows,g):
    return np.flatnonzero(indicators(rows,'36')[g])


def assess(g,n,c,e,pc,pe,base,seen,mode):
    yc,fc,tc=[np.array([r[k] for r in c]) for k in ('y','firm','origin')]
    y,f,t,br=[np.array([r[k] for r in e]) for k in ('y','firm','origin','branch')]
    wt=weights if mode=='firm' else lambda x:np.ones(len(x))
    wc,w=wt(fc),wt(f)
    dominant=Counter(br).most_common(1)[0][0]
    dc=draws(np.r_[fc,f])
    dt=draws(t,True)
    de=dc[:,len(fc):]
    # Evaluation-only cluster counts for fixed-map bin and threshold estimates.
    df=draws(f)
    by={}
    for method in ['raw','offset','platt']:
        key=[g,n,method]
        start=clock()
        ab=(0,1) if method=='raw' else calibrate(pc,yc,fc,wc,method=='platt')
        elapsed=clock()-start
        if not ab:continue
        p=pe if method=='raw' else adjust(pe,ab)
        assert np.array_equal(np.argsort(pe,kind='stable'),np.argsort(p,kind='stable'))
        assert len(np.unique(pe))==len(np.unique(p))
        if method!='raw':
            buf=json.dumps(ab)
            maps['/'.join(key+[mode])]=ab
            np.testing.assert_array_equal(p,adjust(pe,json.loads(buf)))
            ms=latency(lambda:adjust(pe[:1],ab))
            start=clock()
            for _ in range(100):adjust(pe,ab)
            tab('Benchmarks',H+' Weight a b FitMs Bytes P50 P95 P99 RowsPerSec',key+[mode],list(ab)+[elapsed*1000,len(buf),*ms,100*len(pe)/(clock()-start)])
        for period,mask in [('pool',y>=0),('2017',t<'2018'),('2018',t>='2018'),('unseen',~np.isin(f,list(seen))),('without-'+dominant,br!=dominant)]:
            if not mask.any():continue
            v,u,j=p[mask],y[mask],wt(f[mask])
            avg=lambda x:np.average(x,weights=j)
            b,l=losses(u,v,j)
            b0,l0=losses(u,pe[mask],j)
            z=logit(clip(v))
            slope=estimate(z,u,j,True)
            intercept=estimate(z,u,j,False)
            auc,ap=[fn(u,v,sample_weight=j) for fn in (roc_auc_score,average_precision_score)] if len(set(u))>1 else [None,None]
            errs=[]
            for equal in (False,True):
                ids=bins(v,j,equal)
                gaps=[]
                rel=res=0
                for k in np.unique(ids):
                    a=ids==k
                    mass=j[a].sum()/j.sum()
                    pred,obs=[np.average(x[a],weights=j[a]) for x in (v,u)]
                    rel+=mass*(pred-obs)**2
                    res+=mass*(obs-avg(u))**2
                    gaps.append((mass,abs(pred-obs)))
                    if period=='pool':
                        nf=len(set(f[mask][a]))
                        row=[k,a.sum(),nf,pred,obs,*interval(df,y,w*a),*interval(dt,y,w*a),'thin' if nf<30 else 'ok']
                        tab('Reliability',H+' Weight Bins Bin N Firms Mean Event FirmLo FirmHi TimeLo TimeHi Flag',key+[mode,'quantile' if equal else 'fixed'],row)
                        if g=='emerging' and mode=='firm' and not equal:plots.append(key+row)
                errs.extend([sum(m*d for m,d in gaps),max(d for m,d in gaps),rel,res])
            tab('Probability',H+' Weight Period N Firms Brier Skill Loss CITL Slope Mean Event AUC AP Unique Min P50 Max Bgain Brelative Lgain Lrelative Uncertainty ECE MCE Rel Res qECE qMCE qRel qRes',key+[mode,period],
                [len(v),len(set(f[mask])),b,1-b/losses(u,base[mask],j)[0],l,intercept and intercept[0],slope and slope[1],avg(v),avg(u),auc,ap,len(set(v)),min(v),np.median(v),max(v),b0-b,1-b/b0,l0-l,1-l/l0,avg(u)*(1-avg(u)),*errs])
        if mode!='firm':continue
        if method=='raw':
            for policy,vals in policies(e,p).items():
                tab('Rank policies','Group Model Policy Months Pool Slots Hits Firms Coverage Precision Lift Recall Micro Repeat Top5 Max HHI',[g,n,policy],vals)
        for cut in [.5,.6,.7,.8]:
            a=p>=cut
            if a.any():
                nf=len(set(f[a]))
                tab('Thresholds',H+' Cut Slots Firms Coverage Precision Recall FirmLo FirmHi TimeLo TimeHi',key,[cut,a.sum(),nf,nf/len(set(f)),y[a].mean(),y[a].sum()/y.sum(),*interval(df,y,a),*interval(dt,y,a)])
        if method=='raw':continue
        delta=(p-y)**2-(pe-y)**2
        for kind,cd,ed in [('company',dc[:,:len(fc)],de),('quarter',draws(tc,True),dt)]:
            conditional=(ed@(w*delta))/(ed@w)
            refits=[]
            for m,r in zip(cd,ed):
                par=estimate(logit(clip(pc)),yc,wc*m,method=='platt')
                if par and par[1]>0:
                    refits.append(np.average((adjust(pe,par)-y)**2-(pe-y)**2,weights=w*r))
            tab('Paired Brier',H+' Draw Delta FixedLo FixedHi Valid RefitLo RefitHi',key+[kind],[np.average(delta,weights=w),*ci(conditional),len(refits),*(ci(refits) if refits else [None,None])])


maps={}


@threadpool_limits.wrap(limits=1)
def run():
    rows=load()
    raw=read(OUT/'raw.json')
    assert raw['source']==digest(FILE)
    tr,ca,ev=[[rows[i] for i in ix] for ix in stages(rows)]
    seen={r['firm'] for r in tr+ca}
    for g in ['emerging','discovery','established','all']:
        prior=set()
        for label,part in zip(['base','calibration','later'],[tr,ca,ev]):
            counts=Counter(part[i]['firm'] for i in group(part,g))
            tab('Stage support','Group Stage Rows Firms Repeat PriorGroup',[g,label],[sum(counts.values()),len(counts),sum(v>1 for v in counts.values()),len(prior.intersection(counts))])
            prior.update(counts)
        i,j=group(ca,g),group(ev,g)
        for n,model in raw['models'].items():
            if n=='M22' and g!='emerging':continue
            if g=='emerging':tab('Raw latency','Model P50 P95 P99',[n],model['ms'])
            for mode in ['firm','row']:
                assess(g,n,[ca[k] for k in i],[ev[k] for k in j],np.array(model['p'])[i],np.array(model['p'])[len(ca)+j],np.array(raw['models']['M1freq']['p'])[len(ca)+j],seen,mode)
    save(OUT/'parameters.json',maps)
    save(OUT/'plot.json',plots)
    Path('reports/phase_5b3_tables.md').write_text('# Experimental development results\n\n[Definitions](../docs/probability_calibration_methodology.md)\n'+''.join('\n## '+k+'\n\n'+'\n'.join(v)+'\n' for k,v in tables.items()))
    print('peak',peak(),raw['peak'])


if __name__=='__main__':run()
