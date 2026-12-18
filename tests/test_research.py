import unittest
from src.models.content_eval import *
from src.models.screening import select


class Research(unittest.TestCase):
    def test_identity(self):
        row={'Company':'Example Inc','PI Name':'Jordan Black','Contract':'XYZ-12345'}
        self.assertEqual(clean('Example Inc Jordan Black XYZ-12345 <b>laser</b> a@b.com',row),'laser')

    def test_plan(self):
        self.assertFalse(flags('will build in phase II',2013)['outcome'])
        self.assertTrue(flags('phase II was awarded',2013)['outcome'])
        self.assertTrue(flags('December 2015',2013)['later'])

    def test_trigger(self):
        t=date(2014,1,31)
        a=dict(Phase='Phase I',start=t,Branch='Army',Abstract='')
        a.update({'Award Title':'laser','Award Amount':'50','Topic Code':'a','Solicitation Number':'b'})
        b=dict(a,Abstract='optics')
        self.assertEqual(aggregate([a,b],t),aggregate([b,a],t))
        self.assertEqual(aggregate([a],t)['style'][-1],1)
        with self.assertRaises(ValueError): aggregate([dict(a,Phase='Phase II')],t)
        with self.assertRaises(ValueError): aggregate([a],eom(t,-1))

    def test_frozen(self):
        x=['laser sensing','optical sensing','laser optical']*4
        v,a,b=fit_text(x,['secretfuture'])
        u,c,d=fit_text(x,['changed test data'])
        self.assertEqual(v.vocabulary_,u.vocabulary_)
        np.testing.assert_array_equal(v.idf_,u.idf_)
        self.assertEqual(b.nnz,0)
        self.assertTrue(sparse.issparse(a))
        l,y,_=latent(a,b,2)
        m,z,_=latent(c,d,2)
        np.testing.assert_allclose(l.components_,m.components_)
        np.testing.assert_allclose(y,z)
        np.testing.assert_allclose(v.transform(['laser sensing'])@a[0].toarray().T,[[1]])
        model=LogisticRegression().fit(a,[0,1,0]*4)
        pipe=make_pipeline(v,model)
        np.testing.assert_allclose(pipe.predict_proba(x),pickle.loads(pickle.dumps(pipe)).predict_proba(x))

    def test_boundaries(self):
        docs=[dict(safe=x,abstract=x) for x in ('laser','fiber')]
        rows=[dict(origin='2017-01-31',firm='A'),dict(origin='2017-02-28',firm='B')]
        self.assertFalse(external(0,1,docs,rows))
        self.assertFalse(external(1,0,docs,rows,1))
        self.assertTrue(external(1,0,docs,rows))
        self.assertFalse(external(1,0,[docs[0]]*2,rows))
        rows[1]['firm']='A'
        self.assertFalse(external(1,0,docs,rows))

    def test_isolation(self):
        docs=source()
        self.assertEqual(primary(D['blocks']['0'][1],docs).sum(),465)
        for fold,(tr,va) in D['blocks'].items():
            self.assertTrue(set(tr).isdisjoint(va))
            self.assertLess(max(R[i]['origin'] for i in tr+va),'2019')
            if (OUT/f'peers_{fold}_0.json').exists():
                p=peer_features(docs,fold)
                self.assertEqual(set(p['order']),set(tr))
                for i in tr+va:
                    x=p['rows'][i]
                    if x['sim'][0]!=None:
                        self.assertTrue(-1e-8<=1-x['sim'][0]<=1)
                    if R[i]['origin']<'2013-08': self.assertIsNone(x['peer'][0])

    def test_rank(self):
        x={1:[('a',.2,True,0),('b',.2,True,1)]}
        self.assertEqual(select(x,'once',416),select(x,'once',416))
        self.assertEqual(screen(np.array([0,1]),np.array([.2,.2]),['a','b'],[1,1])[1]['0.1'][0],.5)

    def test_peer_perturbation(self):
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from src.features import research
        with TemporaryDirectory(dir=OUT) as folder:
            rows=[dict(origin=t,firm=k,branch='Army',y=1) for t,k in
                  [('2011-01-31','a'),('2013-06-30','b'),('2013-07-31','c'),('2013-08-31','d'),('2014-04-30','e')]]
            docs=[dict(safe='laser optics '+s,abstract=s,amount=100) for s in ['air','beam','metal','light','blue']]
            blocks={n:([0,1,2,3,4],[]) for n in ('a','b')}
            with patch.multiple(research,R=rows,D={'blocks':blocks},OUT=Path(folder)):
                old=peer_features(docs,'a')['rows']
                self.assertEqual(old[2]['peer'][2],0)
                self.assertEqual(old[3]['peer'][2],1)
                self.assertEqual(old[3]['prices'],[None]*3)
                docs[4].update(safe='future',amount=100000)
                for i in (1,2,3,4): rows[i]['y']=0
                self.assertEqual(old[:4],peer_features(docs,'b')['rows'][:4])
