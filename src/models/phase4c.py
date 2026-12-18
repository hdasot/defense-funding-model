"""4C.1 development experiments. Run after src.features.dynamic_peers."""
from .content_eval import *
from ..features.dynamic_peers import BANK,save,verify,gov
from threadpoolctl import threadpool_limits

RUN = BANK/digest(Path(__file__))[:16]
RUN.mkdir(exist_ok=True)
CORE = dict(M14='E T',M15='E N origin',M16='H A C D L',M17='A B W L',
            M18='A P W L D T',M19='A P W L D T',M19first='A P W L D T')
CHECK = dict(Fiscal='E S',National='E N',Dept='E L',DeptBudget='E L N origin',
             Lag2='E N2 two',Real='E NR real',Count='E N count',Value='E N value',
             Recent='E N recent',Position='A P W L',NoTiming='A P W L D',
             WithBudget='A P W L D T origin',NoText='A P L D T',Latent='V',
             NoPeers='A X W L T',Delay1='A P W L D T',Delay3='A P W L D T',Delay6='A P W L D T')
OLD = ROOT/(ROOT/'current').read_text().strip()


def refine(s):
    s = re.sub(r'\b(?:in response to|this solicitation|topic number|phase (?:i|ii|1|2)|'
               r'small business technology transfer|sbir|sttr|proposed work|technical objectives|'
               r'will be developed|period of performance|proposes to|inc|llc|corp|ltd)\b',' ',s)
    return re.sub(r'\b(?=\w*\d)(?=\w*[a-z])\w{8,}\b|\S+@\S+|https?://\S+',' ',s)


def vector4c():
    return TfidfVectorizer(stop_words='english',min_df=3,max_df=.65,max_features=5000,
                           ngram_range=(1,2),sublinear_tf=True)


def reference(fold):
    prior = json.loads((directory()/f'eval{fold}.json').read_text())
    bench = json.loads((OLD/'bench.json').read_text())
    for n in (['M3','M5'] if fold=='0' else ['M5']):
        tag = bench['models'][n]['tag'] if fold=='0' else f'{fold}_0_M5_1_0.1_0.5'
        yield n,json.loads((OLD/(tag+'.json')).read_text())['predictions']
    for n in ['M9','M10','M11']:
        record = json.loads((directory()/f'model-{fold}-{n}.json').read_text())
        yield n,next(v['pred'] for v in record['models'] if v['c']==prior[n]['c'])


def check_split(ti,vi):
    assert not set(ti).intersection(vi)
    assert max(R[i]['origin'] for i in vi)<'2019'
    assert max(deadline(date.fromisoformat(R[i]['origin']),30) for i in ti)<min(date.fromisoformat(R[i]['origin']) for i in vi)


def numeric(k,i,docs,data,frozen,lag):
    d,r,g = docs[i],R[i]['0'],data[i]
    c = g['cal']
    p = g['peers'][lag]
    if k in g['ex']:
        return [g['ex'][k][0]]
    if k in ['N','N2','NR']:
        return [g['budget'][['N','N2','NR'].index(k)]['dod']['growth']]
    return dict(A=[r[n] for n in D['base'][:3]]+d['structure'],C=d['style'],
                D=p['sim']+p['density'],T=[c['pending'],c['enacted'],c['typical']],
                S=[c['elapsed']],X=[np.log1p(d['amount'])],
                P=[np.log1p(d['amount'])]+p['prices'],
                B=[np.log1p(d['amount'])]+frozen[i]['prices'])[k]


def latency(fn):
    for _ in range(5): fn()
    samples=[]
    for _ in range(101):
        tick=clock()
        fn()
        samples.append((clock()-tick)*1000)
    return np.percentile(samples,[50,95,99]).tolist()


def experiment(name,spec,fold,docs,data,frozen,cache):
    dest=RUN/f'{fold}-{name}.json'
    if dest.exists():
        v=json.loads(dest.read_text())
        assert all(digest(RUN/k)==h for k,h in v['files'].items())
        return
    start,cpu=clock(),time.process_time()
    train_ids,vi=D['blocks'][fold]
    pop=name if name.startswith('M19') else 'pool'
    ti=[i for i in train_ids if pop=='pool' or cohort(i) and (pop=='M19' or docs[i]['first'])]
    ids=ti+vi
    lag=name[-1] if name.startswith('Delay') else '0'
    keys=spec.split()
    en='E' in keys
    blocks=[]
    estimators={}
    prep={}
    for k in keys:
        key=(pop,k,lag if k in ('P','D') else '0',en)
        if key not in cache:
            tick=clock()
            est=None
            if k in ('W','V'):
                if k=='V':
                    x=cache[(pop,'W','0',False)][0]
                    est,u,v=latent(x[:len(ti)],x[len(ti):],25)
                    mat=sparse.csr_matrix(np.vstack([u,v]))
                else:
                    est=vector4c()
                    words=[refine(docs[i]['safe']) for i in ids]
                    mat=sparse.vstack([est.fit_transform(words[:len(ti)]),est.transform(words[len(ti):])],format='csr')
            elif k=='L':
                est=OneHotEncoder(handle_unknown='ignore').fit([[R[i]['branch']] for i in ti])
                mat=est.transform([[R[i]['branch']] for i in ids])
                if en: mat=mat.toarray()
            else:
                if k in ('E','H'):
                    cols=D['base']+(D['extra'] if k=='E' else [])
                    mat=design([R[i]['0'] for i in ids],cols,cols)
                else:
                    mat=np.asarray([numeric(k,i,docs,data,frozen,lag) for i in ids],float)
                if not en:
                    est=make_pipeline(SimpleImputer(strategy='median',add_indicator=True,keep_empty_features=True),StandardScaler())
                    est.fit(mat[:len(ti)])
                    mat=sparse.csr_matrix(est.transform(mat))
            cache[key]=mat,est,clock()-tick
        mat,estimators[k],prep[k]=cache[key]
        blocks.append(mat)
    if 'V' in keys: estimators['W']=cache[('pool','W','0',False)][1]
    features=np.hstack(blocks) if en else sparse.hstack(blocks,format='csr')
    x,z=features[:len(ti)],features[len(ti):]
    y=np.array([R[i]['y'] for i in ti])
    w=weights([R[i]['firm'] for i in ti])
    tick=clock()
    if en:
        clf,_,ok=train(x,y,np.ones(len(y)) if fold=='0' else w,1 if fold=='0' else .1,.5)
    else:
        clf=LogisticRegression(C=.1,max_iter=1000,tol=1e-6,random_state=SEED).fit(x,y,sample_weight=w)
        ok=clf.n_iter_[0]<1000
    fit=clock()-tick
    assert ok,name
    blob=pickle.dumps((NOTICE,keys,estimators,clf))
    tick=clock()
    pred=clf.predict_proba(z)[:,1]
    batch=len(z if en else vi)/(clock()-tick)
    np.testing.assert_allclose(pickle.loads(blob)[-1].predict_proba(z)[:,1],pred)
    extra={}
    if fold=='0':
        first=z[:1]
        extra['ms']=latency(lambda:clf.predict_proba(first))
        if 'W' in keys or 'V' in keys:
            def raw():
                q=estimators['W'].transform([refine(docs[vi[0]]['safe'])])
                if 'V' in keys: q=sparse.csr_matrix(estimators['V'].transform(q))
                return clf.predict_proba(sparse.hstack([q if k in ('W','V') else m[len(ti):len(ti)+1] for k,m in zip(keys,blocks)],format='csr'))[0,1]
            np.testing.assert_allclose(raw(),pred[0])
            extra['raw']=latency(raw)
        if name=='Latent':
            terms=estimators['W'].get_feature_names_out()
            extra['leaders']=[terms[np.argsort(abs(row))[-5:]].tolist() for row in estimators['V'].components_]
    path=dest.with_suffix('.pkl')
    path.write_bytes(blob)
    matrix=dest.with_suffix('.npz')
    if en: np.savez_compressed(matrix,x=features)
    else: sparse.save_npz(matrix,features)
    save(dest,dict(p=pred.tolist(),fit=fit,prep=prep,size=len(blob),train=len(ti),features=x.shape[1],
                   batch=batch,cpu=time.process_time()-cpu,seconds=clock()-start,peak=peak(),
                   files={v.name:digest(v) for v in (path,matrix)},**extra))
    print(fold,name,flush=True)


@threadpool_limits.wrap(limits=1)
def run():
    verify()
    docs=source()
    data=json.loads((BANK/'features.json').read_text())
    for fold in ('0','2016','2017','2018'):
        ti,vi=D['blocks'][fold]
        check_split(ti,vi)
        y=np.array([R[i]['y'] for i in vi])
        j=primary(vi,docs)
        prior=json.loads((directory()/f'eval{fold}.json').read_text())
        for n,p in reference(fold):
            np.testing.assert_allclose(np.mean((np.array(p)[j]-y[j])**2),prior[n]['groups']['primary']['brier'])
        if fold=='0':
            assert (len(ti),len(vi),sum(j),sum(y[j]))==(4081,2235,465,219)
        cache={}
        frozen=peer_features(docs,fold)['rows']
        for n,s in (CORE | (CHECK if fold=='0' else {})).items():
            experiment(n,s,fold,docs,data,frozen,cache)


if __name__=='__main__':
    run()

