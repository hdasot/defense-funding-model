"""Paired scores and forward-only screens, no fitting."""
from .nonlinear import *
from .phase4c_stats import paired

REF=['M0','M1freq','M3','M5','M9','M10','Position']


def predict5(job,x):
    rec=load5(job)
    names,pre,m=pickle.loads((STORE/(key(job)+'.pkl')).read_bytes())
    assert x.shape[1]==len(names)
    return prob(m,transform(pre,x))


def predictions(fold):
    out={n:np.array(v) for n,v in reference(fold) if n!='M11'}
    if fold=='0':
        bench=json.loads((OLD/'bench.json').read_text())
        for n in ['M0','M1freq']:
            out[n]=np.array(json.loads((OLD/(bench['models'][n]['tag']+'.json')).read_text())['predictions'])
        out['Position']=np.array(json.loads((RUN/'0-Position.json').read_text())['p'])
    for job in jobs():
        k,n,c,mode=job
        if k!=fold: continue
        label=n if c=='C' and mode=='base' else n+'-'+(c if mode=='base' else mode)
        out[label]=np.array(load5(job)['p'])
    return out


def calc(y,f,t,p):
    g=measured(y,p,f,t)
    screens=list(g['screens'].values())
    slots=np.ceil([v['n']/10 for v in screens])
    hits=np.dot(slots,[v['0.1'][0] for v in screens])
    g.update(slots=slots.sum(),pooled=hits/slots.sum(),reach=slots.sum()/len(y),
             capture=hits/y.sum() if y.sum() else None,lo=p.min(),hi=p.max(),
             extreme=int(((p<.05)|(p>.95)).sum()))
    return g


def evaluate(fold):
    ti,vi=D['blocks'][fold]
    y,f,t=arrays(vi)
    j=primary(vi,DOC)
    assert len(set(f[j]))==j.sum()
    if fold=='0': assert (sum(j),sum(y[j]))==(465,219)
    freq=Counter(R[i]['firm'] for i in ti)
    masks=dict(primary=j,all=np.ones(len(y),bool),unseen=~np.isin(f,list(freq)),
        infrequent=~np.isin(f,[k for k,v in freq.most_common(int(np.ceil(.01*len(freq))))]),
        inactive=np.array([all(R[i]['0'][k]==0 for k in ('i_n','ii_n','direct_n')) for i in vi]),
        otherTopic=j&np.array(['AF183-005' not in DOC[i]['topics'] for i in vi]))
    for k in ['emerging','established','unknown']:
        masks[k]=np.array([R[i]['0']['cohort']==k for i in vi])
    for k in ['Army','Navy','Air Force']:
        masks[k]=j&np.array([R[i]['branch']==k for i in vi])
    pr=predictions(fold)
    if fold=='0':
        for n in NAMES:
            job=('0',n,'C','base')
            _,x,names=matrix('0','C')
            for lag in (1,3,6):
                pr[n+'-score'+str(lag)]=predict5(job,matrix('0','C',lag)[1])
            for label,sl in [('noAward',slice(26,32)),('noPeer',slice(32,41))]:
                z=x.copy()
                z[:,sl]=np.nan
                pr[n+'-'+label]=predict5(job,z)
            if n in NAMES[2:5]:
                z=matrix('0','D')[1].copy()
                z[:,x.shape[1]:]=np.nan
                pr[n+'-noText']=predict5(('0',n,'D','base'),z)
    result={}
    for n,p in pr.items():
        groups={k:calc(y[h],f[h],t[h],p[h]) for k,h in masks.items() if h.any() and
                (k=='primary' or (n in NAMES+REF and (fold=='0' or k=='otherTopic')))}
        if n in NAMES+REF or n.endswith('-row'):
            groups['obs']=metrics(y,p,np.ones(len(y)))
            if 'all' not in groups: groups['all']=calc(y,f,t,p)
        if n in NAMES:
            a,b,c=arrays(ti)
            groups['train']=metrics(a,np.array(load5((fold,n,'C','base'))['train']),weights(b))
        result[n]=groups
    pairs={}
    for n in NAMES:
        for ref in (['M5','M10','Position'] if fold=='0' else ['M5','M10']):
            pairs[n+'-'+ref]=paired(y[j],t[j],pr[n][j],pr[ref][j],result[n]['primary'],result[ref]['primary'])
    save(STORE/f'eval{fold}.json',dict(scores=result,paired=pairs))


def simulate():
    vi=D['blocks']['0'][1]
    rows=[R[i] for i in vi]
    check_split(D['blocks']['0'][0],vi)
    ev={r['id']:r['event_offsets'] for r in pq.read_table(PROC/'company_outcomes.parquet',
        columns=['id','event_offsets'],filters=[('id','in',[r['id'] for r in rows]),('horizon','=',24)]).to_pylist()}
    for n in NAMES+['M0','M1freq']:
        path=STORE/(n+'-policy.json')
        if path.exists(): continue
        if n in NAMES: p=load5(('0',n,'C','base'))['p']
        else: p=predictions('0')[n]
        save(path,policy(rows,DOC,vi,p,[ev[r['id']] for r in rows]))
        print(n,flush=True)


if __name__=='__main__':
    import sys
    if 'policy' in sys.argv: simulate()
    else:
        for fold in FOLDS:
            evaluate(fold)
            print(fold,flush=True)
