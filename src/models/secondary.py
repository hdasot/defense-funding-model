"""Fixed development robustness and limited stratified experiments."""
from .evaluate import *


def run():
    d,out=setup()
    tr,va=[[d['rows'][i] for i in g] for g in d['blocks']['0']]
    results=out/'secondary'
    results.mkdir(exist_ok=True)
    for name,cols,c,l1,lags in [
        ('M3',d['base'],.01,0,['1','3','6']),
        ('M4',d['base']+d['macro'],.001,0,['1','3','6','slow']),
        ('M5',d['base']+d['extra'],1,.5,['1','3','6']),
        ('M6',d['base']+d['extra']+d['macro'],.1,.5,['1','3','6','slow']),
        ('Interactions',d['base'],.01,0,['0']),
        ('Emerging',d['base'],.01,0,['0']),('Established',d['base'],.01,0,['0']),
        ('MatchedNom',d['base']+['usd','usd_12','mean_usd','decay_usd_12'],.01,0,['0']),
        ('MatchedReal',d['base']+d['real'],.01,0,['0']),
        ('MatchedMacro',d['base']+d['macro'],.01,0,['0']),
        ('MatchedElastic',d['base']+d['extra']+d['macro'],1,.5,['0'])]:
        for lag in lags:
            tag=name+'_'+lag
            dest=results/(tag+'.json')
            if dest.exists(): continue
            def subset(rows):
                if name in ('Emerging','Established'):
                    return [r for r in rows if r[lag]['cohort']==name.lower()]
                return rows
            a,b=subset(tr),subset(va)
            def matrix(rows):
                x=design([r[lag] for r in rows],cols,cols)
                if name=='Interactions':
                    return np.c_[x,x[:,[4,7,9,11,13]]*(x[:,3:4]==1)]
                return x
            x,v=matrix(a),matrix(b)
            start=clock()
            model,pre,ok=train(x,np.array([r['y'] for r in a]),np.ones(len(a)),c,l1)
            runtime=clock()-start
            p=predict(model,v)
            payload=pickle.dumps((NOTICE,name,cols,model))
            np.testing.assert_allclose(p,predict(pickle.loads(payload)[-1],v))
            (results/(tag+'.pkl')).write_bytes(payload)
            z=evaluate(b,a,p,lag,True)
            meta=dict(notice=NOTICE,train=len(a),test=len(b),lag=lag,ok=ok,
                      seconds=runtime,pre=pre,C=c,l1=l1,cols=cols,intercept=model[-1].intercept_[0],
                      coef=model[-1].coef_[0].tolist(),predictions=p.tolist(),metrics=z)
            dest.write_text(json.dumps(meta,allow_nan=False))
            print(tag,ok,round(z['all']['brier'],5),round(z['all']['lift'],3))


if __name__=='__main__':
    run()
