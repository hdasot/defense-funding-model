"""Integrity and inference replay on trusted locally generated development artifacts."""
from .phase4c import *
from ..features.dynamic_peers import AWARDS,IDS


@threadpool_limits.wrap(limits=1)
def run():
    verify()
    tic=clock()
    cpu=time.process_time()
    docs=source()
    data=json.loads((BANK/'features.json').read_text())
    fixed=D['blocks']['0'][1]
    i=fixed[0]
    offsets=pq.read_table(IDS,columns=['offsets']).take([R[i]['id']])['offsets'][0].as_py()
    cols='Company|PI Name|Contact Name|Contract|Agency Tracking Number|Duns|UEI|Award Title|Abstract|Topic Code|Branch|Solicitation Number|Award Amount|Phase|start'.split('|')
    raw=pq.read_table(AWARDS,columns=cols).take(offsets).to_pylist()
    def text():
        return refine(aggregate(raw,date.fromisoformat(R[i]['origin']))['safe'])
    assert text()==refine(docs[i]['safe'])
    info=dict(clean=latency(text),raw={},batch={},heads={},count=0)
    for fold in ['0','2016','2017','2018']:
        ti,vi=D['blocks'][fold]
        check_split(ti,vi)
        for n in (CORE | (CHECK if fold=='0' else {})):
            path=RUN/f'{fold}-{n}.json'
            rec=json.loads(path.read_text())
            assert all(digest(RUN/k)==v for k,v in rec['files'].items())
            _,keys,est,clf=pickle.loads(path.with_suffix('.pkl').read_bytes())
            z=(np.load(path.with_suffix('.npz'))['x'] if 'E' in keys else sparse.load_npz(path.with_suffix('.npz')))[rec['train']:]
            assert z.shape[0]==len(vi)
            np.testing.assert_allclose(clf.predict_proba(z)[:,1],rec['p'],atol=1e-10)
            info['count']+=1
            if fold!='0': continue
            if n in CORE or n in ('Position','NoTiming'):
                info['batch'][n]=latency(lambda:clf.predict_proba(z[:1000]))
            if n in ('M17','M18','M19','M19first','Position'):
                width=len(est['W'].vocabulary_)
                offset=0
                for k in keys[:keys.index('W')]:
                    offset+=len(est[k].get_feature_names_out())
                def raw_prediction():
                    matrix=sparse.hstack([z[:1,:offset],est['W'].transform([text()]),z[:1,offset+width:]],format='csr')
                    return clf.predict_proba(matrix)[0,1]
                np.testing.assert_allclose(raw_prediction(),rec['p'][0])
                info['raw'][n]=latency(raw_prediction)
            if n in ['M14','M18','NoTiming']:
                info['heads'][n]=[float(np.mean(rec['p'])),float(np.std(rec['p']))]
    for n in CORE | CHECK:
        pol=json.loads((RUN/f'{n}-policy.json').read_text())
        assert pol['source']==digest(RUN/f'0-{n}.json') and len(pol['results'])==15
    for subset in [ti for ti in D['blocks']['0']]:
        assert all(data[i]['budget'][0]['dod']['reference']==data[i]['cal']['fy']-1 for i in subset)
    info.update(seconds=clock()-tic,cpu=time.process_time()-cpu,peak=peak())
    save(RUN/'replay.json',info)
    save(RUN/'manifest.json',dict(bank=digest(BANK/'manifest.json'),versions=[sklearn.__version__,np.__version__],
         code={str(p):digest(p) for p in Path('src/models').glob('phase4c*.py')},
         files={p.name:digest(p) for p in RUN.iterdir() if p.name!='manifest.json'}))
    print(info)


if __name__=='__main__':
    run()
