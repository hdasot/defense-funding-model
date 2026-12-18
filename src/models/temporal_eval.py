"""Annual comparison and frozen-score diagnostics."""
from .temporal import *


def once(vi,p):
    months=defaultdict(list)
    for i,q in zip(vi,p):
        if cohort(i):
            months[month(date.fromisoformat(R[i]['origin']))].append((R[i]['firm'],q,DOC[i]['first'],i))
    firms=len({v[0] for a in months.values() for v in a})
    return np.mean([evaluate_lists(select(months,'once',seed),R,firms) for seed in range(SEED,SEED+100)],axis=0).tolist()


def compact(g):
    return {k:v for k,v in g.items() if k in 'n hits firms rate mean brier loss roc ap slope offset ece precision10 pooled capture lift slots reach'.split()}


def score(ix,p):
    y,f,t=arrays(ix)
    return calc(y,f,t,p)


def annual(fold):
    ti,vi=D['blocks'][fold]
    ix=np.array(vi)
    j=primary(vi,DOC)
    y,f,t=arrays(ix[j])
    ref=cached(fold)
    records={}
    for n in MODELS:
        base=calc(y,f,t,ref[n][j])
        for k in STRATS:
            path=ROOT5/f'{fold}-{n}-{k}.json'
            if not path.exists(): continue
            rec=json.loads(path.read_text())
            p=np.array(rec.pop('p'))
            g=calc(y,f,t,p[j])
            unseen=~np.isin(arrays(vi)[1],[R[i]['firm'] for i in ti if R[i]['origin']>=rec['start']])
            a,b,c=arrays(vi)
            rows=metrics(a,p,np.ones(len(p)))
            records[n+'-'+k]=dict(**rec,primary=compact(g),all=compact(score(ix,p)),obs=compact(rows),
                unseen=compact(score(ix[unseen],p[unseen])),once=once(vi,p),
                delta=paired(y,t,p[j],ref[n][j],g,base))
    return records


def decomposition():
    out={}
    fixed=cached('0')
    for fold in YEARS:
        ti,vi=D['blocks'][fold]
        j=primary(vi,DOC)
        ix=np.array(vi)[j]
        br=np.array([broad(R[i]['branch']) for i in ix])
        tt=arrays(ix)[2]
        pr=cached(fold)
        predictions_by_name={n:pr[n][j] for n in MODELS+['M10','M25','M21','M23','M24']}
        if fold!='2016':
            fixed_ix=D['blocks']['0'][1]
            lookup={i:k for k,i in enumerate(fixed_ix)}
            predictions_by_name.update({'fixed'+n:p[[lookup[i] for i in ix]] for n,p in fixed.items()
                                        if n in MODELS+['M10','Position','M25']})
        rows={}
        for name,p in predictions_by_name.items():
            g=score(ix,p)
            by={}
            for branch in sorted(set(br)):
                h=br==branch
                by[branch]=compact(score(ix[h],p[h]))
                by['omit'+branch]=compact(score(ix[~h],p[~h]))
            monthly=[]
            for m,v in sorted(g['screens'].items()):
                h=tt!=m
                left=[w['0.1'][1] for s,w in g['screens'].items() if s!=m and w['0.1'][1]!=None]
                monthly.append([m,v['n'],v['rate'],int(np.ceil(v['n']/10)),*v['0.1'],np.mean(left),
                                np.mean((p[h]-arrays(ix[h])[0])**2)])
            rows[name]=dict(metrics=compact(g),by=by,monthly=monthly)
        out[fold]=rows
    return out


if __name__=='__main__':
    timed('decomp',decomposition)
    for fold in YEARS:
        assert (ROOT5/f'fit{fold}.json').exists()
        timed('scores'+fold,lambda:annual(fold))
        print(fold,flush=True)
