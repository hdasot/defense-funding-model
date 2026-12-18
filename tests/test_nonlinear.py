"""Exercise 5A against local development artifacts, never the test population."""
import unittest
from pathlib import Path
import numpy as np


@unittest.skipUnless(Path('artifacts/5a/diagnostic.json').exists(),'requires 5A development cache')
class Nonlinear(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from src.models import nonlinear_audit as m
        cls.m=m
        cls.x,cls.v,cls.names=m.matrix('0','C')

    def test_schema(self):
        self.assertEqual(self.x.shape,(4081,len(self.names)))
        self.assertEqual(len(self.v),2235)
        self.assertFalse({'firm','id','y','growth','budget','pending'} & set(self.names))
        self.assertTrue(all(len(set(self.m.matrix('0',k)[2]))==self.m.matrix('0',k)[0].shape[1] for k in 'ABCDE'))

    def test_preprocessing(self):
        a=np.array([[1.,np.nan],[3,1],[2,2]])
        pre=self.m.prep('M20','base',a)
        pre.transform([[99,99]])
        self.assertEqual(pre.transform([[np.nan,np.nan]]).tolist(),[[2,1.5,1]])
        self.assertIsNone(self.m.prep('M22','base',a))

    def test_weights(self):
        w=self.m.weights(['a','a','b'])
        self.assertEqual(w.mean(),1)
        self.assertEqual(w[0]+w[1],w[2])

    def test_seed(self):
        self.assertEqual(len(set(self.m.jobs())),63)
        for n in self.m.NAMES[:5]:
            model=self.m.make(n,False,416,self.x,self.names)
            self.assertEqual(model.random_state,416)

    def test_maturity(self):
        for fold in self.m.FOLDS:
            self.m.check_split(*self.m.D['blocks'][fold])

    def test_feature_order(self):
        np.testing.assert_equal(self.x[:,:26],self.m.matrix('0','B')[0])
        np.testing.assert_equal(self.v,self.m.matrix('0','D')[1][:,:self.v.shape[1]])

    def test_serialization(self):
        for job in self.m.jobs():
            a=self.m.load5(job)
            fold,n,c,mode=job
            v=self.m.matrix(fold,c,int(mode) if mode.isdigit() else 0)[1]
            p=self.m.predict5(job,v)
            self.assertTrue(((p>=0)&(p<=1)).all())
            np.testing.assert_allclose(p,a['p'],atol=1e-12,rtol=1e-10)

    def test_delay(self):
        a=self.m.matrix('0','C',6)[1]
        np.testing.assert_equal(a[:,:32],self.v[:,:32])
        self.assertTrue((a[:,35]<=self.v[:,35]).all())

    def test_frozen_text(self):
        tf=self.m.pickle.loads((self.m.directory()/'0_pool_safe.pkl').read_bytes())[1]
        prior=tf.idf_.copy()
        tf.transform(['neverobservedfuturetoken'])
        np.testing.assert_equal(prior,tf.idf_)
        self.assertNotIn('neverobservedfuturetoken',tf.vocabulary_)

    def test_future_perturbation(self):
        m=self.m
        ti,vi=m.D['blocks']['0']
        self.assertLess(max(r['origin'] for r in m.R),'2019')
        rows=m.R+[dict(origin='2022-12-31',y=0,amount=0)]
        def fit():
            ix=[i for i in ti if rows[i]['origin']<'2015']
            model=m.make('M22',False,416,self.x,self.names)
            model.fit(self.x[:len(ix)],[rows[i]['y'] for i in ix])
            return m.prob(model,self.v[:12])
        with m.threadpool_limits(limits=1):
            before=fit()
            rows[-1].update(y=1,amount=1e9)
            np.testing.assert_equal(before,fit())

    def test_resampling(self):
        y=np.arange(48)%2
        p=y*.4+.3
        t=np.repeat(np.arange(24),2)
        g=self.m.calc(y,np.arange(48),t,p)
        self.assertEqual(g['slots'],24)
        self.assertTrue(all(all(v==0 for v in a) for a in self.m.paired(y,t,p,p,g,g).values()))

    def test_latency(self):
        calls=[]
        q=self.m.timing(lambda:calls.append(1))
        self.assertEqual(len(calls),26)
        self.assertTrue(0<=q[0]<=q[1]<=q[2])

    def test_screens(self):
        months={k:[(i,1,True,i) for i in range(10)] for k in range(12)}
        self.assertEqual(self.m.select(months,'once',416),self.m.select(months,'once',416))
        self.assertEqual(len({a[0] for a,b in self.m.select(months,'once',416)}),10)
