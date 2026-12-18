"""Fold-specific sparse pipelines, no held-out text or labels."""
from ..features.research import *
from ..models.fit import design,weights
from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import OneHotEncoder
from itertools import chain


SPECS=dict(M7='A B',M8title='title',M8abstract='abstract',M8='safe',M9='svd25',M9wide='svd50',
           M10='A B safe',M11='H A C F G',M12='H A safe',M13='A safe',
           Calendar='K',Component='L',M7plain='A',Style='A C',History='H A C',
           Similar='H A C F',Peer='H A C F G I',Full='combined',Light='basic',
           AllPlanRemoved='mask',Delay3='J A C F G',DelayedText='H A',FirstBase='A')
MAIN=['M7','M8','M9','M10','M11','M12','M13']


def fit_text(train,test):
    v=vector()
    return v,v.fit_transform(train),v.transform(test)


def latent(x,y,n):
    sv=TruncatedSVD(n_components=n,random_state=SEED,n_iter=5)
    return sv,sv.fit_transform(x),sv.transform(y)


def cohort(i):
    return R[i]['0']['cohort']=='emerging'


def run():
    docs=source()
    dest=OUT/digest(Path(__file__))[:12]
    dest.mkdir(exist_ok=True)
    (OUT/'run').write_text(dest.name)
    offsets=pq.read_table(PROC/'company_identifiers.parquet',columns=['offsets']).take([r['id'] for r in R])['offsets'].to_pylist()
    ids=sorted(set(chain.from_iterable(offsets)))
    fields='Company|PI Name|Contact Name|Contract|Agency Tracking Number|Duns|UEI|Award Title|Abstract|Topic Code|Branch|Solicitation Number|Award Amount|Phase|start'.split('|')
    raw=dict(zip(ids,pq.read_table(Path(SOURCE['output'])/CFG['snapshot']/'awards.parquet',columns=fields).take(ids).to_pylist()))
    for fold in ('0','2016','2017','2018'):
        train,val=D['blocks'][fold]
        assert max(deadline(date.fromisoformat(R[i]['origin']),30) for i in train)<min(date.fromisoformat(R[j]['origin']) for j in val)
        assert max(R[i]['origin'] for i in val)<'2019'
        peers=peer_features(docs,fold)['rows']
        for pop in ['pool','em','first']:
            ti=[i for i in train if pop=='pool' or cohort(i) and (pop=='em' or docs[i]['first'])]
            blocks={}
            def block(k):
                if k in blocks: return blocks[k]
                tick=clock()
                trans=0
                model=None
                extra={}
                if k.startswith('svd'):
                    x,z,_,_=block('safe')
                    model,x,z=latent(x,z,int(k[3:]))
                    extra['variance']=model.explained_variance_ratio_.sum()
                    labels=[k+'_'+str(j) for j in range(x.shape[1])]
                elif len(k)>1:
                    def doc(i):
                        return ('' if docs[i]['flags']['phase'] else docs[i]['safe']) if k=='mask' else docs[i][k]
                    model=vector()
                    x=model.fit_transform([doc(i) for i in ti])
                    begin=clock()
                    z=model.transform([doc(i) for i in val])
                    trans=clock()-begin
                    labels=model.get_feature_names_out().tolist()
                    extra.update(empty=int((z.getnnz(axis=1)==0).sum()),terms=len(labels))
                    sparse.save_npz(dest/f'{fold}_{pop}_{k}.npz',sparse.vstack([x,z]))
                elif k=='L':
                    model=OneHotEncoder(handle_unknown='ignore')
                    x=model.fit_transform([[R[i]['branch']] for i in ti])
                    z=model.transform([[R[i]['branch']] for i in val])
                    labels=model.get_feature_names_out().tolist()
                else:
                    def features(ix):
                        if k in ('H','J'):
                            return design([R[i]['0' if k=='H' else '3'] for i in ix],D['base'],D['base'])
                        def row(i):
                            a=docs[i]; r=R[i]['0']; p=peers[i]
                            calendar=[r[n] for n in D['base'][:3]]
                            return dict(A=calendar+a['structure'],K=calendar,
                                B=[np.log1p(a['amount'])]+p['prices'],C=a['style'],F=p['sim'],
                                G=p['density'],I=p['peer'])[k]
                        return np.array([row(i) for i in ix],float)
                    model=make_pipeline(SimpleImputer(strategy='median',add_indicator=True,keep_empty_features=True),StandardScaler())
                    x=model.fit_transform(features(ti))
                    z=model.transform(features(val))
                    labels=[k+str(j) for j in range(x.shape[1])]
                blocks[k]=(sparse.csr_matrix(x),sparse.csr_matrix(z),labels,model)
                meta=dict(seconds=clock()-tick,transform=trans,**extra)
                prefix=dest/f'{fold}_{pop}_{k}'
                prefix.with_suffix('.json').write_text(json.dumps(meta))
                prefix.with_suffix('.pkl').write_bytes(pickle.dumps((NOTICE,model)))
                return blocks[k]
            for name,spec in SPECS.items():
                if ('first' if name in ('M13','FirstBase') else 'em' if name=='M12' else 'pool')!=pop: continue
                if fold!='0' and name not in MAIN: continue
                path=dest/f'model-{fold}-{name}.json'
                if path.exists(): continue
                start=clock()
                cpu=time.process_time()
                keys=spec.split()+(['L'] if 'A' in spec.split() else [])
                parts=[block(k) for k in keys]
                x,z=[sparse.hstack([p[j] for p in parts],format='csr') for j in [0,1]]
                y=np.array([R[i]['y'] for i in ti])
                models=[]
                for c in PLAN['C'] if fold=='0' else [.1]:
                    tic=clock()
                    clf=LogisticRegression(C=c,max_iter=1000,tol=1e-6,random_state=SEED)
                    clf.fit(x,y,sample_weight=weights([R[i]['firm'] for i in ti]))
                    sec=clock()-tic
                    pred=clf.predict_proba(z)[:,1]
                    blob=pickle.dumps((NOTICE,keys,clf))
                    np.testing.assert_allclose(pickle.loads(blob)[2].predict_proba(z)[:,1],pred)
                    (dest/f'{path.stem}-{c}.pkl').write_bytes(blob)
                    models.append(dict(c=c,fit=sec,size=len(blob),pred=pred.tolist(),
                        beta=clf.coef_[0].tolist(),iterations=int(clf.n_iter_[0]),intercept=clf.intercept_[0]))
                timing={}
                if fold=='0' and name in MAIN:
                    def from_text():
                        i=val[0]
                        a=aggregate([raw[j] for j in offsets[i]],date.fromisoformat(R[i]['origin']))
                        pieces=[]
                        for key,(_,test,_,est) in zip(keys,parts):
                            if key in ('safe','title','abstract'):
                                pieces.append(est.transform([a[key]]))
                            elif key.startswith('svd'):
                                pieces.append(sparse.csr_matrix(est.transform(blocks['safe'][3].transform([a['safe']]))))
                            else: pieces.append(test[:1])
                        return clf.predict_proba(sparse.hstack(pieces,format='csr'))
                    np.testing.assert_allclose(from_text()[0,1],pred[0],atol=1e-9)
                    for label,fn in [('text',from_text),('one',lambda:clf.predict_proba(z[:1])),('batch',lambda:clf.predict_proba(z[:1000]))]:
                        for _ in range(3): fn()
                        elapsed=[]
                        for _ in range(101):
                            tick=clock()
                            fn()
                            elapsed.append((clock()-tick)*1000)
                        timing[label]=np.percentile(elapsed,[50,95,99]).tolist()
                rec=dict(timing=timing,name=name,fold=fold,pop=pop,keys=keys,train=len(ti),hits=int(y.sum()),
                         labels=sum([p[2] for p in parts],[]),models=models,peak=peak(),
                         seconds=clock()-start,cpu=time.process_time()-cpu,notice=NOTICE)
                tmp=path.with_suffix('.tmp')
                tmp.write_text(json.dumps(rec,allow_nan=False))
                tmp.replace(path)
                print(fold,name,len(ti),z.shape,flush=True)


if __name__=='__main__':
    run()
