"""Domain classification deliberately has no funding labels, dates or IDs in X."""
from .shift import *
from sklearn.feature_extraction import DictVectorizer
from sklearn.metrics import roc_auc_score

FAMILIES={'history':['priorI','priorII','priorUSD','recency','tenure','frequency','hhi'],
          'award':['amount','p24','similarity'],'component':['branch'],'text':['words','semantic']}


def folds(y,f):
    return StratifiedGroupKFold(5,shuffle=True,random_state=SEED).split(np.zeros(len(f)),y,groups=f)


def domain(rec):
    out=[]
    # Stateless alphabetic-token hash prevents learning a vocabulary on held-out companies.
    text=HashingVectorizer(n_features=128,stop_words='english',token_pattern=r'(?u)\b[a-zA-Z]{3,}\b').transform(
        [d['safe'] for d in DOC]).toarray()
    for first,last in PAIRS:
        a,b=[SETS[k][primary(SETS[k],DOC)] for k in [first,last]]
        ix=np.r_[a,b]
        y=np.r_[np.zeros(len(a)),np.ones(len(b))]
        f=np.array([R[i]['firm'] for i in ix])
        for model in ['ridge','forest']:
            configs=list(FAMILIES)+['combined','calendar']
            pred={k:np.zeros(len(ix)) for k in configs}
            perm={k:np.zeros(len(ix)) for k in FAMILIES}
            for tr,va in folds(y,f):
                assert not set(f[tr])&set(f[va])
                one=DictVectorizer(sparse=False)
                branches=[{'branch':rec[i]['branch']} for i in ix]
                one.fit([branches[i] for i in tr])
                blocks={'component':one.transform(branches),'text':np.c_[text[ix],[rec[i]['words'] for i in ix]],
                        'calendar':np.array([[month(date.fromisoformat(R[i]['origin']))] for i in ix])}
                for k in ['history','award']:
                    blocks[k]=np.array([[rec[i][v] for v in FAMILIES[k]] for i in ix],float)
                for k in configs:
                    x=np.hstack([blocks[g] for g in FAMILIES]) if k=='combined' else blocks[k]
                    est=LogisticRegression(C=.1,max_iter=500,random_state=SEED) if model=='ridge' else RandomForestClassifier(
                        n_estimators=40,max_depth=4,min_samples_leaf=10,random_state=SEED,n_jobs=1)
                    pipe=make_pipeline(SimpleImputer(keep_empty_features=True,add_indicator=True),StandardScaler(),est)
                    pipe.fit(x[tr],y[tr])
                    pred[k][va]=prob(pipe,x[va])
                    if k=='combined':
                        start=0
                        for g in FAMILIES:
                            end=start+blocks[g].shape[1]
                            q=x[va].copy()
                            q[:,start:end]=q[np.random.default_rng(SEED).permutation(len(q)),start:end]
                            perm[g][va]=prob(pipe,q)
                            start=end
            for k,p in pred.items():
                auc=roc_auc_score(y,p)
                out.append([first,last,model,k,len(a),len(b),auc,balanced_accuracy_score(y,p>=.5),
                            *([auc-roc_auc_score(y,q) for q in perm.values()] if k=='combined' else [None]*4)])
        print(first,last,flush=True)
    return out


if __name__=='__main__':
    with threadpool_limits(limits=1):
        timed('domain',lambda:domain(json.loads((ROOT5/'raw.json').read_text())['result']))
