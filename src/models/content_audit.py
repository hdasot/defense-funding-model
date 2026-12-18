"""Condition on historical months and compare paired scores, including sparse availability."""
from .content_eval import *


def run():
    dest=directory()
    read=lambda name:json.loads((dest/(name+'.json')).read_text())
    a=read('eval0')
    docs=source()
    ti,vi=D['blocks']['0']
    j=primary(vi,docs)
    y=np.array([R[i]['y'] for i in vi])[j]
    f=np.arange(len(y))
    t=np.array([R[i]['origin'] for i in vi])[j]
    old=ROOT/(ROOT/'current').read_text().strip()
    tag=json.loads((old/'bench.json').read_text())['models']['M5']['tag']
    preds={'M5':np.array(json.loads((old/(tag+'.json')).read_text())['predictions'])[j]}
    for n in MAIN+['History','Similar','FirstBase','M7plain','Peer']:
        m=read('model-0-'+n)
        preds[n]=np.array(next(x['pred'] for x in m['models'] if x['c']==a[n]['c']))[j]
    tr=[R[i] for i in ti if cohort(i) and docs[i]['first']]
    avg=np.mean([r['y'] for r in tr])
    preds['Prior']=np.full(len(j.nonzero()[0]),avg)
    rates=defaultdict(list)
    for r in tr: rates[r['branch']].append(r['y'])
    preds['PriorBranch']=np.array([(sum(rates[r['branch']])+20*avg)/(20+len(rates[r['branch']]))
                         for r in [R[i] for i in vi if cohort(i) and docs[i]['first']]])
    draws=np.random.default_rng(SEED).integers(0,24,(2000,8))
    draws=((draws[:,:,None]+np.arange(3))%24).reshape(2000,24)
    lift={}
    for n,p in preds.items():
        g=screen(y,p,f,t)
        lift[n]=np.array([g[m]['0.1'][1] for m in sorted(g)])
        assert np.isfinite(lift[n]).all()
        if n.startswith('Prior'): print(n,np.mean((y-p)**2),lift[n].mean())
    for left,right in [('M10','M7'),('M10','M5'),('M13','FirstBase'),('Similar','History'),('M11','M5'),('M5','Prior')]:
        q=cluster(y,[preds[left],preds[right]],f)
        print(left,right,np.percentile(q[:,0]-q[:,1],[2.5,97.5]),np.percentile((lift[left]-lift[right])[draws].mean(1),[2.5,97.5]))
    for n in ['M8','M10','M11']:
        for year in ['0','2016','2017','2018']:
            m=read('model-'+year+'-'+n)
            weights=dict(zip(m['labels'],m['models'][0]['beta']))
            print(n,year,[round(weights.get(k,0),3) for k in ['data','algorithms','will be','B0','F0','F1','G0']])
    print('sizes',sum(p.stat().st_size for p in OUT.rglob('*') if p.is_file()))
    peers=peer_features(docs,'0')['rows']
    for group in [ti,vi]:
        print('coverage',len(group),[sum(peers[i]['prices'][k]!=None for i in group) for k in range(3)],
              sum(peers[i]['peer'][0]!=None for i in group),sum(not docs[i]['safe'] for i in group))
    print('primary amounts',[np.percentile([docs[i]['amount'] for i in group if cohort(i) and docs[i]['first']],[10,50,90]) for group in [ti,vi]])
    print('variance',[read(y+'_pool_svd25')['variance'] for y in ['2016','2017','2018']])
    manifest={str(p.relative_to(OUT)):digest(p) for p in OUT.rglob('*') if p.is_file() and p.name!='manifest.json'}
    (OUT/'manifest.json').write_text(json.dumps(dict(files=manifest,plan=PLAN,source=CFG['snapshot'],development=digest(DEV),notice=NOTICE),indent=2))


if __name__=='__main__':
    run()
