"""Prespecified 5A CPU fits with per-model atomic completion records."""
from .nonlinear_data import *
from sklearn.ensemble import RandomForestClassifier,ExtraTreesClassifier,HistGradientBoostingClassifier
from xgboost import XGBClassifier
from lightgbm import LGBMClassifier
from pygam import LogisticGAM,s,l

HASH=hashlib.sha256((''.join(digest(p) for p in [PLAN5,Path(__file__),Path('src/models/nonlinear_data.py'),
    DEV,BANK/'manifest.json',RUN/'manifest.json',OUT/'manifest.json'])+str(VERS)).encode()).hexdigest()
STORE=BASE/HASH[:16]
STORE.mkdir(exist_ok=True)


def make(n,alt,seed,z,names):
    if n in ('M20','M21'):
        return (RandomForestClassifier if n=='M20' else ExtraTreesClassifier)(
            n_estimators=300 if alt else 200,max_depth=9 if alt else 6,min_samples_leaf=10 if alt else 20,
            max_features=.5 if alt else 'sqrt',bootstrap=n=='M20',random_state=seed,n_jobs=1)
    args=dict(max_depth=4 if alt else 3,learning_rate=.05 if alt else .04,random_state=seed)
    rounds=150 if alt else 100
    if n=='M22':
        return HistGradientBoostingClassifier(max_iter=rounds,max_leaf_nodes=15 if alt else 7,
            min_samples_leaf=25 if alt else 45,l2_regularization=3 if alt else 8,early_stopping=False,**args)
    args.update(n_estimators=rounds,subsample=.9 if alt else .8,colsample_bytree=.9 if alt else .8,
                reg_alpha=.1 if alt else .3,reg_lambda=3 if alt else 6,n_jobs=1)
    if n=='M23':
        return XGBClassifier(objective='binary:logistic',tree_method='hist',min_child_weight=6 if alt else 12,
                             gamma=0 if alt else .1,**args)
    if n=='M24':
        return LGBMClassifier(objective='binary',num_leaves=13 if alt else 7,min_child_samples=25 if alt else 45,
                              subsample_freq=1,verbosity=-1,deterministic=True,force_col_wise=True,**args)
    assert n=='M25'
    terms=None
    for j,k in enumerate(names):
        if np.ptp(z[:,j])==0: continue
        term=s(j,n_splines=6 if alt else 5) if k in ['ii_n','last_i_days','last_ii_days','n_12','delta_n','count_hhi','amount','p24','count24'] else l(j)
        terms=term if terms is None else terms+term
    return LogisticGAM(terms,lam=3 if alt else 12,max_iter=150)


def prep(n,mode,x):
    if n=='M22' and mode!='alt': return None
    imp=SimpleImputer(strategy='median',keep_empty_features=True,add_indicator=True)
    return (make_pipeline(imp,StandardScaler()) if n=='M25' else imp).fit(x)


def transform(pre,x):
    return pre.transform(x) if pre is not None else x


def prob(model,z):
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore',message='X does not have valid feature names.*')
        p=model.predict_proba(z)
    p=p if p.ndim==1 else p[:,1]
    assert np.all((p>=0)&(p<=1))
    return p


def jobs():
    for kind in 'ABC':
        for n in NAMES: yield '0',n,kind,'base'
    for mode in ['alt','row','seed']:
        for n in NAMES: yield '0',n,'C',mode
    for fold in FOLDS[1:]:
        for n in NAMES: yield fold,n,'C','base'
    for kind in 'DE':
        for n in NAMES[2:5]: yield '0',n,kind,'base'
    for lag in '136': yield '0','M22','C',lag


def key(job):
    return '-'.join(job)


def load5(job):
    path=STORE/key(job)
    rec=json.loads(path.with_suffix('.json').read_text())
    assert rec['hash']==HASH and rec['job']==list(job) and digest(path.with_suffix('.pkl'))==rec['sha']
    return rec


def fit5(job):
    fold,n,kind,mode=job
    path=STORE/key(job)
    if path.with_suffix('.json').exists():
        load5(job)
        return
    tick,cpu=clock(),time.process_time()
    ti,vi=D['blocks'][fold]
    x,v,names=matrix(fold,kind,int(mode) if mode.isdigit() else 0)
    gen=clock()-tick
    y,f,t=arrays(ti)
    w=np.ones(len(y)) if mode=='row' else weights(f)
    pre=prep(n,mode,x)
    z,q=transform(pre,x),transform(pre,v)
    model=make(n,mode=='alt',SEED+int(mode=='seed'),z,names)
    start=clock()
    model.fit(z,y,**{('weights' if n=='M25' else 'sample_weight'):w})
    fit=clock()-start
    p=prob(model,q)
    trainp=prob(model,z)
    blob=pickle.dumps((names,pre,model))
    _,pre2,m=pickle.loads(blob)
    np.testing.assert_allclose(prob(m,transform(pre2,v)),p,rtol=1e-10,atol=1e-12)
    path.with_suffix('.pkl').write_bytes(blob)
    save(path.with_suffix('.json'),dict(hash=HASH,job=job,sha=hashlib.sha256(blob).hexdigest(),
        fit=fit,gen=gen,seconds=clock()-tick,cpu=time.process_time()-cpu,peak=peak(),size=len(blob),
        inputs=x.shape[1],width=z.shape[1],p=p.tolist(),train=trainp.tolist()))
    print(key(job),flush=True)


@threadpool_limits.wrap(limits=1)
def run():
    assert (BASE/'diagnostic.json').exists()
    for job in jobs(): fit5(job)


if __name__=='__main__':
    run()
