"""Phase 5A uses only development ordinals and the verified Phase 4 banks."""
from .phase4c import *
from functools import lru_cache
from importlib.metadata import version

BASE=Path('artifacts/5a')
BASE.mkdir(exist_ok=True)
PLAN5=Path('configs/phase5a.md')
VERS={k:version(k) for k in ['numpy','scipy','scikit-learn','pygam','lightgbm','xgboost','joblib']}
DATA=json.loads((BANK/'features.json').read_text())
DOC=source()
FOLDS=['0','2016','2017','2018']
NAMES=['M'+str(i) for i in range(20,26)]


def arrays(ids):
    return tuple(np.array([R[i][k] for i in ids]) for k in ['y','firm','origin'])


def group(i,lag):
    p=DATA[i]['peers'][str(lag)]
    d=DOC[i]
    return [np.log1p(d['amount']),*d['structure'],*p['prices'],p['counts'][1],
            *p['activity'],p['area'][1],*p['technology']]


@lru_cache(None)
def matrix(fold,kind,lag=0):
    ti,vi=D['blocks'][fold]
    check_split(ti,vi)
    ix=ti+vi
    names=D['base']+([] if kind=='A' else D['extra'])
    x=design([R[i]['0'] for i in ix],names,names)
    if kind in 'CDE':
        levels=sorted({R[i]['branch'] for i in ti})
        x=np.c_[x,np.array([group(i,lag) for i in ix],float),
                [[float(R[i]['branch']==k) for k in levels] for i in ix]]
        names+=['amount','awards','topics','branches','solicitations','fyMonth','p12','p24','p36',
                'count24','activity','dollars','area','tech','techUSD']+['dept'+k for k in levels]
    if kind=='D':
        assert fold=='0'
        sv=pickle.loads((directory()/'0_pool_svd25.pkl').read_bytes())[1]
        latent=sv.transform(sparse.load_npz(directory()/'0_pool_safe.npz'))
        peer=[DATA[i]['peers'][str(lag)] for i in ix]
        x=np.c_[x,latent,np.array([p['sim']+p['density']+DOC[i]['style'] for p,i in zip(peer,ix)],float)]
        names+=['sv'+str(j) for j in range(25)]+['maxSim','topSim','sameSim','dense','firms','momentum','title','words','distinct','digits','empty']
    if kind=='E':
        x=np.c_[x,[[DATA[i]['cal'][k] for k in ('pending','enacted','typical')] for i in ix]]
        names+=['pending','enacted','typical']
    assert x.shape==(len(ix),len(set(names))) and not np.isinf(x).any()
    return x[:len(ti)],x[len(ti):],names


def drift(ix):
    topic=Counter(k for i in ix for k in DOC[i]['topics'])
    return dict(n=len(ix),rate=arrays(ix)[0].mean(),branch=Counter(R[i]['branch'] for i in ix),
        topics=len(topic),top=topic.most_common(3),amount=np.percentile([DOC[i]['amount'] for i in ix],[10,50,90]),
        words=np.median([DOC[i]['style'][1] for i in ix]),missing=sum(not DOC[i]['safe'] for i in ix),
        history=np.mean([R[i]['0']['i_n'] for i in ix]),
        position=sum(DATA[i]['peers']['0']['prices'][1]!=None for i in ix))


def diagnose():
    verify()
    for folder in [RUN,OUT]:
        assert all(digest(folder/k)==v for k,v in json.loads((folder/'manifest.json').read_text())['files'].items())
    ti,vi=D['blocks']['0']
    x=sparse.load_npz(RUN/'0-M18.npz')
    _,keys,est,clf=pickle.loads((RUN/'0-M18.pkl').read_bytes())
    np.testing.assert_allclose(clf.predict_proba(x[len(ti):])[:,1],json.loads((RUN/'0-M18.json').read_text())['p'])
    j=np.where(primary(vi,DOC))[0]+len(ti)
    report={'versions':VERS,'train':drift(ti),'validation':drift(vi),'blocks':{}}
    pos=0
    for k in keys:
        size=len(est[k].vocabulary_) if k=='W' else len(est[k].get_feature_names_out())
        sl=slice(pos,pos+size)
        beta=clf.coef_[0,sl]
        a=x[:len(ti),sl]
        b=x[j,sl]
        rec=dict(beta=abs(beta).max(),shift=(b@beta).mean()-(a@beta).mean(),maxZ=abs(b).max())
        if k not in ('W','L'):
            u,v=a.toarray(),b.toarray()
            rec.update(out=((v<u.min(0))|(v>u.max(0))).mean(0),means=v.mean(0),
                       median=est[k][0].statistics_,coef=beta)
        report['blocks'][k]=rec
        pos+=size
    assert pos==x.shape[1]
    report['logit']=[np.percentile(clf.decision_function(z),[5,50,95]) for z in [x[:len(ti)],x[j]]]
    for fold in FOLDS:
        t,v=D['blocks'][fold]
        ix=np.array(v)[primary(v,DOC)]
        seen={k for i in t for k in DOC[i]['topics']}
        report[fold]=dict(**drift(ix),new=sum(seen.isdisjoint(DOC[i]['topics']) for i in ix))
        a,b,names=matrix(fold,'C')
        report[fold]['missing']=[np.isnan(z).mean(0)[:41] for z in [a,b]]
    path=BASE/'diagnostic.json'
    path.write_text(json.dumps(report,default=lambda v:v.tolist()))
    print({k:(round(r['shift'],3),round(r['maxZ'],2)) for k,r in report['blocks'].items()},report['logit'])


if __name__=='__main__':
    diagnose()
