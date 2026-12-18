"""Run from repository root. One BLAS thread per fit."""
import os
for var in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:
    os.environ[var]='1'
import json, hashlib, warnings, pickle, time, platform
from pathlib import Path
from collections import Counter
import numpy as np
import sklearn
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.exceptions import ConvergenceWarning
from ..features.pipeline import peak

ROOT=Path('artifacts/4a')
NOTICE='RETROSPECTIVE RESEARCH ONLY - NOT APPROVED FOR PRODUCTION FORECASTING'
SEED=416
clock=time.perf_counter
GRID=[.001,.01,.1,1,10,100]
EN=[(.01,.1),(.01,.5),(.01,.9),(.1,.1),(.1,.5),(.1,.9),(1,.5),(10,.5)]


def weights(firms):
    counts=Counter(firms)
    return np.array([len(firms)/len(counts)/counts[f] for f in firms])


def design(rows,names,allowed):
    if not set(names)<=set(allowed) or len(set(names))!=len(names):
        raise ValueError('unsafe predictors')
    x=np.asarray([[r[k] for k in names] for r in rows],float)
    if np.isinf(x).any():
        raise ValueError('infinite')
    for j,k in enumerate(names):
        if k.startswith(('last_','decay_','real_','usd','sd_','mean_')) or k in (
                'trigger_n','ii_n','direct_n','i_n','n_12','gap_median'):
            x[:,j]=np.log1p(x[:,j])
    return x


def key(r,kind):
    if kind=='M0':
        return 'all'
    if kind=='M1':
        return r['cohort']
    return r['cohort']+str(np.searchsorted([0,1,4,9],r['ii_n'] or 0))


def baseline(rows,y,w,kind):
    p=np.average(y,weights=w)
    rates={}
    keys=np.array([key(r,kind) for r in rows])
    for k in np.unique(keys):
        z=keys==k
        mass=20 if kind=='M1freq' else 0
        rates[str(k)]=(w[z]@y[z]+mass*p)/(w[z].sum()+mass)
    return dict(kind=kind,p=p,rates=rates)


def predict(model,rows):
    if isinstance(model,dict):
        return np.array([model['rates'].get(key(r,model['kind']),model['p']) for r in rows])
    return model.predict_proba(rows)[:,1]


def train(x,y,w,c,ratio):
    pipe=make_pipeline(SimpleImputer(strategy='median',add_indicator=True,keep_empty_features=True),
                       StandardScaler(),LogisticRegression(C=c,l1_ratio=ratio,
                       solver='saga' if ratio else 'lbfgs',max_iter=2500,
                       tol=1e-4 if ratio else 1e-8,random_state=SEED))
    tic=clock()
    z=pipe[:-1].fit_transform(x)
    pre=clock()-tic
    with warnings.catch_warnings(record=True) as log:
        warnings.simplefilter('always')
        pipe[-1].fit(z,y,sample_weight=w)
    return pipe,pre,not any(issubclass(a.category,ConvergenceWarning) for a in log)


def setup():
    file=ROOT/'dev.json'
    d=json.loads(file.read_text())
    h=hashlib.sha256(file.read_bytes()+Path(__file__).read_bytes()+sklearn.__version__.encode()).hexdigest()
    out=ROOT/h[:16]
    out.mkdir(exist_ok=True)
    (ROOT/'current').write_text(out.name)
    (out/'manifest.json').write_text(json.dumps(dict(hash=h,inputs=d['hashes'],seed=SEED,
        notice=NOTICE,python=platform.python_version(),system=platform.platform(),
        numpy=np.__version__,sklearn=sklearn.__version__,threads=1)))
    return d,out


def run():
    d,out=setup()
    rows=d['rows']
    base,macro,ext,real=[d[k] for k in ('base','macro','extra','real')]
    allowed=base+macro+ext+real
    money=['usd','usd_12','mean_usd','decay_usd_12']
    expanded=base+ext
    sets=dict(M0=[],M1=[],M1freq=[],M2=base,M3=base,M4=base+macro,
              M5=expanded,M6=expanded+macro,Infl=base+macro[:3],Rate=base+macro[3:],
              Nom=base+money,Real=base+real,M6real=[k for k in expanded if k not in money+['sd_usd']]+real+macro,
              Decay=base+['decay_ii_12'],Var=base+['sd_usd','inactive_q_share'])
    for group,drop in dict(Calendar=base[:3],Volume=['trigger_n','ii_n','direct_n','n_12','ii_share'],
                           Recency=['last_i_days','last_ii_days'],Momentum=['delta_n','delta_ii'],
                           Branch=['branch_n','origin_share','count_hhi']).items():
        sets['No'+group]=[k for k in base if k not in drop]
    for fold in ('0','2016','2017','2018'):
        ti,vi=d['blocks'][fold]
        y=np.array([rows[i]['y'] for i in ti])
        firms=[rows[i]['firm'] for i in ti]
        for lag in (['0','1','3','6','slow'] if fold=='0' else ['0']):
            tr=[rows[i][lag] for i in ti]
            va=[rows[i][lag] for i in vi]
            for name,cols in sets.items():
                if lag!='0' and name not in ('M1freq','M3','M4') or fold!='0' and name not in list(sets)[:8]:
                    continue
                hist=not cols
                x=tr if hist else design(tr,cols,allowed)
                v=va if hist else design(va,cols,allowed)
                for balance in ([1,0] if lag=='0' and name in list(sets)[:8] and fold=='0' else [1]):
                    w=weights(firms) if balance else np.ones(len(ti))
                    grid=[(1,0)] if hist else [(np.inf,0)] if name=='M2' else (
                        EN if fold=='0' and name in ('M5','M6') else [(.1,.5)]) if name.startswith(('M5','M6')) else (
                        [(c,0) for c in GRID] if fold=='0' and lag=='0' and name in ('M3','M4') else [(.1,0)])
                    for c,ratio in grid:
                        tag=f'{fold}_{lag}_{name}_{balance}_{c}_{ratio}'
                        dest=out/(tag+'.json')
                        if dest.exists():
                            continue
                        tic=clock()
                        cpu=time.process_time()
                        if hist:
                            model,pre,ok=baseline(x,y,w,name),0,True
                        else:
                            model,pre,ok=train(x,y,w,c,ratio)
                        fit=clock()-tic
                        cpu=time.process_time()-cpu
                        p=predict(model,v)
                        blob=pickle.dumps((NOTICE,cols,model))
                        # Only deserialize bytes created here.
                        np.testing.assert_allclose(p,predict(pickle.loads(blob)[2],v),atol=1e-12)
                        (out/(tag+'.pkl')).write_bytes(blob)
                        meta=dict(tag=tag,fold=fold,lag=lag,name=name,balanced=balance,C=str(c),ratio=ratio,
                                  cols=cols,seconds=fit,cpu=cpu,pre=pre,ok=ok,peak=peak(),size=len(blob),
                                  predictions=p.tolist(),train=len(ti),notice=NOTICE,cut=max(rows[i]['origin'] for i in ti))
                        if not hist:
                            z=model[:-1].transform(x)
                            labels=model[0].get_feature_names_out(cols).tolist()
                            coef=model[-1].coef_[0]
                            mat=np.c_[np.ones(len(z)),z]
                            meta.update(intercept=model[-1].intercept_[0],coef=dict(zip(labels,coef)),
                                odds=dict(zip(labels,np.exp(coef))),iterations=int(model[-1].n_iter_[0]),
                                nonzero=int(np.count_nonzero(coef)),rank=int(np.linalg.matrix_rank(mat)),
                                dim=mat.shape[1],condition=str(np.linalg.cond(mat)),unique=len(np.unique(z,axis=1).T),
                                constant=int((np.ptp(z,axis=0)==0).sum()))
                        tmp=dest.with_suffix('.tmp')
                        tmp.write_text(json.dumps(meta,allow_nan=False))
                        tmp.replace(dest)
            print(fold,lag,len(list(out.glob('*.json'))),flush=True)


if __name__=='__main__':
    run()
